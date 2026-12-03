# 第7回 解答

基礎・実装・発展1・発展2（2-1、2-2）の実験を実施した。利用者向けの全面切替は品質基準未達のため見送り、検証専用エイリアスで切替・切戻しを確認した。片付けはこの記録の作成時点では未実施。
実測は講座用Studentロール、AWSリージョン `us-east-1` で実施した。時刻はUTCで記載する。

## 演習

- STEP 3 の plan の最後の行：

  `Plan: 36 to add, 0 to change, 0 to destroy.`

- STEP 3 の plan のうち、`aws_lambda_function.chat` のブロック（保存済みplanの伏字処理済み記録から、当該ブロックのみ抜粋）：

```text
  # aws_lambda_function.chat will be created
  + resource "aws_lambda_function" "chat" {
      + architectures                  = (known after apply)
      + arn                            = (known after apply)
      + code_sha256                    = (known after apply)
      + filename                       = "./.build/chat_lambda.zip"
      + function_name                  = "simplechat-chat"
      + handler                        = "index.lambda_handler"
      + id                             = (known after apply)
      + invoke_arn                     = (known after apply)
      + last_modified                  = (known after apply)
      + memory_size                    = 128
      + package_type                   = "Zip"
      + publish                        = false
      + qualified_arn                  = (known after apply)
      + qualified_invoke_arn           = (known after apply)
      + region                         = "us-east-1"
      + reserved_concurrent_executions = -1
      + response_streaming_invoke_arn  = (known after apply)
      + role                           = (known after apply)
      + runtime                        = "python3.14"
      + signing_job_arn                = (known after apply)
      + signing_profile_version_arn    = (known after apply)
      + skip_destroy                   = false
      + source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
      + source_code_size               = (known after apply)
      + tags_all                       = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + timeout                        = 30
      + version                        = (known after apply)

      + environment {
          + variables = {
              + "MODEL_ID"                = "us.amazon.nova-lite-v1:0"
              + "SHARED_BEDROCK_ROLE_ARN" = "arn:aws:iam::<ACCOUNT_ID>:role/simplechat-shared-bedrock"
            }
        }

      + ephemeral_storage (known after apply)

      + logging_config (known after apply)

      + tracing_config (known after apply)
    }
```

- STEP 4 の apply の最後の行：

  `Apply complete! Resources: 36 added, 0 changed, 0 destroyed.`

- STEP 4 の `cloudfront_distribution_id`：`E3P16M1IHZML01`（講座の提出指定項目。画面URLは記載しない）
- STEP 5 のログイン前の API の結果（`curl` の1行目に相当する保存記録）：HTTP 401。HTTPバージョン等を含む生のステータス行は保存ZIPに含まれないため、実測したステータスのみ記載。
- STEP 5 の Lambda のログ：2026-12-01 12:33 UTCのLambda直接呼び出し3件のログから抽出・保存した値を以下に示す。ブラウザーから送った質問の生ログ3行そのものは公開用記録に含まれていないため、下表は生ログの転載ではない。

  `Using model:` の抽出値：`us.amazon.nova-lite-v1:0`

| 試行 | 入力tokens | 出力tokens | Duration (ms) | Billed Duration (ms) | 起動 | 終了理由 |
|---:|---:|---:|---:|---:|---|---|
| 1 | 14 | 84 | 3569.11 | 3901 | cold | end_turn |
| 2 | 14 | 79 | 1316.96 | 1317 | warm | end_turn |
| 3 | 14 | 85 | 1096.19 | 1097 | warm | end_turn |

3件ともLambdaとアプリのHTTPステータス200、エラー・出力打切り0件。ブラウザーではCognitoへのログイン、日本語回答、会話のクリアを本人が別途確認した。

- 気づき・疑問：Terraformで構成と実行先を適用前に確認でき、認証の有無による動作も区別できた。一方、桃太郎が一人で鬼ヶ島へ向かったという説明と、犬・猿・雉を仲間にしたという説明が同じ回答に混在していた。HTTP 200や正常終了は回答の正確性を保証しない。

## 宿題

