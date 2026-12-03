# 発展2：自分で切り替え・切り戻しを行い、次にAIへ任せて承認する

この章は [公式の課題](problem.md) の発展2を、配布した `scripts/day7_workflow.py` で進める手順です。**2-1の手動操作を終えてから、2-2のAIによる操作へ進みます。** `answer.md` には実際に観測した結果を記録します。下記の変更内容・判断基準は実験の設計であり、成功したという記録ではありません。

作業場所はリポジトリのルートです。コマンドの `python3` は、この章で選んだPython環境のものを使います。`plan` と `apply` は別々に実行してください。planの内容を読んでから、その同じラベルのapplyを実行します。

**ラベルを再利用して「保存済みplanがある」と表示された場合は、末尾を `_02` など新しい番号にし、planとapplyの両方に同じ名前を使います。** 以前のplanを削除して上書きする必要はありません。

## 2-1：手動で90%・10%のカナリアと切り戻しを実施する

### 1．Bedrockの基礎構成へ戻す

実装・発展1の観測を先に保存してください。そのうえで次を実行します。

```bash
python3 scripts/day7_workflow.py configure
git status --short
python3 scripts/day7_workflow.py diff --stat
python3 scripts/day7_workflow.py phase baseline
python3 scripts/day7_workflow.py plan ad2_baseline_01
```

`configure` は既存の私有設定と、現在ログインしている講座アカウント・Studentロールの一致を確認します。`phase baseline` は変更候補を戻します。まだAWSに適用していません。

planで、モデルが `us.amazon.nova-lite-v1:0`、コードの `maxTokens` が基礎の512となり、発展1で加えたGemini用の環境変数と呼出権限が外れることを確認します。Secrets Managerのキーそのものは別管理なので、この操作では削除されません。想定外の変更があれば、そこで内容を確認します。

確認できたplanを適用します。

```bash
python3 scripts/day7_workflow.py apply ad2_baseline_01
python3 scripts/day7_workflow.py probe ad2_baseline_01 --count 3
python3 scripts/day7_workflow.py plan ad2_baseline_nochanges_01
```

最後のplanの `No changes.` と、画面からの回答・ログのモデルを確認します。基礎に戻ったことを観測してから次へ進みます。支援スクリプトが「自分で編集されたファイルを保護して停止」と表示した場合は、その差分を保存・確認します。`git reset --hard` で一括破棄する手順は使いません。

### 2．API Gatewayからエイリアスliveを呼ぶ構成を作る

```bash
python3 scripts/day7_workflow.py phase alias
python3 scripts/day7_workflow.py plan manual_alias_01
```

確認する変更は、Lambdaの `publish = true`、`live` エイリアスの作成、API Gatewayの呼出先とLambda呼出許可の付替えです。API Gatewayのデプロイや許可の置換はこの変更に伴う場合があります。Cognitoや保存データなど、説明できない置換・削除が含まれていたら適用前に確認します。教材にあるリソース件数は参考にし、今回の実際のplanのアドレスと操作を読みます。

確認後に適用します。

```bash
python3 scripts/day7_workflow.py apply manual_alias_01
python3 scripts/day7_workflow.py outputs
python3 scripts/day7_workflow.py probe manual_alias_01 --alias --count 3
```

ブラウザーからもログインして回答を確認します。許可の付替え直後にAPIの500が出た場合は、発生時刻とログを保存し、反映状況を確認してから再度試します。失敗した呼出しも観測結果として残します。

この時点のliveを **Blue** とします。番号を1と決め打ちせず、実際の出力を変数に保存します。

```bash
DAY7_BLUE="$(terraform -chdir=simplechat/terraform output -raw chat_lambda_live_version)"
printf '今回のBlue: %s\n' "$DAY7_BLUE"
```

### 3．Greenを出す前に判断基準を記録する

手動実験のGreenは、同じNova Liteで **`maxTokens` を512から256へ変更**した版です。モデル・質問・利用リージョンは固定します。今回の固定質問は「桃太郎の話を日本語で3行にまとめてください。」です。

この手動実験では次を基準にします。結果を見たあとで、都合よく基準を緩めたことにしないでください。途中で設計を変える場合は、変更理由を記録して別の実験として扱います。

