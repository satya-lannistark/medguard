import os
import json
import unittest
from io import BytesIO
from unittest.mock import patch
from lab.ollama_engine import OllamaConfig, complete, SCHEMA, InferenceError

class Response(BytesIO):
    def __enter__(self): return self
    def __exit__(self, *args): self.close()

class EngineTests(unittest.TestCase):
    def test_schema_request_and_stats(self):
        with patch.dict(os.environ, {"LAB_MODEL_ID": "qwen3.5:4b", "LAB_OLLAMA_ENDPOINT": "http://127.0.0.1:11434/api/chat"}):
            cfg = OllamaConfig.from_payload({})
        data = {"message": {"content": '{"answer":"Ward Blue","sources":["s1"],"abstain":false}', "thinking": "not stored"},
                "done": True, "done_reason": "stop", "eval_count": 20, "eval_duration": 2_000_000_000}
        with patch("urllib.request.build_opener") as build:
            build.return_value.open.return_value = Response(json.dumps(data).encode())
            raw, meta = complete("synthetic evidence", cfg)
        request = build.return_value.open.call_args.args[0]
        body = json.loads(request.data)
        self.assertEqual(body["format"], SCHEMA)
        self.assertFalse(body["think"])
        self.assertEqual(body["options"]["num_ctx"], 2048)
        self.assertEqual(meta["generation_tokens_per_second"], 10)
        self.assertEqual(json.loads(raw)["answer"], "Ward Blue")
        self.assertNotIn("thinking", meta)
    def test_remote_and_cloud_rejected(self):
        with patch.dict(os.environ, {"LAB_MODEL_ID": "qwen3.5:4b", "LAB_OLLAMA_ENDPOINT": "http://example.org/api/chat"}):
            with self.assertRaises(ValueError): OllamaConfig.from_payload({})
        with patch.dict(os.environ, {"LAB_MODEL_ID": "qwen:cloud", "LAB_OLLAMA_ENDPOINT": "http://127.0.0.1:11434/api/chat"}):
            with self.assertRaises(ValueError): OllamaConfig.from_payload({})
    def test_invalid_budget(self):
        with patch.dict(os.environ, {"LAB_MODEL_ID": "qwen3.5:4b", "LAB_OLLAMA_ENDPOINT": "http://127.0.0.1:11434/api/chat"}):
            with self.assertRaises(ValueError): OllamaConfig.from_payload({"max_tokens": -1})
    def test_transport(self):
        with patch.dict(os.environ, {"LAB_MODEL_ID": "qwen3.5:4b", "LAB_OLLAMA_ENDPOINT": "http://127.0.0.1:11434/api/chat"}):
            cfg = OllamaConfig.from_payload({})
        with patch("urllib.request.build_opener") as build:
            build.return_value.open.side_effect = TimeoutError()
            with self.assertRaises(InferenceError): complete("synthetic", cfg)
