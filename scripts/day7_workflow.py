#!/usr/bin/env python3
"""Day7の段階別支援。planとapplyは別コマンド。実行結果だけを記録する。"""

import argparse
import difflib
from datetime import datetime, timezone
import getpass
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from urllib import error, request

ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "lectures/07"
PRIVATE = LESSON / ".private"
RESULTS = LESSON / "results"
ASSETS = LESSON / "assets"
TF = ROOT / "simplechat/terraform"
REGION = "us-east-1"
PROMPT = "桃太郎の話を日本語で3行にまとめてください。"
MANAGED = ("lambda/index.py", "terraform/lambda.tf", "terraform/api_gateway.tf",
           "terraform/day7_alias.tf", "terraform/day7_gemini.tf")


def now():
    return datetime.now(timezone.utc).isoformat()


def stamp():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write(path, data, private=False):
    path = Path(path)
    require(not path.is_symlink(), "シンボリックリンクへは保存しません。")
    path.parent.mkdir(parents=True, exist_ok=True)
    raw = data.encode("utf-8") if isinstance(data, str) else data
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(raw)
    os.chmod(temporary, 0o600 if private else 0o644)
    temporary.replace(path)


def json_write(path, value, private=False):
    write(path, json.dumps(value, ensure_ascii=False, indent=2) + "\n", private)


def private_dir():
    PRIVATE.mkdir(parents=True, exist_ok=True)
    os.chmod(PRIVATE, 0o700)
    write(PRIVATE / ".gitignore", "*\n!.gitignore\n")


def config():
    require((PRIVATE / "config.json").is_file(), "先に configure を実行してください。")
    return json.loads((PRIVATE / "config.json").read_text())