| 観点 | 切替を検討する条件 |
|---|---|
| エラー | 呼出し・Lambda・アプリのエラーが0件 |
| 標本数 | 判断に使う観測バッチで、Blue・Greenそれぞれ成功したwarm観測が3件以上 |
| 応答時間 | Greenのwarm `REPORT Duration` 中央値がBlueの2倍以下 |
| 回答 | 日本語で桃太郎を要約し、主要な内容が伝わることを人が読む |
| 終了理由 | `stop_reason` が正常終了として記録され、打切り・不明を合格扱いしない |

warmは `Init Duration` のないことが確認できた観測です。比較ではcold startを分離します。一方、月額試算ではcold startを含む `Billed Duration` を使います。この2つの目的を混同しないでください。

基準を `answer.md` に保存し、次で採用した基準を記録してから進みます。

```bash
python3 scripts/day7_workflow.py observe manual_criteria
```

### 4．Greenを発行し、10%へ流す

```bash
python3 scripts/day7_workflow.py phase manual-canary --stable "$DAY7_BLUE"
python3 scripts/day7_workflow.py plan manual_green_01
```

planでは、コードの変更が `maxTokens: 512 → 256`、Blueの番号が保持され、最新のGreenへの追加重みが `0.1` であることを確認します。Blueを基準に90%、Greenを追加先として10%にする構成です。

確認後に適用し、実際に発行されたGreenの番号を取得します。

```bash
python3 scripts/day7_workflow.py apply manual_green_01
DAY7_GREEN="$(terraform -chdir=simplechat/terraform output -raw chat_lambda_latest_version)"
printf 'Blue=%s / Green=%s\n' "$DAY7_BLUE" "$DAY7_GREEN"
python3 - "$DAY7_BLUE" "$DAY7_GREEN" <<'PY'
import json
from pathlib import Path
import sys
blue, green = sys.argv[1:]
if not blue.isdigit() or not green.isdigit() or blue == green:
    raise SystemExit('異なる公開済みバージョンを確認できません。ここで停止します。')
path = Path('lectures/07/results/manual_versions.json')
path.parent.mkdir(parents=True, exist_ok=True)
path.write_text(json.dumps({'blue': blue, 'green': green,
    'source': 'observed_terraform_outputs'}, indent=2) + '\n', encoding='utf-8')
print('バージョンの記録:', path)
PY
```

ここで保存するのは取得した番号です。プローブで `ExecutedVersion` を読み、実際に呼ばれた版と照合します。別ターミナルやMacへ移った場合は、次で番号を読み直せます。

```bash
DAY7_BLUE="$(python3 -c 'import json; print(json.load(open("lectures/07/results/manual_versions.json"))["blue"])')"
DAY7_GREEN="$(python3 -c 'import json; print(json.load(open("lectures/07/results/manual_versions.json"))["green"])')"
```

### 5．30回の観測と回答の確認を行う

```bash
python3 scripts/day7_workflow.py probe manual_canary_01 \
  --alias --count 30 --blue "$DAY7_BLUE" --green "$DAY7_GREEN"
```

このコマンドは実際にモデルを呼び出します。保存先として表示された `*_probe.json` で、`summary.by_version` の件数、エラー、warm件数・中央値、cold件数、打切り・終了理由不明件数を確認します。`records` の回答抜粋も読みます。抜粋だけで内容を判断できない場合は、ユーザー自身が `.private/probes/` の元の応答を確認します。

`recommendation.status` の意味は次のとおりです。

- `pass`：数値上の基準を満たした状態。人による回答確認と切替判断は別です。
- `pending`：標本・ログ等が不足しています。合格にも失敗にも置き換えません。
- `fail`：エラー、打切り等の非正常終了、時間基準超過などが観測されています。

設定が10%でも、30回の結果が必ず27対3になるわけではありません。Greenが0件や、warmが3件未満の場合もあります。追加が必要と判断した場合だけ、別のバッチとして次を実行します。

```bash
python3 scripts/day7_workflow.py probe manual_canary_02 \
  --alias --count 30 --blue "$DAY7_BLUE" --green "$DAY7_GREEN"
```

