"""Offline contract tests; neither AWS credentials nor a network are used."""

import contextlib
import importlib.util
import io
import json
from pathlib import Path
import socket
import sys
import types
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError, URLError


class FakeResponse:
    status = 200

    def __init__(self, value):
        self.value = value

    def __enter__(self):
        return self

    def __exit__(self, *_):
        return False

    def read(self, limit):
        raw = self.value if isinstance(self.value, bytes) else json.dumps(self.value).encode()
        return raw[:limit]


class TestGeminiAdapter(unittest.TestCase):
    def setUp(self):
        self.secret = Mock()
        self.secret.get_secret_value.return_value = {"SecretString": "test-only-key-never-valid"}
        fake_boto3 = types.ModuleType("boto3")
        fake_boto3.client = Mock(return_value=self.secret)
        fake_config = types.ModuleType("botocore.config")
        fake_config.Config = lambda **kwargs: kwargs
        self.boto = fake_boto3
        spec = importlib.util.spec_from_file_location("day7_gemini_test_module", Path(__file__).with_name("index_gemini.py"))
        self.app = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"boto3": fake_boto3, "botocore.config": fake_config}), patch.dict(
                "os.environ", {"MODEL_ID": "gemini-3.5-flash-lite", "GEMINI_SECRET_ARN": "mock-secret-resource"}):
            spec.loader.exec_module(self.app)
        self.response = {"candidates": [{"content": {"parts": [{"text": "短い回答"}]}, "finishReason": "STOP"}],
                         "usageMetadata": {"promptTokenCount": 12, "candidatesTokenCount": 4, "totalTokenCount": 16}}
        self.app.http_open = Mock(return_value=FakeResponse(self.response))
        self.context = Mock()
        self.context.get_remaining_time_in_millis.return_value = 27000

    def invoke(self, body):
        with contextlib.redirect_stdout(io.StringIO()) as log:
            response = self.app.lambda_handler({"body": json.dumps(body)}, self.context)
        return response, json.loads(response["body"]), log.getvalue()

    def test_roles_payload_and_frontend_contract(self):
        response, body, log = self.invoke({"message": "今の質問", "conversationHistory": [
            {"role": "user", "content": "以前の質問"}, {"role": "assistant", "content": "以前の回答"}]})
        self.assertEqual(response["statusCode"], 200)
        self.assertTrue(body["success"])
        self.assertEqual(body["response"], "短い回答")
        self.assertEqual(body["conversationHistory"][-1]["role"], "assistant")
        request = self.app.http_open.call_args.args[0]
        sent = json.loads(request.data)
        self.assertEqual([row["role"] for row in sent["contents"]], ["user", "model", "user"])
        self.assertEqual(sent["generationConfig"], {"maxOutputTokens": 512})
        self.assertEqual(request.get_header("X-goog-api-key"), "test-only-key-never-valid")
        self.assertNotIn("test-only-key-never-valid", request.full_url)
        for private in ["今の質問", "以前の回答", "test-only-key-never-valid", "mock-secret-resource", "短い回答"]:
            self.assertNotIn(private, log)
        record = json.loads(log)
        self.assertEqual(record["usage"]["totalTokenCount"], 16)
        self.assertEqual(record["finish_reason"], "STOP")
        self.assertEqual(self.app.http_open.call_args.kwargs["timeout"], 20.0)

    def test_secret_cached_and_refreshed_after_expiry(self):
        self.invoke({"message": "A"})
        self.invoke({"message": "B"})
        self.assertEqual(self.secret.get_secret_value.call_count, 1)
        self.app._cache_expires = 0
        self.invoke({"message": "C"})
        self.assertEqual(self.secret.get_secret_value.call_count, 2)
        self.assertEqual(self.boto.client.call_args.kwargs["config"]["retries"]["total_max_attempts"], 1)

    def test_bad_input_does_not_retrieve_secret_or_call_provider(self):
        for body in [{"message": " "}, {"message": "x" * 4001}, {"message": "OK", "conversationHistory": "wrong"},
                     {"message": "OK", "conversationHistory": [{"role": "system", "content": "unexpected"}]}]:
            response, data, _ = self.invoke(body)
            self.assertEqual(response["statusCode"], 400)
            self.assertEqual(data["error_code"], "BAD_REQUEST")
        self.boto.client.assert_not_called()
        self.app.http_open.assert_not_called()

    def test_provider_http_failure_is_distinct_and_does_not_leak_or_retry(self):
        self.app.http_open.side_effect = HTTPError("https://fixed.invalid", 429,
            "secret-like-provider-body", None, io.BytesIO(b"test-only-key-never-valid"))
        response, body, log = self.invoke({"message": "private prompt"})
        self.assertEqual(response["statusCode"], 503)
        self.assertFalse(body["success"])
        self.assertEqual(body["error_code"], "PROVIDER_HTTP_429")
        self.assertEqual(self.app.http_open.call_count, 1)
        self.assertEqual(json.loads(log)["http_status"], 429)
        self.assertNotIn("secret-like-provider-body", log + response["body"])
        self.assertNotIn("test-only-key-never-valid", log + response["body"])

    def test_invalid_model_404_can_be_observed_without_false_success(self):
        self.app.MODEL_ID = "gemini-day7-invalid-model"
        self.app.http_open.side_effect = HTTPError("https://fixed.invalid", 404, "not found", None, None)
        response, body, log = self.invoke({"message": "Hello"})
        self.assertEqual(response["statusCode"], 502)
        self.assertEqual(body["error_code"], "PROVIDER_HTTP_404")
        self.assertEqual(json.loads(log)["status"], "failed")

    def test_timeout_and_remaining_lambda_budget(self):
        self.context.get_remaining_time_in_millis.return_value = 7000
        self.app.http_open.side_effect = URLError(socket.timeout("private timeout details"))
        response, body, log = self.invoke({"message": "Hello"})
        self.assertEqual(self.app.http_open.call_args.kwargs["timeout"], 5.0)
        self.assertEqual(response["statusCode"], 504)
        self.assertEqual(body["error_code"], "PROVIDER_TIMEOUT")
        self.assertNotIn("private timeout details", log)

    def test_empty_or_malformed_upstream_is_not_success(self):
        for fake in [FakeResponse({"candidates": []}), FakeResponse(b"not-json"),
                     FakeResponse({"candidates": [{"finishReason": "SAFETY"}]})]:
            self.app.http_open.return_value = fake
            response, body, _ = self.invoke({"message": "Hello"})
            self.assertEqual(response["statusCode"], 502)
            self.assertFalse(body["success"])

    def test_partial_answer_and_thought_text_are_distinguished(self):
        self.app.http_open.return_value = FakeResponse({"candidates": [{
            "finishReason": "MAX_TOKENS", "content": {"parts": [
                {"thought": True, "text": "internal reasoning"}, {"text": "途中"}]}}]})
        response, body, log = self.invoke({"message": "Hello"})
        self.assertEqual(response["statusCode"], 200)
        self.assertEqual(body["response"], "途中")
        self.assertTrue(body["providerMetadata"]["truncated"])
        self.assertNotIn("internal reasoning", log + response["body"])

    def test_consecutive_user_turns_are_grouped_without_changing_ui_history(self):
        response, body, _ = self.invoke({"message": "new", "conversationHistory": [
            {"role": "assistant", "content": "orphan"},
            {"role": "user", "content": "failed request", "untrusted": "ignore"}]})
        self.assertEqual(response["statusCode"], 200)
        sent = json.loads(self.app.http_open.call_args.args[0].data)
        self.assertEqual(len(sent["contents"]), 1)
        self.assertEqual(len(sent["contents"][0]["parts"]), 2)
        self.assertEqual(len(body["conversationHistory"]), 3)
        self.assertNotIn("untrusted", json.dumps(body))

    def test_secret_failure_message_is_redacted(self):
        self.secret.get_secret_value.side_effect = RuntimeError("sensitive AWS ARN or key")
        response, body, log = self.invoke({"message": "Hello"})
        self.assertEqual(response["statusCode"], 500)
        self.assertEqual(body["error_code"], "SECRET_UNAVAILABLE")
        self.assertNotIn("sensitive AWS", log + response["body"])
        self.app.http_open.assert_not_called()

    def test_redirect_is_not_followed(self):
        handler = self.app.NoRedirect()
        self.assertIsNone(handler.redirect_request(None, None, 302, "moved", {}, "https://elsewhere.invalid"))


if __name__ == "__main__":
    unittest.main()