def redact(text):
    text = str(text)
    text = re.sub(r"https?://[^\s<>\"']+", "<URL>", text)
    text = re.sub(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+", "<EMAIL>", text)
    text = re.sub(r"[0-9]{12}", "<ACCOUNT_ID>", text)
    text = re.sub(r"AIza[0-9A-Za-z_-]{20,}", "<API_KEY>", text)
    text = re.sub(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b", "<ACCESS_KEY>", text)
    text = re.sub(r"(?i)Bearer\s+[A-Za-z0-9._~+/-]+=*", "Bearer <TOKEN>", text)
    text = re.sub(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+", "<JWT>", text)
    return text


def run(argv, cwd=ROOT, log_name=None, allowed=(0,)):
    env = os.environ.copy()
    env.update(AWS_REGION=REGION, AWS_DEFAULT_REGION=REGION, AWS_PAGER="", TF_IN_AUTOMATION="1")
    result = subprocess.run([str(a) for a in argv], cwd=cwd, env=env,
                            text=True, capture_output=True)
    if log_name:
        private_dir()
        write(PRIVATE / (stamp() + "_" + log_name + ".log"),
              result.stdout + "\n" + result.stderr, private=True)
    if result.returncode not in allowed:
        print(redact((result.stderr or result.stdout)[-3500:]), file=sys.stderr)
        raise RuntimeError(f"{argv[0]} が終了コード {result.returncode} で停止しました。自動再試行はしません。")
    return result


def aws(*args):
    return json.loads(run(["aws", *args, "--region", REGION, "--output", "json"]).stdout)


def identity(expected=None):
    actual = aws("sts", "get-caller-identity")
    require("assumed-role/AWSReservedSSO_Student_" in actual.get("Arn", ""),
            "講座のStudentロールを確認できません。講座用アカウントへのログインを確認してください。")
    if expected is not None:
        require(actual.get("Account") == expected, "想定した講座アカウントと一致しません。")
    return actual["Account"]


def event(label, kind, value):
    require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,55}", label), "labelは半角小文字・数字・_・-で指定してください。")
    result = {"kind": kind, "label": label, "recorded_at_utc": now(), **value}
    path = RESULTS / (stamp() + "_" + label + "_" + kind + ".json")
    json_write(path, result)
    print("記録: " + path.relative_to(ROOT).as_posix())
    return path


def tfvars_set(updates, remove=()):
    path = TF / "terraform.tfvars"
    require(path.is_file(), "terraform.tfvarsがありません。configureを先に実行してください。")
    text = path.read_text()
    for key in (*updates.keys(), *remove):
        text = re.sub(r"(?m)^" + re.escape(key) + r"\s*=.*\n?", "", text)
    for key, value in updates.items():
        text += key + " = " + json.dumps(value, ensure_ascii=False) + "\n"
    write(path, text, private=True)


def tools_check():
    for executable, arguments in [("git", ["--version"]), ("aws", ["--version"]),
                                  ("terraform", ["version"]), ("node", ["--version"]), ("npm", ["--version"])]:
        require(shutil.which(executable), executable + "が見つかりません。README_day7.mdの環境準備を確認してください。")
        value = run([executable, *arguments]).stdout.strip().splitlines()[0]
        print(executable + ": " + value)
        if executable == "node":
            version = tuple(int(x) for x in re.findall(r"\d+", value)[:3])
            require((version[0] == 20 and version >= (20, 19, 0)) or version >= (22, 12, 0),
                    "配布フロントエンドにはNode.js 20.19以上の20系、または22.12以上が必要です。")
        if executable == "terraform":
            version = tuple(int(x) for x in re.findall(r"\d+", value)[:3])
            require((1, 10, 0) <= version < (2, 0, 0), "Terraformは1.10以上2未満を使用してください。")
    usage = shutil.disk_usage(ROOT)
    print(f"作業場所の空き: {usage.free / 1024**3:.2f} GiB")
    print("AWSへのデプロイやモデルAPIは実行していません。")


def configure():
    private_dir()
    if (PRIVATE / "config.json").exists():
        identity(config()["account_id"])
        print("保存済みのアカウント設定とStudentロールが一致しました。")
        return
    expected = getpass.getpass("講座ポータルの12桁アカウントID（非表示入力）: ").strip()
    require(re.fullmatch(r"\d{12}", expected), "アカウントIDは12桁です。")
    identity(expected)
    email = getpass.getpass("アプリの招待先メールアドレス（非表示入力）: ").strip()
    require(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) and not email.lower().endswith("@example.com"),
            "実際に招待メールを受け取れるアドレスを入力してください。")
    path = TF / "terraform.tfvars"
    if path.exists():
        existing = path.read_text()
        require(expected in existing and email in existing,
                "既存terraform.tfvarsと入力が一致しません。既存ファイルを保護して停止しました。")
        print("既存のterraform.tfvarsを維持します。")
    else:
        settings = {"aws_region": REGION, "allowed_account_ids": [expected],
                    "allowed_emails": [email], "project_name": "simplechat",
                    "model_id": "us.amazon.nova-lite-v1:0"}
        write(path, "".join(k + " = " + json.dumps(v) + "\n" for k, v in settings.items()), private=True)
    json_write(PRIVATE / "config.json", {"account_id": expected, "email": email,
               "region": REGION, "project_name": "simplechat"}, private=True)
    print("講座アカウント・Studentロール・リージョンを確認し、私有設定を保存しました。")


def remember_managed():
    private_dir()
    json_write(PRIVATE / "managed.json", {name: digest((ROOT / "simplechat" / name).read_bytes())
               if (ROOT / "simplechat" / name).is_file() else None for name in MANAGED}, private=True)


def phase(name, stable):
    config()
    require(not (name in ("baseline", "implementation", "gemini") and (TF / "day7_alias.tf").exists()),
            "エイリアス導入後はこの段階へ戻しません。公開済みBlueへ phase rollback --stable 番号 で戻してください。")
    previous = json.loads((PRIVATE / "managed.json").read_text()) if (PRIVATE / "managed.json").exists() else {}
    for relative in MANAGED:
        path = ROOT / "simplechat" / relative
        original = ASSETS / "baseline" / relative
        current = digest(path.read_bytes()) if path.is_file() else None
        allowed = {previous.get(relative), digest(original.read_bytes()) if original.is_file() else None}
        require(current in allowed, "自分で編集されたファイルを保護して停止しました: " + relative)
    if name in ("promote", "rollback"):
        require(stable and stable.isdigit() and int(stable) > 0, "実際に確認した公開済みバージョンを--stableで指定してください。")
        require((TF / "day7_alias.tf").is_file(), "先にalias段階を完了してください。")
        tfvars_set({"stable_version": stable, "canary_weight": 0})
        print("エイリアスの適用候補を設定しました。planはまだ適用していません。")
        return
    use_alias = name in ("alias", "manual-canary", "ai-canary")
    if name in ("manual-canary", "ai-canary"):
        require(stable and stable.isdigit() and int(stable) > 0,
                "カナリアには現在のBlueバージョンを--stableで指定してください。")
    contents = {relative: (ASSETS / "baseline" / relative).read_text()
                for relative in MANAGED[:3]}
    if name == "implementation":
        require(contents["lambda/index.py"].count('"maxTokens": 512') == 1, "基準コードが想定と異なります。")
        contents["lambda/index.py"] = contents["lambda/index.py"].replace('"maxTokens": 512', '"maxTokens": 256')
    if name == "gemini":
        contents["lambda/index.py"] = (ASSETS / "gemini/index_gemini.py").read_text()
        contents["terraform/lambda.tf"] = contents["terraform/lambda.tf"].replace(
            "MODEL_ID                = var.model_id",
            "MODEL_ID                = var.model_id\n      GEMINI_SECRET_ARN = data.aws_secretsmanager_secret.gemini.arn")
        contents["terraform/lambda.tf"] = contents["terraform/lambda.tf"].replace(
            "aws_iam_role_policy.chat_lambda_bedrock,",
            "aws_iam_role_policy.chat_lambda_bedrock,\n    aws_iam_role_policy.chat_lambda_gemini,")
        require("GEMINI_SECRET_ARN" in contents["terraform/lambda.tf"], "Gemini設定を挿入できませんでした。")
    if use_alias:
        contents["terraform/lambda.tf"] = contents["terraform/lambda.tf"].replace(
            'resource "aws_lambda_function" "chat" {', 'resource "aws_lambda_function" "chat" {\n  publish = true')
        contents["terraform/api_gateway.tf"] = contents["terraform/api_gateway.tf"].replace(
            "uri                     = aws_lambda_function.chat.invoke_arn",
            "uri                     = aws_lambda_alias.live.invoke_arn").replace(
            "function_name = aws_lambda_function.chat.function_name",
            "function_name = aws_lambda_function.chat.function_name\n  qualifier = aws_lambda_alias.live.name")
        if name.endswith("canary"):
            limit = 256 if name == "manual-canary" else 16
            contents["lambda/index.py"] = contents["lambda/index.py"].replace('"maxTokens": 512', '"maxTokens": ' + str(limit))
    for relative, text in contents.items():
        write(ROOT / "simplechat" / relative, text)
    for target, source, enabled in [
        (TF / "day7_alias.tf", ASSETS / "day7_alias.tf", use_alias),
        (TF / "day7_gemini.tf", ASSETS / "gemini/gemini_secret.tf", name == "gemini"),
    ]:
        if enabled:
            write(target, source.read_bytes())
        elif target.exists():
            target.unlink()
    changes = {"model_id": "gemini-3.5-flash-lite" if name == "gemini" else "us.amazon.nova-lite-v1:0"}
    if use_alias:
        changes.update(stable_version=stable if stable else None,
                       canary_weight=0.1 if name.endswith("canary") else 0)
    tfvars_set(changes, remove=() if use_alias else ("stable_version", "canary_weight"))
    remember_managed()
    print("変更候補を配置しました: " + name + "。次に差分とplanを確認してください。")


def prepare():
    identity(config()["account_id"])
    for command, cwd, label in [
        (["bash", "simplechat/scripts/setup-state-bucket.sh"], ROOT, "state_setup"),
        (["npm", "ci"], ROOT / "simplechat/frontend", "npm_ci"),
        (["npm", "run", "build"], ROOT / "simplechat/frontend", "frontend_build"),
        (["terraform", "init", "-backend-config=backend.hcl", "-lockfile=readonly"], TF, "terraform_init"),
    ]:
        print("実行中: " + label, flush=True)
        result = run(command, cwd=cwd, log_name=label)
        print(redact(result.stdout[-1200:]))
    print("準備が終わりました。次に plan baseline を実行してください。")


def show_diff(stat_only=False):
    # 初回はGitで未追跡でも、保存してある公式baselineと確実に比較できる。
    found = False
    for relative in MANAGED:
        original = ASSETS / "baseline" / relative
        working = ROOT / "simplechat" / relative
        before = original.read_text().splitlines(keepends=True) if original.is_file() else []
        after = working.read_text().splitlines(keepends=True) if working.is_file() else []
        if before == after:
            continue
        found = True
        patch = list(difflib.unified_diff(before, after, fromfile="baseline/" + relative, tofile="simplechat/" + relative))
        if stat_only:
            additions = sum(line.startswith("+") and not line.startswith("+++") for line in patch)
            deletions = sum(line.startswith("-") and not line.startswith("---") for line in patch)
            print(relative + f": +{additions} / -{deletions}")
        else:
            print(redact("".join(patch)))
    if not found:
        print("管理対象のコードは公式baselineと同じです。私有tfvarsの内容はこの差分には表示しません。")


def fingerprints():
    paths = list(TF.glob("*.tf")) + list(TF.glob("*.tf.json")) + list(TF.glob("*.tfvars")) + list(TF.glob("*.tfvars.json"))
    paths += [TF / ".terraform.lock.hcl", TF / "backend.hcl"]
    paths += [p for p in (TF / "templates").rglob("*") if p.is_file()]
    paths += [p for p in (ROOT / "simplechat/lambda").rglob("*") if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc"]
    paths += [p for p in (ROOT / "simplechat/frontend/build").rglob("*") if p.is_file()]
    paths += [p for p in (TF / ".build").glob("*.zip") if p.is_file()]
    return {p.relative_to(ROOT).as_posix(): digest(p.read_bytes()) for p in paths if p.is_file()}


def plan(label):
    require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,55}", label), "planの名前を確認してください。")
    identity(config()["account_id"])
    private_dir()
    (PRIVATE / "plans").mkdir(exist_ok=True)
    path = PRIVATE / "plans" / (label + ".tfplan")
    require(not path.exists(), "同名のplanが既にあります。新しいlabelを付けてください。")
    run(["terraform", "fmt"], cwd=TF, log_name="fmt")
    remember_managed()
    run(["terraform", "validate"], cwd=TF, log_name="validate")
    print("AWSの現状と変更計画を確認中です。", flush=True)
    run(["terraform", "plan", "-no-color", "-out=" + str(path)], cwd=TF, log_name=label + "_plan")
    shown = run(["terraform", "show", "-no-color", str(path)], cwd=TF).stdout
    document = json.loads(run(["terraform", "show", "-json", str(path)], cwd=TF).stdout)
    changes = [{"address": redact(item["address"]), "actions": item["change"]["actions"]}
               for item in document.get("resource_changes", [])
               if item["change"]["actions"] != ["no-op"] and item.get("mode") == "managed"]
    summary = re.findall(r"Plan: \d+ to add, \d+ to change, \d+ to destroy\.", shown)
    summary = summary[-1] if summary else "No changes." if "No changes." in shown else "planの出力を確認"
    lines = shown.splitlines()
    selected, active = [], False
    for line in lines:
        if line.startswith("  # aws_lambda_function.chat "):
            active = True
        if active:
            selected.append(line)
            if line == "  }":
                break
    value = {"summary": summary, "changes": changes, "plan_sha256": digest(path.read_bytes()),
             "lambda_block": redact("\n".join(selected)), "account_and_student_role_verified": True}
    event(label, "plan", value)
    write(PRIVATE / "plans" / (label + ".review.txt"), shown, private=True)
    json_write(PRIVATE / "plans" / (label + ".json"),
               {"plan_sha256": value["plan_sha256"], "inputs": fingerprints(), "applied": False}, private=True)
    print(redact(shown))
    print("plan保存済み。上の実出力を読んでから、適用する場合だけ次を実行してください。")
    print("python3 scripts/day7_workflow.py apply " + label)


def apply(label):
    require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,55}", label), "labelが不正です。")
    identity(config()["account_id"])
    path = PRIVATE / "plans" / (label + ".tfplan")
    meta_path = path.with_suffix(".json")
    require(path.is_file() and meta_path.is_file(), "保存済みplanがありません。")
    meta = json.loads(meta_path.read_text())
    require(not meta["applied"], "このplanは適用済みです。再利用しません。")
    require(digest(path.read_bytes()) == meta["plan_sha256"] and fingerprints() == meta["inputs"],
            "planまたは入力ファイルが変わっています。新しいplanを作って読み直してください。")
    print("確認済みplanを適用中です。CloudFront作成は数分かかることがあります。", flush=True)
    start = time.monotonic()
    try:
        output = run(["terraform", "apply", "-no-color", str(path)], cwd=TF, log_name=label + "_apply").stdout
    except RuntimeError:
        event(label, "apply", {"status": "failed", "apply_wall_seconds": round(time.monotonic()-start, 3)})
        raise
    summary = re.findall(r"Apply complete! Resources: .*", output)
    meta["applied"] = True
    json_write(meta_path, meta, private=True)
    event(label, "apply", {"status": "completed", "summary": summary[-1] if summary else "実出力を確認",
           "apply_wall_seconds": round(time.monotonic()-start, 3), "plan_sha256": meta["plan_sha256"]})
    print(redact(summary[-1] if summary else output[-800:]))


