# Day7 実行・提出ガイド

作成日: 2026年12月1日。対象: takerunakao/lecture-ai-engineering-2026。

基礎 → 実装 → 発展1 → 発展2-1 → 発展2-2の順に実行し、できたところまで提出します。
このキットはコードと記録手順を準備したものです。AWSへのデプロイ、モデルの呼出し、AIへの承認はまだ実施していません。

## 取り組む内容

| 段階 | 実行すること | 残す証拠 |
|---|---|---|
| 基礎 | 配布アプリをAWSへ初回デプロイ | plan/apply、ログインと回答、認証なしAPIの401、構成・公開範囲、月額試算 |
| 実装 | Nova Liteの出力上限を512から256へ変更して再デプロイ | 変更理由、差分、同じ質問の前後比較、元に戻した結果 |
| 発展1 | Geminiの最小リクエストを試し、アプリの接続先を変更 | API仕様、実際の失敗と対応、回答、Bedrockへ戻した確認 |
| 発展2-1 | Lambda liveエイリアスで90%/10%のカナリア、切替、切戻し | 事前基準、実バージョン別の件数・エラー・時間、切戻し時間、Terraformとのずれ |
| 発展2-2 | 別の変更を実際のAIエージェントへ任せる | AIの実操作、3か所の報告と本人の承認・否認、実出力との照合 |

公式の詳細は [problem.md](problem.md)、提出先の回答は [answer.md](answer.md) です。
公式ソースは `99750187aece75d2a3625a4eec77b657db54a0bd` に固定しています。初期の `simplechat` は公式配布版を基準にしています。

## 0. 今回の作業場所

まず講座用AWSアカウントの**通常のCloudShell**で基礎から進めます。Codespacesの予算設定を変える必要はありません。
CloudShellにStudentロールの利用権限がなければ、下の「Macで実行する場合」へ進みます。

CloudShell自体には追加料金がありませんが、そこで作るAWSリソースとモデルAPIには利用料金が発生し得ます。
CloudShellは2 GiBメモリ・ホーム1 GBです。再作成できるTerraform/npmキャッシュは環境設定スクリプトで一時領域へ置き、コードと記録はホーム、Terraform stateはS3に保存します。
発展2-2のAI CLIは、メモリとブラウザー認証の都合からMacでの実行を案内しています。

### AWSへログインする

1. 添付の「AWSアクセスポータルへの初回ログイン手順」にあるポータルを開きます。
2. 講座に登録したメールでログインします。初回は検証コードとパスワード設定を行います。
3. 自分用アカウントの **Student** を開きます。
4. AWSコンソールのリージョンを **米国東部（バージニア北部）us-east-1** にします。
5. CloudShellを開きます。VPC環境を新規作成する必要はありません。

アカウントが表示されない、Studentで入れない、CloudShellがAccessDeniedになる場合は、そこで止めて状況を確認します。自分で権限を広げる操作は行いません。

### 提出用スクリプトをアップロードする

ダウンロードした `install_day7.py` を、CloudShellの **Actions → Upload file** でアップロードします。
ファイル名が `install_day7 (1).py` などに変わった場合は、手元で `install_day7.py` に直してからアップロードしてください。

CloudShellのターミナルで、次を1ブロックずつ実行します。途中でエラーになったら、次へ進みません。

```bash
cd "$HOME"
git clone https://github.com/takerunakao/lecture-ai-engineering-2026.git
```

既に同名フォルダーがあると表示された場合、削除してやり直さず、既存の作業状態を確認してください。

```bash
cd "$HOME/lecture-ai-engineering-2026"
git switch -c lec07
python3 "$HOME/install_day7.py"
```

インストーラーは自分のfork・`lec07`ブランチを確認してから配置します。既存の内容が違うファイルは保護して止まります。
Gitへのcommit/pushやAWSの変更はこのコマンドでは行いません。

### ツールを確認する

```bash
source scripts/day7_env.sh
python3 scripts/day7_install_terraform.py
python3 scripts/day7_workflow.py tools
```

Terraformは公式1.17.2のZIPを固定SHA256と照合して `~/.local/bin` に置きます。
Node.jsは20.19以上の20系または22.12以上、AWS CLI、npm、Gitが必要です。`tools`で不足・バージョン不一致が出た場合は、その出力を確認してから対応します。

新しいターミナルを開いた際は、リポジトリのルートで再び `source scripts/day7_env.sh` を実行してください。
一時キャッシュが消えた場合は `prepare` が再作成できます。実データやstateを一時領域だけに置かないでください。

