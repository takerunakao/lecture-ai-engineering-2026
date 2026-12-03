# Day7 月額試算の根拠と使い方

基礎の Nova Lite 観測で実際に記録された入力・出力 tokens を使い、予測する月間質問数へ換算します。**試算はAWSの請求額でも、宿題の完了証明でもありません。** この計算用スクリプトはAWS・モデルAPIを呼び出しません。

単価の前提日：**2026-12-01**。通貨：USD。サービスリージョン：`us-east-1`。無料枠、教育用アカウントのクレジット、税金、割引は反映しません。

## 実測を使うコマンド

リポジトリのルートで、基礎観測の実際の保存先を指定します。

```bash
python scripts/day7_cost.py \
  --probe lectures/07/results/basic_probe.json \
  --questions 200 \
  --users 1 \
  --output lectures/07/results/cost.json
```

`basic_probe.json` は保存先の例です。存在する自分の観測ファイル名に置き換えてください。`--questions` は月間質問数、`--users` は月間アクティブユーザー数の**予測**です。省略時はそれぞれ200、1です。

計算式：

```text
平均入力tokens = 観測した全入力tokens / 観測件数
平均出力tokens = 観測した全出力tokens / 観測件数

Nova Lite 月額 = 月間質問数 × 平均入力tokens / 1,000,000 × 0.06
              + 月間質問数 × 平均出力tokens / 1,000,000 × 0.24
```

入力は `day7_probe.py` の `schema_version: 1` のJSONです。`region: us-east-1`、`model_requests_executed: true`、全レコードの `provider: bedrock` と対象Nova Liteモデルを確認します。Geminiや他モデル、モデル不明、失敗レコードは混ぜません。入力・出力tokensが一つでも欠ければ明示的に停止し、欠測を0とした試算を出しません。

Lambda は全件の `billed_duration_ms` と `memory_size_mb` がある場合だけ計算します。実際の `REPORT Billed Duration` を用い、cold start を含む全件を使います。`wall_ms`、通常の `Duration`、warm中央値での代用はしません。

```text
平均GB秒 = 平均(Billed Duration ms / 1000 × Memory Size MB / 1024)
Lambda 月額 = 月間質問数 × 平均GB秒 × 0.0000166667
             + 月間質問数 / 1,000,000 × 0.20
```

これは upstream の既定 `x86_64` と「1質問につきLambda1回」を仮定した式です。実際に別アーキテクチャ・再試行・追加呼び出しを使う場合は見直します。課金時間の記録が欠ける場合はLambdaを「未算出」と表示し、0円とは扱いません。

Cognito は `--users` と **Essentials** 単価から別項目として試算します。上流Terraformがtierを明示しない場合、AWS `CreateUserPool` の既定値は `ESSENTIALS` です。観測ファイルだけではtierを確認できないため、デプロイ後の設定を別途確認してください。

結果には入力ファイルと単価ファイルのSHA256、数値集計、前提、公式資料URLを保存します。プローブのプロンプト、回答、アカウント番号、ログ、実行対象URL、秘密情報は転記しません。

## 単価と資料

単価データは `lectures/07/assets/cost/prices.json`。異なるパスの単価を使う場合は `--prices PATH` を指定します。

