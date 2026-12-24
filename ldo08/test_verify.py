import importlib.util
import unittest
from pathlib import Path
import tempfile

spec=importlib.util.spec_from_file_location("variant",Path(__file__).with_name("verify.py"))
v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)

class SurgeTests(unittest.TestCase):
    def setUp(self):
        self.t=[0,15e-6,19e-6,20e-6,20.2e-6,21e-6,65e-6,70e-6]
        self.vin=[1.2]*4+[1.8]*4
    def test_pass(self):
        m=v.surge_metrics(self.t,[.8,.8,.8,.8,.88,.84,.80,.80],self.vin)
        self.assertTrue(m["passed"])
    def test_overvoltage(self):
        self.assertFalse(v.surge_metrics(self.t,[.8,.8,.8,.8,.881,.84,.8,.8],self.vin)["passed"])
    def test_shutoff_not_a_pass(self):
        self.assertFalse(v.surge_metrics(self.t,[.8,.8,.8,.8,.83,.4,.4,.4],self.vin)["passed"])
    def test_not_regulated_before_surge(self):
        self.assertFalse(v.surge_metrics(self.t,[.7,.7,.7,.7,.83,.84,.8,.8],self.vin)["passed"])
    def test_incomplete(self):
        with self.assertRaises(ValueError):v.surge_metrics(self.t[:-1],[.8]*7,self.vin[:-1])
    def test_coverage(self):
        self.assertEqual(len(v.surge_jobs(False)),18)
        self.assertTrue(all(j["vin"]<=1.32 for j in v.surge_jobs(False)))
        self.assertEqual(len(v.surge_jobs(True)),2)

if __name__=="__main__":unittest.main()
