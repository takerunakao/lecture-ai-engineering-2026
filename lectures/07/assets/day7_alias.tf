resource "aws_lambda_alias" "live" {
  name             = "live"
  function_name    = aws_lambda_function.chat.function_name
  function_version = coalesce(var.stable_version, aws_lambda_function.chat.version)

  dynamic "routing_config" {
    for_each = var.canary_weight > 0 ? [1] : []
    content {
      additional_version_weights = {
        (aws_lambda_function.chat.version) = var.canary_weight
      }
    }
  }

  lifecycle {
    precondition {
      condition     = var.canary_weight == 0 || (var.stable_version != null && var.stable_version != aws_lambda_function.chat.version)
      error_message = "カナリアには、最新と異なる公開済みstable_versionを指定してください。"
    }
  }
}

variable "stable_version" {
  description = "liveが主に指す公開済みバージョン。番号は実際の出力で確認する。"
  type        = string
  default     = null
  validation {
    condition     = var.stable_version == null ? true : can(regex("^[1-9][0-9]*$", var.stable_version))
    error_message = "stable_versionは公開済みのバージョン番号にしてください。"
  }
}

variable "canary_weight" {
  type    = number
  default = 0
  validation {
    condition     = var.canary_weight >= 0 && var.canary_weight < 1
    error_message = "canary_weightは0以上1未満です。"
  }
}

output "chat_lambda_latest_version" {
  value = aws_lambda_function.chat.version
}

output "chat_lambda_live_version" {
  value = aws_lambda_alias.live.function_version
}
