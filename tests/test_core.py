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

class DiagnosticTests(unittest.TestCase):
    def test_invalid_json_and_truncation_not_accuracy(self):
        from lab.core import decode_case, summarize
        bad=decode_case(CASES[0],"not JSON",{"done":True,"done_reason":"stop"},20)
        cut=decode_case(CASES[0], '{"answer":', {"done_reason":"length"},30)
        empty=decode_case(CASES[0], "", {"done_reason":"stop"},31)
        self.assertEqual([x["status"] for x in [bad,cut,empty]],["invalid_json","truncated","empty_output"])
        self.assertIsNone(summarize([bad,cut,empty])["conditional_scores_valid_outputs_only"]["exact"])
    def test_missing_answer_key_not_valid(self):
        self.assertFalse(evaluate(CASES[1], {"sources":[],"abstain":True})["schema"])
    def test_null_json_is_schema_violation(self):
        from lab.core import decode_case
        self.assertEqual(decode_case(CASES[1], "null", {"done":True}, 12)["status"],"schema_violation")
    def test_wrong_valid_answer_counted(self):
        from lab.core import decode_case, summarize
        raw='{"answer":"wrong","sources":["s1"],"abstain":false}'
        wrong=decode_case(CASES[0],raw,{"done":True},10)
        self.assertEqual(wrong["status"],"completed")
        self.assertEqual(summarize([wrong])["conditional_scores_valid_outputs_only"]["exact"],0)
    def test_local_inference_mixed_results(self):
        from unittest.mock import patch
        from lab.ollama_engine import InferenceError
        import os
        with patch.dict(os.environ, {"LAB_MODEL_ID":"qwen3.5:4b","LAB_OLLAMA_ENDPOINT":"http://127.0.0.1:11434/api/chat"}):
            with patch("lab.core.complete",side_effect=[
                ('{"answer":"Ward Blue","sources":["s1"],"abstain":false}', {"done":True,"done_reason":"stop"}),
                InferenceError("fixture timeout"), ("invalid",{"done":True}),
                ('{"answer":"SIM-42","sources":["s4"],"abstain":false}',{"done":True}),
                ('{"answer":null,"sources":[],"abstain":true}',{"done":True})
            ]):
                r=run({"mode":"local-model"})
        self.assertEqual(r["status_counts"],{"completed":3,"inference_error":1,"invalid_json":1})
        self.assertEqual(r["scores"]["exact"],.6)
        self.assertEqual(r["conditional_scores_valid_outputs_only"]["exact"],1)