## 1. 基礎: 実行先を設定してplanを読む

```bash
python3 scripts/day7_workflow.py configure
```

講座ポータルに表示される12桁の自分のアカウントIDと、アプリの招待メールを受け取るアドレスを入力します。
入力内容は画面に表示されません。入力後にEnterを押してください。アカウントIDとStudentロールが一致しなければ停止します。
CloudShellではコンソールから渡された認証を使います。Mac用の名前付きAWSプロファイルをここで設定する必要はありません。

次は、state用S3バケットの作成・設定、フロントエンドのビルド、Terraform初期化です。

```bash
python3 scripts/day7_workflow.py prepare
```

続いて変更計画を作ります。この時点ではアプリ本体を適用しません。

```bash
python3 scripts/day7_workflow.py plan basic_initial
```

画面で確認する内容:

- 自分のアカウント・Studentロール・us-east-1を使っている。
- 初回は新規作成中心。公式例は `Plan: 36 to add, 0 to change, 0 to destroy.`。**実際の出力を記録**する。
- 想定外の削除・置換や、別の環境の変更がない。
- `aws_lambda_function.chat` のruntime、memory、timeout、環境変数と、Cognitoで認証する構成が意図どおり。

件数が例と違う場合も、理由を確認する前に同じコマンドを連続実行しないでください。
planの公開用記録は `lectures/07/results/`、生のplanと出力は `.private/` に分けて保存します。
同名planを上書きしないので、修正後の計画は `basic_initial_v2` のように新しい名前を使います。

## 2. 基礎: 適用・ブラウザー・API・費用の確認

上のplanを読んで適用すると決めたら、保存した計画を指定します。

```bash
python3 scripts/day7_workflow.py apply basic_initial
python3 scripts/day7_workflow.py outputs
```

CloudFrontの作成に数分かかることがあります。プロンプトが戻るまで待ち、別ターミナルから重ねてapplyしないでください。
このスクリプトは適用中の生ログを私有フォルダーに保存します。
plan作成後に設定・コードが変わった場合はapplyを止めます。その場合は新しいplanを作り、読み直してください。

### 公開した画面を確認する

1. `outputs` に表示されたCloudFront URLを自分のブラウザーで開く。
2. Cognitoから届く件名 `simplechat: temporary password` のメールを確認する。
3. 招待されたメールと仮パスワードでログインし、画面の案内に従って新しいパスワードを設定する。
4. 履歴を空にして、次の質問を送る。
5. ログインできたか、質問に回答が返ったか、回答内容と時刻を記録する。

```text
桃太郎の話を日本語で3行にまとめてください。
```

AWSアクセスポータルのパスワードと、作成したアプリのCognitoパスワードは別です。
招待メールが届かない場合は迷惑メールと入力アドレスを確認します。既存ユーザーへ勝手に何度も再送する操作は同梱していません。

```bash
python3 scripts/day7_workflow.py check-api
python3 scripts/day7_workflow.py probe basic --count 3
python3 scripts/day7_workflow.py observe basic_browser
```

`check-api` は認証なしの呼出しがHTTP401になるかを確認します。
`probe` はLambdaを直接3回呼び出し、実モデル・回答・usage・処理時間を記録します。**モデルAPIが実際に呼び出されます。**
これはブラウザーを経由する確認を代替しないので、`observe` に自分が画面で確かめた内容も入力します。

公開範囲は「画面の配信は公開、チャットAPIはCognito認証が必要、利用者の自己登録は無効、招待したメールだけが利用可能」です。
構成は CloudFront → S3の画面、画面 → Cognito / API Gateway → Lambda → Bedrock、ログ → CloudWatchです。state用S3は別です。

### 月額を試算する

次のコマンドは、直近の `basic` の実測ファイルを選び、**月200質問・利用者1人**の仮定で計算します。

```bash
python3 - <<'PY'
from pathlib import Path
import subprocess, sys
files = sorted(Path("lectures/07/results").glob("*_basic_probe.json"))
if not files:
    raise SystemExit("basicの実測結果がありません。probeの結果を確認してください。")
subprocess.run([sys.executable, "scripts/day7_cost.py", "--probe", str(files[-1]),
                "--questions", "200", "--users", "1", "--include-example"], check=True)
PY
```