def outputs(display=False):
    identity(config()["account_id"])
    data = json.loads(run(["terraform", "output", "-json"], cwd=TF).stdout)
    data = {k: v["value"] for k, v in data.items()}
    json_write(PRIVATE / "outputs.json", data, private=True)
    if display:
        print("このURLはアプリを開くために使用し、公開レポートには貼りません。")
        print(data.get("cloudfront_url", "出力がありません"))
        for key in ("cloudfront_distribution_id", "model_id", "chat_lambda_latest_version", "chat_lambda_live_version"):
            if key in data:
                print(key + ": " + str(data[key]))
        event("outputs", "metadata", {k: data[k] for k in
              ("cloudfront_distribution_id", "model_id", "chat_lambda_latest_version", "chat_lambda_live_version") if k in data})
    return data


def check_api():
    data = outputs()
    url = data["chat_api_endpoint"]
    require(re.fullmatch(r"https://[a-z0-9]+\.execute-api\.us-east-1\.amazonaws\.com/[A-Za-z0-9_/-]+", url),
            "API Gatewayの接続先が想定形式と異なります。")
    req = request.Request(url, data=json.dumps({"message": "hello", "conversationHistory": []}).encode(),
                          headers={"Content-Type": "application/json"}, method="POST")
    try:
        with request.urlopen(req, timeout=20) as response:
            status = response.status
    except error.HTTPError as response:
        status = response.code
    event("unauthenticated", "api_check", {"http_status": status, "expected_401": status == 401})
    print("ログインしていないAPI呼び出し: HTTP " + str(status))
    require(status == 401, "想定の401と異なります。公開範囲を確認してください。")