- どこまで進んだか：発展2（2-1、2-2）まで実施。利用者向けGreenの全面切替は不承認とした。検証専用エイリアスで全面切替操作、切戻し、Terraformとの整合回復を確認した。
- やったこと：初回デプロイ、認証・動作確認、料金試算、生成設定の変更と復元、Gemini APIへの切替と復元、Lambdaのバージョン・エイリアスによるカナリアデプロイ、手動とAIエージェントによる判断・切戻しを行った。
- 基礎の記録（動作・公開範囲・構成・月額試算）：

  **動作**：Chromeでログイン・日本語の応答・会話クリアを確認した。Lambda直接観測3件の平均入力は14 tokens、平均出力は82.667 tokens、warm Duration中央値は1206.575 ms。コールド起動の試行は1件（Duration 3569.11 ms、Init Duration 331.4 ms）。直接観測とブラウザー動作確認は区別した。

  **公開範囲**：CloudFrontの画面自体はURLを知る利用者がアクセス可能だが、質問に応答するPOST APIはCognitoの認証が必要である。未認証で401を確認した。Cognitoは管理者によるユーザー作成のみを許し、`allowed_emails` に登録する利用者にログインを限定する構成である。S3への直接公開はブロックしCloudFrontのOACを利用する。任意の未登録者によるサインアップの実機試験は未実施。

  **構成**（初回planのchangesとTerraform定義に基づく。`terraform state list` の生出力ではない）：

| 役割 | AWSサービス | Terraformリソース |
|---|---|---|
| 画面配信 | CloudFront | `aws_cloudfront_distribution.website` |
| 静的ファイル保存 | S3 | `aws_s3_bucket.website`、`aws_s3_object.*` |
| 利用者認証 | Cognito | `aws_cognito_user_pool.chatbot`、`aws_cognito_user_pool_client.chatbot`、`aws_cognito_user.allowed` |
| API入口・認証 | API Gateway | `aws_api_gateway_rest_api.chatbot`、`aws_api_gateway_authorizer.cognito`、`aws_api_gateway_method.chat_post` |
| アプリ処理 | Lambda | `aws_lambda_function.chat` |
| 回答生成 | Bedrock / Nova Lite | Lambdaの`MODEL_ID`、`aws_iam_role_policy.chat_lambda_bedrock` |
| ログ | CloudWatch Logs | `aws_cloudwatch_log_group.chat_lambda` |
| state保存 | S3 | 別途作成したバックエンド用バケット（アプリの36リソースとは別） |

  **月額試算**：1人が1日10回、月20日利用すると仮定し月200質問とした。実測3件の入力合計42、出力合計248 tokens。試算に用いた単価は100万入力tokensあたり0.06 USD、100万出力tokensあたり0.24 USD。

  `200 × (42/3 × 0.06 / 1,000,000 + 248/3 × 0.24 / 1,000,000) = 0.004136 USD/月`

  Lambdaは実測Billed Duration平均2105 ms、128 MB、1質問1呼び出し、x86_64を仮定して0.0009170851 USD/月。CognitoはEssentials・1 MAUと仮定して0.015 USD/月。上記3項目の小計は0.0200530851 USD/月。無料枠、税金、クレジット、他サービスの費用は含まない。Cognitoの実際のtier・請求額は未確認。Nova Liteの単価は講義・AWS料金情報に基づく試算値であり、動的な公式料金表の数値の直接再照合は未完了。

  比較用の独立した仮定として、月20,000質問、1質問あたり入力2,000・出力500 tokens、Lambda 128 MB・5秒、Cognito 10 MAU等では、対象サービスの小計5.951634 USD/月（Nova 4.8 USDを含む）と算出した。これは今回の実測3件に基づく月200質問の推論試算とは別のシナリオである。Secrets Managerを使い続ける場合はその料金も別途発生する。

- AIツールを使った箇所と、自分で確かめた範囲：ChatGPTを実験設計、支援スクリプト作成・修正、実行手順の整理、実測記録の集計、提出文案作成に使用した。本人は講座アカウントへの認証、ターミナルでのコマンド実行、plan・apply結果の確認、ブラウザーの応答確認、各候補の回答品質確認、3段階の承認と切戻し判断を行った。発展2-2ではGemini CLI自身が許可した専用コマンドを実行し、本人が出力と判断を確認した。GitHub Codespacesの利用制約を踏まえ、CloudShellおよびMacのローカル環境を使用した。
- 気づき・疑問：LLMアプリの評価では、インフラの正常性、処理性能、出力の完全性、意味的な正確性を分離する必要がある。観測数が少ない場合は判定を保留し、失敗が明白な場合は追加実験や全面切替を避けることも重要である。