モデル使用量の欠測を0とは扱いません。Nova Lite以外・失敗を含む場合も止めます。
実測の平均トークン数を月の仮定へ伸ばした額と、教材の利用規模を基にした月2万質問の例は区別しています。
主計算は全インフラの請求合計ではありません。無料枠・クレジットは控除せず、単価の確認日と取得上の制約も保存します。
詳しくは [COST_NOTES.md](COST_NOTES.md) を読み、想定した利用量と試算範囲をanswer.mdに記録します。

## 3. 実装: 出力上限を1か所変えて戻す

基礎で応答が返ることを確認してから進めます。
変更は `maxTokens: 512 → 256` の1か所。狙いは、出力上限を減らしたときに短い要約の品質・トークン数・時間がどう変わるかを見ることです。

```bash
python3 scripts/day7_workflow.py phase implementation
python3 scripts/day7_workflow.py diff
python3 scripts/day7_workflow.py plan implementation_256
```

planを確認し、意図した変更なら適用します。

```bash
python3 scripts/day7_workflow.py apply implementation_256
python3 scripts/day7_workflow.py probe implementation --count 3
python3 scripts/day7_workflow.py observe implementation_browser
```

ブラウザーでも履歴を空にして同じ質問を送り、基礎の結果と比較します。
上限256だから必ず256トークン使うわけではありません。同じ質問でも生成の揺れがあるため、3件だけで優劣を一般化しません。

元へ戻す操作:

```bash
python3 scripts/day7_workflow.py phase baseline
python3 scripts/day7_workflow.py plan implementation_restore
```

戻すplanを確認後:

```bash
python3 scripts/day7_workflow.py apply implementation_restore
python3 scripts/day7_workflow.py probe implementation_restored --count 1
python3 scripts/day7_workflow.py observe implementation_comparison
```

`observe` には、実測した違い、3行の要約になったか、戻して確認した内容を書きます。

## 4. 発展1: Geminiへ接続先を変える

講座の指定例は `gemini-3.5-flash-lite`。実際のモデル利用可否・割当・料金は自分のGoogle側アカウントで確認します。
過去の演習で使ったAPIキーがあれば、自分で直接入力できます。チャットやGitHubへ貼り付けないでください。

