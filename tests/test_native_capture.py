import contextlib
import io
from pathlib import Path
import sys
import unittest
import numpy as np
sys.path.insert(0,str(Path(__file__).parents[1]/'src'))
from heads import native_baseline,partition,predictions


class NativeCapture(unittest.TestCase):
    def test_exact_native_capture_and_bag_average(self):
        rng=np.random.RandomState(19)
        x=rng.normal(size=(160,5));y=np.tile([0,0,1,1],40);g=np.tile(np.arange(4),40)
        with contextlib.redirect_stdout(io.StringIO()):
            record=native_baseline(x,y,g,x[:16],y[:16],g[:16],20261130)
        fit,tune=partition(g,20261130)
        self.assertEqual(record['fit'],fit.tolist());self.assertEqual(record['tune'],tune.tolist())
        self.assertEqual(len(record['tuning']),7);self.assertEqual(len(record['bagged_heads']),20)
        for candidate in record['tuning']:
            self.assertEqual(predictions(candidate['head'],x[tune]).tolist(),candidate['prediction'])
        self.assertTrue(np.allclose(np.mean([h['coef']for h in record['bagged_heads']],axis=0),record['head']['coef'],atol=1e-12))
        self.assertEqual(predictions(record['head'],x[:16]).tolist(),record['test_prediction'])
