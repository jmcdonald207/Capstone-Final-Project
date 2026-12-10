import unittest
from investment.full_optimizer import optimize_full
class FullTests(unittest.TestCase):
    def fixture(self):
        # Synthetic known-answer data only, not actual evidence.
        date="2026-11-30"; funds=("SGOV","IEF","BND","VT")
        holdings="fund,issuer_id,weight,as_of,source\n"+"".join(f"{t},{t}{i},0.05,{date},fixture\n" for t in funds for i in range(20))
        turnover="fund,weight,as_of,source,prior_year_turnover\n"+"".join(f"{t},0.25,{date},fixture,0\n" for t in funds)
        liquidity="fund,redeemable_fraction_5days,as_of,source\n"+"".join(f"{t},1,{date},fixture\n" for t in funds)
        return [[100.]*61 for _ in funds],holdings.encode(),turnover.encode(),liquidity.encode()
    def test_missing(self):
        r=optimize_full([.08]*4,[[.01 if i==j else 0 for j in range(4)] for i in range(4)],None,None,None,None,True)
        self.assertEqual(r["status"],"INSUFFICIENT EVIDENCE")
    def test_known_equal(self):
        p,h,t,l=self.fixture()
        C=[[.01 if i==j else 0 for j in range(4)] for i in range(4)]
        r=optimize_full([.08]*4,C,p,h,t,l,True)
        self.assertEqual(r["status"],"CONDITIONAL NUMERICAL PASS")
        for w in r["portfolio"]["weights"]: self.assertAlmostEqual(w,.25,places=4)
        self.assertAlmostEqual(r["portfolio"]["volatility"],.05,places=5)
        self.assertEqual(r["grid_counts"]["total"],176851)
    def test_return_infeasible(self):
        p,h,t,l=self.fixture()
        r=optimize_full([.04]*4,[[.01 if i==j else 0 for j in range(4)] for i in range(4)],p,h,t,l,True)
        self.assertEqual(r["status"],"INFEASIBLE")
        self.assertAlmostEqual(r["maximum_return"],.04)
    def test_turnover_conflict(self):
        p,h,t,l=self.fixture()
        t=t.replace(b",fixture,0\n",b",fixture,0.26\n")
        r=optimize_full([.08]*4,[[.01 if i==j else 0 for j in range(4)] for i in range(4)],p,h,t,l,True)
        self.assertEqual(r["status"],"INFEASIBLE")
if __name__=="__main__": unittest.main()
