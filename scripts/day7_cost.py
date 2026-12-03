#!/usr/bin/env python3
"""保存済みのDay7観測から月額を試算する。AWS・モデルAPIは呼び出さない。"""

import argparse
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import hashlib
import json
from pathlib import Path
import sys
import tempfile


MILLION = Decimal(1_000_000)
NOVA_MODELS = {"us.amazon.nova-lite-v1:0", "amazon.nova-lite-v1:0"}
ROUNDING = Decimal("0.0000000001")


def decimal_number(value, name, *, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        raise ValueError(f"{name} は有限の数値で指定してください。")
    try:
        result = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f"{name} は有限の数値で指定してください。") from exc
    if not result.is_finite() or result < 0 or (positive and result == 0):
        raise ValueError(f"{name} は{'正の' if positive else '0以上の'}有限値が必要です。")
    return result


def rounded(value):
    """JSONは数値、計算中はDecimal。微小な費用も小数10桁まで保存する。"""
    return float(value.quantize(ROUNDING, rounding=ROUND_HALF_UP))


def price(prices, section, key):
    try:
        value = prices[section][key]
    except (KeyError, TypeError) as exc:
        raise ValueError("単価ファイルの必須項目が不足しています。") from exc
    return decimal_number(value, "単価")


def observed_tokens(row, field, index):
    usage = row.get("usage")
    value = usage.get(field) if isinstance(usage, dict) else None
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(
            f"観測 {index} の {field} が未記録または不正です。"
            "使用量を0と扱わず停止しました。Nova Liteの使用量を記録できた基礎観測を指定してください。"
        )
    return value


def validate_probe(probe):
    if not isinstance(probe, dict) or probe.get("schema_version") != 1:
        raise ValueError("day7_probe.py の schema_version=1 の結果を指定してください。")
    n = probe.get("recorded_count")
    if (probe.get("region") != "us-east-1"
            or probe.get("expected_account_and_student_role_verified") is not True
            or type(n) is not int or n < 1
            or not isinstance(probe.get("records"), list)
            or any(probe.get(k) != n for k in (
                "requested_count", "lambda_invocations_attempted",
                "successful_app_responses", "model_response_evidence_count"))
            or len(probe["records"]) != n):
        raise ValueError("us-east-1でモデルを実行した観測記録であることを確認できません。")
    rows = probe.get("records")
    if not isinstance(rows, list) or not rows:
        raise ValueError("観測レコードがありません。使用量を0と扱わず停止しました。")
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            raise ValueError(f"観測 {index} の形式が不正です。")
        if row.get("provider") != "bedrock" or row.get("model") not in NOVA_MODELS:
            raise ValueError(
                f"観測 {index} を対象のNova Liteと確認できません。"
                "Gemini・他モデル・モデル不明を混ぜず、Nova Liteだけの基礎観測を指定してください。"
            )
        if row.get("error") is not False:
            raise ValueError(
                f"観測 {index} が失敗または成功未確認です。"
                "失敗を無料とみなしたり除外した平均は作成しません。基礎観測のエラーを確認してください。"
            )
        observed_tokens(row, "input_tokens", index)
        observed_tokens(row, "output_tokens", index)
    return rows


def lambda_projection(rows, questions, prices):
    """実際のREPORT Billed Durationを全件使用。warm平均やwall_msを代用しない。"""
    missing = sum(row.get("billed_duration_ms") is None or row.get("memory_size_mb") is None for row in rows)
    if missing:
        return {
            "status": "not_available",
            "cost_usd": None,
            "missing_billing_fields_count": missing,
            "reason": "全件のREPORT Billed DurationとMemory Sizeが必要です。Duration・wall_ms・warm中央値で代用せず、費用は未算出です。",
        }
    gb_seconds = []
    billed_ms = []
    memory_sizes = set()
    for row in rows:
        duration = decimal_number(row["billed_duration_ms"], "Billed Duration", positive=True)
        memory = decimal_number(row["memory_size_mb"], "Memory Size", positive=True)
        gb_seconds.append(duration / 1000 * memory / 1024)
        billed_ms.append(duration)
        memory_sizes.add(rounded(memory))
    mean_gb_seconds = sum(gb_seconds) / len(rows)
    duration_cost = mean_gb_seconds * questions * price(prices, "lambda", "usd_per_gb_second")
    request_cost = Decimal(questions) / MILLION * price(prices, "lambda", "usd_per_million_requests")
    return {
        "status": "estimated_from_observed_billing_fields",
        "architecture_assumption": "x86_64 (upstream default; not measured by probe)",
        "sample_count": len(rows),
        "observed_cold_start_count": sum(row.get("cold_start") is True for row in rows),
        "cold_start_status_unknown_count": sum(row.get("cold_start") is None for row in rows),
        "cold_start_samples_excluded": False,
        "mean_billed_duration_ms": rounded(sum(billed_ms) / len(rows)),
        "observed_memory_sizes_mb": sorted(memory_sizes),
        "mean_gb_seconds_per_question": rounded(mean_gb_seconds),
        "one_lambda_invocation_per_question_assumed": True,
        "compute_usd": rounded(duration_cost),
        "request_usd": rounded(request_cost),
        "cost_usd": rounded(duration_cost + request_cost),
        "formula": "月間質問数 × 平均(Billed Duration ms / 1000 × Memory Size MB / 1024) × GB秒単価 + 月間質問数 / 1000000 × リクエスト単価",
        "note": "観測したcold startも含む全件を利用。将来のcold start頻度・再試行・失敗・追加呼び出し回数は未予測です。",
    }


