"""Run from this folder with python -B -m unittest -v."""
from copy import deepcopy
from itertools import product
from pathlib import Path
import json
import unittest
from janus import core as j

def load(name):
    return json.loads((Path(__file__).parent.parent/'examples'/(name+'.json')).read_text(encoding='utf8'))

class Checks(unittest.TestCase):
    def setUp(self):
        self.q=load('build')
        self.b=load('no-export')
    def check(self,q=None):
        r=j.compare(q if q is not None else self.q)
        self.assertEqual(r['effects'],[])
        return r
    def add(self,k,value,**parts):
        r=dict(self.q['observations'][0],id='r'+str(len(self.q['observations'])+1),check=k,value=value)
        r.update(parts)
        self.q['observations'].append(r)
    def test_frame(self):
        self.assertEqual(self.check()['frame']['receiver'],'Inquisitor')
        for key in ('root','local','cut','choice','receiver','case'):
            with self.assertRaises(ValueError): self.check(dict(self.q,**{key:''}))
    def test_fork(self):
        self.assertEqual(self.check()['live'],list('ABCD'))
        self.q['worlds'][3]['given']=self.q['worlds'][0]['given'][::-1]
        with self.assertRaises(ValueError): self.check()
    def test_project(self):
        self.assertEqual(self.check()['conditional']['D'],['launch','producer'])
        self.q['worlds'][0]['needs'].append('dangling')
        with self.assertRaises(ValueError): self.check()
    def test_contest(self):
        self.assertEqual(self.check()['probe']['faces'],dict(yes=list('BC'),no=list('AD'),unknown=[]))
        del self.q['worlds'][0]['predicts']['export']
        self.add('export',True)
        self.assertEqual(self.check()['live'],list('ABC'))
    def test_share(self):
        self.add('export',True,given=['right-target'])
        self.assertEqual(self.check()['live'],list('BCD'))
        self.assertEqual(self.check()['worlds']['B']['origins'],['launch-trace'])
        self.assertEqual(self.check()['worlds']['D']['seen'],['r1'])
    def test_stale(self):
        self.add('export',False,cut='yesterday')
        self.add('export',False,case='elsewhere')
        self.add('start',True,given=['unreachable'])
        self.assertEqual(len(self.check()['excluded']),3)
        self.assertEqual(self.check()['live'],list('ABCD'))
    def test_reconcile(self):
        r=self.check(self.b)
        self.assertEqual(r['live'],list('AD'))
        self.assertEqual(r['worlds']['C']['defeat'],['r2'])
        self.assertEqual(r['worlds']['C']['support'],['r1'])
    def test_conflict(self):
        self.add('export',True)
        self.add('export',False)
        r=self.check()
        self.assertEqual((r['status'],r['common'],r['probe']),('conflict',[],None))
    def test_empty(self):
        self.q['observations'][0]['value']=True
        r=self.check()
        self.assertEqual((r['status'],r['common'],r['probe']),('no-survivor',[],None))
    def test_intersect(self):
        self.assertEqual(self.check()['common'],['trace'])
        for field in ('receiver','effect','operands','prerequisites','order','authority','recovery'):
            q=deepcopy(self.q)
            q['steps'].append(dict(q['steps'][0],id='altered',**{field:'different'}))
            q['worlds'][0]['needs'][0]='altered'
            self.assertEqual(self.check(q)['common'],[])
    def test_open(self):
        q=dict(self.q,scope='open',residual='another interface')
        self.assertEqual(self.check(q)['common'],[])
        with self.assertRaises(ValueError):self.check(dict(q,residual=''))
    def test_probe(self):
        self.assertEqual(self.check()['probe']['check'],'export')
        self.q['checks'][0]['allowed']=False
        self.assertEqual(self.check()['probe']['check'],'correct-target')
        self.q['budget']=1
        self.assertIsNone(self.check()['probe'])
    def test_bloom(self):
        def run(path=[],n=1):
            return j.bloom(self.q,'A','was a plan consumed?',path,n)
        x=run()
        self.assertEqual(x['siblings'],list('BCD'))
        self.assertEqual(x['depth'],1)
        self.assertEqual(run([x['signature']])['stop'],'cycle')
        self.assertEqual(run(n=0)['stop'],'limit')
        with self.assertRaises(ValueError):run(n=5)
        self.q['depth']=8
        self.assertEqual(run()['stop'],'limit')
    def test_reopen(self):
        c=deepcopy(self.q)
        c['cut']=c['observations'][0]['cut']='cut-3'
        r=j.reopen(self.b,c)
        self.assertEqual(r['current'],self.check(c))
        self.assertEqual(r['current']['live'],list('ABCD'))
        self.assertEqual(r['previous']['live'],list('AD'))
        self.assertFalse(j.reopen(c,c)['revised'])
        with self.assertRaises(ValueError): j.reopen(c,dict(c,observations=[]))
    def test_reopen_local(self):
        c=deepcopy(self.q)
        self.add('export',True,given=['right-target'])
        self.q['cut']='cut-4'
        for r in self.q['observations']:r['cut']='cut-4'
        self.assertEqual(j.reopen(c,self.q)['changed'],['A','B'])
    def test_order(self):
        before=self.check(self.b)
        for k in ('observations','worlds','steps','checks'):self.b[k].reverse()
        self.assertEqual(self.check(self.b),before)
    def test_intent(self):
        r=self.check(load('intent'))
        self.assertEqual(r['common'],['format'])
        self.assertIsNone(r['probe'])
        self.assertEqual(len(r['live']),2)
    def test_integrity(self):
        with self.assertRaises(ValueError):j.unique([('cut','a'),('cut','b')])
        with self.assertRaises(ValueError):self.check(dict(self.q,dispatch=True))
        with self.assertRaises(ValueError):self.check(dict(self.q,budget=True))
        self.q['observations']*=2
        with self.assertRaises(ValueError):self.check()
    def test_bounds(self):
        for a in ('steps','worlds','checks','observations'):
            lim=256 if a=='observations' else 64
            rows=[dict(self.q[a][0],id=str(i)) for i in range(lim+1)]
            with self.assertRaisesRegex(ValueError,'array bound'):self.check(dict(self.q,**{a:rows}))
    def test_table(self):
        # Independent truth table. Bits describe export and correct target.
        bits={'A':(0,1),'B':(1,1),'C':(1,0),'D':(0,0)}
        for a,b in product((None,False,True),repeat=2):
            self.q=load('build')
            if a is not None:self.add('export',a)
            if b is not None:self.add('correct-target',b)
            live=[k for k,(u,v) in bits.items() if (a is None or a==u) and (b is None or b==v)]
            r=self.check()
            self.assertEqual(r['live'],live)
            self.assertEqual('producer' in r['common'],a is False)
            self.assertEqual('launch' in r['common'],b is False)
            self.assertEqual('archive' in r['common'],a is True and b is True)
