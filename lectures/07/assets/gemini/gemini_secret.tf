# Add as simplechat/terraform/gemini_secret.tf for Advanced1 only.
# Create the secret value separately using AWS CLI or the AWS console.
# This data source reads metadata only: never use secret_version here.
data "aws_secretsmanager_secret" "gemini" {
  name = "${var.project_name}/gemini-api-key"
}

data "aws_iam_policy_document" "chat_lambda_gemini" {
  statement {
    actions   = ["secretsmanager:GetSecretValue"]
    resources = [data.aws_secretsmanager_secret.gemini.arn]
  }
}

resource "aws_iam_role_policy" "chat_lambda_gemini" {
  name   = "gemini-secret-read"
  role   = aws_iam_role.chat_lambda.id
  policy = data.aws_iam_policy_document.chat_lambda_gemini.json
}
