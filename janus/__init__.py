"""Janus 0.2.1. Pure offline joins for trusted, normalized 0.1 packets."""
from copy import deepcopy
import json
from . import core as prior

def encoded(x):
    return json.dumps(x,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':'))

def compare(request):
    """Expose every restriction and conditional result without sharing mutable state."""
    return deepcopy(prior.compare(request))

def consume(expected, returns):
    """Validate a complete batch against independently retained occurrence bindings."""
    prior.require(type(expected) is dict and expected and all(map(prior.token,expected)), 'expected callers')
    prior.require(type(returns) is list and len(returns)==len(expected),'return count')
    out={}
    for row in returns:
        prior.record(row,'occurrence request result')
        key=row['occurrence']
        prior.require(prior.token(key) and key in expected and key not in out,'wrong or repeated occurrence')
        request=expected[key]
        prior.require(encoded(request)==encoded(row['request']),'unexpected request')
        actual=compare(request)
        prior.require(encoded(actual)==encoded(row['result']),'unexpected result')
        out[key]=actual
    return out

def index(q,field):
    return {x['id']:x for x in q[field]}

def _fact(o):
    return (o['origin'], o['check'], tuple(sorted(o['given'])), o['value'])


def _applied(q, result):
    return {o['id']: _fact(o) for o in q['observations']
            if o['id'] not in result['excluded']}


def revise(old,new):
    """Diff evidence and actual step bindings. Recompute the entire comparison."""
    prior.require(old['case']==new['case'],'different case')
    prior.require(old['cut']!=new['cut'] or encoded(old)==encoded(new),'changed input at same cut')
    a,b=compare(old),compare(new)
    x,y=index(old,'steps'),index(new,'steps')
    steps={k for k in x.keys()|y.keys() if x.get(k)!=y.get(k)}
    u,v=index(old,'worlds'),index(new,'worlds')
    before, after = _applied(old, a), _applied(new, b)
    rebound = {i for i in before.keys() & after.keys() if before[i] != after[i]}
    readers=set()
    global_change=any(old[k]!=new[k] for k in ('receiver','choice','root','local','scope','residual','depth','budget'))
    global_change |= index(old,'checks')!=index(new,'checks')
    for k in u.keys()|v.keys():
        uses=set(u.get(k,{}).get('needs',[])+v.get(k,{}).get('needs',[]))
        if (global_change or steps & uses or u.get(k)!=v.get(k)
                or a['worlds'].get(k)!=b['worlds'].get(k)
                or a['conditional'].get(k)!=b['conditional'].get(k)
                or rebound.intersection(a['worlds'][k]['seen'])):
            readers.add(k)
    return dict(previous=a,current=b,steps=sorted(steps),readers=sorted(readers),
                revised=encoded(old)!=encoded(new),effects=[])

def refine(q,parent,distinction,path,remaining):
    """Use stable semantic tokens and qualified facts, excluding administrative cut IDs."""
    comparison = compare(q)
    prior.require(type(path) is list and all(map(prior.token,path)), 'path of saved guard strings')
    prefix = 'janus-dispute-v2:'
    prior.require(all(g.startswith(prefix) for g in path),
                  'obsolete guard: rebuild the path from saved ancestor packets')
    result=deepcopy(prior.bloom(q,parent,distinction,[],remaining))
    facts = sorted(set(_applied(q, comparison).values()))
    # World labels may rotate. Premises uniquely identify each admitted world.
    rivals = sorted((sorted(w['given']), sorted(w['needs']), w['predicts'])
                    for w in q['worlds'])
    selected = sorted(index(q,'worlds')[parent]['given'])
    guard = prefix + encoded([
        q['case'], q['receiver'], q['choice'], q['local'], q['root'],
        q['scope'], q['residual'], distinction, selected, rivals,
        index(q,'steps'), index(q,'checks'), facts])
    result['guard']=guard
    if result['stop'] is None and guard in path:
        result.update(stop='cycle',depth=q['depth'])
    return result