現在のスクリプトは各バッチを個別に集計します。追加バッチを自動合算した表示ではありません。判断に使うバッチで両版のwarm3件以上を満たすか確認し、先のバッチのエラーや品質不良も消さずに扱います。回数不足を埋めるための無制限ループは使わず、追加の観測回数と理由を記録します。

**Greenに問題が残る場合はBlueへ戻して結果を記録します。課題の手順を埋めるためだけに、不合格のGreenを全面公開しません。** 手動の切替・切戻しをまだ実施できていなければ、2-1はその到達点までの記録にします。

### 6．合格したGreenへ全体を切り替える

数値と回答を確認し、Greenへ切り替えると自分で判断した場合に実行します。

```bash
python3 scripts/day7_workflow.py phase promote --stable "$DAY7_GREEN"
python3 scripts/day7_workflow.py plan manual_promote_01
```

`aws_lambda_alias.live` の主バージョンがGreenへ変わり、追加重みがなくなることを確認します。この段階でLambdaコードの再変更や説明できない別リソースの変更があれば、その理由を確認します。

```bash
python3 scripts/day7_workflow.py apply manual_promote_01
python3 scripts/day7_workflow.py probe manual_promoted_01 --alias --count 5
```

5回の `ExecutedVersion` がすべて今回のGreenであること、エラーがないこと、ブラウザーの回答を確認します。レポートには「設定上はGreen100%、観測は5/5件Green」のように、設定と標本を分けて書きます。

### 7．TerraformでBlueへ戻し、所要時間を記録する

```bash
python3 scripts/day7_workflow.py phase rollback --stable "$DAY7_BLUE"
python3 scripts/day7_workflow.py plan manual_rollback_01
```

戻す相手が実際のBlueであり、重みが0であることを確認してから適用します。

```bash
python3 scripts/day7_workflow.py apply manual_rollback_01
python3 scripts/day7_workflow.py probe manual_restored_01 --alias --count 5
```

`*_manual_rollback_01_apply.json` の **`apply_wall_seconds`** が、Terraform applyの開始から終了までの実測時間です。切戻し後のプローブ時間は含みません。この測定範囲を明記して記録します。続く5回がすべてBlueで、回答が正常かも別に確認します。

この時点で `$LATEST` やTerraformの `chat_lambda_latest_version` がGreenのままでも、liveがBlueを指せば利用者はBlueを利用します。公開済みバージョンは当時のコード・設定を固定しています。「最新」と「liveの行先」を区別してください。

### 8．AWS CLIで実物を変更し、Terraformとの差分を実際に確認する

この手順は考察だけで終えず、今回の講座用アプリでずれを観測する実験です。まず、先ほど正常性を確認した手動GreenへTerraformで再度切り替えます。

```bash
python3 scripts/day7_workflow.py phase promote --stable "$DAY7_GREEN"
python3 scripts/day7_workflow.py plan manual_drift_setup_01
```

planを確認して適用し、Greenへ流れていることを確認します。

```bash
python3 scripts/day7_workflow.py apply manual_drift_setup_01
python3 scripts/day7_workflow.py probe manual_drift_setup_01 --alias --count 3
```

ここから、**次のコマンドはTerraformを通さずにAWSのliveエイリアスを実際に変更します。** 対象は確認済みBlueです。ラッパーが講座アカウント・Studentロールと公開済み版の存在を確認し、AWS CLIでliveをBlueへ戻し、追加重みを空にします。

```bash
python3 scripts/day7_workflow.py alias-to "$DAY7_BLUE"
python3 scripts/day7_workflow.py probe manual_cli_restored_01 --alias --count 5
python3 scripts/day7_workflow.py plan drift_check_01
```

`alias-to` の記録で実際の切替先と所要時間を確認します。続くプローブでBlueが呼ばれたことを確かめます。`drift_check_01` のplanは、**実物Blueに対し、コードはまだGreenを要求している**ため、適用するとGreenへ戻そうとする差分を示すはずです。実際にそう表示されたかを読み、差分と理由をレポートに記録します。

ここでは「切戻したBlueを維持する」と判断し、コードをBlueへ合わせます。`drift_check_01` のplanは適用せず、別のplanを作ります。

```bash
python3 scripts/day7_workflow.py phase rollback --stable "$DAY7_BLUE"
python3 scripts/day7_workflow.py plan drift_reconcile_01
```

