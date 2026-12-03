#!/usr/bin/env python3
"""AWS Lambdaを最大30回観測し、公開可能な項目だけを保存する。設定変更はしない。"""

import argparse
import base64
from collections import defaultdict
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
from statistics import median
import subprocess
import sys
import tempfile
import time

REGION = "us-east-1"
PROMPT = "桃太郎の話を日本語で3行にまとめてください。"
COMPLETE = {"end_turn", "stop", "complete", "completed"}
TRUNCATED = {"max_tokens", "max_output_tokens", "length"}


def sanitize(value, limit=240):
    text = str(value)
    patterns = [
        (r"https?://[^\s<>\"']+", "<URL>"),
        (r"arn:aws[^:\s]*:[^\s<>\"']+", "<AWS_ARN>"),
        (r"[^\s@<>\"']+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "<EMAIL>"),
        (r"(?<!\d)\d{12}(?!\d)", "<ACCOUNT_ID>"),
        (r"AIza[0-9A-Za-z_-]{25,}", "<API_KEY>"),
        (r"(?:AKIA|ASIA)[A-Z0-9]{16}", "<ACCESS_KEY>"),
        (r"eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+", "<TOKEN>"),
        (r"(?i)Bearer\s+\S+", "Bearer <TOKEN>"),
        (r"[A-Za-z0-9_+/=-]{45,}", "<TOKEN>"),
    ]
    for pattern, replacement in patterns:
        text = re.sub(pattern, replacement, text)
    return "".join(c for c in text if c in "\n\t" or ord(c) >= 32)[:limit]


def number(value):
    return value if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0 else None


def normalized_usage(raw):
    pairs = {"input_tokens": ("inputTokens", "promptTokenCount"),
             "output_tokens": ("outputTokens", "candidatesTokenCount"),
             "total_tokens": ("totalTokens", "totalTokenCount"),
             "thinking_tokens": ("thoughtsTokenCount",)}
    if not isinstance(raw, dict):
        return {}
    return {name: number(raw[key]) for name, keys in pairs.items()
            for key in keys if key in raw and number(raw[key]) is not None}


def parse_tail(log_text):
    """Parse only observed provider/REPORT fields; missing tail data remains unknown."""
    result = {"model": None, "provider": None, "stop_reason": None, "usage": {},
              "duration_ms": None, "init_duration_ms": None, "cold_start": None,
              "billed_duration_ms": None, "memory_size_mb": None,
              "provider_status": None, "provider_http_status": None, "provider_error_code": None}
    for line in log_text.splitlines():
        if "Using model:" in line:
            result["model"] = sanitize(line.split("Using model:", 1)[1].strip(), 120)
        marker = "Bedrock response:" if "Bedrock response:" in line else None
        try:
            fragment = line.split(marker, 1)[1].strip() if marker else line[line.index("{"):]
            data, _ = json.JSONDecoder().raw_decode(fragment)
        except (ValueError, TypeError):
            data = None
        if isinstance(data, dict) and marker:
            result.update(provider="bedrock", stop_reason=data.get("stopReason"),
                          usage=normalized_usage(data.get("usage")))
        elif isinstance(data, dict) and data.get("event") == "day7_gemini_request":
            result.update(provider="gemini", model=sanitize(data.get("model", ""), 120),
                          stop_reason=data.get("finish_reason"), usage=normalized_usage(data.get("usage")))
            result["provider_status"] = data.get("status") if data.get("status") in ("completed", "failed") else None
            result["provider_http_status"] = number(data.get("http_status"))
            code = data.get("error_code")
            result["provider_error_code"] = code if isinstance(code, str) and re.fullmatch(r"[A-Z0-9_]{1,80}", code) else None
        if "REPORT RequestId:" in line:
            duration = re.search(r"(?<!Billed )(?<!Init )\bDuration:\s*(\d+(?:\.\d+)?)\s*ms", line)
            init = re.search(r"Init Duration:\s*(\d+(?:\.\d+)?)\s*ms", line)
            if duration:
                result["duration_ms"] = float(duration.group(1))
                result["cold_start"] = bool(init)
            if init:
                result["init_duration_ms"] = float(init.group(1))
            for key, field, unit in (("billed_duration_ms", "Billed Duration", "ms"),
                                     ("memory_size_mb", "Memory Size", "MB")):
                match = re.search(field + r":\s*(\d+(?:\.\d+)?)\s*" + unit, line)
                if match:
                    result[key] = float(match.group(1))
    reason = result["stop_reason"]
    result["stop_reason"] = reason.lower() if isinstance(reason, str) and re.fullmatch(r"[A-Za-z_]{1,64}", reason) else None
    return result


def parse_invocation(metadata, payload, elapsed_ms):
    """Lambda invocation HTTP200 does not imply application success."""
    metadata = metadata if isinstance(metadata, dict) else {}
    try:
        log_text = base64.b64decode(metadata.get("LogResult", ""), validate=True).decode("utf-8", "replace")
    except (ValueError, TypeError):
        log_text = ""
    result = parse_tail(log_text)
    version = metadata.get("ExecutedVersion")
    result["version"] = version if isinstance(version, str) and re.fullmatch(r"[1-9]\d{0,9}|\$LATEST", version) else None
    result["wall_ms"] = round(elapsed_ms, 3)
    result["invocation_status"] = number(metadata.get("StatusCode"))
    result["function_error"] = bool(metadata.get("FunctionError"))
    result["transport_error"] = None
    try:
        body = payload.get("body") if isinstance(payload, dict) else None
        body = json.loads(body) if isinstance(body, str) else body
    except (ValueError, TypeError):
        body = None
    result["application_status"] = number(payload.get("statusCode")) if isinstance(payload, dict) else None
    valid_body = isinstance(body, dict)
    response = body.get("response") if valid_body else None
    result["application_success"] = valid_body and body.get("success") is True and isinstance(response, str) and bool(response.strip())
    result["response_excerpt"] = sanitize(response) if isinstance(response, str) else ""
    # The Gemini patch also returns provider metadata when the 4KB log tail is incomplete.
    provider_meta = body.get("providerMetadata") if valid_body else None
    if isinstance(provider_meta, dict) and provider_meta.get("provider") == "gemini":
        result["provider"] = "gemini"
        result["model"] = sanitize(provider_meta.get("model", result["model"] or ""), 120)
        reason = provider_meta.get("finishReason")
        if isinstance(reason, str) and re.fullmatch(r"[A-Za-z_]{1,64}", reason):
            result["stop_reason"] = reason.lower()
        result["usage"] = normalized_usage(provider_meta.get("usageMetadata")) or result["usage"]
    result["error"] = (result["invocation_status"] != 200 or result["function_error"]
                       or result["application_status"] != 200 or not result["application_success"])
    reason = result["stop_reason"]
    result["truncated"] = reason in TRUNCATED
    result["stop_complete"] = None if reason is None else reason in COMPLETE
    return result


def summarize(records, blue_version=None, green_version=None):
    grouped = defaultdict(list)
    for row in records:
        grouped[row.get("version") or "unknown"].append(row)
    by_version = {}
    for version, rows in sorted(grouped.items()):
        warm = [r["duration_ms"] for r in rows if r.get("cold_start") is False
                and number(r.get("duration_ms")) is not None and not r["error"]]
        by_version[version] = {
            "n": len(rows), "errors": sum(r["error"] for r in rows), "warm_n": len(warm),
            "warm_median_ms": round(median(warm), 3) if warm else None,
            "cold_n": sum(r.get("cold_start") is True for r in rows),
            "duration_unknown_n": sum(r.get("duration_ms") is None for r in rows),
            "truncated_n": sum(r["truncated"] for r in rows),
            "stop_unknown_n": sum(r["stop_complete"] is None for r in rows),
            "stop_noncomplete_n": sum(r["stop_complete"] is False for r in rows),
        }
    recommendation = {"status": "not_requested", "reasons": [], "human_approval_required": True}
    if blue_version is not None and green_version is not None:
        fail, pending = [], []
        blue, green = by_version.get(blue_version), by_version.get(green_version)
        if blue_version == green_version:
            pending.append("blue_and_green_are_identical")
        if any(r["error"] for r in records):
            fail.append("observed_invocation_or_application_error")
        if any(r["stop_complete"] is False for r in records):
            fail.append("observed_truncated_or_other_noncomplete_output")
        for name, version_data in (("blue", blue), ("green", green)):
            if not version_data or version_data["warm_n"] < 3:
                pending.append(name + "_needs_at_least_3_successful_warm_samples")
        if any(r["stop_complete"] is None for r in records):
            pending.append("missing_stop_reason")
        if any(r.get("duration_ms") is None for r in records):
            pending.append("missing_report_duration")
        if set(by_version) - {blue_version, green_version}:
            pending.append("unexpected_or_unknown_version")
        if blue and green and blue["warm_median_ms"] is not None and green["warm_median_ms"] is not None:
            if green["warm_median_ms"] > 2 * blue["warm_median_ms"]:
                fail.append("green_warm_median_exceeds_twice_blue")
        recommendation.update(status="fail" if fail else "pending" if pending else "pass",
                              reasons=fail + pending)
    return {"by_version": by_version, "recommendation": recommendation,
            "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"}


def aws(args, timeout=55):
    env = dict(os.environ, AWS_PAGER="", AWS_MAX_ATTEMPTS="1", AWS_RETRY_MODE="standard")
    return subprocess.run(["aws", "--region", REGION, "--no-cli-pager", *args],
                          capture_output=True, text=True, timeout=timeout, env=env)


def verify_identity(expected_account):
    result = aws(["sts", "get-caller-identity", "--output", "json"], timeout=20)
    try:
        data = json.loads(result.stdout)
    except ValueError:
        data = {}
    if not isinstance(data, dict):
        data = {}
    role = re.fullmatch(r"arn:aws:sts::(\d{12}):assumed-role/AWSReservedSSO_Student_[A-Za-z0-9]+/[^/]+", data.get("Arn", ""))
    if result.returncode or data.get("Account") != expected_account or not role or role.group(1) != expected_account:
        raise RuntimeError("AWSの実行先を確認できません。想定アカウントのStudentロールでログインしてください。")


def write_json(path, value, private=False):
    path = Path(path)
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise RuntimeError("保存先にシンボリックリンクを使うことはできません。")
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as f:
            temp = Path(f.name)
            json.dump(value, f, ensure_ascii=False, indent=2, allow_nan=False)
            f.write("\n")
        temp.chmod(0o600 if private else 0o644)
        temp.replace(path)
    finally:
        if temp:
            temp.unlink(missing_ok=True)


def collect(function, qualifier, count, label, expected_account, out, private_dir=None,
            blue_version=None, green_version=None):
    if (not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", function) or not 1 <= count <= 30
            or not re.fullmatch(r"[A-Za-z0-9_-]{1,48}", label)
            or not re.fullmatch(r"\d{12}", expected_account)
            or (qualifier and not re.fullmatch(r"[A-Za-z0-9_-]{1,128}|\$LATEST", qualifier))
            or bool(blue_version) != bool(green_version)
            or any(v and not re.fullmatch(r"[1-9]\d{0,9}", v) for v in (blue_version, green_version))):
        raise ValueError("function/qualifier/label/account、count(1〜30)、Blue/Greenを確認してください")
    if private_dir and not {".private", ".day7-private"}.intersection(Path(private_dir).resolve().parts):
        raise ValueError("raw保存先は.privateまたは.day7-private内にしてください。")
    verify_identity(expected_account)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    rows = []
    event = json.dumps({"body": json.dumps({"message": PROMPT, "conversationHistory": []}, ensure_ascii=False)}, ensure_ascii=False)
    with tempfile.TemporaryDirectory(prefix="day7-probe-") as tempdir:
        for i in range(1, count + 1):
            payload_path = Path(tempdir) / (str(i) + ".json")
            args = ["lambda", "invoke", "--function-name", function, "--invocation-type", "RequestResponse",
                    "--cli-binary-format", "raw-in-base64-out", "--log-type", "Tail", "--payload", event,
                    "--cli-connect-timeout", "5", "--cli-read-timeout", "40", "--output", "json"]
            if qualifier:
                args += ["--qualifier", qualifier]
            args.append(str(payload_path))
            start, metadata, payload, stderr, transport = time.perf_counter(), {}, {}, "", None
            try:
                response = aws(args)
                stderr = response.stderr
                if response.returncode:
                    transport = "aws_cli_exit_nonzero"
                else:
                    metadata = json.loads(response.stdout)
                    payload = json.loads(payload_path.read_text(encoding="utf-8"))
                    if not isinstance(metadata, dict):
                        raise ValueError("metadata")
            except subprocess.TimeoutExpired:
                transport = "aws_cli_timeout"
            except (OSError, ValueError):
                transport = "aws_cli_or_payload_parse_failure"
            row = parse_invocation(metadata if isinstance(metadata, dict) else {}, payload, (time.perf_counter() - start) * 1000)
            row.update(sequence=i, transport_error=transport)
            row["error"] = bool(row["error"] or transport)
            rows.append(row)
            if private_dir:
                write_json(Path(private_dir) / "probes" / (label + "_" + stamp) / (str(i) + ".json"),
                           {"metadata": metadata, "payload": payload, "stderr": stderr}, private=True)
            print(f"[{i}/{count}] version={row['version'] or 'unknown'} error={row['error']} duration_ms={row['duration_ms']}", flush=True)
    report = {"schema_version": 1, "label": sanitize(label, 48), "checked_at_utc": datetime.now(timezone.utc).isoformat(),
              "region": REGION, "expected_account_and_student_role_verified": True, "prompt": PROMPT,
              "requested_count": count, "recorded_count": len(rows), "lambda_invocations_attempted": len(rows),
              "successful_app_responses": sum(not r["error"] for r in rows),
              "model_response_evidence_count": sum(bool(r["provider"] and (r["stop_reason"] or r["usage"])) for r in rows),
              "scope": "direct_lambda_invocation_does_not_test_cloudfront_cognito_or_api_gateway",
              "configuration_mutated": False, "qualifier": sanitize(qualifier or "$LATEST", 128),
              "collector_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "records": rows, "summary": summarize(rows, blue_version, green_version)}
    write_json(out, report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--function", required=True)
    parser.add_argument("--qualifier")
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--label", required=True)
    parser.add_argument("--expected-account", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--private-dir")
    parser.add_argument("--blue-version")
    parser.add_argument("--green-version")
    options = parser.parse_args()
    report = collect(**vars(options))
    print(json.dumps(report["summary"], ensure_ascii=False, indent=2))
    return 1 if any(row["error"] for row in report["records"]) else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError):
        print("観測を開始・保存できませんでした。AWSログイン先と保存先を確認してください。秘密情報を含む生のエラーは表示していません。", file=sys.stderr)
        raise SystemExit(2)