| 項目 | 使用する単価 | 公式資料 |
|---|---:|---|
| Nova Lite 入力／出力 | $0.06／$0.24 / 100万tokens | [Bedrock料金](https://aws.amazon.com/bedrock/pricing/)、[AWSのNova Lite比較例](https://aws.amazon.com/blogs/migration-and-modernization/migrate-your-ai-workloads-to-amazon-bedrock-with-aws-transform/) |
| Lambda x86 | $0.0000166667 / GB秒、$0.20 / 100万回 | [Lambda料金](https://aws.amazon.com/lambda/pricing/) |
| API Gateway REST | $3.50 / 100万回、応答転送 $0.09 / GB | [API Gateway料金](https://aws.amazon.com/api-gateway/pricing/) |
| CloudFront 日本エッジ | $0.114 / GB、HTTPS $0.012 / 1万回 | [従量課金](https://aws.amazon.com/cloudfront/pricing/pay-as-you-go/) |
| S3 Standard | $0.023 / GB月、PUT等 $0.005 / 1,000回、GET等 $0.0004 / 1,000回 | [S3料金](https://aws.amazon.com/s3/pricing/)、[us-east-1の公式計算例](https://docs.aws.amazon.com/ja_jp/solutions/latest/live-streaming-on-aws-with-amazon-s3/cost-example-1.html) |
| Cognito Essentials | $0.015 / MAU | [Cognito料金](https://aws.amazon.com/cognito/pricing/)、[APIのtier既定値](https://docs.aws.amazon.com/cognito-user-identity-pools/latest/APIReference/API_CreateUserPool.html) |
| CloudWatch Logs | 取込 $0.50 / GB、圧縮保存 $0.03 / GB月 | [CloudWatch料金](https://aws.amazon.com/cloudwatch/pricing/) |
| Secrets Manager | $0.40 / secret月、API $0.05 / 1万回 | [Secrets Manager料金](https://aws.amazon.com/secrets-manager/pricing/) |

**Nova Lite単価の確認範囲：** 講義の例とAWS公式記事の単価を採用しました。調査時、現在のBedrock料金ページの動的なNova表から数値行を直接取得できませんでした。「最新の動的料金表の数値を直接再確認した」とは扱いません。利用日の公式表で対象モデル・リージョン・Standard料金を再確認し、必要なら単価ファイルを更新してください。

CloudFrontは配信元のリージョンと閲覧側のエッジ料金を分けます。日本での閲覧は日本エッジの仮定です。S3からCloudFrontへの配信元転送は公式料金上無料で、CloudFrontから閲覧者への転送と二重計上しません。APIの応答転送は別項目です。

## 全構成を考えるための参考例

次のオプションで、実測による主計算とは**独立した参考シナリオ**をJSONに追加できます。

```bash
python scripts/day7_cost.py \
  --probe lectures/07/results/basic_probe.json \
  --questions 200 \
  --users 1 \
  --include-example
```

参考例は以下をすべて仮定します。自分の実測値という意味ではありません。

| 項目 | 月間の仮定 | USD/月 |
|---|---|---:|
| Nova Lite | 2万質問、各入力2,000・出力500tokens | 4.800000 |
| Lambda | 128 MB、平均課金5秒、2万回 | 0.212334 |
| REST API | POSTとOPTIONSを合わせて4万回 | 0.140000 |
| API応答転送 | 0.1 GB | 0.009000 |
| CloudFront | 日本への1 GB配信、HTTPS1万回 | 0.126000 |
| Cognito Essentials | 10 MAU | 0.150000 |
| S3 | 平均0.1 GB、書込・一覧1,000回、読込1万回 | 0.011300 |
| CloudWatch Logs | 取込1 GB、平均圧縮保存0.1 GB | 0.503000 |
| **対象基本構成の小計** | 無料枠・税金等の反映前 | **5.951634** |

S3保存量にはフロントエンドと保持したstateの各バージョンを含めます。ログの月間取込量と平均保存量は別の仮定です。上流のログ保持期間は7日で、保存期間と圧縮率により平均保存量が変わります。

S3の平均容量と書込・一覧回数を据え置き、その他の利用量とMAUを10倍にした例は **$59.450638/月**。それぞれの仮定が自分の用途に合うか考察してください。

発展1でsecretを1個・1か月保存し、APIで2万回取得する例は **$0.50追加**です。全質問をGeminiへ切り替えた場合は、Nova Liteの$4.80を除いてGeminiモデル料金を加えます。同じその他の条件ならAWS側は **$1.651634 + Geminiモデル料金**となります。Lambdaの実行時間は切替後に再観測します。GeminiとBedrockの両方に同じ全質問数を二重計上しません。

この参考例は既存ユーザーの30日間の定常利用を想定しています。初回設定・追加デプロイ・CloudFront invalidation、SMS・メール、NAT・ALB・WAF・独自ドメイン、Provisioned Concurrency・SnapStart・APIキャッシュ、独自メトリクス・アラーム・Logs Insights、AIコーディングCLI自体のモデル消費は含みません。使用する場合はその費用を追加します。

## レポートに記録すること

- 観測ファイル、観測件数、入力・出力tokensの平均と、同じ質問を将来利用に当てはめる限界。
- 自分が仮定した月間質問数、会話長、利用者数、利用増加時の見積もり。
- Lambda課金時間の確認可否、対象tier、転送・ストレージ・ログの仮定。
- 公式単価の確認日、無料枠等を反映したか、未算出の費用。

短い単発質問のプローブは長い会話を代表しません。未知の使用量を0に置き換えず、観測・予測・未確認を区別します。講座アカウントの支払者・残クレジット・予算・利用期限は、このスクリプトからは確認できません。