def illustrative_example(prices):
    """実測とは分離した20,000質問/月の例。各数値は予測用の仮定。"""
    d = Decimal
    components = {
        "nova_lite": d(40) * price(prices, "nova_lite", "input_usd_per_million_tokens") + d(10) * price(prices, "nova_lite", "output_usd_per_million_tokens"),
        "lambda_compute": d(20000) * 5 * 128 / 1024 * price(prices, "lambda", "usd_per_gb_second"),
        "lambda_requests": d(20000) / MILLION * price(prices, "lambda", "usd_per_million_requests"),
        "rest_requests": d(40000) / MILLION * price(prices, "api_gateway_rest", "usd_per_million_requests"),
        "api_response_transfer": d("0.1") * price(prices, "api_gateway_rest", "response_transfer_usd_per_gb"),
        "cloudfront_transfer_japan": price(prices, "cloudfront_japan", "transfer_usd_per_gb"),
        "cloudfront_https_japan": price(prices, "cloudfront_japan", "https_usd_per_10000_requests"),
        "cognito_essentials": d(10) * price(prices, "cognito", "usd_per_monthly_active_user"),
        "s3_storage": d("0.1") * price(prices, "s3_standard", "storage_usd_per_gb_month"),
        "s3_write_list": price(prices, "s3_standard", "write_list_usd_per_1000_requests"),
        "s3_reads": d(10) * price(prices, "s3_standard", "read_usd_per_1000_requests"),
        "cloudwatch_ingest": price(prices, "cloudwatch_logs", "standard_ingest_usd_per_gb"),
        "cloudwatch_storage": d("0.1") * price(prices, "cloudwatch_logs", "compressed_storage_usd_per_gb_month"),
    }
    total = sum(components.values())
    fixed = components["s3_storage"] + components["s3_write_list"]
    secret = price(prices, "secrets_manager", "usd_per_secret_month") + d(2) * price(prices, "secrets_manager", "usd_per_10000_requests")
    return {
        "status": "illustrative_assumptions_only_not_measured",
        "independent_of_cli_questions_users_and_probe": True,
        "assumptions": {
            "questions_per_month": 20000, "input_tokens_per_question": 2000, "output_tokens_per_question": 500,
            "lambda_invocations_per_month": 20000, "lambda_memory_mb": 128, "lambda_billed_seconds_per_invocation": 5,
            "rest_requests_including_options": 40000, "api_response_gb": 0.1,
            "cloudfront_japan_transfer_gb": 1, "cloudfront_https_requests": 10000,
            "cognito_essentials_monthly_active_users": 10,
            "s3_mean_stored_gb_including_state_versions": 0.1, "s3_write_list_requests": 1000, "s3_read_requests": 10000,
            "log_ingest_gb": 1, "mean_compressed_log_storage_gb": 0.1,
            "month_days": 30,
        },
        "components_usd": {key: rounded(value) for key, value in components.items()},
        "selected_components_total_usd": rounded(total),
        "tenfold_traffic_total_usd": rounded((total - fixed) * 10 + fixed),
        "tenfold_traffic_rule": "S3平均保存容量と書込・一覧回数のみ据置。他の利用量とMAUを10倍と仮定。",
        "optional_secret_usd": rounded(secret),
        "optional_secret_assumption": "1個を1か月保存し、APIを20,000回実行。キャッシュ時は実際の取得回数に置換する。",
        "all_gemini_aws_subtotal_excluding_gemini_model_usd": rounded(total - components["nova_lite"] + secret),
        "gemini_switch_note": "全質問をGeminiへ切替える場合、Nova Lite料金を除き、Geminiモデル料金を別途加算する。Lambda実行時間も再観測する。",
        "excluded_items": [
            "無料枠・クレジット・税金・割引", "初回設定・追加デプロイ・CloudFront invalidation", "SMS・メール送信", "NAT・ALB・WAF・独自ドメイン",
            "Provisioned Concurrency・SnapStart・APIキャッシュ", "独自メトリクス・アラーム・Logs Insights", "AIコーディングCLI自身のモデル利用",
        ],
        "note": "追加構成を使用した場合は別途加算。最低料金・上限・実請求額ではありません。",
    }


