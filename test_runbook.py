import io
import json
import unittest
from unittest.mock import patch

from runbook import ask, load, retrieve, validate


class RunbookTests(unittest.TestCase):
    def setUp(self):
        self.docs = load()
        self.ctx = retrieve("HTTP 429", self.docs)
        self.line = self.docs["quota"]["lines"][0]
        self.row = {"source": "quota", "quote": self.line}

    def test_top_one(self):
        self.assertEqual(list(retrieve("HTTP 429", self.docs, k=1)), ["quota"])

    def test_budget(self):
        self.assertEqual(retrieve("HTTP 429", self.docs, budget=20), {})

    @patch("runbook.urlopen")
    def test_empty_context_skips_model(self, http):
        self.assertEqual(ask("weather", retrieve("weather", self.docs), "demo"), [])
        http.assert_not_called()

    @patch("runbook.urlopen")
    def test_chat_contract(self, http):
        content = json.dumps({"evidence": [self.row, self.row]})
        http.return_value = io.BytesIO(json.dumps({"message": {"content": content}}).encode())
        self.assertEqual(ask("HTTP 429", self.ctx, "demo"), [("quota", self.line)])
        payload = json.loads(http.call_args.args[0].data)
        self.assertEqual(payload["model"], "demo")
        self.assertEqual(json.loads(payload["messages"][1]["content"])["sections"], self.ctx)

    def test_wrong_source(self):
        with self.assertRaises(ValueError):
            validate({"evidence": [dict(self.row, source="gateway")]}, self.ctx)

    def test_reject_partial_answer(self):
        with self.assertRaises(ValueError):
            validate({"evidence": [self.row, dict(self.row, quote="Retry immediately.")]}, self.ctx)

    def test_reject_free_text(self):
        with self.assertRaises(ValueError):
            validate({"evidence": [], "answer": "Trust me"}, self.ctx)

    def test_abstain(self):
        self.assertEqual(validate({"evidence": []}, self.ctx), [])