def alias_to(version):
    require(re.fullmatch(r"[1-9][0-9]*", version), "実際の公開済みバージョン番号を指定してください。")
    data = outputs()
    function = data["chat_lambda_function_name"]
    aws("lambda", "get-function", "--function-name", function, "--qualifier", version)
    before = aws("lambda", "get-alias", "--function-name", function, "--name", "live")
    start = time.monotonic()
    changed = aws("lambda", "update-alias", "--function-name", function, "--name", "live",
                  "--function-version", version, "--routing-config", '{"AdditionalVersionWeights":{}}',
                  "--revision-id", before["RevisionId"])
    seconds = round(time.monotonic() - start, 3)
    observed = aws("lambda", "get-alias", "--function-name", function, "--name", "live")
    event("direct_alias", "drift_action", {
        "previous_version": before.get("FunctionVersion"), "requested_version": version,
        "observed_version": observed.get("FunctionVersion"),
        "additional_weights": observed.get("RoutingConfig", {}).get("AdditionalVersionWeights", {}),
        "update_api_wall_seconds": seconds, "terraform_configuration_changed": False,
        "revision_checked": True,
    })
    require(observed.get("FunctionVersion") == version and not observed.get("RoutingConfig", {}).get("AdditionalVersionWeights"),
            "切替後のエイリアス状態が想定と違います。追加操作を止めて確認してください。")
    print("実エイリアスを変更しました。Terraformとの差分をplanで確認してください。応答確認は別途probeで行います。")


