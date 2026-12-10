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
    def test_equity_bridge(self):
        from corporate.valuation_bridge import reconcile, INDUSTRY_WACC
        b=reconcile(299780.90)
        self.assertEqual(b["funded_debt"],44762)
        self.assertEqual(b["finance_leases"],6761)
        self.assertEqual(b["nci"]+b["redeemable_nci"],6563)
        self.assertAlmostEqual(b["adjusted_equity_proxy"],252421.90)
        self.assertAlmostEqual(b["original_equity_proxy"]-b["adjusted_equity_proxy"],13324)
        self.assertAlmostEqual(b["adjusted_per_share"],31.66,places=2)
        self.assertLess(b["excess_cash_sensitivity"],b["adjusted_per_share"])
        self.assertAlmostEqual(INDUSTRY_WACC,0.07264736,places=5)
        r=evaluate()
        self.assertEqual(r["equity_bridges"]["base"]["enterprise"],r["base_ev"])
        self.assertGreater(r["equity_bridges"]["upside"]["adjusted_per_share"],r["equity_bridges"]["downside"]["adjusted_per_share"])
    def test_guard(self):
        with self.assertRaises(ValueError): guard('{"category":"buy"}')
        self.assertEqual(guard('{"category":"model_scope","hypothesis":"A shared input could be stale.","verification":"Check the original source date."}')["category"],"model_scope")
if __name__=="__main__": unittest.main()
