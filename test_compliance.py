import unittest
from investment.compliance import issuer_exposure, turnover_evidence, reserve_history, assess
class ComplianceTests(unittest.TestCase):
    # Synthetic known-answer fixtures only; never actual fund evidence.
    def test_shared_issuer(self):
        raw=b"fund,issuer_id,weight,as_of,source\nSGOV,TREASURY,1,2026-01-01,fixture\nIEF,TREASURY,1,2026-01-01,fixture\nBND,BOND,1,2026-01-01,fixture\nVT,EQUITY,1,2026-01-01,fixture\n"
        r=issuer_exposure(raw,[.05,.05,0,.9])
        self.assertEqual(r["verdict"],"FAIL")
        self.assertAlmostEqual(next(x["weight"] for x in r["issuers"] if x["issuer"]=="TREASURY"),.1)
        with self.assertRaises(ValueError): issuer_exposure(raw.replace(b"SGOV,TREASURY,1,",b"SGOV,TREASURY,0.5,"),[.05,.05,0,.9])
    def test_turnover(self):
        raw=b"fund,weight,as_of,source,prior_year_turnover\nSGOV,.25,2026-01-01,fixture,.02\nIEF,.25,2026-01-01,fixture,.02\nBND,.25,2026-01-01,fixture,.02\nVT,.25,2026-01-01,fixture,.02\n"
        r=turnover_evidence(raw,[.05,0,0,.95])
        self.assertAlmostEqual(r["proposed_one_way"],.7)
        self.assertAlmostEqual(r["total"],.72)
        self.assertEqual(r["verdict"],"FAIL")
    def test_missing(self):
        c,s=assess([.05,0,0,.95])
        self.assertEqual(s,"NOT CERTIFIED")
        self.assertEqual(c["issuer_8pct"]["verdict"],"INSUFFICIENT EVIDENCE")
    def test_calendar(self):
        r=reserve_history([[100.]*61])
        self.assertEqual(set(r["annual_returns"]),{"2022","2023","2024","2025"})
        self.assertEqual(r["worst"],0)
if __name__=="__main__": unittest.main()