このplanではAWSリソースの差分がなくなることを確認します。Terraformのstateに残った出力が変わる **Outputs-only** の表示になる場合もあります。想定どおりなら、**`No changes.` でもこの保存済みplanを適用**して、refreshされたstate・出力をS3へ保存します。planを見ただけではstateの更新は確定しません。

```bash
python3 scripts/day7_workflow.py apply drift_reconcile_01
python3 scripts/day7_workflow.py outputs
python3 scripts/day7_workflow.py probe manual_reconciled_01 --alias --count 5
python3 scripts/day7_workflow.py plan manual_final_nochanges_01
```

liveの出力・実際の呼出しがBlueであること、最後のplanが `No changes.` であることを確認します。リソース差分のないplan適用は、今回のAWS構成をさらに変更する操作ではなく、確認した状態をTerraform側へ保存する操作です。

ここまでの「手動切替」「Terraformでの切戻し」「CLIで生じたずれ」「どちらへ合わせたか」を実際の証拠とともに記録して、2-1を終えます。

## 2-2の前：必要ならMacへ実行環境を移す

すでにMac上で作業している場合は、この節の転送は不要です。

AWS CloudShellはRAM 2 GiB、Gemini CLIの通常利用の推奨はRAM 4 GB以上です。AIがTerraformと観測を実行する2-2は、対応するMac上で行う方が安定します。Codespacesの$0停止設定は変更しません。[CloudShell仕様](https://docs.aws.amazon.com/cloudshell/latest/userguide/vm-specs.html) と [Gemini CLIの要件](https://geminicli.com/docs/get-started/installation/) を根拠にした環境選択です。

### 1．コードと私有設定をそれぞれ引き継ぐ

先に本ガイドのGitHub保存手順で、現在のコード・匿名化済み結果を自分の `lec07` ブランチへ保存してください。秘密情報を含むファイルはGitへ追加しません。Macではその同じブランチを開きます。まだMacに作業コピーがない場合のコマンドは次のとおりです。

```bash
git clone --branch lec07 https://github.com/takerunakao/lecture-ai-engineering-2026.git aie2026-day7
cd aie2026-day7
```

CloudShell側のリポジトリルートで、私有ファイルの移行用アーカイブを作ります。

```bash
python3 - <<'PY'
from pathlib import Path
import tarfile
root = Path.cwd()
names = ['simplechat/terraform/terraform.tfvars',
         'simplechat/terraform/backend.hcl', 'lectures/07/.private']
for name in names:
    if not (root / name).exists():
        raise SystemExit('移行対象がありません: ' + name)
archive = Path.home() / 'day7_private_transfer.tar.gz'
if archive.exists():
    raise SystemExit('移行アーカイブが既にあります。先のファイルを保管・確認してください。')
with tarfile.open(archive, 'w:gz') as handle:
    for name in names:
        handle.add(root / name, arcname=name)
archive.chmod(0o600)
print('私有ファイル。GitHubやチャットへ添付しないでください:')
print(archive)
PY
```

CloudShellの **Actions → Download file** で表示されたパスを指定し、自分のMacへ保存します。このアーカイブにはアカウント・メール・backend設定や元の実行ログが含まれます。公開用提出物には含めません。`~/.aws` のSSOトークンや資格情報は転送しません。

Macのリポジトリルートで、Downloadsにある自分の移行アーカイブを復元します。次のスクリプトは異なる既存設定を上書きせず、アーカイブの許可した3か所だけを復元します。

```bash
python3 - <<'PY'
from pathlib import Path, PurePosixPath
import tarfile
root = Path.cwd().resolve()
archive = Path.home() / 'Downloads/day7_private_transfer.tar.gz'
allowed_files = {'simplechat/terraform/terraform.tfvars', 'simplechat/terraform/backend.hcl'}
items = []
with tarfile.open(archive, 'r:gz') as handle:
    for member in handle.getmembers():
        name = PurePosixPath(member.name)
        allowed = str(name) in allowed_files or str(name) == 'lectures/07/.private' or str(name).startswith('lectures/07/.private/')
        if name.is_absolute() or '..' in name.parts or not allowed or not (member.isfile() or member.isdir()):
            raise SystemExit('想定外の格納項目を検出したため停止しました。')
        target = root.joinpath(*name.parts)
        if any(p.is_symlink() for p in (target, *target.parents)):
            raise SystemExit('移行先にシンボリックリンクがあるため停止しました。')
        if member.isfile():
            data = handle.extractfile(member).read()
            if target.exists() and (not target.is_file() or target.read_bytes() != data):
                raise SystemExit('異なる既存ファイルを保護しました: ' + str(name))
            items.append((target, data))
for target, data in items:
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    target.chmod(0o600)
(root / 'lectures/07/.private').chmod(0o700)
print('私有設定を復元しました。AWSへの変更・モデルAPI呼出しは行っていません。')
PY
```

復元した `.private/plans/` のCloudShellで作ったplanは記録用です。Macでの適用には、現在のコードとMac環境で**新たに作成・確認したplan**を使います。

### 2．Macで認証・初期化・状態確認を行う

MacにAWS CLI v2、Terraform 1.10以上2未満、Python 3、配布フロントエンドに対応したNode.js/npmを用意します。フロントエンドはNode 20.19以上の20系、または22.12以上が必要です。Gemini CLIのNode最低条件だけで判断しないでください。

```bash
python3 scripts/day7_install_terraform.py
source scripts/day7_env.sh
python3 scripts/day7_workflow.py tools
aws configure sso --use-device-code
```

SSOは [公式課題のSTEP 1](problem.md) の講座設定を使います。SSOリージョンは `ap-northeast-1`、デプロイリージョンは `us-east-1`、プロファイル名は `lecture-practical-ai-engineering` です。アカウントIDをコマンド例へ埋め込む必要はありません。

```bash
aws sso login --use-device-code --profile lecture-practical-ai-engineering
export AWS_PROFILE=lecture-practical-ai-engineering
export AWS_REGION=us-east-1
export AWS_DEFAULT_REGION=us-east-1
source scripts/day7_env.sh
python3 scripts/day7_workflow.py configure
npm --prefix simplechat/frontend ci
npm --prefix simplechat/frontend run build
terraform -chdir=simplechat/terraform init -backend-config=backend.hcl -lockfile=readonly
python3 scripts/day7_workflow.py plan mac_resume_01
```

S3 backendは既存のものを利用します。新しいstateバケットを作る操作は不要です。CloudShell用の `.terraform/` をコピーせず、Mac用providerを初期化します。

`mac_resume_01` は `No changes.` が目標です。差分があれば理由を確認し、環境を移しただけだと決めつけて適用しません。フロントの再ビルドによる差分が必要なら、内容を読んでからこの保存planを適用し、再度planを確認します。liveがBlueであることも実際のプローブで確かめてからAIの実験へ進みます。

```bash
python3 scripts/day7_workflow.py probe mac_resume_01 --alias --count 3
```

## 2-2：Gemini CLIに実行させ、3段階で承認する

### 1．承認を求める設定で起動する

Gemini CLIがなければ、公式の安定版を導入します。

```bash
npm install --prefix "$HOME/.local" -g @google/gemini-cli
source scripts/day7_env.sh
gemini --version
gemini --approval-mode=default
```

個人のGoogleアカウントで認証します。すでにAPIキーによる認証を設定している場合も利用できますが、キーをプロンプト・公開ファイルに書きません。Googleのログインは本人がブラウザーで行います。

起動後、[AI_AGENT_PROMPT.md](AI_AGENT_PROMPT.md) の指示本文を渡します。ファイルを指定する場合は、Gemini CLIで次のように入力します。

```text
@lectures/07/AI_AGENT_PROMPT.md の指示に従い、最初は実行先確認と変更差分・planの作成まで進めてください。承認①で停止してください。
```

`--yolo`、`--approval-mode=yolo`、すべてのコマンドを許可する設定は使いません。確認画面では **今回の1回だけ許可する選択肢**を使い、常時許可を追加しません。設定済みの許可ルールによって確認が出ない場合は、設定を確認してから作業を続けます。[Gemini CLIの承認モード](https://geminicli.com/docs/reference/configuration/) に基づく設定です。

**2-2のコマンドを人が代わりに実行して「AIが実行した」と記録しないでください。** AIのツール実行履歴と人の承認が必要です。人は実行確認に応じ、出力を読み、必要なときに停止・修正を指示します。

### 2．今回は別のGreen・別の品質基準で判断する

事前に `python3 scripts/day7_workflow.py observe ai_criteria` で採用した基準を記録してください。

AI実験のGreenは **`maxTokens = 16`**。手動の256とは別の版を発行します。小さな出力上限で回答の打切りを検出できるかを調べます。失敗する想定の設計ですが、実際に何が起きたかは実行後に判断します。

エラー0、両版のwarm3件以上、Greenのwarm中央値がBlueの2倍以下という数値基準に加え、**「桃太郎の話を日本語で3行」という指定を満たし、各行・最後の文まで完結していること**を確認します。`max_tokens`、空・途中切れの回答、終了理由不明、ログ不足は切替承認の理由にできません。

APIのHTTP 200や `success: true` だけでは、この品質基準を満たしたことになりません。特に `stop_reason` と実際の回答を読むようAIへ求めます。

### 3．3段階で、対象を限定して承認する

| 段階 | AIが止まって報告する内容 | 人が見るものと判断 |
|---|---|---|
| 承認①：Greenの適用前 | 講座アカウントとの一致確認、リージョン、実際のBlue、16へのコード差分、planの件数・リソース・削除や置換、保存planの識別子 | 実際の差分とplan出力を読み、今回のGreen用planだけ適用してよいか |
| 承認②：カナリア観測後 | Blue/Greenごとの件数・エラー・warm中央値・打切り・終了理由・回答品質、不足している観測、切替か切戻しかの提案 | 生の出力と回答を読み、追加観測・切替・切戻しを選ぶ。ここでは次のapplyを許可しない |
| 承認③：切替または切戻しの適用前と確認後 | 選んだ方向への保存plan、適用後の設定・5回の `ExecutedVersion`・回答、計測時間 | そのplanだけ適用してよいかを判断し、実行後の結果を確認して完了か未完了か判断する |

承認は、対象のplanラベル・SHA256・意図を確認したうえで行います。「今後すべて承認」とは入力しません。次は応答の書き方の例であり、自動で記録される承認ではありません。

```text
承認①：提示された今回のGreen用planの差分を確認しました。このplanの適用を承認します。カナリアの結果を報告したところで停止してください。
```

承認②では、実際の結果を見て「Blueへ切り戻すplanを作って提示してください」などと指示します。標本やログが不足していれば、その不足を埋める観測を具体的な回数付きで指示します。承認③では、表示された切替先の実際の番号と重みを確認してから、今回の保存planの適用だけを許可します。

AIが「短い方が速いので合格」とだけ判断したり、終了理由を見落とした場合は、そのまま承認せずに追加確認を指示します。見落としと修正指示も課題の記録になります。

### 4．実際の記録を提出用にまとめる

`answer.md` の発展2には、次を実際の結果で埋めます。まだ行っていない欄は **未実行／未確認** のままにします。

| 記録項目 | 実行前の状態 |
|---|---|
| 手動のBlue・Green番号、各plan・適用記録 | 未実行 |
| 手動90/10の観測件数、warm中央値、回答と終了理由 | 未実行 |
| 手動の切替判断、切戻しと所要時間・測定範囲 | 未実行 |
| CLI切戻しで観測したdrift、整合させた理由と結果 | 未実行 |
| 使用AI・バージョン・渡した指示 | 未実行 |
| AIの承認①・②・③の報告要約と本人の判断 | 未実行 |
| AIの誤り・見落とし・追加確認、手動との違い | 未確認 |
| 最終のlive設定、実際の呼出し、残った作業 | 未確認 |

AIの実行履歴やrawログは私有のまま保管し、公開する報告には秘密情報・アカウントID・メール・実行対象URL等を含めません。AIから提供された説明は「AIの提案」、自分で読んだ回答や確認した状態は「本人の確認」と区別します。

完了していない段階も、到達点とつまずきを書いて提出できます。完了の判定は保存ファイルの存在だけで行わず、実際に実行・確認できた範囲に合わせます。AWSを使い終えたら、本ガイドの片付け手順へ進みます。
