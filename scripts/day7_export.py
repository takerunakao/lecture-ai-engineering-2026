#!/usr/bin/env python3
"""Create a reviewed-text-only Day7 ZIP; never uploads it or changes Git/AWS."""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import zipfile

PINNED_UPSTREAM = "99750187aece75d2a3625a4eec77b657db54a0bd"
EXTRA_TERRAFORM = {
    "simplechat/terraform/day7_alias.tf",
    "simplechat/terraform/day7_gemini.tf",
    "simplechat/terraform/day7_drill.tf",
}
PUBLIC_SUFFIXES = {".md", ".txt", ".json", ".csv", ".py", ".sh", ".tf", ".hcl", ".yaml", ".yml", ".toml"}
SKIP_PARTS = {".git", ".private", ".terraform", ".build", "node_modules", "__pycache__", "logs", "build"}
EMAIL = re.compile(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}")
ACCOUNT = re.compile(r"(?<![A-Za-z0-9])\d{12}(?![A-Za-z0-9])")
PUBLIC_EXAMPLE_ACCOUNTS = {"801829805030", "123456789012", "000000000000", "111111111111"}
PATTERNS = (
    ("Google API key", re.compile(r"\bAIza[A-Za-z0-9_-]{20,}")),
    ("Bearer token", re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{16,}", re.I)),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")),
    ("AWS access key", re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b")),
    ("API secret", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
)
AWS_APP_HOST = re.compile(r"\b([A-Za-z0-9-]+)\.(?:cloudfront\.net|execute-api\.[a-z0-9-]+\.amazonaws\.com)\b", re.I)
PRIVATE_NAME = re.compile(r"(^|[_.-])(secrets?|credentials?|tokens?|passwords?)([_.-]|$)", re.I)


class ExportError(Exception):
    pass


def excluded(relative):
    parts, name = relative.parts, relative.name
    return (any(part in SKIP_PARTS for part in parts)
            or name == "backend.hcl"
            or name.endswith((".tfvars", ".tfvars.json", ".tfstate", ".tfstate.backup", ".tfplan", ".zip", ".pdf", ".log", ".pyc"))
            or (name.startswith(".env") and not name.endswith(".example"))
            or (PRIVATE_NAME.search(name) is not None and relative.suffix in {".json", ".txt", ".csv", ".yaml", ".yml"}))


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        raise ExportError("JSONを確認できません: " + path.name) from None


def identities_from_private(private):
    identities = []
    config = private / "config.json"
    if config.is_symlink():
        raise ExportError("private configのsymlinkは読み取りません")
    if config.exists():
        data = read_json(config)
        if not isinstance(data, dict):
            raise ExportError("private configの形式を確認できません")
        for key in ("account_id", "email"):
            value = data.get(key)
            if isinstance(value, (str, int)) and str(value):
                identities.append(("configured " + key, str(value)))

    def collect_urls(value):
        if isinstance(value, dict):
            for child in value.values():
                collect_urls(child)
        elif isinstance(value, list):
            for child in value:
                collect_urls(child)
        elif isinstance(value, str) and value.startswith(("https://", "http://")):
            identities.append(("private endpoint URL", value.rstrip("/")))

    if config.exists():
        collect_urls(data)
    # Terraform output snapshots may have several names. Inspect private JSON only,
    # take URLs only, and never copy their contents into the archive.
    for path in private.rglob("*.json"):
        if path == config or path.is_symlink() or path.resolve() != path or path.stat().st_size > 2_000_000:
            continue
        try:
            collect_urls(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, UnicodeError, ValueError):
            continue
    return identities


def scan(text, identities):
    categories = set()
    for category, value in identities:
        if value.casefold() in text.casefold():
            categories.add(category)
    for category, pattern in PATTERNS:
        if pattern.search(text):
            categories.add(category)
    for match in EMAIL.finditer(text):
        email = match.group(0).lower()
        domain = email.split("@", 1)[1]
        if email != "git@github.com" and not any(domain == example or domain.endswith("." + example)
                                                for example in ("example.com", "example.net", "example.org", "example.ac.jp")):
            categories.add("email address")
    if any(match.group(0) not in PUBLIC_EXAMPLE_ACCOUNTS for match in ACCOUNT.finditer(text)):
        categories.add("AWS account-like identifier")
    if any(not re.fullmatch(r"d?x+", match.group(1), re.I) for match in AWS_APP_HOST.finditer(text)):
        categories.add("deployed application URL")
    return sorted(categories)


def display_path(relative, identities):
    value = relative.as_posix()
    for _, private_value in identities:
        value = re.sub(re.escape(private_value), "[REDACTED]", value, flags=re.I)
    value = EMAIL.sub("[EMAIL]", value)
    for _, pattern in PATTERNS:
        value = pattern.sub("[SECRET]", value)
    value = AWS_APP_HOST.sub("[APP_HOST]", value)
    return ACCOUNT.sub("[ACCOUNT_ID]", value)


def collect(root):
    root = Path(root).resolve()
    for required in (root / "lectures", root / "lectures/07", root / "lectures/07/source_manifest.json"):
        if required.is_symlink():
            raise ExportError("提出資料フォルダーまたはmanifestのsymlinkは使用しません")
    manifest_path = root / "lectures/07/source_manifest.json"
    manifest = read_json(manifest_path)
    entries = manifest.get("files", []) if isinstance(manifest, dict) else []
    approved = {entry["path"] for entry in entries if isinstance(entry, dict)
                and entry.get("repo") == "matsuolab/lecture-ai-engineering-2026"
                and entry.get("ref") == PINNED_UPSTREAM
                and entry.get("path", "").startswith("simplechat/")}
    if not approved:
        raise ExportError("source_manifest.json に固定コミットの simplechat 一覧がありません")
    approved |= EXTRA_TERRAFORM
    private = root / "lectures/07/.private"
    if private.is_symlink():
        raise ExportError("privateフォルダーのsymlinkは使用しません")
    identities = identities_from_private(private)
    candidates, errors = [], []
    for base in (root / "simplechat", root / "lectures/07", root / "scripts"):
        if base.is_symlink():
            raise ExportError("対象フォルダーのsymlinkは使用しません: " + base.name)
        for path in sorted(base.rglob("*")):
            relative = path.relative_to(root)
            if excluded(relative):
                continue
            if path.is_symlink():
                errors.append(display_path(relative, identities) + ": symlink/non-regular file")
                continue
            if path.is_dir():
                continue
            name = relative.as_posix()
            selected = (name in approved or
                        (name.startswith("lectures/07/") and (path.suffix in PUBLIC_SUFFIXES or path.name == ".gitignore")) or
                        (len(relative.parts) == 2 and re.fullmatch(r"scripts/day7_[A-Za-z0-9_.-]+\.(py|sh)", name)))
            if not selected:
                continue
            shown = display_path(relative, identities)
            if path.resolve() != path or not path.is_file():
                errors.append(shown + ": symlink/non-regular file")
                continue
            try:
                data = path.read_bytes()
                text = data.decode("utf-8")
            except (OSError, UnicodeError):
                errors.append(shown + ": UTF-8 text could not be read")
                continue
            findings = scan(text + "\n" + name, identities)
            if findings:
                errors.append(shown + ": " + ", ".join(findings))
            else:
                candidates.append((name, data, 0o755 if path.stat().st_mode & 0o111 else 0o644))
    if errors:
        raise ExportError("公開ZIPの作成を停止しました。該当箇所を確認してください（値は表示しません）。\n" + "\n".join(errors))
    if not candidates or not any(name == "lectures/07/answer.md" for name, _, _ in candidates):
        raise ExportError("公開対象の answer.md がありません")
    return candidates, private


def export(root):
    root = Path(root).resolve()
    candidates, private = collect(root)
    private.mkdir(parents=True, exist_ok=True)
    ignore = private / ".gitignore"
    if ignore.is_symlink():
        raise ExportError("privateの.gitignoreがsymlinkです")
    if not ignore.exists():
        ignore.write_text("*\n!.gitignore\n", encoding="utf-8")
    elif "*" not in ignore.read_text(encoding="utf-8").splitlines():
        raise ExportError("privateの.gitignoreで全ファイルを除外してください")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    destination = private / ("public-export-" + stamp + ".zip")
    fd, tmp_name = tempfile.mkstemp(prefix=".public-export-", suffix=".tmp", dir=private)
    os.close(fd)
    temporary = Path(tmp_name)
    try:
        with zipfile.ZipFile(temporary, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for name, data, mode in candidates:
                info = zipfile.ZipInfo(name)
                info.external_attr = (0o100000 | mode) << 16
                info.compress_type = zipfile.ZIP_DEFLATED
                archive.writestr(info, data)
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)
    return destination, len(candidates)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    try:
        destination, count = export(args.repo)
    except (ExportError, OSError) as error:
        print(str(error) if isinstance(error, ExportError) else "公開ZIPを書き出せませんでした。", file=sys.stderr)
        return 1
    print("公開用ZIP: " + str(destination))
    print("格納ファイル数: " + str(count))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
