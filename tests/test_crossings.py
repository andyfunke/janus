"""Frozen offline consumer expectations. Standard library only."""
from pathlib import Path
from copy import deepcopy
import json, unittest, itertools
from janus import core as legacy

def load(key='build'):
    return json.loads((Path(__file__).parent.parent/'examples'/(key+'.json')).read_text(encoding='utf8'))

def recut(q):
    v=deepcopy(q)
    v['cut']='new-cut'
    for o in v['observations']:o['cut']=v['cut']
    return v

def check_table():
    # From the four authored cases A to D, without calling the comparator.
    return [
      (None,None,'ABCD',['trace'],'export'),
      (None,False,'CD',['launch','trace'],'export'),
      (None,True,'AB',['trace'],'export'),
      (False,None,'AD',['producer','trace'],'correct-target'),
      (False,False,'D',['launch','producer','trace'],None),
      (False,True,'A',['producer','trace'],None),
      (True,None,'BC',['trace'],'correct-target'),
      (True,False,'C',['launch','trace'],None),
      (True,True,'B',['archive','trace'],None)]

def packet(q,call):
    return dict(occurrence=call,request=deepcopy(q),result=legacy.compare(q))

def run_negative_controls():
    q=load()
    p=[packet(q,'P'),packet(q,'Q')]
    bad=[p[0],p[0]]
    assert len(bad)==len(p) and [x['occurrence'] for x in bad]!=['P','Q']
    assert all(x['result']==legacy.compare(x['request']) for x in bad)
    a=recut(q)
    a['steps'][0]['operands']='revision-2'
    old=legacy.reopen(q,a)
    prior=legacy.bloom(q,'A','plan',[],1)
    cycle=legacy.bloom(recut(q),'A','plan',[prior['signature']],1)
    assert old['changed']==[] and cycle['stop'] is None
    assert len(set((a,b) for a,b,*_ in check_table()))==9
    assert all(len(list(t))==len(set(t)) for _,_,t,_,_ in check_table())
    print(json.dumps(dict(passing_local_receipts=[x['occurrence'] for x in bad],required=['P','Q'],
       unchanged_evidence_rows=old['changed'],changed_operand=a['steps'][0]['operands'],
       literal_cycle_guard=cycle['stop'],prior=prior['signature'],new=cycle['signature'],
       oracle=check_table()),indent=2))

class Crossings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import janus as bridge
        cls.engine=bridge
    def test_bind(self):
        p,q=load(),load('intent')
        a,b=packet(p,'P'),packet(q,'Q')
        expected={'P':p,'Q':q}
        for ls in ([a,b],[b,a]):
            r=self.engine.consume(expected,ls)
            self.assertEqual(r,{'P':a['result'],'Q':b['result']})
        for ls in ([a,a],[a],[b,a,a],[dict(a,occurrence='Q'),dict(b,occurrence='P')],
                   [dict(a,result=b['result']),b],[a,dict(b,result=dict(b['result'],effects=['write']))],
                   [dict(a,request=dict(p,budget=20)),b],[a,dict(b,extra='command')]):
            with self.assertRaises(ValueError):self.engine.consume(expected,ls)
    def test_purity(self):
        p=load()
        r=packet(p,'P')
        out=self.engine.consume({'P':p},[r])
        out['P']['live'].clear()
        self.assertEqual(r,packet(p,'P'))
        self.assertEqual(self.engine.consume({'P':p},[r])['P']['live'],list('ABCD'))
    def test_rebind(self):
        q=load()
        for field in ('effect','receiver','authority','operands','order','prerequisites','recovery'):
            other=recut(q)
            other['steps'][1][field]='revised'
            r=self.engine.revise(q,other)
            self.assertEqual(r['steps'],['producer'])
            self.assertEqual(r['readers'],['A','D'])
            self.assertEqual(r['current'],legacy.compare(other))
        other=recut(q)
        other['steps'].reverse()
        other['worlds'].reverse()
        self.assertEqual(self.engine.revise(q,other)['readers'],[])
        with self.assertRaises(ValueError):
            self.engine.revise(q,dict(q,scope='open',residual='unexamined'))
    def test_withdraw(self):
        q=load('no-export')
        z=recut(load())
        r=self.engine.revise(q,z)
        self.assertEqual(r['current']['live'],list('ABCD'))
        self.assertEqual(r['current']['common'],['trace'])
        self.assertEqual(r['readers'],list('ABCD'))
        self.assertFalse(self.engine.revise(q,q)['readers'])
    def test_child(self):
        q=load()
        x=self.engine.refine(q,'A','plan',[],2)
        self.assertIsNone(x['stop'])
        path=[x['guard']]
        other=recut(q)
        other['depth']=1
        other['budget']=2
        other['worlds'].reverse()
        self.assertEqual(self.engine.refine(other,'A','plan',path,1)['stop'],'cycle')
        self.assertIsNone(self.engine.refine(load('no-export'),'A','plan',path,1)['stop'])
        self.assertEqual(self.engine.refine(other,'A','other',path,0)['stop'],'limit')
        self.assertEqual(x['siblings'],list('BCD'))
        self.assertEqual(x['effects'],[])
    def test_profile(self):
        for a,b,ids,common,probe in check_table():
            p=load()
            for key,val in [('export',a),('correct-target',b)]:
                if val is not None:p['observations'].append(dict(p['observations'][0],id=key,check=key,value=val))
            for perm in itertools.permutations(p['worlds']):
                q=dict(p,worlds=list(perm))
                r=self.engine.compare(q)
                self.assertEqual((r['live'],r['common'],(r['probe'] or {}).get('check'),r['effects']),
                                 (list(ids),common,probe,[]))
    def test_holds(self):
        for status in ('gap','conflict','no-survivor'):
            p=load()
            if status=='gap':p.update(scope='open',residual='other causes')
            if status=='conflict':p['observations'].append(dict(p['observations'][0],id='different',value=True))
            if status=='no-survivor':p['observations'][0]['value']=True
            r=self.engine.compare(p)
            self.assertEqual((r['status'],r['common'],r['effects']),(status,[],[]))
            if status!='gap':self.assertIsNone(r['probe'])

if __name__=='__main__':run_negative_controls()
