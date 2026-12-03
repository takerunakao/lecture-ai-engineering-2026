"""Day7 Advanced1: Gemini generateContent adapter (Lambda runtime SDK + stdlib)."""

import json
import os
import re
import socket
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

import boto3
from botocore.config import Config

MODEL_ID = os.environ.get("MODEL_ID", "gemini-3.5-flash-lite")
SECRET_ARN = os.environ.get("GEMINI_SECRET_ARN", "")
MAX_MESSAGE_CHARS = 4000
MAX_HISTORY_MESSAGES = 20
MAX_RESPONSE_BYTES = 1_000_000
KEY_CACHE_SECONDS = 300
RESPONSE_HEADERS = {
    "Content-Type": "application/json",
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token",
    "Access-Control-Allow-Methods": "OPTIONS,POST",
}
_secret_client = None
_cached_key = None
_cache_expires = 0.0


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, message, headers, new_url):
        # Keep the API-key header on the one fixed Google endpoint only.
        return None


http_open = build_opener(NoRedirect()).open


class RequestError(Exception):
    pass


class ProviderError(Exception):
    def __init__(self, code, status=502):
        self.code, self.status = code, status


def make_response(status, body):
    return {"statusCode": status, "headers": RESPONSE_HEADERS,
            "body": json.dumps(body, ensure_ascii=False)}


def parse_request(event):
    if not isinstance(event, dict):
        raise RequestError("request must be an object")
    try:
        body = json.loads(event.get("body") or "")
    except (json.JSONDecodeError, TypeError):
        raise RequestError("request body must be JSON") from None
    if not isinstance(body, dict):
        raise RequestError("request body must be a JSON object")
    message = body.get("message")
    if not isinstance(message, str) or not message.strip():
        raise RequestError("message must be a non-empty string")
    if len(message) > MAX_MESSAGE_CHARS:
        raise RequestError("message must be at most 4000 characters")
    history = body.get("conversationHistory", [])
    if not isinstance(history, list):
        raise RequestError("conversationHistory must be a list")
    for item in history:
        if (not isinstance(item, dict) or item.get("role") not in ("user", "assistant")
                or not isinstance(item.get("content"), str)
                or len(item["content"]) > MAX_MESSAGE_CHARS):
            raise RequestError("conversationHistory has an invalid message")
    history = history[-MAX_HISTORY_MESSAGES:]
    while history and history[0]["role"] != "user":
        history = history[1:]
    # Copy permitted fields only; never forward arbitrary client-supplied fields.
    history = [{"role": item["role"], "content": item["content"]} for item in history]
    return message, history


def get_api_key():
    global _secret_client, _cached_key, _cache_expires
    if _cached_key is not None and time.monotonic() < _cache_expires:
        return _cached_key
    if not SECRET_ARN:
        raise ProviderError("SECRET_NOT_CONFIGURED", 500)
    try:
        if _secret_client is None:
            _secret_client = boto3.client(
                "secretsmanager", region_name=os.environ.get("AWS_REGION", "us-east-1"),
                config=Config(connect_timeout=2, read_timeout=3,
                              retries={"mode": "standard", "total_max_attempts": 1}))
        value = _secret_client.get_secret_value(SecretId=SECRET_ARN)["SecretString"]
        if not isinstance(value, str):
            raise ValueError("not text")
        key = json.loads(value).get("api_key") if value.lstrip().startswith("{") else value
        if (not isinstance(key, str) or not key.strip() or len(key) > 4096
                or "\r" in key or "\n" in key):
            raise ValueError("invalid key shape")
    except Exception:
        # AWS error bodies can contain an ARN; never return/log their strings.
        raise ProviderError("SECRET_UNAVAILABLE", 500) from None
    _cached_key, _cache_expires = key.strip(), time.monotonic() + KEY_CACHE_SECONDS
    return _cached_key


def build_contents(messages):
    contents = []
    for message in messages:
        role = "model" if message["role"] == "assistant" else "user"
        part = {"text": message["content"]}
        # A failed UI request may leave consecutive user turns in its history.
        if contents and contents[-1]["role"] == role:
            contents[-1]["parts"].append(part)
        else:
            contents.append({"role": role, "parts": [part]})
    return contents