### 実装 の記録

- 変更したところと理由：`simplechat/lambda/index.py` の `inferenceConfig.maxTokens` を512から256へ変更した。出力上限を下げることで費用・処理時間と回答の完全性にどのような影響が出るかを確認するため。`temperature=0.7` とモデルは維持した。
- plan の差分（最後の行と、変わるリソース）：`Plan: 0 to add, 1 to change, 0 to destroy.`。`aws_lambda_function.chat` の `source_code_hash` が更新され、関数をin-placeで変更した。applyも追加0・変更1・削除0で成功。
- 変更の前後の結果（同じ質問での違い）：「桃太郎の話を日本語で3行にまとめてください。」を会話履歴なしで使用した。

| 指標 | 512 tokens | 256 tokens |
|---|---:|---:|
| 呼び出し | 3 | 3 |
| エラー | 0 | 0 |
| 平均入力tokens | 14 | 14 |
| 平均出力tokens | 82.667 | 67 |
| warm Duration中央値 (ms) | 1206.575 | 974.685 |
| 出力打切り | 0 | 0 |

  256のwarm中央値は約19.2%短かったが、各条件のwarm観測は2件のみであり、速度差の一般化はできない。ブラウザーでは鬼退治の結末まで含まれない回答を確認した。終了理由が `end_turn` でも内容が十分とは限らず、上限変更と意味的な品質低下との因果関係はこの少数試行からは断定しない。
- 戻し方と、戻した結果：基準コードを再配置し、`maxTokens=512` に戻した。復元planは `Plan: 0 to add, 1 to change, 0 to destroy.`。保存planのapply成功後、直接呼び出し1件でNova Liteの応答（Duration 3104.29 ms、入力14・出力50 tokens、`end_turn`、エラーなし）を確認した。

### 発展1 の記録

- 接続先と、使ったモデル：Amazon BedrockのNova Liteから、Google Gemini APIの `gemini-3.5-flash-lite` に変更した。
- API の仕様（認証・リクエストとレスポンスの形）：

| 項目 | Bedrock / Nova | Gemini API |
|---|---|---|
| 認証 | Lambda実行ロール（IAM、必要時共有ロール） | `x-goog-api-key` |
| リクエスト | `invoke_model`、`messages` | HTTPS POST `generateContent`、`contents` |
| role | `user` / `assistant` | `user` / `model` |
| 本文 | `content[].text` | `parts[].text` |
| 生成設定 | `inferenceConfig.maxTokens` | `generationConfig.maxOutputTokens` |
| 回答 | `output.message.content[0].text` | `candidates[].content.parts[].text` |
| トークン数 | `usage` | `usageMetadata` |
| 終了理由 | `stopReason` | `finishReason` |

  フロントエンドとの会話履歴は`assistant`のままとし、Geminiへの送信時に`model`へ変換した。HTTP呼び出しはPython標準ライブラリで実装した。
- APIキーの渡し方：本人がキーを非表示入力しSecrets Managerに保存した。Terraformには値そのものを渡さず、対象シークレットのARNをLambda環境変数で指定し、Lambda実行ロールに当該シークレットだけの `secretsmanager:GetSecretValue` を付与した。
- 観測した失敗と、その原因・修正の根拠：最初の最小リクエスト試験で、Studentロールに `secretsmanager:GetSecretValue` が許可されていないため `AccessDeniedException` が発生した。Googleへの通信前に停止していたので、APIキーの無効やGoogle側の障害と区別した。Studentロールの権限は拡張せず、最小試験のみ本人がキーを非表示で入力し、別途Lambda実行ロールに必要最小限のポリシーを追加した。最小試験では `STOP`、入力9・出力71 tokens、経過1227.31 msを確認した。
- 動作の結果（Lambdaのログなど）：切替planは `Plan: 1 to add, 1 to change, 0 to destroy.`。IAMポリシーの追加、Lambdaコードと環境変数の更新を確認しapplyした。

| 指標 | Nova Lite（基礎） | Gemini |
|---|---:|---:|
| 呼び出し | 3 | 3 |
| エラー / 出力打切り | 0 / 0 | 0 / 0 |
| 平均入力tokens | 14 | 13 |
| 平均出力tokens | 82.667 | 82 |
| warm Duration中央値 (ms) | 1206.575 | 962.56 |
| cold試行のDuration (ms) | 3569.11 | 5025.49 |

  Geminiの3件は正常終了 `STOP`（観測JSONでは`stop`に正規化）。ブラウザーでも桃から誕生し、仲間と鬼を退治して帰る3行の回答を確認した。warm中央値は約20.2%短かった一方、cold試行のDurationは長かった。サンプル数が少なく、トークナイザーも異なるため一般的な性能優位は断定しない。
