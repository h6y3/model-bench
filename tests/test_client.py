import json
import unittest
from unittest import mock

from lib.client import _parse_response, ClientError, chat

# Build reasoning-markup literals programmatically: the transport mangles
# literal sequences, so never write them contiguous in source.
TAG_OPEN = "<" + "think>"
TAG_CLOSE = "</" + "think>"


def _tagged(inner):
    return TAG_OPEN + inner + TAG_CLOSE


class TestParse(unittest.TestCase):
    def test_plain(self):
        payload = {"choices": [{"message": {"role": "assistant", "content": "OK"}}],
                   "usage": {"prompt_tokens": 18, "completion_tokens": 2}}
        r = _parse_response(payload)
        self.assertEqual(r["content"], "OK")
        self.assertEqual(r["usage"]["prompt_tokens"], 18)

    def test_inline_tags_moved_to_reasoning(self):
        payload = {"choices": [{"message": {"content": _tagged("hello") + "world"}}],
                   "usage": {}}
        r = _parse_response(payload)
        self.assertEqual(r["content"], "world")
        self.assertIn("hello", r["reasoning"])
        self.assertEqual(r["usage"]["completion_tokens"], 0)

    def test_reasoning_field_merged(self):
        payload = {"choices": [{"message": {"content": "ans", "reasoning": "think"}}],
                   "usage": {"prompt_tokens": 1, "completion_tokens": 5}}
        r = _parse_response(payload)
        self.assertEqual(r["content"], "ans")
        self.assertEqual(r["reasoning"], "think")

    def test_missing_choices_raises(self):
        with self.assertRaises(ClientError):
            _parse_response({"error": "boom"})


class TestServedAndCost(unittest.TestCase):
    def test_router_fields_recorded(self):
        payload = {"model": "qwen/qwen3.8-flash", "provider": "Alibaba",
                   "choices": [{"message": {"content": "OK"}, "finish_reason": "stop"}],
                   "usage": {"prompt_tokens": 10, "completion_tokens": 2, "cost": 0.00012}}
        r = _parse_response(payload)
        self.assertEqual(r["served_model"], "qwen/qwen3.8-flash")
        self.assertEqual(r["served_provider"], "Alibaba")
        self.assertAlmostEqual(r["cost"], 0.00012)

    def test_no_cost_means_none_not_zero(self):
        # Zero would read as "free"; None sends the bench to the RATES estimate.
        r = _parse_response({"choices": [{"message": {"content": "OK"}}], "usage": {}})
        self.assertIsNone(r["cost"])
        self.assertIsNone(r["served_provider"])


class FakeResp:
    def __init__(self, payload):
        self._b = json.dumps(payload).encode()

    def read(self):
        return self._b

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class TestRequestBody(unittest.TestCase):
    def test_extra_body_merged_and_key_only_in_header(self):
        seen = {}

        def fake_urlopen(req, timeout):
            seen["body"] = json.loads(req.data.decode())
            seen["auth"] = req.get_header("Authorization")
            return FakeResp({"choices": [{"message": {"content": "OK"}}], "usage": {}})

        extra = {"provider": {"only": ["alibaba"], "allow_fallbacks": False},
                 "usage": {"include": True}}
        with mock.patch("urllib.request.urlopen", fake_urlopen):
            chat("https://openrouter.ai/api/v1", "qwen/qwen3.8-flash",
                 [{"role": "user", "content": "hi"}], api_key="sk-test-secret",
                 extra_body=extra)
        self.assertEqual(seen["body"]["provider"], extra["provider"])
        self.assertEqual(seen["body"]["usage"], {"include": True})
        self.assertEqual(seen["body"]["model"], "qwen/qwen3.8-flash")
        self.assertEqual(seen["auth"], "Bearer sk-test-secret")
        self.assertNotIn("sk-test-secret", json.dumps(seen["body"]))


if __name__ == "__main__":
    unittest.main()


class TestOpenclawChat(unittest.TestCase):
    OUT = ("[log] preamble\n" + __import__("json").dumps({"result": {
        "payloads": [{"text": "OK"}],
        "meta": {"finalAssistantVisibleText": "OK", "completion": {"finishReason": "stop"},
                 "agentMeta": {"usage": {"input": 30000, "output": 9}},
                 "executionTrace": {"winnerProvider": "openai", "winnerModel": "gpt-6.2-sol",
                                    "fallbackUsed": False}}}}))

    def fake(self, out, rc=0):
        calls = []

        class P:
            returncode, stdout, stderr = rc, out, "boom"

        def run(argv, **kw):
            calls.append(argv)
            return P()
        return run, calls

    def test_parses_reply_usage_and_served_model(self):
        from lib.client import openclaw_chat
        run, calls = self.fake(self.OUT)
        r = openclaw_chat("openai/gpt-6.2-sol", [{"role": "user", "content": "hi"}],
                          thinking="medium", run=run)
        self.assertEqual(r["content"], "OK")
        self.assertEqual(r["usage"], {"prompt_tokens": 30000, "completion_tokens": 9})
        self.assertEqual(r["served_model"], "openai/gpt-6.2-sol")
        argv = calls[0]
        self.assertEqual(argv[argv.index("--thinking") + 1], "medium")
        self.assertEqual(argv[argv.index("--model") + 1], "openai/gpt-6.2-sol")
        self.assertTrue(argv[argv.index("--session-key") + 1].startswith("agent:main:model-bench-"))

    def test_fallback_is_an_error(self):
        from lib.client import ClientError, openclaw_chat
        run, _ = self.fake(self.OUT.replace('"fallbackUsed": false', '"fallbackUsed": true'))
        with self.assertRaises(ClientError):
            openclaw_chat("openai/gpt-6.2-sol", [{"role": "user", "content": "hi"}], run=run)
        run, _ = self.fake(self.OUT)
        with self.assertRaises(ClientError):  # answered by a different model
            openclaw_chat("ollama/glm-5.3-flash:cloud", [{"role": "user", "content": "hi"}], run=run)

    def test_nonzero_exit_is_an_error(self):
        from lib.client import ClientError, openclaw_chat
        run, _ = self.fake("", rc=1)
        with self.assertRaises(ClientError):
            openclaw_chat("m", [{"role": "user", "content": "hi"}], run=run)

