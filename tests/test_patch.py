"""Janus 0.2.1. Expected observations specified at the consumer."""
import unittest
import janus as bridge
from test_crossings import load, recut


class ChangedWork(unittest.TestCase):
    def setUp(self):
        self.q = load()
        self.other = recut(self.q)
        self.path = [bridge.refine(self.q, 'A', 'plan', [], 2)['guard']]

    def stop(self):
        return bridge.refine(self.other, 'A', 'plan', self.path, 1)['stop']

    def test_siblings(self):
        for w in self.other['worlds'][1:3]:
            w['needs'].append('producer')
        for a, b in [(self.q, self.other), (self.other, self.q)]:
            r = bridge.revise(a, b)
            self.assertEqual(r['readers'], list('ABCD'))
            self.assertNotEqual(r['previous']['conditional']['A'], r['current']['conditional']['A'])
        self.assertIsNone(self.stop())

    def test_partition_only(self):
        self.other['worlds'][1]['given'].append('new-premise')
        self.assertIsNone(self.stop())

    def test_excluded(self):
        self.other['observations'].append(dict(self.other['observations'][0],
                                              id='different', given=['other-site']))
        self.assertEqual(self.stop(), 'cycle')
        self.assertEqual(bridge.revise(self.q, self.other)['readers'], [])

    def test_restore(self):
        self.q['checks'].append(dict(id='listed', allowed=True, cost=3))
        for w in self.q['worlds'][1:3]:
            w['predicts']['listed'] = True
        p = recut(self.q)
        p['observations'].append(dict(p['observations'][0], id='absent', check='listed',
                                      origin='inventory', given=['export']))
        for a, b in [(self.q, p), (p, self.q)]:
            self.assertEqual(bridge.revise(a, b)['readers'], list('ABCD'))
        self.assertEqual(bridge.compare(p)['common'], ['producer','trace'])

    def test_binding(self):
        for w in self.q['worlds']:
            w['given'].append('site')
        p = recut(self.q)
        p['observations'][0]['given'] = ['site']
        self.assertEqual(bridge.revise(self.q, p)['readers'], list('ABCD'))

    def test_unrelated(self):
        self.other['steps'][1]['recovery'] = 'changed'
        self.assertEqual(bridge.revise(self.q, self.other)['readers'], ['A','D'])
        self.assertIsNone(self.stop())

    def test_cosmetic(self):
        self.other['worlds'][1]['id'] = 'renamed'
        self.other['observations'][0]['id'] = 'renamed'
        for w in self.other['worlds']:
            w['given'].reverse()
            w['needs'].reverse()
        self.assertEqual(self.stop(), 'cycle')

    def test_rebuild(self):
        with self.assertRaisesRegex(ValueError, 'rebuild'):
            bridge.refine(self.q, 'A', 'plan', ['old-guard'], 1)

    def test_probe_boundaries(self):
        self.assertEqual(bridge.compare(dict(self.q,budget=1))['probe']['check'], 'export')
        self.other['checks'][1]['cost'] = 1
        self.assertEqual(bridge.compare(self.other)['probe']['check'], 'correct-target')
        for w in self.other['worlds']:
            w['needs'] = ['trace']
        self.assertIsNone(bridge.compare(self.other)['probe'])
        del self.q['worlds'][0]['predicts']['export']
        self.assertEqual(bridge.compare(self.q)['probe']['check'], 'correct-target')

    def test_permission(self):
        self.other['checks'][0]['allowed'] = False
        self.assertEqual(bridge.revise(self.q, self.other)['readers'], list('ABCD'))

    def test_support_without_decision_change(self):
        # A new supporting witness changes only two evidence rows.
        self.other['observations'].append(dict(self.other['observations'][0],
                                              id='second', origin='audit', given=['export']))
        for a, b in [(self.q, self.other), (self.other, self.q)]:
            r = bridge.revise(a, b)
            for field in ('live', 'conditional', 'common', 'probe'):
                self.assertEqual(r['previous'][field], r['current'][field])
            self.assertEqual(r['readers'], ['B', 'C'])