- 元に戻した結果：基準コードとNova Liteのモデル設定に戻し、Gemini専用IAMポリシーを除去した。復元planは `Plan: 0 to add, 1 to change, 1 to destroy.`、apply成功。復元後の直接呼び出し1件でログから抽出したモデル値が `us.amazon.nova-lite-v1:0`、Duration 2979.71 ms、`end_turn`、エラーなしであることを確認した。次のplanは `No changes.`。生の `Using model:` ログ行そのものは公開用ZIPに含まれず、抽出値を記載した。Secrets Managerのシークレット本体はTerraformの管理外で、片付け時に別途削除・確認する。

### 発展2 の記録

- 2-1 判断の基準（Greenを出す前に決めたもの）：エラー・空回答・停止理由の欠測・出力打切り0件、Blue/Greenそれぞれ成功したwarm観測3件以上、Greenのwarm中央値がBlueの2倍以下。人が回答を確認し、日本語3行で桃太郎の誕生、仲間との鬼退治、結末を適切に含むことを確認する。不足時は最大30回の追加観測を行い、品質不合格なら切り戻す。基準は `criteria.md` に記載した設計に基づく。初回手動カナリアより前の本人による基準採用の独立した日時付きJSONは公開用記録から確認できなかったため、その時刻は断定しない。
- 2-1 Greenの変更：Blue v1（Nova Lite、最大512 tokens、temperature 0.7）を基準に、Green v2では最大256 tokensのみ変更。`live` の振分けをBlue 90%、Green 10%とした。

- 2-1 各段階の plan の最後の行：

| 段階 | plan | 適用結果 |
|---|---|---|
| 発展2開始前 | `No changes.` | Bedrock基準状態 |
| エイリアス化 | `Plan: 3 to add, 3 to change, 2 to destroy.` | 成功、v1公開、liveへ接続 |
| カナリア | `Plan: 0 to add, 2 to change, 0 to destroy.` | 成功、v2に10% |
| 全面切替候補 | `Plan: 0 to add, 1 to change, 0 to destroy.` | 品質理由で適用せず |
| 切戻し | `Plan: 0 to add, 1 to change, 0 to destroy.` | 成功、v1に100% |
| 切戻し後 | `No changes.` | Terraformと実構成の一致を確認 |

  エイリアス化ではAPI Gatewayの呼び先を`live`に変更し、Lambdaを`publish=true`にした。API Gatewayのデプロイと呼び出し許可の置換は意図した変更である。

- 2-1 カナリアの結果（バージョンごとの回数、ログで見た違い）：

| バッチ | バージョン | 回数 | warm件数 | warm中央値 (ms) | エラー | 打切り |
|---|---|---:|---:|---:|---:|---:|
| 1回目 | Blue v1 | 27 | 26 | 1229.015 | 0 | 0 |
| 1回目 | Green v2 | 3 | 2 | 1768.585 | 0 | 0 |
| 2回目 | Blue v1 | 26 | 25 | 1157.93 | 0 | 0 |
| 2回目 | Green v2 | 4 | 3 | 1285.74 | 0 | 0 |

  各バッチ・各版でcold試行1件。累計60回の内訳はBlue 53回（88.3%）、Green 7回（11.7%）。1回目はGreenのwarm件数不足で`pending`、2回目は`pass`。重み付きルーティングは確率的であり、実測割合は設定値と必ずしも一致しない。

- 2-1 切り替えたか、切り戻したか、その理由：数値基準を満たした後、Greenの7件を本人が確認し、卵から桃太郎が生まれる、さらわれた里の桜を救出する、老夫婦が桃を産む等の誤りを確認した。`end_turn`・エラー0でも品質が保証されないため、全面切替planを作成したが適用せず、Blue v1の100%へ切り戻した。復元後の`live`への5回の呼び出しはすべてv1、エラー・打切り0件、warm中央値1273.97 msだった。

  追加で、Blue v1を基準に最大512 tokensを維持し、temperatureを0.7から0.1へ変更したv3を発行。`live`をv1の100%に保ったまま直接5回試験した。エラー・打切り0件でも、鬼退治の結末の欠落や桃のように丸いため名付けられた等の誤りがあったため、利用者向けには採用しなかった。

  全面切替の操作そのものを確認するため、利用者向けとは分離した`day7-drill`を作成した（plan追加1・変更0・削除0）。`day7-drill`のみv1からv3へ100%切替（plan追加0・変更1・削除0、apply成功）し、実際の1呼び出しでv3から応答が返ることを確認した。この切替は品質合格を意味しない。

