#!/usr/bin/env python3
"""公式配布の固定版TerraformをSHA256照合後、本人の ~/.local/bin に配置する。"""

from hashlib import sha256
from io import BytesIO
import os
from pathlib import Path
import platform
import sys
import tempfile
from urllib.request import urlopen
from zipfile import ZipFile

VERSION = "1.17.2"
CHECKSUMS = {
    ("Linux", "x86_64"): ("linux_amd64", "e6f16b2f0b137ee5729caa8c4e79a3bae4ee261acd198a1fcfa8584a6296605b"),
    ("Linux", "aarch64"): ("linux_arm64", "858e08c181a76b6b223e8c767a8e983922eebe2d062db949a2de66ce040c368c"),
    ("Darwin", "arm64"): ("darwin_arm64", "da0c7ef278a911347862758e7573a5907365e66485c2637cf5c217c5e227992e"),
    ("Darwin", "x86_64"): ("darwin_amd64", "66b472dcc36cf770d83757ed4d002c476174842c05c68637b40a7e99519cf3e1"),
}


def main():
    key = (platform.system(), platform.machine())
    if key not in CHECKSUMS:
        raise RuntimeError("対応環境はLinux/macOSのamd64/arm64です。公式インストール手順を確認してください。")
    suffix, expected = CHECKSUMS[key]
    name = "terraform_" + VERSION + "_" + suffix + ".zip"
    url = "https://releases.hashicorp.com/terraform/" + VERSION + "/" + name
    print("取得中: " + url, flush=True)
    with urlopen(url, timeout=60) as response:
        data = response.read(80 * 1024 * 1024)
    if sha256(data).hexdigest() != expected:
        raise RuntimeError("公式の固定SHA256と一致しません。配置せずに停止しました。")
    with ZipFile(BytesIO(data)) as archive:
        binary = archive.read("terraform")
    directory = Path.home() / ".local/bin"
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / "terraform"
    if target.is_symlink():
        raise RuntimeError("既存のシンボリックリンクを保護して停止しました。")
    if target.exists():
        if target.read_bytes() == binary:
            print("同じTerraformが配置済みです。")
            return
        raise RuntimeError("異なるTerraformが ~/.local/bin にあります。既存ファイルを保護して停止しました。")
    with tempfile.NamedTemporaryFile(dir=directory, delete=False) as stream:
        temporary = Path(stream.name)
        stream.write(binary)
    os.chmod(temporary, 0o755)
    temporary.replace(target)
    print("配置完了: " + str(target))
    print("次に source scripts/day7_env.sh を実行してください。")
    print("AWSリソースの作成・変更は行っていません。")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("停止: " + str(exc), file=sys.stderr)
        raise SystemExit(1)
