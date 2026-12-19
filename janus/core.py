"""Janus 0.1. Offline comparison of host-normalized cases. No host operations."""
from collections import defaultdict
from itertools import combinations
import json

def require(ok, why):
    if not ok:
        raise ValueError(why)

def token(s):
    return type(s) is str and bool(s.strip())

def record(d, keys):
    require(type(d) is dict and set(d) == set(keys.split()), "expected fields " + keys)

def seq(x, limit=64):
    require(type(x) is list and len(x) <= limit, "array bound or type")
    return x

def names(x):
    require(all(map(token, seq(x))) and len(x) == len(set(x)), "duplicate or empty name")
    return x

def count(x, limit):
    require(type(x) is int and 0 <= x <= limit, "invalid integer or bound")
    return x

def frame(q):
    record(q, "case cut receiver choice root local scope residual depth budget worlds steps checks observations")
    require(all(token(q[k]) for k in "case cut receiver choice root local".split()), "missing frame")
    require(q["scope"] in ("closed","open"), "scope")
    require(type(q["residual"]) is str and bool(q["residual"].strip()) == (q["scope"]=="open"), "declare residual")
    count(q["depth"],8)
    count(q["budget"],10**6)
    return {k:q[k] for k in "case cut receiver choice root local scope residual depth budget".split()}

def index(rows, keys, limit=64):
    out={}
    for row in seq(rows,limit):
        record(row,keys)
        key=row["id"]
        require(token(key) and key not in out, "duplicate or missing id")
        out[key]=row
    return out

def fork(q):
    worlds=index(q["worlds"], "id given needs predicts")
    require(worlds, "empty world inventory")
    for w in worlds.values():
        names(w["given"])
        require(w["given"], "unbound world")
    require(len({tuple(sorted(w["given"])) for w in worlds.values()})==len(worlds), "split ambiguous assumptions")
    return worlds

def project(q, worlds):
    steps=index(q["steps"],"id receiver effect operands prerequisites order authority recovery")
    for s in steps.values():
        require(all(map(token,s.values())), "incomplete step pin")
    checks=index(q["checks"],"id cost allowed")
    for c in checks.values():
        count(c["cost"],10**6)
        require(type(c["allowed"]) is bool,"permission type")
    for w in worlds.values():
        require(set(names(w["needs"])) <= steps.keys(), "unbound step")
        p=w["predicts"]
        require(type(p) is dict and p.keys() <= checks.keys() and all(type(v) is bool for v in p.values()),"prediction")
    return steps,checks

def contest(worlds, check):
    return {side:sorted(k for k,w in worlds.items() if w["predicts"].get(check) is value)
            for side,value in (("yes",True),("no",False),("unknown",None))}

def share(q, worlds, checks):
    observations=index(q["observations"],"id case cut origin check given value",256)
    joined={k:defaultdict(list) for k in worlds}
    excluded={}
    for key,o in observations.items():
        require(all(token(o[t]) for t in ("case","cut","origin","check")) and type(o["value"]) is bool,"observation")
        conditions=set(names(o["given"]))
        if (o["case"],o["cut"]) != (q["case"],q["cut"]):
            excluded[key]="other frame"
            continue
        require(o["check"] in checks,"unknown check")
        matched=False
        for k,w in worlds.items():
            if conditions <= set(w["given"]):
                joined[k][o["check"]].append(o)
                matched=True
        if not matched:
            excluded[key]="outside represented conditions"
    return joined,excluded

def reconcile(worlds, joined):
    out={}
    for key,w in worlds.items():
        support=[]; defeat=[]; conflict=[]; origins=set(); seen=[]
        for check,obs in joined[key].items():
            vals={o["value"] for o in obs}
            ids=sorted(o["id"] for o in obs)
            seen.extend(ids)
            origins.update(o["origin"] for o in obs)
            if len(vals)>1:
                conflict.extend(ids)
            elif check in w["predicts"]:
                (support if w["predicts"][check] in vals else defeat).extend(ids)
        status="conflict" if conflict else "defeated" if defeat else "live"
        out[key]=dict(status=status,support=sorted(support),defeat=sorted(defeat),
                      conflict=sorted(conflict),seen=sorted(seen),origins=sorted(origins),
                      missing=sorted(w["predicts"].keys()-joined[key].keys()))
    return out

def intersect(q, worlds, outcomes):
    live=sorted(k for k,v in outcomes.items() if v["status"]=="live")
    if any(v["conflict"] for v in outcomes.values()):
        return live,[],"conflict"
    if not live:
        return live,[],"no-survivor"
    if q["scope"]=="open":
        return live,[],"gap"
    common=set.intersection(*(set(worlds[k]["needs"]) for k in live))
    return live,sorted(common),"bounded"

def probe(q, worlds, live, checks, joined):
    # Rank only guaranteed contrasts between different projected step sets.
    choices=[]
    for k,c in checks.items():
        if not c["allowed"] or c["cost"]>q["budget"]:
            continue
        pairs=[]
        for a,b in combinations(live,2):
            x,y=worlds[a],worlds[b]
            if set(x["needs"])==set(y["needs"]) or k in joined[a] or k in joined[b]:
                continue
            if k in x["predicts"] and k in y["predicts"] and x["predicts"][k]!=y["predicts"][k]:
                pairs.append([a,b])
        if pairs:
            choices.append((-len(pairs),c["cost"],k,pairs))
    if not choices:
        return None
    neg,cost,k,pairs=min(choices)
    return dict(check=k,cost=cost,separates=pairs,faces=contest({i:worlds[i] for i in live},k),
                inconclusive="Preserve both cases. Ask Galileo for the missing observation.")

def compare(q):
    f=frame(q)
    worlds=fork(q)
    steps,checks=project(q,worlds)
    joined,excluded=share(q,worlds,checks)
    out=reconcile(worlds,joined)
    live,common,status=intersect(q,worlds,out)
    next_check=probe(q,worlds,live,checks,joined) if status in ("bounded","gap") else None
    return dict(frame=f,status=status,worlds=out,live=live,common=common,
                conditional={k:sorted(set(worlds[k]["needs"])-set(common)) for k in live},
                excluded=excluded,probe=next_check,effects=[])

def bloom(q, parent, distinction, on_path, remaining):
    """Return a suspended question or an external refinement proposal only."""
    before=compare(q)
    require(parent in before["live"] and token(distinction),"invalid child question")
    count(remaining,q["budget"])
    w=fork(q)[parent]
    signature=[q["case"],q["cut"],sorted(w["given"]),distinction]
    stop=("conflict" if before["status"]=="conflict" else "cycle" if signature in on_path
          else "limit" if q["depth"]>=8 or not remaining else None)
    return dict(parent=parent,at=before["frame"],signature=signature,
                siblings=sorted(set(before["live"])-{parent}),remaining=remaining,
                depth=q["depth"] if stop else q["depth"]+1,stop=stop,effects=[])

def reopen(old,new):
    """Full replay across cuts. Report changed world rows and whole-result change."""
    a,b=compare(old),compare(new)
    require(old["case"]==new["case"], "different decision")
    require(old==new or old["cut"]!=new["cut"], "changed bytes require fresh cut")
    keys=a["worlds"].keys()|b["worlds"].keys()
    return dict(previous=a,current=b,changed=sorted(k for k in keys if a["worlds"].get(k)!=b["worlds"].get(k)),
                revised=a!=b,effects=[])

def unique(pairs):
    d={}
    for k,v in pairs:
        require(k not in d,"duplicate JSON field")
        d[k]=v
    return d

