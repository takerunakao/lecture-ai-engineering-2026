#!/usr/bin/env python3
"""保存済みのDay7実測JSONを一覧化する。完了レベル・本人の観察は自動認定しない。"""

import json
from pathlib import Path
import re
import sys
from day7_workflow import redact, write

ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "lectures/07"


def cell(value):
    if value is None:
        return "未記録"
    return redact(str(value)).replace("|", "\\|").replace("\n", " ")


def digest_cell(value):
    """SHA256は構造化された既知のフィールドだけ、形式を検証して表示する。"""
    if isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value):
        return value
    return cell(value)


def redact_structured_json(data):
    """従来の伏字処理を維持し、既知のハッシュ・実測参照名だけ保持する。

    対象は公開用JSONのトップレベルの既知フィールドに限定する。
    元JSONやAWSの状態は変更しない。
    """
    raw = json.dumps(data, ensure_ascii=False, indent=2)
    rendered = redact(raw)
    safe_digests = {
        "plan_sha256", "probe_sha256", "prices_sha256",
        "live_before_sha256", "drill_before_sha256", "collector_sha256",
    }
    if not isinstance(data, dict):
        return rendered
    lines = rendered.split("\n")
    for key, value in data.items():
        if not isinstance(value, str):
            continue
        digest_ok = key in safe_digests and re.fullmatch(r"[0-9a-f]{64}", value)
        probe_ok = (
            key == "probe_file"
            and re.fullmatch(r"[0-9]{8}T[0-9]{12}Z_[a-z0-9_-]+_probe\.json", value)
            and (LESSON / "results" / value).is_file()
        )
        if not (digest_ok or probe_ok):
            continue
        line = "  " + json.dumps(key) + ": " + json.dumps(value)
        for ending in ("", ","):
            before = redact(line + ending)
            if lines.count(before) == 1:
                lines[lines.index(before)] = line + ending
                break
    return "\n".join(lines)


def main():
    rows, probes, plans, observations, costs, others = [], [], [], [], [], []
    for path in sorted((LESSON / "results").glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        link = "[" + path.name + "](results/" + path.name + ")"
        kind = data.get("kind")
        if "records" in data and "summary" in data and "prompt" in data:
            probes.append((path, data, link))
            outcome = str(data.get("successful_app_responses", "?")) + "/" + str(data.get("recorded_count", "?")) + " 応答成功"
        elif kind == "plan":
            plans.append((data, link))
            outcome = data.get("summary")
        elif kind == "human_observation":
            observations.append((data, link))
            outcome = data.get("result")
        elif kind == "apply":
            outcome = str(data.get("status")) + " / " + str(data.get("apply_wall_seconds")) + "秒"
        elif kind == "api_check":
            outcome = "認証なしHTTP " + str(data.get("http_status"))
        else:
            others.append((data, link))
            outcome = data.get("status", "保存済み。詳細JSON参照")
        rows.append((data.get("label", path.stem), kind or "probe/estimate", outcome, link))

    text = ["# Day7 実測記録の集計", "",
            "このファイルは保存済みJSONから生成しています。AWSの状態を再取得する処理ではありません。",
            "完了したレベル、画面での動作確認、回答の品質、AIへの承認は、本人が実際の証拠を見て answer.md に記録してください。",
            "失敗した記録も残しています。後の成功で前の失敗を消していません。", ""]
    if not rows:
        text += ["**実測記録はまだありません。デプロイ・モデル呼び出し・切替の完了を示すものではありません。**", ""]
    else:
        text += ["## 保存済みの記録", "", "| 段階 | 種類 | 結果 | 根拠 |", "|---|---|---|---|"]
        text += ["| " + " | ".join(cell(v) if i < 3 else v for i, v in enumerate(row)) + " |" for row in rows]
        text += [""]
    if plans:
        text += ["## planの実出力", ""]
        for data, link in plans:
            text += ["### " + cell(data.get("label")), "", "根拠: " + link, "",
                     "- 結果: " + cell(data.get("summary")),
                     "- 保存planのSHA256: `" + digest_cell(data.get("plan_sha256")) + "`", ""]
            if data.get("lambda_block"):
                text += ["```text", redact(data["lambda_block"]).replace("```", "'''"), "```", ""]
    if probes:
        text += ["## Lambda直接呼び出しの観測", "",
                 "直接invokeは、ブラウザー・Cognito・API Gatewayを通る動作の確認を代替しません。",
                 "warm中央値にはInit Durationのあるcold startを含めません。料金にはBilled Durationを使います。", ""]
        for _, data, link in probes:
            summary = data["summary"]
            text += ["### " + cell(data.get("label")), "", "根拠: " + link, "",
                     "質問: " + cell(data.get("prompt")), "",
                     "```json", json.dumps(summary, ensure_ascii=False, indent=2), "```", "",
                     "回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。", ""]
    if observations:
        text += ["## 本人が入力した観察", "", "機械検証ではなく、本人の入力記録です。", ""]
        for data, link in observations:
            text += ["- **" + cell(data.get("label")) + "**（" + cell(data.get("result")) + "）: " + cell(data.get("observation")),
                     "  根拠: " + link, ""]
    if others:
        text += ["## その他の記録", ""]
        for data, link in others:
            text += ["### " + cell(data.get("label", "記録")), "", "根拠: " + link, "",
                     "```json", redact_structured_json(data).replace("```", "'''"), "```", ""]
    text += ["## 自分で確認する項目", "",
             "- ブラウザーでのログインと質問・回答、ログイン前APIの401。",
             "- 同じ質問で変更前後を比較した内容、実際に戻して確かめた結果。",
             "- Geminiで実際に観測した失敗。未観測なら失敗を作らず、観測なしと記録。",
             "- カナリアの判断基準を事前に決めた時刻、回答内容の確認、昇格または切戻しの理由。",
             "- 発展2-2でAIが実際に操作した証拠と、3か所での本人の承認または否認。",
             "- 片付けの実施状況。未実施なら具体的な予定。", ""]
    target = LESSON / "evidence_report.md"
    write(target, "\n".join(text))
    print("集計しました: " + target.relative_to(ROOT).as_posix())
    print("answer.mdの本人記述は変更していません。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print("停止: " + redact(str(exc)), file=sys.stderr)
        raise SystemExit(1)