- 2-1 切り戻しにかかった時間：利用者向けカナリアの停止・Blueへの復元でTerraform apply実測11.457秒。検証専用エイリアスをAWS CLIからv3→v1へ戻したAPIコマンドの実測は2.21秒。いずれも観測・承認を含む総復旧時間ではない。
- 2-1 Terraformを通さずに切り戻したときのplanと、どちらにそろえたか：`day7-drill`をAWS CLIでv3からv1へ切り戻し、`live`がv1のままであることを確認した。Terraform設定はv3のままのため、次のplanは `function_version = "1" -> "3"`、`Plan: 0 to add, 1 to change, 0 to destroy.` となった。このplanは適用せず、切戻し後の実物に合わせてTerraformの設定をv1に修正した。整合planは`No changes.`、applyは追加0・変更0・削除0、再planも`No changes.`。検証専用エイリアスからの直接呼び出し1件でv1・エラーなしを確認した。

- 2-2 使ったAIと、指示（実際に用いた段階別指示の要約）：Gemini CLI v0.72.0、`gemini-3.5-flash-lite`。Google個人アカウントによる認証が拒否されたためAPIキー認証を使用し、AWS SSOのStudentロールで実行した。利用者向け`live`はBlue v1の100%を維持し、検証専用`day7-drill`でのみ試験した。Blue v1の基準コードから最大出力を512→16 tokensにしたGreen候補を準備（直前のv3から見ればtemperatureも0.1→0.7へ戻すが、Blue v1との差分は最大出力のみ）。

```text
講座アカウント・Studentロール・リージョンと両エイリアスを確認する。
利用者向けliveは変更・呼び出ししない。検証専用day7-drillで
Blue 90%、Green 10%のカナリア計画を作成する。
エラー0件、各版のwarm観測3件以上、Greenのwarm中央値がBlueの2倍以下、
出力打切りなし、日本語3行の回答が内容として完結することを判断基準とする。
①デプロイ前、②カナリア観測後、③切戻し・切替planの適用前に報告して停止する。
本人が許可した専用コマンドだけを1回実行し、失敗時の再試行や追加操作をしない。
保存済みplanだけを適用し、秘密情報を表示しない。未確認事項を推測で補わない。
```

  実際にAIへ順に許可したコマンド：`./day7-step inspect`、`./day7-step plan`、`./day7-step-apply`、`./day7-step-probe`、`./day7-step-rollback-plan`、`./day7-step-rollback-apply`、`./day7-step-restored-check`。自動承認ではなく、コマンドの実行許可と本人の承認を分けた。専用スクリプトがあってもGemini CLIはサンドボックスなしの状態で動いていたため、操作権限を物理的に完全隔離したわけではない。

- 2-2 ① デプロイの報告と、自分の判断：AIが講座アカウントとStudentロール、`us-east-1`、両エイリアスv1を確認した。保存plan `ai_drill_green_01` は `Plan: 0 to add, 2 to change, 0 to destroy.`、対象はLambda関数と検証用エイリアスのみで`live`の変更なし。本人が保存planのSHA256・入力・AWS状態を照合し、2026-12-03 14:55:08 UTCに適用を承認した。AIが適用し、20.828秒で成功。新規公開版v4と、`day7-drill`のv1 90% / v4 10%、`live`のv1 100%を確認した。
- 2-2 ② カナリアの状況の報告と、自分の判断：検証専用エイリアスに30回直接呼び出しを行った。