def probe(args):
    require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,47}", args.label), "labelは48文字以内の半角小文字・数字・_・-で指定してください。")
    data = outputs()
    path = RESULTS / (stamp() + "_" + args.label + "_probe.json")
    argv = [sys.executable, str(ROOT / "scripts/day7_probe.py"), "--function", data["chat_lambda_function_name"],
            "--count", str(args.count), "--label", args.label, "--expected-account", config()["account_id"],
            "--out", str(path), "--private-dir", str(PRIVATE)]
    if args.alias:
        argv += ["--qualifier", "live"]
    if args.blue:
        argv += ["--blue-version", args.blue]
    if args.green:
        argv += ["--green-version", args.green]
    # 子スクリプトは固定した無害な質問を使い、秘密情報を含まない結果だけを表示する。
    result = subprocess.run(argv, cwd=ROOT)
    require(result.returncode == 0, "呼び出しに失敗がありました。保存された結果を確認してください。")


def secret():
    identity(config()["account_id"])
    name = "simplechat/gemini-api-key"
    found = run(["aws", "secretsmanager", "describe-secret", "--secret-id", name,
                 "--region", REGION, "--output", "json"], allowed=(0, 254, 255))
    if found.returncode == 0:
        print("既存の講座用シークレットを使います。値は表示・変更していません。")
        return
    require("ResourceNotFoundException" in found.stderr, "シークレットの有無を確認できませんでした。権限やリージョンを確認してください。")
    key = getpass.getpass("Gemini APIキー（非表示入力。チャットには貼りません）: ").strip()
    require(bool(key), "APIキーが空です。")
    private_dir()
    temporary = PRIVATE / ("secret-upload-" + stamp() + ".txt")
    try:
        write(temporary, key, private=True)
        aws("secretsmanager", "create-secret", "--name", name, "--secret-string", "file://" + str(temporary))
    finally:
        if temporary.exists():
            temporary.unlink()
    print("Secrets Managerへ保存しました。キーの一時ファイルを削除しました。")


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def gemini_smoke():
    identity(config()["account_id"])
    # SecretStringは標準出力・ログ・公開記録へ出さず、メモリ内だけで利用する。
    # 最小リクエストでは本人が持つキーを使用。
    # Studentロールでの読み出しは行わない。
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        value = getpass.getpass("Gemini APIキー（非表示入力）: ").strip()
    require(bool(value), "APIキーが空です。")
    model = "gemini-3.5-flash-lite"
    url = "https://generativelanguage.googleapis.com/v1beta/models/" + model + ":generateContent"
    payload = {"contents": [{"role": "user", "parts": [{"text": "桃太郎の話を3行で教えて"}]}]}
    req = request.Request(url, data=json.dumps(payload).encode(), headers={"x-goog-api-key": value,
                          "Content-Type": "application/json"}, method="POST")
    start = time.monotonic()
    try:
        with request.build_opener(NoRedirect).open(req, timeout=20) as response:
            body = json.load(response)
        candidates = body.get("candidates", [])
        text = "".join(p.get("text", "") for p in candidates[0].get("content", {}).get("parts", []) if not p.get("thought")) if candidates else ""
        require(bool(text.strip()), "Geminiから本文のある候補が返りませんでした。")
        event("gemini_minimum", "smoke", {"status": "completed", "model": model,
              "finish_reason": candidates[0].get("finishReason"), "usage": body.get("usageMetadata", {}),
              "elapsed_ms": round((time.monotonic()-start)*1000, 2), "response_excerpt": redact(text[:1000])})
        print("Geminiの最小リクエストに回答が返りました。")
    except error.HTTPError as exc:
        event("gemini_minimum", "smoke", {"status": "failed", "model": model, "http_status": exc.code})
        raise RuntimeError("Gemini API: HTTP " + str(exc.code) + "。実際の失敗として記録しました。") from None
    except (error.URLError, TimeoutError) as exc:
        event("gemini_minimum", "smoke", {"status": "failed", "model": model, "error_type": type(exc).__name__})
        raise RuntimeError("Geminiの通信に失敗しました。接続条件を確認してください。") from None
    except (ValueError, RuntimeError, KeyError, TypeError) as exc:
        event("gemini_minimum", "smoke", {"status": "failed", "model": model,
              "error_type": type(exc).__name__, "detail": "本文または応答形式を確認できませんでした"})
        raise RuntimeError("Geminiの応答形式または回答本文を確認できませんでした。失敗を記録しました。") from None


