import sys
from pathlib import Path
import unittest
import numpy as np
sys.path.insert(0, str(Path(__file__).parents[1]/'src'))
from heads import capped_mass, choose, partition, predictions, weighted_candidates


class HeadRules(unittest.TestCase):
    def test_capped_mass(self):
        mass = capped_mass([.00001, .001, 1., 1000.])
        self.assertAlmostEqual(mass.sum(), 1.)
        self.assertTrue(np.all(mass >= .05))
        self.assertTrue(np.all(mass <= .7))

    def test_selection_constraint_and_ties(self):
        rows = [{'order':0,'metrics':{'worst':.9,'adjusted':.7}},
                {'order':1,'metrics':{'worst':.8,'adjusted':.9}},
                {'order':2,'metrics':{'worst':.8,'adjusted':.9}}]
        self.assertEqual(choose(rows,.9)['order'],1)
        self.assertIsNone(choose(rows,1.))

    def test_split_and_decision_boundary(self):
        groups=np.tile(np.arange(4),20)
        fit,tune=partition(groups,20261130)
        self.assertFalse(set(fit)&set(tune))
        self.assertEqual(len(set(fit)|set(tune)),80)
        self.assertEqual(predictions({'coef':[1.],'intercept':0.},np.array([[-1.],[0.],[1.]])).tolist(),[0,0,1])

    def test_matched_first_adaptive_step(self):
        rng=np.random.RandomState(10);x=rng.normal(size=(80,5));y=np.tile([0,0,1,1],20);g=np.tile(np.arange(4),20)
        controls,adaptive=weighted_candidates(x,y,g,x,y,g,np.full(4,.25),5)
        self.assertEqual(len(controls),35);self.assertEqual(len(adaptive),35)
        for c in range(7):
            self.assertEqual(controls[14+c]['head'],adaptive[5*c]['head'])
