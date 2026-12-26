import unittest
import run


class Checks(unittest.TestCase):
    def test_accuracy_regression(self):
        self.assertEqual(run.gate(.95, .90, .1), "block")

    def test_nonfinite(self):
        self.assertEqual(run.gate(.8, float("nan"), .1), "block")

    def test_drift_boundary(self):
        self.assertEqual(run.gate(.8, .9, .20), "block")
        self.assertEqual(run.gate(.8, .9, .10), "shadow")