def parse_provider_response(data, record):
    if not isinstance(data, dict):
        raise ProviderError("PROVIDER_INVALID_RESPONSE")
    candidates = data.get("candidates") or []
    if not isinstance(candidates, list) or not candidates:
        raise ProviderError("PROVIDER_NO_CANDIDATE")
    candidate = candidates[0]
    if not isinstance(candidate, dict):
        raise ProviderError("PROVIDER_INVALID_RESPONSE")
    reason = candidate.get("finishReason", "UNKNOWN")
    record["finish_reason"] = reason if isinstance(reason, str) and re.fullmatch(r"[A-Z_]{1,64}", reason) else "UNKNOWN"
    usage = data.get("usageMetadata", {})
    record["usage"] = {key: value for key, value in usage.items()
                       if key in ("promptTokenCount", "candidatesTokenCount", "thoughtsTokenCount", "totalTokenCount")
                       and type(value) is int and value >= 0} if isinstance(usage, dict) else {}
    content = candidate.get("content") or {}
    parts = content.get("parts", []) if isinstance(content, dict) else []
    if not isinstance(parts, list):
        raise ProviderError("PROVIDER_INVALID_RESPONSE")
    answer = "".join(part["text"] for part in parts
                     if isinstance(part, dict) and isinstance(part.get("text"), str)
                     and not part.get("thought", False))
    if not answer.strip():
        raise ProviderError("PROVIDER_NO_TEXT")
    record["truncated"] = record["finish_reason"] == "MAX_TOKENS"
    return answer


def lambda_handler(event, context):
    started = time.monotonic()
    valid_model = bool(re.fullmatch(r"gemini-[A-Za-z0-9._-]{1,100}", MODEL_ID))
    record = {"event": "day7_gemini_request", "provider": "gemini",
              "model": MODEL_ID if valid_model else "invalid-config", "status": "failed",
              "http_status": None, "finish_reason": None, "usage": {}}
    try:
        message, history = parse_request(event)
        if not valid_model:
            raise ProviderError("MODEL_NOT_CONFIGURED", 500)
        key = get_api_key()
        remaining = context.get_remaining_time_in_millis() / 1000 if context else 30
        timeout = min(20.0, remaining - 2.0)
        if timeout < 1.0:
            raise ProviderError("INSUFFICIENT_TIME", 504)
        messages = history + [{"role": "user", "content": message}]
        payload = {"contents": build_contents(messages),
                   "generationConfig": {"maxOutputTokens": 512}}
        request = Request(
            "https://generativelanguage.googleapis.com/v1beta/models/" + MODEL_ID + ":generateContent",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"), method="POST",
            headers={"Content-Type": "application/json", "x-goog-api-key": key})
        with http_open(request, timeout=timeout) as response:
            record["http_status"] = response.status
            raw = response.read(MAX_RESPONSE_BYTES + 1)
        if len(raw) > MAX_RESPONSE_BYTES:
            raise ProviderError("PROVIDER_RESPONSE_TOO_LARGE")
        try:
            data = json.loads(raw)
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise ProviderError("PROVIDER_INVALID_RESPONSE") from None
        answer = parse_provider_response(data, record)
        record["status"] = "completed"
        return make_response(200, {"success": True, "response": answer,
            "conversationHistory": messages + [{"role": "assistant", "content": answer}],
            "providerMetadata": {"provider": "gemini", "model": MODEL_ID,
                "finishReason": record["finish_reason"], "truncated": record["truncated"],
                "usageMetadata": record["usage"]}})
    except RequestError as error:
        record["error_code"] = "BAD_REQUEST"
        return make_response(400, {"success": False, "error": str(error), "error_code": "BAD_REQUEST"})
    except HTTPError as error:
        record["http_status"] = error.code
        record["error_code"] = "PROVIDER_HTTP_" + str(error.code)
        return make_response(503 if error.code == 429 or error.code >= 500 else 502,
            {"success": False, "error": "Gemini request failed", "error_code": record["error_code"]})
    except (URLError, TimeoutError, socket.timeout) as error:
        is_timeout = isinstance(error, (TimeoutError, socket.timeout)) or isinstance(getattr(error, "reason", None), (TimeoutError, socket.timeout))
        record["error_code"] = "PROVIDER_TIMEOUT" if is_timeout else "PROVIDER_NETWORK"
        return make_response(504 if is_timeout else 502,
            {"success": False, "error": "Gemini connection failed", "error_code": record["error_code"]})
    except ProviderError as error:
        record["error_code"] = error.code
        return make_response(error.status, {"success": False, "error": "Gemini request could not complete", "error_code": error.code})
    except Exception:
        record["error_code"] = "INTERNAL_ERROR"
        return make_response(500, {"success": False, "error": "Internal server error", "error_code": "INTERNAL_ERROR"})
    finally:
        record["elapsed_ms"] = round((time.monotonic() - started) * 1000, 2)
        print(json.dumps(record, ensure_ascii=False, separators=(",", ":")))