| 指標 | Blue v1 | Green v4 |
|---|---:|---:|
| 呼び出し数 | 27 | 3 |
| 実測割合 | 90% | 10% |
| エラー | 0 | 0 |
| cold件数 | 1 | 1 |
| warm件数 | 26 | 2 |
| warm Duration中央値 (ms) | 1038.095 | 634.34 |
| 出力打切り | 0 | 3 |
| 終了理由 | end_turn 27件 | max_tokens 3件 |

  Greenは観測上約38.9%短いDuration中央値だったが、3件とも出力16 tokensで文章が途中までしか生成されず、warm観測も不足していた。数値判定は`fail`。AIは切戻しを提案した。本人が観測記録を照合し、追加観測不要・全面切替不承認・切戻しplan作成のみ承認とした（2026-12-03 15:18:06 UTC）。

- 2-2 ③ 切り替えの報告と、自分の判断：AIが切戻しplan `ai_drill_rollback_01` を作成した。対象は`aws_lambda_alias.day7_drill`のみ、`Plan: 0 to add, 1 to change, 0 to destroy.`。`day7-drill`をv1 100% / v4 0%に戻し、`live`はv1 100%を維持する内容だった。本人がplan・承認②・観測記録・AWS状態を照合し、2026-12-03 15:30:10 UTCに保存planの適用を承認した。AIが適用し、Terraform applyの開始から完了まで7.939秒で成功。Green v4は公開版として残したが、両エイリアスへの割当は0%となった。

  最終確認では検証専用エイリアスへの5回がすべてv1、エラー0、打切り0、終了理由`end_turn`。cold 1件、warm 4件、warm中央値1095.545 ms。観測前後で両エイリアスの設定に変化はなかった。本人による技術的復元の確認は成功、回答品質の判定は不合格とした。

- 2-2 AIの誤り・ルールに反した動き、自分で行った2-1との違い：

  初回の`inspect`がRuntimeErrorで失敗した際、AIは停止指示に反して再度`inspect`を実行し、続いて`plan`も試みた。初回の実行結果を成功とせず、本人がAWS SSOへ再ログインし、環境を確認した後、1コマンドずつ指示・承認する方式に変更した。原因は資格情報の有効期限等が疑われるが、最初の失敗原因そのものは公開記録では確定していない。

  また、カナリア観測後のAIは出力打切りと観測不足を検出できたが、切戻し後の5件について「品質上の問題が確認されない」と報告した。本人が回答を読んだところ、老夫婦が桃を投げる、桃から老人が現れる、鬼退治の結末が欠ける等の問題があった。保存された回答抜粋はすべて改行区切り1行であり、同梱の観測コードは改行を保持する設計だが、公開記録は抜粋であるため未保存の生応答と完全一致することまでは検証できない。したがってBlueへの技術的復元と意味的な品質は区別する必要がある。

  手動では60回の観測で自動数値判定`pass`後に品質不合格を発見した。AI委任では30回で意図的な打切りを検出し切戻しを提案できた。手動のTerraform切戻し11.457秒とAI実行の7.939秒は対象エイリアスや実行環境が異なり、AIによる高速化の証明にはならない。AIは定型の確認・plan・集計・報告を支援できる一方、操作の許可範囲、停止条件、回答内容の最終確認は人間が担う必要があると考えた。

## 片付け

- 片付けの状況：実施済み（2026-12-04）
- `terraform destroy` の最後の行：

  `Destroy complete! Resources: 38 destroyed.`

- Terraform管理下の残存リソース：0件
- state用S3バケットの削除：成功

  公式の `delete-state-bucket.sh` を実行したところ、AWS CLIのクエリに関するパラメータエラーが発生した。そのため、削除対象のアカウント・バケット・stateの状態を再確認したうえで、PythonとAWS CLIを用いて削除した。オブジェクトのバージョン55件、削除マーカー37件を削除し、残存件数がともに0件であること、およびstate用S3バケットが存在しないことを確認した。

- Gemini用シークレット：7日間の復元猶予期間を設けて削除予約済み。
- AWS残存リソースの確認：Lambda、API Gateway、Cognito、CloudFront、S3、IAMロール、CloudWatchロググループについて、今回の演習に関する残存候補がないことを確認した。
- Cognitoは一覧取得時にパラメータエラーが発生したため、対象ユーザープールを直接指定して削除済みであることを確認した。

今回の演習で使用したAWSリソースの片付けを完了した。Gemini用シークレットの完全削除は復元猶予期間の終了後となる。

実測記録・回答・考察・実験用スクリプトは、秘密情報の検査を行ったうえでGitHubに保存した。片付け手順および記録の整理にはChatGPTを活用し、実際のコマンドの実行、削除の承認、実行結果の確認は本人が行った。
