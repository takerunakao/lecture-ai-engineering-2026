resource "aws_lambda_alias" "day7_drill" {
  name             = "day7-drill"
  description      = "Day7 isolated deployment exercise"
  function_name    = aws_lambda_function.chat.function_name
  function_version = "1"
}
