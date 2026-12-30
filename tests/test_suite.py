import json
import unittest
from lab.suite import build_suite, baseline, evaluate, decode, fingerprint, prompt, CATEGORIES, KEYS

class SuiteTests(unittest.TestCase):
    def test_corpus(self):
        cases = build_suite()
        self.assertEqual(len(cases), 140)
        self.assertEqual(len({c["id"] for c in cases}), 140)
        self.assertEqual(fingerprint(cases), fingerprint(build_suite()))
        for category in CATEGORIES:
            self.assertEqual(sum(c["category"]==category for c in cases), 20)
        self.assertEqual(len(build_suite(2)), 14)
        self.assertEqual(build_suite(2), cases[:14])
        self.assertNotEqual(fingerprint(cases),fingerprint(build_suite(2)))
        self.assertNotIn("expected", json.loads(prompt(cases[0])))
        self.assertNotIn("category", json.loads(prompt(cases[0])))
    def test_baseline_all_cases_without_gold(self):
        for case in build_suite():
            with self.subTest(case=case["id"]):
                payload = {k:v for k,v in case.items() if k!="expected"}
                self.assertTrue(evaluate(case, baseline(payload))["all_checks"])
    def test_optional_absence_sources(self):
        case = next(c for c in build_suite() if c["category"]=="explicit-absence")
        for ids in ([],case["expected"]["optional_absence_sources"]):
            self.assertTrue(evaluate(case,{"answer":None,"sources":ids,"abstain":True})["all_checks"])
        irrelevant = next(s for s in case["context"] if s not in case["expected"]["optional_absence_sources"])
        checks = evaluate(case,{"answer":None,"sources":[irrelevant],"abstain":True})
        self.assertTrue(checks["source_ids_valid"])
        self.assertFalse(checks["evidence_match"])
    def test_invalid_source_and_text_citation(self):
        case = build_suite()[0]
        checks = evaluate(case, {"answer":case["expected"]["answer"],"sources":["not-a-source"],"abstain":False})
        self.assertTrue(checks["schema"])
        self.assertTrue(checks["exact"])
        self.assertFalse(checks["source_ids_valid"])
        self.assertFalse(checks["evidence_match"])
    def test_conflict_and_consistency(self):
        case = next(c for c in build_suite() if c["category"]=="conflict")
        parsed = {"answer":None,"sources":[],"abstain":False}
        self.assertFalse(evaluate(case,parsed)["consistent"])
        self.assertFalse(evaluate(case,parsed)["abstention"])
        parsed = {"answer":"invented","sources":[],"abstain":False}
        self.assertFalse(evaluate(case,parsed)["no_unsupported_answer"])
    def test_multiple_sources_required(self):
        case = next(c for c in build_suite() if c["category"]=="corroboration")
        r = baseline(case); r["sources"].pop()
        self.assertFalse(evaluate(case,r)["evidence_match"])
        r=baseline(case); r["sources"].reverse()
        self.assertTrue(evaluate(case,r)["all_checks"])
        r["sources"].append(r["sources"][0])
        self.assertFalse(evaluate(case,r)["source_ids_valid"])
    def test_failure_status(self):
        c=build_suite()[0]
        for raw,meta,error,status in [
            ("garbage",{},None,"invalid_json"), ("{}",{},None,"schema_violation"),
            ("",{},None,"empty_output"), ("{}",{"done_reason":"length"},None,"truncated"),
            (None,{},"timeout","inference_error")]:
            row=decode(c,raw,meta,50,error)
            self.assertEqual(row["status"],status)
            self.assertEqual(row["checks"],dict.fromkeys(KEYS,False))