def calculate(probe, prices, questions=200, users=1, *, include_example=False):
    if isinstance(questions, bool) or not isinstance(questions, int) or questions < 1:
        raise ValueError("月間質問数は1以上の整数が必要です。")
    if isinstance(users, bool) or not isinstance(users, int) or users < 0:
        raise ValueError("月間利用者数は0以上の整数が必要です。")
    if not isinstance(prices, dict) or prices.get("schema_version") != 1 or prices.get("region") != "us-east-1" or prices.get("currency") != "USD":
        raise ValueError("us-east-1/USDの単価ファイルを指定してください。")
    if prices.get("free_allowances_deducted") is not False or prices.get("taxes_and_credits_included") is not False:
        raise ValueError("この計算は無料枠・税金・クレジットを控除しない単価を使用します。")
    rows = validate_probe(probe)
    n = len(rows)
    input_sum = sum(row["usage"]["input_tokens"] for row in rows)
    output_sum = sum(row["usage"]["output_tokens"] for row in rows)
    input_rate = price(prices, "nova_lite", "input_usd_per_million_tokens")
    output_rate = price(prices, "nova_lite", "output_usd_per_million_tokens")
    input_month = Decimal(input_sum) * questions / n
    output_month = Decimal(output_sum) * questions / n
    input_cost = input_month / MILLION * input_rate
    output_cost = output_month / MILLION * output_rate
    inference_cost = input_cost + output_cost
    lambda_cost = lambda_projection(rows, questions, prices)
    cognito_cost = Decimal(users) * price(prices, "cognito", "usd_per_monthly_active_user")
    subtotal = inference_cost + cognito_cost
    if lambda_cost["cost_usd"] is not None:
        subtotal += Decimal(str(lambda_cost["cost_usd"]))
    result = {
        "schema_version": 1,
        "status": "estimate_from_observed_nova_lite_tokens",
        "calculated_at_utc": datetime.now(timezone.utc).isoformat(),
        "price_assumptions_date": prices["assumptions_date"],
        "currency": "USD", "region": "us-east-1",
        "aws_or_model_api_called_by_calculator": False,
        "free_allowances_deducted": False, "taxes_and_credits_included": False,
        "monthly_question_assumption": questions,
        "observation": {
            "sample_count": n, "model": "Nova Lite", "provider": "bedrock",
            "input_tokens_sum": input_sum, "output_tokens_sum": output_sum,
            "mean_input_tokens": rounded(Decimal(input_sum) / n), "mean_output_tokens": rounded(Decimal(output_sum) / n),
            "truncated_count": sum(row.get("truncated") is True for row in rows),
            "stop_reason_unknown_count": sum(row.get("stop_complete") is None for row in rows),
        },
        "model_inference": {
            "monthly_input_tokens": rounded(input_month), "monthly_output_tokens": rounded(output_month),
            "input_usd_per_million_tokens": rounded(input_rate), "output_usd_per_million_tokens": rounded(output_rate),
            "input_cost_usd": rounded(input_cost), "output_cost_usd": rounded(output_cost), "cost_usd": rounded(inference_cost),
            "formula": f"({input_sum}/{n}) × {questions}/1000000 × {input_rate} + ({output_sum}/{n}) × {questions}/1000000 × {output_rate}",
            "scope": "観測した質問・会話長を将来の質問にも適用する予測。回答品質・課題の修了判定・請求額の証明ではありません。",
        },
        "lambda_projection": lambda_cost,
        "cognito_projection": {
            "status": "assumed_tier_and_users_not_measured", "assumed_tier": "ESSENTIALS",
            "monthly_active_users_assumption": users, "cost_usd": rounded(cognito_cost),
            "note": prices["cognito"]["tier_note"],
        },
        "known_selected_components_subtotal_usd": rounded(subtotal),
        "is_complete_infrastructure_estimate": False,
        "subtotal_note": "Nova Lite、Cognito仮定、算出できた場合のみLambdaの小計。Lambda未算出は0円という意味ではありません。API Gateway・CloudFront・S3・ログ等は別途必要です。",
        "price_verification_limit": prices["nova_lite"]["verification_limit"],
        "sources": list(prices["nova_lite"]["sources"]) + [prices["lambda"]["source"]] + list(prices["cognito"]["sources"]),
        "assumptions_and_limits": [
            "月間質問数と利用者数は利用予測。実測したのは入力ファイル内の各呼び出しの使用量です。",
            "長い会話、異なる質問、再試行、失敗、追加モデル呼び出しで金額は変わります。",
            "stop reason不明や打切りを含む観測は、必要な回答を完了する費用を代表しない可能性があります。",
            "講座アカウントの支払者・残クレジット・予算・利用期限はこの計算では確認していません。",
        ],
    }
    if include_example:
        result["illustrative_other_component_scenario"] = illustrative_example(prices)
    return result


