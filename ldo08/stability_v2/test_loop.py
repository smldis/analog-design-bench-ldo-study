import cmath, math, unittest
import loop_measure as lm
class LoopTests(unittest.TestCase):
    def arr(self,db,phase):return [10**(g/20)*cmath.exp(1j*math.radians(p)) for g,p in zip(db,phase)]
    def test_return_identity(self):
        # For a two-port admittance matrix Y=[[A,B],[C,D]], the loop ratio
        # derived from the two injections equals (B-C)/(A+D+2C).
        A,B,C,D=2+1j,90-40j,.03+.09j,.1+.5j
        # Voltage injection: i1+i2=0, v1-v2=1; current injection: equal terminal voltage and i1+i2=1.
        v2=-(A+C)/(A+B+C+D);v1=1+v2
        vv=1/(A+B+C+D);i1=(A+B)*vv;i2=(C+D)*vv
        self.assertAlmostEqual(lm.ratio(v1,v2,i1,i2),(B-C)/(A+D+2*C))
    def test_good(self):
        d=lm.analyze([1,100,100e3,1e6],self.arr([95,40,1,-20],[0,-30,-90,-110]),strict_grid=False)
        self.assertTrue(d['loop_pass']);self.assertEqual(d['loop_crossing_count'],1)
    def test_monotonic_cumulative(self):
        d=lm.analyze([1,100,1e3,1e4,100e3,1e6],self.arr([95,40,40.0006,40.0012,1,-20],[0,-30,-40,-50,-90,-110]),strict_grid=False)
        self.assertFalse(d['loop_monotonic']);self.assertAlmostEqual(d['loop_gain_rise_db'],.0012,places=7)
    def test_monotonic_tolerance(self):
        d=lm.analyze([1,100,1e3,100e3,1e6],self.arr([95,40,40.0006,1,-20],[0,-30,-40,-90,-110]),strict_grid=False)
        self.assertTrue(d['loop_monotonic'])
    def test_upward_reentry(self):
        d=lm.analyze([1,100e3,1e6,10e6],self.arr([100,20,-1,12],[0,-80,-110,-200]),strict_grid=False)
        self.assertFalse(d['loop_pass']);self.assertIsNone(d['phase_margin_deg']);self.assertEqual(d['loop_crossing_count'],2)
    def test_low_phase(self):
        d=lm.analyze([1,100e3,1e6],self.arr([100,1,-1],[0,-160,-175]),strict_grid=False)
        self.assertFalse(d['loop_pm_pass'])
    def test_low_gain(self):
        d=lm.analyze([1,100e3,1e6],self.arr([89,1,-1],[0,-90,-110]),strict_grid=False)
        self.assertFalse(d['loop_gain_pass'])
    def test_no_crossing(self):
        d=lm.analyze([1,100e3,1e6],self.arr([95,20,1],[0,-90,-110]),strict_grid=False)
        self.assertFalse(d['loop_pass']);self.assertEqual(d['loop_crossing_count'],0)
    def test_bad_grid(self):
        with self.assertRaises(ValueError):lm.analyze([1,100e6],[10000+0j,.1+0j])
    def test_coverage(self):
        self.assertEqual(len(lm.jobs()),77);self.assertEqual(len(lm.jobs(False)),59)
        self.assertEqual(sum(j['vin']==1.8 for j in lm.jobs()),18)
if __name__=='__main__':unittest.main()
