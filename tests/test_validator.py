import importlib.util
from pathlib import Path
import unittest
import numpy as np
spec=importlib.util.spec_from_file_location('independent_validator',Path(__file__).parents[1]/'scripts/validate.py')
validator=importlib.util.module_from_spec(spec);spec.loader.exec_module(validator)


class IndependentMath(unittest.TestCase):
    def test_prediction_and_group_weighting(self):
        x=np.zeros((8,2048));x[:,0]=[-1,1,-1,1,-1,1,-1,1]
        head={'coef':[1.]+[0.]*2047,'intercept':0.}
        pred=validator.infer(head,x)
        self.assertEqual(pred.tolist(),[0,1,0,1,0,1,0,1])
        checked=validator.measure(pred,np.array([0,1,1,1,1,0,1,0]),np.repeat(np.arange(4),2),np.array([.4,.3,.2,.1]))
        self.assertEqual(checked['group_accuracy'],[1.,.5,0.,0.])
        self.assertAlmostEqual(checked['adjusted'],.55)
        with self.assertRaises(AssertionError):
            validator.same_metrics(checked,{**checked,'worst':1.})

    def test_independent_feasibility_rule(self):
        rows=[{'id':'bad','order':0,'metrics':{'worst':1.,'adjusted':.5}},
              {'id':'good','order':1,'metrics':{'worst':.8,'adjusted':.9}}]
        self.assertEqual(validator.winner(rows,.9),'good')
        self.assertIsNone(validator.winner(rows,1.))