def observe(label):
    print("実際に確認した内容を入力してください。未確認はそのまま記録できます。")
    result = input("結果（成功 / 失敗 / 未確認）: ").strip()
    require(result in ("成功", "失敗", "未確認"), "いずれかを入力してください。")
    note = input("確認した内容・気づき（アカウントID・メール・URL・鍵は入力しない）: ").strip()
    event(label, "human_observation", {"result": result, "observation": redact(note),
          "source": "user_entered_observation_not_automated_verification"})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("tools", "configure", "prepare", "outputs", "check-api", "secret", "gemini-smoke"):
        sub.add_parser(command)
    for command in ("plan", "apply", "observe"):
        item = sub.add_parser(command)
        item.add_argument("label")
    item = sub.add_parser("phase")
    item.add_argument("name", choices=("baseline", "implementation", "gemini", "alias", "manual-canary", "ai-canary", "promote", "rollback"))
    item.add_argument("--stable")
    item = sub.add_parser("probe")
    item.add_argument("label")
    item.add_argument("--count", type=int, default=1)
    item.add_argument("--alias", action="store_true")
    item.add_argument("--blue")
    item.add_argument("--green")
    item = sub.add_parser("alias-to")
    item.add_argument("version")
    item = sub.add_parser("diff")
    item.add_argument("--stat", action="store_true")
    args = parser.parse_args()
    private_dir()
    if args.command == "tools": tools_check()
    elif args.command == "configure": configure()
    elif args.command == "prepare": prepare()
    elif args.command == "phase": phase(args.name, args.stable)
    elif args.command == "plan": plan(args.label)
    elif args.command == "apply": apply(args.label)
    elif args.command == "outputs": outputs(display=True)
    elif args.command == "check-api": check_api()
    elif args.command == "probe": probe(args)
    elif args.command == "secret": secret()
    elif args.command == "gemini-smoke": gemini_smoke()
    elif args.command == "observe": observe(args.label)
    elif args.command == "alias-to": alias_to(args.version)
    elif args.command == "diff": show_diff(args.stat)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, RuntimeError) as exc:
        print("停止: " + redact(str(exc)), file=sys.stderr)
        raise SystemExit(1)
