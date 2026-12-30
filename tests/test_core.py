import unittest
from lab.core import run,evaluate,CASES
class CoreTests(unittest.TestCase):
    def test_baseline(self):
        result=run({"mode":"baseline"})
        self.assertEqual(len(result["cases"]),5)
        self.assertEqual(result["scores"]["exact"],1)
    def test_false_citation(self):
        result=evaluate(CASES[0],{"answer":"Ward Blue","sources":["fake"],"abstain":False})
        self.assertFalse(result["grounded"])
    def test_unjustified_answer(self):
        result=evaluate(CASES[1],{"answer":"invented","sources":[],"abstain":False})
        self.assertFalse(result["abstention"])
    def test_invalid_schema(self):
        self.assertFalse(evaluate(CASES[0], {"answer":[],"sources":"s1"})["schema"])