def default_prices_path():
    script = Path(__file__).resolve()
    repository_asset = script.parent.parent / "lectures/07/assets/cost/prices.json"
    return repository_asset if repository_asset.is_file() else script.with_name("prices.json")


def read_json(path):
    raw = path.read_bytes()
    def reject_constant(_):
        raise ValueError("JSONに有限ではない数値があります。")
    try:
        return json.loads(raw.decode("utf-8"), parse_constant=reject_constant), raw
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError("入力JSONを読み取れません。day7_probe.pyの保存ファイルを指定してください。") from exc


def write_json(path, result):
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise ValueError("出力先にシンボリックリンクは使用できません。")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(result, handle, ensure_ascii=False, indent=2, allow_nan=False)
            handle.write("\n")
        temporary.chmod(0o644)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", type=Path, required=True, help="Nova Liteだけを観測した基礎のJSON")
    parser.add_argument("--questions", type=int, default=200, help="予測する月間質問数（既定200）")
    parser.add_argument("--users", type=int, default=1, help="予測する月間アクティブユーザー数（既定1）")
    parser.add_argument("--output", type=Path, default=Path("lectures/07/results/cost.json"))
    parser.add_argument("--prices", type=Path, default=default_prices_path())
    parser.add_argument("--include-example", action="store_true", help="実測と独立した全構成の月2万質問の試算例も保存")
    args = parser.parse_args(argv)
    if args.output.resolve() in {args.probe.resolve(), args.prices.resolve()}:
        raise ValueError("観測・単価ファイルを出力で上書きすることはできません。")
    probe, probe_bytes = read_json(args.probe)
    prices, price_bytes = read_json(args.prices)
    result = calculate(probe, prices, args.questions, args.users, include_example=args.include_example)
    result["probe_sha256"] = hashlib.sha256(probe_bytes).hexdigest()
    result["prices_sha256"] = hashlib.sha256(price_bytes).hexdigest()
    write_json(args.output, result)
    observed, model = result["observation"], result["model_inference"]
    print(f"Nova Lite実測 {observed['sample_count']}件：平均入力 {observed['mean_input_tokens']:g} / 平均出力 {observed['mean_output_tokens']:g} tokens")
    print(f"月間 {args.questions}質問と仮定：{model['formula']} = {model['cost_usd']:.10f} USD/月（モデル推論）")
    projected_lambda = result["lambda_projection"]
    if projected_lambda["cost_usd"] is None:
        print("Lambda：課金時間・メモリの観測が不足しているため未算出（0円ではありません）。")
    else:
        print(f"Lambda：cold startを含むBilled Duration全件の平均から {projected_lambda['cost_usd']:.10f} USD/月")
    print(f"Cognito：Essentials・{args.users} MAUと仮定し {result['cognito_projection']['cost_usd']:.6f} USD/月（tierは別途確認）")
    print("無料枠・税金・クレジットは反映していません。アプリ全体の費用と実請求額は別です。")
    print("Nova Lite単価は講義・AWS公式記事に基づきます。動的な最新料金表の数値は別途再確認してください。")
    if args.include_example:
        example = result["illustrative_other_component_scenario"]
        print(f"参考例（実測とは独立）：月2万質問等の仮定で対象基本構成 {example['selected_components_total_usd']:.6f} USD/月")
    print(f"保存先: {args.output}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError, KeyError, TypeError, InvalidOperation) as exc:
        message = str(exc) if isinstance(exc, ValueError) else "観測・単価・出力先を読み書きできません。入力形式と保存先を確認してください。"
        print(f"試算を作成しませんでした: {message}", file=sys.stderr)
        raise SystemExit(2)
