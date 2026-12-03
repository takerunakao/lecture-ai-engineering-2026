# Day7 発展1：Gemini接続パッチ

これは、ユーザーが承認して実行するための準備コードです。準備中にAWSやGeminiへの接続は行っていません。コードの確認とモックテストを、実環境の成功記録と混同しないでください。

## インターフェース

- `index_gemini.py` を `simplechat/lambda/index.py` に配置する。
- Lambdaの `MODEL_ID` は講座指定の `gemini-3.5-flash-lite`。
- Lambdaの `GEMINI_SECRET_ARN` はSecrets ManagerのシークレットARN。
- シークレット名は `${project_name}/gemini-api-key`。通常は `simplechat/gemini-api-key`。
- `SecretString` はキーの文字列。補助的に `{"api_key":"キー"}` も受け付ける。
- キーは5分間キャッシュ。SDKの取得は最大1試行、接続2秒・読み取り3秒。Geminiの自動再試行はない。
- HTTPのソケット待ち時間は最大20秒か、Lambda残時間から2秒を引いた短い方。ネットワーク全体の絶対締切を保証するものではなく、最終的な上限はLambda/API Gatewayにも依存する。
- 画面との契約 `success` / `response` / `conversationHistory` を保持する。画面の履歴は `assistant` のまま、Geminiへの送信時だけ `model` に変換する。
- 応答に追加する `providerMetadata` はモデル、停止理由、切詰めフラグ、トークン数のみ。既存フロントエンドは追加項目を無視できる。
- `MAX_TOKENS` でテキストがある場合は部分回答を返すが、`truncated: true` を明示する。

## Terraformに加える変更

`gemini_secret.tf` を `simplechat/terraform/` に配置する。`lambda.tf` の既存の `environment.variables` に次を1行追加する。

```hcl
GEMINI_SECRET_ARN = data.aws_secretsmanager_secret.gemini.arn
```

同じ `aws_lambda_function.chat` の `depends_on` に次を追加する。

```hcl
aws_iam_role_policy.chat_lambda_gemini,
```

既存の `terraform.tfvars` の `model_id` の値を `"gemini-3.5-flash-lite"` に変更する。同名の設定を追記して重複させない。

シークレット値をTerraform変数や `aws_secretsmanager_secret_version` に渡さない。このパッチはメタデータの参照と、対象シークレット1つに限定した取得権限だけを追加する。AWS管理キーで暗号化したシークレットが前提。独自のKMSキーを使う場合は、別途そのキーへの権限設計が必要になる。

## ログとエラーの観察

ログはJSON1行で、`event=day7_gemini_request`、`provider`、`model`、`status`、`http_status`、`finish_reason`、`usage`、`elapsed_ms`、必要に応じ `error_code` を記録する。質問本文・生成本文・トークン・シークレットARN・AWS/Googleの生エラー本文は記録しない。

HTTP 404は `PROVIDER_HTTP_404`、429は `PROVIDER_HTTP_429` のように残る。これらは観測できる形式を用意したもので、実際にその失敗が発生したという記録ではない。

最小リクエストが成功してからLambdaを変更し、同じ質問で動作を比較する。意図的な失敗を調べる場合は、本番設定を変更する前に1回限りの最小リクエストで存在しないモデル名を指定し、返ったステータスを実際に記録する。キーを偽造したり、失敗を成功記録に置き換えたりしない。

## Bedrockへ戻す

元の `index.py` と `lambda.tf` を、発展1の直前に保存した版へ戻す。追加した `gemini_secret.tf` を取り除き、`terraform.tfvars` の `model_id` を `us.amazon.nova-lite-v1:0` へ戻す。planでLambdaと今回のシークレット取得ポリシーの変更だけを確認してから、承認したplanを適用する。

シークレット自体はTerraform管理外なので残る。発展2では使用しない。講座環境を使い終える際に、他の片付けと合わせて削除する。

## 参照した公式資料

確認日：2026年12月1日。

- 講座の発展1要件・指定モデル： https://github.com/matsuolab/lecture-ai-engineering-2026/blob/99750187aece75d2a3625a4eec77b657db54a0bd/lectures/07/problem.md
- GenerateContent REST API： https://aistudio.google.com/api-reference/generate-content
- APIキーの認証： https://aistudio.google.com/docs/api-key
- Secrets Managerの取得・キャッシュ： https://docs.aws.amazon.com/secretsmanager/latest/userguide/retrieving-secrets-python-sdk.html

Googleの一般的なテキスト生成ページが新しいAPIを案内していても、この課題では講座と対応する `models/{model}:generateContent` を比較対象にする。モデルの利用可否は実際のアカウントとAPI応答で確認する。