1. [Google AI Studio](https://aistudio.google.com/) で自分のAPIキーを用意する。
2. 次でSecrets Managerに保存する。既存の同名シークレットがあれば値を変更せず再利用する。

```bash
python3 scripts/day7_workflow.py secret
python3 scripts/day7_workflow.py gemini-smoke
```

`gemini-smoke` は1回の最小RESTリクエストです。成功してからアプリへ組み込みます。
404、403、429、タイムアウトなどが発生した場合は実際の失敗記録が残ります。モデル名・利用可否・割当など、返った状態に対応する原因を調べてから進みます。
何も失敗しなかった場合は「今回の試行では失敗を観測しなかった」と書けます。モックテストの404/429を自分が観測した失敗として書かないでください。

```bash
python3 scripts/day7_workflow.py phase gemini
python3 scripts/day7_workflow.py diff --stat
python3 scripts/day7_workflow.py plan gemini_switch
```

確認する変更はLambdaのコード・MODEL_ID・シークレットARNと、その1つのシークレットを読む権限です。
Terraformへキーの値を渡さず、シークレットのメタデータだけを参照します。

planを確認後:

```bash
python3 scripts/day7_workflow.py apply gemini_switch
python3 scripts/day7_workflow.py probe gemini --count 3
python3 scripts/day7_workflow.py observe gemini_browser
python3 scripts/day7_workflow.py observe gemini_findings
```

ブラウザーで同じ質問を送り、前の応答と比較します。
APIの仕様・履歴のrole変換・停止理由・時間制限の扱いは [assets/gemini/README.md](assets/gemini/README.md) にまとめています。
HTTP200でもMAX_TOKENSなどで回答が途中なら、そのまま記録します。

### 発展2の前にBedrockへ戻す

```bash
python3 scripts/day7_workflow.py phase baseline
python3 scripts/day7_workflow.py plan gemini_restore
```

planを確認後:

```bash
python3 scripts/day7_workflow.py apply gemini_restore
python3 scripts/day7_workflow.py probe gemini_restored --count 1
python3 scripts/day7_workflow.py plan bedrock_restored_check
```

`Using model: us.amazon.nova-lite-v1:0` 相当の実測model、正常な回答、`No changes.` を確認します。
シークレット自体はTerraformの管理外なので残ります。片付けのときに別途削除します。

## 5. 発展2: 手動とAIで切替を行う

次は [ADVANCED2_GUIDE.md](ADVANCED2_GUIDE.md) の順に進めます。
事前の判断基準は [criteria.md](criteria.md)、AIへ渡す完全な指示は [AI_AGENT_PROMPT.md](AI_AGENT_PROMPT.md) です。

バージョン番号は実際の出力から取得します。例の1・2をそのまま使いません。
発展2-2では実際のAIエージェントに操作させ、デプロイ・カナリア判断・切替の3か所で報告と実出力を読んで承認します。
このキットを人が実行しただけでは、AIに任せた作業が終わったとは記録しません。

## 6. 記録をまとめてZIPを作る

途中でも実行できます。失敗した記録も含め、できたところまで残します。

```bash
python3 scripts/day7_report.py
python3 scripts/day7_export.py
```

- `evidence_report.md`: 実測JSONの集計。実行前は「実測記録はまだありません」と表示する。
- `answer.md`: 公式回答欄。集計を根拠に、本人が確かめたこと・変更理由・気づき・承認を記入する。
- `lectures/07/.private/public-export-日時.zip`: 公開候補ファイルだけをまとめたZIP。

CloudShellの **Actions → Download file** に、表示されたZIPの絶対パスを貼ってダウンロードします。
このZIPは、結果を一緒に確認するためにこのチャットへ添付できます。途中の失敗を共有して続きを調整する場合も同じです。

公開ZIPには、state、plan、生ログ、terraform.tfvars、backend.hcl、APIキー、メール、アカウントID、アプリURLを入れません。
検査に引っかかったら、表示されたファイル・項目を確認します。生ファイルをそのまま代わりに公開しないでください。
自動検査は補助なので、公開前にはZIPを開いて内容も読みます。

## 7. GitHubへ保存し、PR・Quriへ進む

先にanswer.mdを実際の記録で埋め、終わらなかった段階は未実施・途中と明示します。

GitHub認証が設定済みのローカル作業環境なら、リポジトリのルートで次を使えます。

```bash
git branch --show-current
git status --short
git add simplechat lectures/07 scripts/day7_*.py scripts/day7_env.sh
git --no-pager diff --cached --stat
git --no-pager diff --cached --check
```

`lec07`であることと、意図したDay7のファイルだけが対象であることを確認します。
ファイル名の一覧を見て、私有設定・生ログが含まれていないかも確認してください。

```bash
git commit -m "Day7課題：クラウドへのデプロイと切替の記録を追加"
git push -u origin lec07
```

CloudShellのGitHub認証がない場合、AWSの認証をGitHubのパスワードとして入力しないでください。次のブラウザー方式で保存できます。

1. 公開ZIPを自分のMacで解凍する。
2. [自分のリポジトリ](https://github.com/takerunakao/lecture-ai-engineering-2026) を開く。
3. `main`から `lec07` ブランチを作る。既にあればそのブランチを選ぶ。
4. リポジトリのルートで **Add file → Upload files** を開く。
5. 解凍した中の `simplechat`、`lectures`、`scripts` の3フォルダーをドラッグする。ZIPそのものをアップロードする操作ではない。
6. 同梱の `.gitignore` と `.terraform.lock.hcl` も含まれるか確認する。MacのFinderでは **Command + Shift + .** で非表示ファイルを表示できる。
7. アップロード一覧を確認し、`lec07`へcommitする。100ファイル上限などで分かれる場合はフォルダーごとに保存する。
8. `base: main` / `compare: lec07`でPRを作る。

[Day7の比較画面](https://github.com/takerunakao/lecture-ai-engineering-2026/compare/main...lec07?expand=1)

PRタイトル例:

```text
Day7課題：クラウドへのデプロイと段階的な切替の実施記録
```

概要には、実際に終えた段階、確認した結果、途中の項目、AIを使った範囲、片付け状況を書きます。
`main and lec07 are identical` はGitHub上に差分がない意味です。ブランチ作成だけでは変更ファイルは保存されません。

Quriの入力:

- **Q1:** 実際に取り組んだ到達レベルを選ぶ。発展のコードを準備しただけで「発展の実行完了」とはしない。
- **Q2:** 公開リポジトリのURLを入力する。PRの確認と必要なマージを終え、mainからDay7回答が見える状態にする。
- **Q3:** 実際の工夫・困難・評価してほしい点を日本語300文字以内にまとめる。実行結果を確認してから仕上げる。

Q2のURL:

```text
https://github.com/takerunakao/lecture-ai-engineering-2026
```

## 8. 片付け

最終課題などでまだAWSを使う場合は、削除せず「後で行う」と予定時期をanswer.mdに記録します。
利用を終える場合は [公式problem.mdの片付け](problem.md) の手順を読み、対象・削除計画を確認して実施してください。

順序はアプリのTerraform管理リソース → 空になったstateを確認 → state用S3の削除です。
`simplechat/scripts/delete-state-bucket.sh` のstate確認やバケット名の入力を省略しません。
発展1のSecrets ManagerシークレットとGoogle側キーは別管理です。必要な利用が終わってから別途処理します。
CodespacesやCloudShellを閉じただけでは、AWSに作成したリソースは削除されません。

## Macで実行する場合

必要なのはGit、Python3、Node.js 22.12以上、AWS CLI v2、Terraformです。インストール済みなら再インストールは不要です。

- [Python公式](https://www.python.org/downloads/macos/)
- [Node.js公式](https://nodejs.org/en/download)
- [AWS CLI v2公式macOSインストール](https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html)
- Terraformは同梱の `day7_install_terraform.py` を使えます。

Macのターミナルで自分のforkをcloneし、`lec07`に切り替えて、ダウンロードしたインストーラーを実行します。
CloudShellから途中で移す場合はインストーラーを重ねず、発展2ガイドの引継ぎ手順を使って現在のコードと設定を保持します。

AWS CLIのSSO設定:

```bash
aws configure sso --use-device-code
```

| 入力欄 | 設定 |
|---|---|
| SSO session name | `aie-sso` |
| SSO start URL | 添付PDFの講座用AWSアクセスポータルURL |
| SSO region | `ap-northeast-1` |
| SSO registration scopes | 表示された既定値でEnter |
| AWS account | 自分用の講座アカウント |
| role | `Student` |
| Default client Region | `us-east-1` |
| Default output format | `json` |
| Profile name | `lecture-practical-ai-engineering` |

認証画面は本人がブラウザーで操作します。端末に表示されたコードやポータルのパスワードをチャットへ貼る必要はありません。

```bash
export AWS_PROFILE=lecture-practical-ai-engineering
aws sso login --use-device-code --profile lecture-practical-ai-engineering
source scripts/day7_env.sh
```

SSOのリージョンとデプロイ先のリージョンは役割が異なるので、上の設定どおりに区別します。
認証の期限が切れたら、同じprofileで再ログインしてから続けます。

## 困ったとき

| 表示・状態 | 確認すること |
|---|---|
| `install_day7.py`が見つからない | アップロード済みか、ファイル名が変わっていないか |
| 既存ファイルを保護して停止 | 前回作業・別の版がある。削除や上書きで進めず差分を確認 |
| Student/アカウント不一致 | 講座アカウントとロール、MacのAWS_PROFILEを確認 |
| Terraform state lock | 他のapplyが動いていないか確認。force-unlockを推測で実行しない |
| Bedrockの利用・割当エラー | 公式課題の該当項目を確認。共有フォールバックは期限付きで、最終課題に使える保証はない |
| Gemini 404/403/429 | 実モデル利用可否、キーの権限、割当を確認。自動の無限再試行をしない |
| probeのexit 0だが判定fail/pending | exit 0は呼出しの成功。回答品質やカナリア判定はJSONで別途確認 |
| 30回でGreenが少ない | 確率的振分け。判定保留にし、追加観測を行うか本人が決める |
| `~`や差分画面で止まった | ページャーなら `q` で戻る。このガイドのdiffは`--no-pager`を付けている |

## 参照した一次資料

- [講座のDay7課題](https://github.com/matsuolab/lecture-ai-engineering-2026/blob/99750187aece75d2a3625a4eec77b657db54a0bd/lectures/07/problem.md)
- [AWS CloudShell FAQ](https://aws.amazon.com/cloudshell/faqs/)
- [CloudShellの仕様](https://docs.aws.amazon.com/cloudshell/latest/userguide/vm-specs.html)
- [CloudShellのファイル送受信](https://docs.aws.amazon.com/cloudshell/latest/userguide/getting-started.html)
- [AWS CLIのSSO](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html)
- [Lambdaエイリアスの重み付け](https://docs.aws.amazon.com/lambda/latest/dg/configuring-alias-routing.html)
- [Terraform 1.17.2のSHA256](https://releases.hashicorp.com/terraform/1.17.2/terraform_1.17.2_SHA256SUMS)
- [GitHubへファイルを追加する](https://docs.github.com/en/repositories/working-with-files/managing-files/adding-a-file-to-a-repository)

添付の講義資料とAWS初回ログイン資料は手順確認に用いています。原PDF・画面画像は公開用キットに同梱していません。
