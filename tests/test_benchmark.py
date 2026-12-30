import contextlib, io, json, os, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from lab.benchmark import run_benchmark, summarize, model_metadata, unload
from lab.ollama_engine import OllamaConfig, InferenceError
from lab.suite import build_suite, decode, baseline

class BenchmarkTests(unittest.TestCase):
    def test_baseline_real_report(self):
        with tempfile.TemporaryDirectory() as root, contextlib.redirect_stdout(io.StringIO()):
            target=Path(root)/"report"
            result=run_benchmark(["baseline"],20,1,target,"mock-machine <unsafe>")
            self.assertEqual(result["observations"],140)
            self.assertEqual(result["results"]["baseline"]["scores"]["all_checks"],1)
            self.assertIsNone(result["results"]["baseline"]["generation_tokens_per_second"])
            self.assertEqual(len((target/"observations.jsonl").read_text().splitlines()),140)
            html=(target/"comparison.html").read_text()
            self.assertIn("mock-machine &lt;unsafe&gt;",html)
            self.assertNotIn("<unsafe>",html)
            self.assertEqual(len(json.loads((target/"cases.json").read_text())),140)
            with self.assertRaises(FileExistsError): run_benchmark(["baseline"],1,1,target,"x")
    def test_two_model_repeats_and_warmups(self):
        def fake_complete(p,cfg,**kwargs):
            case=json.loads(p)
            return json.dumps(baseline(case)),{"done":True,"eval_count":20,"eval_duration":1_000_000_000}
        with tempfile.TemporaryDirectory() as root, contextlib.redirect_stdout(io.StringIO()), patch.dict(os.environ,{"LAB_OLLAMA_ENDPOINT":"http://127.0.0.1:11434/api/chat"}), patch("lab.benchmark.model_metadata",return_value={"digest":"mock"}), patch("lab.benchmark.runtime_request",return_value={"version":"mock"}), patch("lab.benchmark.complete",side_effect=fake_complete), patch("lab.benchmark.unload",return_value=True):
            target=Path(root)/"report"
            result=run_benchmark(["qwen:0.8b","qwen:4b"],1,2,target,"test",True)
            self.assertEqual(result["observations"],28)
            self.assertEqual(len(result["warmups"]),4)
            self.assertTrue(all(w["case"]=="warmup-not-scored" and w["unloaded_verified"] for w in result["warmups"]))
            for score in result["results"].values():
                self.assertEqual(score["n"],14)
                self.assertEqual(score["scores"]["all_checks"],1)
                self.assertEqual(score["generation_tokens_per_second"],20)
            rows=[json.loads(line) for line in (target/"observations.jsonl").read_text().splitlines()]
            self.assertEqual([rows[i]["model"] for i in [0,7,14,21]],["qwen:0.8b","qwen:4b","qwen:4b","qwen:0.8b"])
    def test_failure_preserves_partial(self):
        with tempfile.TemporaryDirectory() as root, contextlib.redirect_stdout(io.StringIO()), patch.dict(os.environ,{"LAB_OLLAMA_ENDPOINT":"http://127.0.0.1:11434/api/chat"}), patch("lab.benchmark.model_metadata",return_value={"digest":"mock"}), patch("lab.benchmark.runtime_request",return_value={"version":"mock"}), patch("lab.benchmark.complete",side_effect=InferenceError("failed")):
            target=Path(root)/"report"
            with self.assertRaises(InferenceError):
                run_benchmark(["baseline","qwen:4b"],1,1,target,"test")
            self.assertEqual(len((target/"observations.jsonl").read_text().splitlines()),7)
            self.assertFalse((target/"summary.json").exists())
            self.assertTrue((target/"warmups.json").exists())
    def test_preflight_and_unload(self):
        cfg=OllamaConfig.from_payload({},model_override="test:4b")
        with patch("lab.benchmark.runtime_request",return_value={"models":[]}):
            with self.assertRaises(ValueError): model_metadata(cfg)
        with patch("lab.benchmark.runtime_request",return_value={"models":[{"name":"test:4b","digest":"x","remote_model":"cloud"}]}):
            with self.assertRaises(ValueError): model_metadata(cfg)
        with patch("lab.benchmark.runtime_request",side_effect=[{"models":[{"name":"test:4b","digest":"x"}]},{},{"models":[]}]) as r:
            self.assertTrue(unload(cfg,{"digest":"x"}))
            self.assertEqual(r.call_args_list[1].args[1],"/api/generate")
    def test_failed_rows_count_end_to_end(self):
        case=build_suite()[0]
        failed=decode(case,"BAD",{},100)
        good=decode(case,json.dumps(baseline(case)),{"done":True},200)
        result=summarize([failed,good])
        self.assertEqual(result["scores"]["exact"],.5)
        self.assertEqual(result["conditional_scores_valid_only"]["exact"],1)
        self.assertEqual(result["status_counts"],{"invalid_json":1,"completed":1})
