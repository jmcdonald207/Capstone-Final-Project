import unittest
from engine import evaluate
from ai_review import guard
class Tests(unittest.TestCase):
    def test_interface(self):
        a=evaluate(exposure=0); b=evaluate(exposure=.01)
        self.assertEqual(a["baseline"],a["stressed"])
        self.assertGreater(b["vt_drag"],0)
        self.assertAlmostEqual(b["vt_before"]-b["vt_after"],b["vt_drag"]+b["buffer"])
        self.assertEqual(b["benchmarks"]["equal_weight"]["weights"],[.25]*4)
        self.assertEqual(b["benchmarks"]["60_40"]["weights"],[0,0,.4,.6])
        self.assertIn(b["full_mandate"],("NOT CERTIFIED","FAIL"))
    def test_reserve(self):
        r=evaluate(eligible=False)
        self.assertIsNone(r["stressed"])
        self.assertEqual(r["system"],"DEFER")
    def test_wacc(self):
        self.assertGreater(evaluate(wacc=.065)["base_ev"],evaluate(wacc=.085)["base_ev"])
        with self.assertRaises(ValueError): evaluate(wacc=.04,terminal_g=.04)
    def test_guard(self):
        with self.assertRaises(ValueError): guard('{"category":"buy"}')
        self.assertEqual(guard('{"category":"model_scope","hypothesis":"A shared input could be stale.","verification":"Check the original source date."}')["category"],"model_scope")
if __name__=="__main__": unittest.main()
