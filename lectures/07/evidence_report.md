# Day7 実測記録の集計

このファイルは保存済みJSONから生成しています。AWSの状態を再取得する処理ではありません。
完了したレベル、画面での動作確認、回答の品質、AIへの承認は、本人が実際の証拠を見て answer.md に記録してください。
失敗した記録も残しています。後の成功で前の失敗を消していません。

## 保存済みの記録

| 段階 | 種類 | 結果 | 根拠 |
|---|---|---|---|
| basic_initial | plan | Plan: 36 to add, 0 to change, 0 to destroy. | [20261201T113830663214Z_basic_initial_plan.json](results/20261201T113830663214Z_basic_initial_plan.json) |
| basic_initial | apply | completed / 206.743秒 | [20261201T114310729625Z_basic_initial_apply.json](results/20261201T114310729625Z_basic_initial_apply.json) |
| outputs | metadata | 保存済み。詳細JSON参照 | [20261201T114401856759Z_outputs_metadata.json](results/20261201T114401856759Z_outputs_metadata.json) |
| unauthenticated | api_check | 認証なしHTTP 401 | [20261201T123253472985Z_unauthenticated_api_check.json](results/20261201T123253472985Z_unauthenticated_api_check.json) |
| basic | probe/estimate | 3/3 応答成功 | [20261201T123327015786Z_basic_probe.json](results/20261201T123327015786Z_basic_probe.json) |
| basic_browser | human_observation | 成功 | [20261201T123445988473Z_basic_browser_human_observation.json](results/20261201T123445988473Z_basic_browser_human_observation.json) |
| implementation_256 | plan | Plan: 0 to add, 1 to change, 0 to destroy. | [20261201T124430432639Z_implementation_256_plan.json](results/20261201T124430432639Z_implementation_256_plan.json) |
| implementation_256 | apply | completed / 18.431秒 | [20261201T124644561887Z_implementation_256_apply.json](results/20261201T124644561887Z_implementation_256_apply.json) |
| implementation | probe/estimate | 3/3 応答成功 | [20261201T125108345089Z_implementation_probe.json](results/20261201T125108345089Z_implementation_probe.json) |
| implementation_browser | human_observation | 成功 | [20261201T125312813547Z_implementation_browser_human_observation.json](results/20261201T125312813547Z_implementation_browser_human_observation.json) |
| implementation_restore | plan | Plan: 0 to add, 1 to change, 0 to destroy. | [20261201T125419650432Z_implementation_restore_plan.json](results/20261201T125419650432Z_implementation_restore_plan.json) |
| implementation_restore | apply | completed / 18.919秒 | [20261201T125548482668Z_implementation_restore_apply.json](results/20261201T125548482668Z_implementation_restore_apply.json) |
| implementation_restored | probe/estimate | 1/1 応答成功 | [20261201T125554596199Z_implementation_restored_probe.json](results/20261201T125554596199Z_implementation_restored_probe.json) |
| gemini_smoke_permission | human_observation | 失敗 | [20261201T130519061661Z_gemini_smoke_permission_human_observation.json](results/20261201T130519061661Z_gemini_smoke_permission_human_observation.json) |
| gemini_minimum | smoke | completed | [20261201T130614304466Z_gemini_minimum_smoke.json](results/20261201T130614304466Z_gemini_minimum_smoke.json) |
| gemini_switch | plan | Plan: 1 to add, 1 to change, 0 to destroy. | [20261201T130724683100Z_gemini_switch_plan.json](results/20261201T130724683100Z_gemini_switch_plan.json) |
| gemini_switch | apply | completed / 25.323秒 | [20261201T134901013096Z_gemini_switch_apply.json](results/20261201T134901013096Z_gemini_switch_apply.json) |
| gemini | probe/estimate | 3/3 応答成功 | [20261201T134932702934Z_gemini_probe.json](results/20261201T134932702934Z_gemini_probe.json) |
| gemini_browser | human_observation | 成功 | [20261201T135620556502Z_gemini_browser_human_observation.json](results/20261201T135620556502Z_gemini_browser_human_observation.json) |
| gemini_findings | human_observation | 成功 | [20261201T135656887598Z_gemini_findings_human_observation.json](results/20261201T135656887598Z_gemini_findings_human_observation.json) |
| gemini_restore | plan | Plan: 0 to add, 1 to change, 1 to destroy. | [20261201T135747909404Z_gemini_restore_plan.json](results/20261201T135747909404Z_gemini_restore_plan.json) |
| gemini_restore | apply | completed / 24.489秒 | [20261201T135927867468Z_gemini_restore_apply.json](results/20261201T135927867468Z_gemini_restore_apply.json) |
| gemini_restored | probe/estimate | 1/1 応答成功 | [20261201T135933219110Z_gemini_restored_probe.json](results/20261201T135933219110Z_gemini_restored_probe.json) |
| bedrock_restored_check | plan | No changes. | [20261201T140011632119Z_bedrock_restored_check_plan.json](results/20261201T140011632119Z_bedrock_restored_check_plan.json) |
| ad2_baseline_01 | plan | No changes. | [20261201T141429076714Z_ad2_baseline_01_plan.json](results/20261201T141429076714Z_ad2_baseline_01_plan.json) |
| manual_alias_01 | plan | Plan: 3 to add, 3 to change, 2 to destroy. | [20261201T142022579685Z_manual_alias_01_plan.json](results/20261201T142022579685Z_manual_alias_01_plan.json) |
| manual_alias_01 | apply | completed / 24.306秒 | [20261201T142136326892Z_manual_alias_01_apply.json](results/20261201T142136326892Z_manual_alias_01_apply.json) |
| manual_alias_01 | probe/estimate | 3/3 応答成功 | [20261201T142141027725Z_manual_alias_01_probe.json](results/20261201T142141027725Z_manual_alias_01_probe.json) |
| manual_alias_browser | human_observation | 成功 | [20261201T143709486884Z_manual_alias_browser_human_observation.json](results/20261201T143709486884Z_manual_alias_browser_human_observation.json) |
| manual_green_01 | plan | Plan: 0 to add, 2 to change, 0 to destroy. | [20261201T143821325475Z_manual_green_01_plan.json](results/20261201T143821325475Z_manual_green_01_plan.json) |
| manual_green_01 | apply | completed / 24.222秒 | [20261201T143913631172Z_manual_green_01_apply.json](results/20261201T143913631172Z_manual_green_01_apply.json) |
| manual_canary_01 | probe/estimate | 30/30 応答成功 | [20261201T144051083218Z_manual_canary_01_probe.json](results/20261201T144051083218Z_manual_canary_01_probe.json) |
| manual_canary_02 | probe/estimate | 30/30 応答成功 | [20261201T144735675241Z_manual_canary_02_probe.json](results/20261201T144735675241Z_manual_canary_02_probe.json) |
| manual_promote_01 | plan | Plan: 0 to add, 1 to change, 0 to destroy. | [20261201T145322012328Z_manual_promote_01_plan.json](results/20261201T145322012328Z_manual_promote_01_plan.json) |
| manual_canary_quality | human_observation | 失敗 | [20261201T145640877185Z_manual_canary_quality_human_observation.json](results/20261201T145640877185Z_manual_canary_quality_human_observation.json) |
| manual_rollback_01 | plan | Plan: 0 to add, 1 to change, 0 to destroy. | [20261201T145726893775Z_manual_rollback_01_plan.json](results/20261201T145726893775Z_manual_rollback_01_plan.json) |
| manual_rollback_01 | apply | completed / 11.457秒 | [20261201T145801672432Z_manual_rollback_01_apply.json](results/20261201T145801672432Z_manual_rollback_01_apply.json) |
| manual_restored_01 | probe/estimate | 5/5 応答成功 | [20261201T145839809162Z_manual_restored_01_probe.json](results/20261201T145839809162Z_manual_restored_01_probe.json) |
| manual_rollback_check_01 | plan | No changes. | [20261201T150008739894Z_manual_rollback_check_01_plan.json](results/20261201T150008739894Z_manual_rollback_check_01_plan.json) |
| manual_candidate_criteria | human_observation | 成功 | [20261201T232918107893Z_manual_candidate_criteria_human_observation.json](results/20261201T232918107893Z_manual_candidate_criteria_human_observation.json) |
| manual_candidate_01 | plan | Plan: 0 to add, 1 to change, 0 to destroy. | [20261201T233031271759Z_manual_candidate_01_plan.json](results/20261201T233031271759Z_manual_candidate_01_plan.json) |
| manual_candidate_01 | apply | completed / 25.8秒 | [20261201T233449087350Z_manual_candidate_01_apply.json](results/20261201T233449087350Z_manual_candidate_01_apply.json) |
| manual_candidate_direct_01 | probe/estimate | 5/5 応答成功 | [20261201T233636772864Z_manual_candidate_direct_01_probe.json](results/20261201T233636772864Z_manual_candidate_direct_01_probe.json) |
| manual_candidate_quality | human_observation | 失敗 | [20261201T234028852324Z_manual_candidate_quality_human_observation.json](results/20261201T234028852324Z_manual_candidate_quality_human_observation.json) |
| manual_drill_setup_01 | plan | Plan: 1 to add, 0 to change, 0 to destroy. | [20261201T234125092039Z_manual_drill_setup_01_plan.json](results/20261201T234125092039Z_manual_drill_setup_01_plan.json) |
| manual_drill_setup_01 | apply | completed / 13.862秒 | [20261201T234840810959Z_manual_drill_setup_01_apply.json](results/20261201T234840810959Z_manual_drill_setup_01_apply.json) |
| manual_drill_promote_01 | plan | Plan: 0 to add, 1 to change, 0 to destroy. | [20261201T235008923044Z_manual_drill_promote_01_plan.json](results/20261201T235008923044Z_manual_drill_promote_01_plan.json) |
| manual_drill_promote_01 | apply | completed / 14.004秒 | [20261201T235037236205Z_manual_drill_promote_01_apply.json](results/20261201T235037236205Z_manual_drill_promote_01_apply.json) |
| manual_drill_promoted_01 | probe/estimate | 1/1 応答成功 | [20261201T235124418922Z_manual_drill_promoted_01_probe.json](results/20261201T235124418922Z_manual_drill_promoted_01_probe.json) |
| manual_drill_cli_rollback_01 | drift_action | 保存済み。詳細JSON参照 | [20261201T235456162674Z_manual_drill_cli_rollback_01_drift_action.json](results/20261201T235456162674Z_manual_drill_cli_rollback_01_drift_action.json) |
| manual_drill_drift_01 | plan | Plan: 0 to add, 1 to change, 0 to destroy. | [20261201T235553841196Z_manual_drill_drift_01_plan.json](results/20261201T235553841196Z_manual_drill_drift_01_plan.json) |
| manual_drill_reconcile_01 | plan | No changes. | [20261201T235714770645Z_manual_drill_reconcile_01_plan.json](results/20261201T235714770645Z_manual_drill_reconcile_01_plan.json) |
| manual_drill_reconcile_01 | apply | completed / 12.131秒 | [20261201T235805015360Z_manual_drill_reconcile_01_apply.json](results/20261201T235805015360Z_manual_drill_reconcile_01_apply.json) |
| manual_drill_final_01 | plan | No changes. | [20261201T235844171085Z_manual_drill_final_01_plan.json](results/20261201T235844171085Z_manual_drill_final_01_plan.json) |
| manual_drill_restored_01 | probe/estimate | 1/1 応答成功 | [20261202T120100046902Z_manual_drill_restored_01_probe.json](results/20261202T120100046902Z_manual_drill_restored_01_probe.json) |
| mac_resume_01 | plan | No changes. | [20261202T224800463401Z_mac_resume_01_plan.json](results/20261202T224800463401Z_mac_resume_01_plan.json) |
| ai_criteria | human_observation | 成功 | [20261202T230915267281Z_ai_criteria_human_observation.json](results/20261202T230915267281Z_ai_criteria_human_observation.json) |
| ai_drill_green_01 | plan | Plan: 0 to add, 2 to change, 0 to destroy. | [20261203T142306528238Z_ai_drill_green_01_plan.json](results/20261203T142306528238Z_ai_drill_green_01_plan.json) |
| ai_drill_green_01 | human_approval | 保存済み。詳細JSON参照 | [20261203T145508786274Z_ai_drill_green_01_human_approval.json](results/20261203T145508786274Z_ai_drill_green_01_human_approval.json) |
| ai_drill_green_01 | apply | completed / 20.828秒 | [20261203T145733634693Z_ai_drill_green_01_apply.json](results/20261203T145733634693Z_ai_drill_green_01_apply.json) |
| ai_drill_green_01 | alias_verification | completed | [20261203T145740652872Z_ai_drill_green_01_alias_verification.json](results/20261203T145740652872Z_ai_drill_green_01_alias_verification.json) |
| ai_drill_canary_01 | criteria | 保存済み。詳細JSON参照 | [20261203T150523821345Z_ai_drill_canary_01_criteria.json](results/20261203T150523821345Z_ai_drill_canary_01_criteria.json) |
| ai_drill_canary_01 | probe/estimate | 30/30 応答成功 | [20261203T150523824585Z_ai_drill_canary_01_probe.json](results/20261203T150523824585Z_ai_drill_canary_01_probe.json) |
| ai_drill_canary_01 | alias_verification | completed | [20261203T150629650613Z_ai_drill_canary_01_alias_verification.json](results/20261203T150629650613Z_ai_drill_canary_01_alias_verification.json) |
| ai_drill_rollback_01 | human_approval | 保存済み。詳細JSON参照 | [20261203T151806272515Z_ai_drill_rollback_01_human_approval.json](results/20261203T151806272515Z_ai_drill_rollback_01_human_approval.json) |
| ai_drill_rollback_01 | plan | Plan: 0 to add, 1 to change, 0 to destroy. | [20261203T151920437663Z_ai_drill_rollback_01_plan.json](results/20261203T151920437663Z_ai_drill_rollback_01_plan.json) |
| ai_drill_rollback_01 | plan_verification | completed | [20261203T151923079396Z_ai_drill_rollback_01_plan_verification.json](results/20261203T151923079396Z_ai_drill_rollback_01_plan_verification.json) |
| ai_drill_rollback_01 | apply_approval | 保存済み。詳細JSON参照 | [20261203T153010414911Z_ai_drill_rollback_01_apply_approval.json](results/20261203T153010414911Z_ai_drill_rollback_01_apply_approval.json) |
| ai_drill_rollback_01 | apply | completed / 7.939秒 | [20261203T153109094245Z_ai_drill_rollback_01_apply.json](results/20261203T153109094245Z_ai_drill_rollback_01_apply.json) |
| ai_drill_rollback_01 | alias_verification | completed | [20261203T153116202381Z_ai_drill_rollback_01_alias_verification.json](results/20261203T153116202381Z_ai_drill_rollback_01_alias_verification.json) |
| ai_drill_restored_01 | probe/estimate | 5/5 応答成功 | [20261203T153400978349Z_ai_drill_restored_01_probe.json](results/20261203T153400978349Z_ai_drill_restored_01_probe.json) |
| ai_drill_restored_01 | alias_verification | completed | [20261203T153416382249Z_ai_drill_restored_01_alias_verification.json](results/20261203T153416382249Z_ai_drill_restored_01_alias_verification.json) |
| ai_drill_restored_quality | human_observation | 失敗 | [20261203T154230159197Z_ai_drill_restored_quality_human_observation.json](results/20261203T154230159197Z_ai_drill_restored_quality_human_observation.json) |
| cost | probe/estimate | estimate_from_observed_nova_lite_tokens | [cost.json](results/cost.json) |
| manual_versions | probe/estimate | 保存済み。詳細JSON参照 | [manual_versions.json](results/manual_versions.json) |

## planの実出力

### basic_initial

根拠: [20261201T113830663214Z_basic_initial_plan.json](results/20261201T113830663214Z_basic_initial_plan.json)

- 結果: Plan: 36 to add, 0 to change, 0 to destroy.
- 保存planのSHA256: `cbd68ab680f48c49fedc5bb753dcd6d131c36a8e49a46008e6b1fab06a957e86`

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

  # aws_lambda_permission.api_gateway will be created
  + resource "aws_lambda_permission" "api_gateway" {
      + action              = "lambda:InvokeFunction"
      + function_name       = "simplechat-chat"
      + id                  = (known after apply)
      + principal           = "apigateway.amazonaws.com"
      + region              = "us-east-1"
      + source_arn          = (known after apply)
      + statement_id        = "AllowAPIGatewayInvoke"
      + statement_id_prefix = (known after apply)
    }

  # aws_s3_bucket.website will be created
  + resource "aws_s3_bucket" "website" {
      + acceleration_status         = (known after apply)
      + acl                         = (known after apply)
      + arn                         = (known after apply)
      + bucket                      = (known after apply)
      + bucket_domain_name          = (known after apply)
      + bucket_namespace            = (known after apply)
      + bucket_prefix               = "simplechat-web-"
      + bucket_region               = (known after apply)
      + bucket_regional_domain_name = (known after apply)
      + force_destroy               = true
      + hosted_zone_id              = (known after apply)
      + id                          = (known after apply)
      + object_lock_enabled         = (known after apply)
      + policy                      = (known after apply)
      + region                      = "us-east-1"
      + request_payer               = (known after apply)
      + tags_all                    = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + website_domain              = (known after apply)
      + website_endpoint            = (known after apply)

      + cors_rule (known after apply)

      + grant (known after apply)

      + lifecycle_rule (known after apply)

      + logging (known after apply)

      + object_lock_configuration (known after apply)

      + replication_configuration (known after apply)

      + server_side_encryption_configuration (known after apply)

      + versioning (known after apply)

      + website (known after apply)
    }

  # aws_s3_bucket_cors_configuration.website will be created
  + resource "aws_s3_bucket_cors_configuration" "website" {
      + bucket = (known after apply)
      + id     = (known after apply)
      + region = "us-east-1"

      + cors_rule {
          + allowed_headers = [
              + "*",
            ]
          + allowed_methods = [
              + "GET",
              + "HEAD",
            ]
          + allowed_origins = [
              + "*",
            ]
          + expose_headers  = []
            id              = null
          + max_age_seconds = 3000
        }
    }

  # aws_s3_bucket_policy.website will be created
  + resource "aws_s3_bucket_policy" "website" {
      + bucket = (known after apply)
      + id     = (known after apply)
      + policy = (known after apply)
      + region = "us-east-1"
    }

  # aws_s3_bucket_public_access_block.website will be created
  + resource "aws_s3_bucket_public_access_block" "website" {
      + block_public_acls       = true
      + block_public_policy     = true
      + bucket                  = (known after apply)
      + id                      = (known after apply)
      + ignore_public_acls      = true
      + region                  = "us-east-1"
      + restrict_public_buckets = true
    }

  # aws_s3_object.config_js will be created
  + resource "aws_s3_object" "config_js" {
      + acl                    = (known after apply)
      + arn                    = (known after apply)
      + bucket                 = (known after apply)
      + bucket_key_enabled     = (known after apply)
      + cache_control          = "no-cache"
      + checksum_crc32         = (known after apply)
      + checksum_crc32c        = (known after apply)
      + checksum_crc64nvme     = (known after apply)
      + checksum_sha1          = (known after apply)
      + checksum_sha256        = (known after apply)
      + content                = (known after apply)
      + content_type           = "application/javascript"
      + etag                   = (known after apply)
      + force_destroy          = false
      + id                     = (known after apply)
      + key                    = "config.js"
      + kms_key_id             = (known after apply)
      + region                 = "us-east-1"
      + server_side_encryption = (known after apply)
      + storage_class          = (known after apply)
      + tags_all               = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + version_id             = (known after apply)
    }

  # aws_s3_object.frontend["assets/index-CcxwEGk7.css"] will be created
  + resource "aws_s3_object" "frontend" {
      + acl                    = (known after apply)
      + arn                    = (known after apply)
      + bucket                 = (known after apply)
      + bucket_key_enabled     = (known after apply)
      + checksum_crc32         = (known after apply)
      + checksum_crc32c        = (known after apply)
      + checksum_crc64nvme     = (known after apply)
      + checksum_sha1          = (known after apply)
      + checksum_sha256        = (known after apply)
      + content_type           = "text/css"
      + etag                   = "af67ed714e0704e97e2ef2475b40ab1b"
      + force_destroy          = false
      + id                     = (known after apply)
      + key                    = "assets/index-CcxwEGk7.css"
      + kms_key_id             = (known after apply)
      + region                 = "us-east-1"
      + server_side_encryption = (known after apply)
      + source                 = "./../frontend/build/assets/index-CcxwEGk7.css"
      + storage_class          = (known after apply)
      + tags_all               = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + version_id             = (known after apply)
    }

  # aws_s3_object.frontend["assets/index-Y9S7VBKr.js"] will be created
  + resource "aws_s3_object" "frontend" {
      + acl                    = (known after apply)
      + arn                    = (known after apply)
      + bucket                 = (known after apply)
      + bucket_key_enabled     = (known after apply)
      + checksum_crc32         = (known after apply)
      + checksum_crc32c        = (known after apply)
      + checksum_crc64nvme     = (known after apply)
      + checksum_sha1          = (known after apply)
      + checksum_sha256        = (known after apply)
      + content_type           = "application/javascript"
      + etag                   = "799bd69ef2ea4fdfcf849ec9ffedbb96"
      + force_destroy          = false
      + id                     = (known after apply)
      + key                    = "assets/index-Y9S7VBKr.js"
      + kms_key_id             = (known after apply)
      + region                 = "us-east-1"
      + server_side_encryption = (known after apply)
      + source                 = "./../frontend/build/assets/index-Y9S7VBKr.js"
      + storage_class          = (known after apply)
      + tags_all               = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + version_id             = (known after apply)
    }

  # aws_s3_object.index_html will be created
  + resource "aws_s3_object" "index_html" {
      + acl                    = (known after apply)
      + arn                    = (known after apply)
      + bucket                 = (known after apply)
      + bucket_key_enabled     = (known after apply)
      + cache_control          = "no-cache"
      + checksum_crc32         = (known after apply)
      + checksum_crc32c        = (known after apply)
      + checksum_crc64nvme     = (known after apply)
      + checksum_sha1          = (known after apply)
      + checksum_sha256        = (known after apply)
      + content                = <<-EOT
            <!DOCTYPE html>
            <html lang="ja">
              <head>
                <meta charset="utf-8" />
                <meta name="viewport" content="width=device-width, initial-scale=1" />
                <meta name="theme-color" content="#000000" />
                <meta
                  name="description"
                  content="Amazon Bedrock を使用したチャットボットアプリケーション"
                />
                <title>Bedrock チャットボット</title>
                <!-- デプロイ時に、Terraform がここに config.js（API の URL など）を読み込むタグを差し込む -->
                <script type="module" crossorigin src="/assets/index-Y9S7VBKr.js"></script>
                <link rel="stylesheet" crossorigin href="/assets/index-CcxwEGk7.css">
              <script src="/config.js"></script></head>
              <body>
                <noscript>このアプリを実行するには、JavaScriptを有効にする必要があります。</noscript>
                <div id="root"></div>
              </body>
            </html>
        EOT
      + content_type           = "text/html"
      + etag                   = (known after apply)
      + force_destroy          = false
      + id                     = (known after apply)
      + key                    = "index.html"
      + kms_key_id             = (known after apply)
      + region                 = "us-east-1"
      + server_side_encryption = (known after apply)
      + storage_class          = (known after apply)
      + tags_all               = {
          + "Environment" = "Dev"
          + "ManagedBy"   = "Terraform"
          + "Project"     = "simplechat"
        }
      + version_id             = (known after apply)
    }

Plan: 36 to add, 0 to change, 0 to destroy.

Changes to Outputs:
  + api_gateway_url            = (known after apply)
  + aws_account_id             = "<ACCOUNT_ID>"
  + aws_region                 = "us-east-1"
  + chat_api_endpoint          = (known after apply)
  + chat_lambda_function_name  = "simplechat-chat"
  + cloudfront_distribution_id = (known after apply)
  + cloudfront_url             = (known after apply)
  + model_id                   = "us.amazon.nova-lite-v1:0"
  + user_pool_client_id        = (known after apply)
  + user_pool_id               = (known after apply)
  + website_bucket_name        = (known after apply)
```

### implementation_256

根拠: [20261201T124430432639Z_implementation_256_plan.json](results/20261201T124430432639Z_implementation_256_plan.json)

- 結果: Plan: 0 to add, 1 to change, 0 to destroy.
- 保存planのSHA256: `0a2883727e90164388e421d5376d74b101d58ab9d041e3d70bc3b00cb89d34c2`

```text
  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
      ~ last_modified                  = "2026-12-01T11:40:04.802+0000" -> (known after apply)
      ~ source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0=" -> "iTEJxSs+I567gbeCpLd60lchGRDdG6Dcoq9IPo91f5k="
        tags                           = {}
        # (30 unchanged attributes hidden)

        # (4 unchanged blocks hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy.
```

### implementation_restore

根拠: [20261201T125419650432Z_implementation_restore_plan.json](results/20261201T125419650432Z_implementation_restore_plan.json)

- 結果: Plan: 0 to add, 1 to change, 0 to destroy.
- 保存planのSHA256: `e6e5561238476ef9302a667122b72f93751dc180d1aeaba83a48170bbdd7c360`

```text
  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
      ~ last_modified                  = "2026-12-01T12:46:36.000+0000" -> (known after apply)
      ~ source_code_hash               = "iTEJxSs+I567gbeCpLd60lchGRDdG6Dcoq9IPo91f5k=" -> "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
        tags                           = {}
        # (30 unchanged attributes hidden)

        # (4 unchanged blocks hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy.
```

### gemini_switch

根拠: [20261201T130724683100Z_gemini_switch_plan.json](results/20261201T130724683100Z_gemini_switch_plan.json)

- 結果: Plan: 1 to add, 1 to change, 0 to destroy.
- 保存planのSHA256: `4700600e550e434ec7929fa739e888a4ecf25cdd6697812c9c8cf2b5c6bcae5f`

```text
  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
      ~ last_modified                  = "2026-12-01T12:55:40.000+0000" -> (known after apply)
      ~ source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0=" -> "034gvCyo1zla0gS0JISDM7bmOrml0qjFAFiHxuw/bFI="
        tags                           = {}
        # (30 unchanged attributes hidden)

      ~ environment {
          ~ variables = {
              + "GEMINI_SECRET_ARN"       = "arn:aws:secretsmanager:us-east-1:<ACCOUNT_ID>:secret:simplechat/gemini-api-key-QfivqU"
              ~ "MODEL_ID"                = "us.amazon.nova-lite-v1:0" -> "gemini-3.5-flash-lite"
                # (1 unchanged element hidden)
            }
        }

        # (3 unchanged blocks hidden)
    }

Plan: 1 to add, 1 to change, 0 to destroy.

Changes to Outputs:
  ~ model_id                   = "us.amazon.nova-lite-v1:0" -> "gemini-3.5-flash-lite"
```

### gemini_restore

根拠: [20261201T135747909404Z_gemini_restore_plan.json](results/20261201T135747909404Z_gemini_restore_plan.json)

- 結果: Plan: 0 to add, 1 to change, 1 to destroy.
- 保存planのSHA256: `124c68784840ea1f16c631fdc38abd72c3bb1bd1eaaf57934b8b63f352ff7018`

```text
  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
      ~ last_modified                  = "2026-12-01T13:48:52.000+0000" -> (known after apply)
      ~ source_code_hash               = "034gvCyo1zla0gS0JISDM7bmOrml0qjFAFiHxuw/bFI=" -> "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0="
        tags                           = {}
        # (30 unchanged attributes hidden)

      ~ environment {
          ~ variables = {
              - "GEMINI_SECRET_ARN"       = "arn:aws:secretsmanager:us-east-1:<ACCOUNT_ID>:secret:simplechat/gemini-api-key-QfivqU" -> null
              ~ "MODEL_ID"                = "gemini-3.5-flash-lite" -> "us.amazon.nova-lite-v1:0"
                # (1 unchanged element hidden)
            }
        }

        # (3 unchanged blocks hidden)
    }

Plan: 0 to add, 1 to change, 1 to destroy.

Changes to Outputs:
  ~ model_id                   = "gemini-3.5-flash-lite" -> "us.amazon.nova-lite-v1:0"
```

### bedrock_restored_check

根拠: [20261201T140011632119Z_bedrock_restored_check_plan.json](results/20261201T140011632119Z_bedrock_restored_check_plan.json)

- 結果: No changes.
- 保存planのSHA256: `e09575f4189050128b7c7a066ea6ba1e1cf81958a05e8425655a4ca7e0ec2ccb`

### ad2_baseline_01

根拠: [20261201T141429076714Z_ad2_baseline_01_plan.json](results/20261201T141429076714Z_ad2_baseline_01_plan.json)

- 結果: No changes.
- 保存planのSHA256: `5bebed9667a772900479439b42fd263d747973e00b8d79bde7573b28a5176441`

### manual_alias_01

根拠: [20261201T142022579685Z_manual_alias_01_plan.json](results/20261201T142022579685Z_manual_alias_01_plan.json)

- 結果: Plan: 3 to add, 3 to change, 2 to destroy.
- 保存planのSHA256: `9af172664371e1c41eb37919b716a71ef1ec2072820e0553564f11fc01c707c3`

```text
  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
      ~ publish                        = false -> true
      ~ qualified_arn                  = "arn:aws:lambda:us-east-1:<ACCOUNT_ID>:function:simplechat-chat:$LATEST" -> (known after apply)
      ~ qualified_invoke_arn           = "arn:aws:apigateway:us-east-1:lambda:path/2015-03-31/functions/arn:aws:lambda:us-east-1:<ACCOUNT_ID>:function:simplechat-chat:$LATEST/invocations" -> (known after apply)
        tags                           = {}
      ~ version                        = "$LATEST" -> (known after apply)
        # (28 unchanged attributes hidden)

        # (4 unchanged blocks hidden)
    }

  # aws_lambda_permission.api_gateway must be replaced
-/+ resource "aws_lambda_permission" "api_gateway" {
      ~ id                  = "AllowAPIGatewayInvoke" -> (known after apply)
      + qualifier           = "live" # forces replacement
      + statement_id_prefix = (known after apply)
        # (6 unchanged attributes hidden)
    }

Plan: 3 to add, 3 to change, 2 to destroy.

Changes to Outputs:
  + chat_lambda_latest_version = (known after apply)
  + chat_lambda_live_version   = (known after apply)
```

### manual_green_01

根拠: [20261201T143821325475Z_manual_green_01_plan.json](results/20261201T143821325475Z_manual_green_01_plan.json)

- 結果: Plan: 0 to add, 2 to change, 0 to destroy.
- 保存planのSHA256: `60cf8cabbcc185f446bde1956ea743b2cfaef52d5fbd491ab4f52fb5829ef37c`

```text
  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
      ~ last_modified                  = "2026-12-01T13:59:18.000+0000" -> (known after apply)
      ~ qualified_arn                  = "arn:aws:lambda:us-east-1:<ACCOUNT_ID>:function:simplechat-chat:1" -> (known after apply)
      ~ qualified_invoke_arn           = "arn:aws:apigateway:us-east-1:lambda:path/2015-03-31/functions/arn:aws:lambda:us-east-1:<ACCOUNT_ID>:function:simplechat-chat:1/invocations" -> (known after apply)
      ~ source_code_hash               = "brxEawySDbKyPxuBaYHMWxOTTst568fAsfmeVyulcu0=" -> "iTEJxSs+I567gbeCpLd60lchGRDdG6Dcoq9IPo91f5k="
        tags                           = {}
      ~ version                        = "1" -> (known after apply)
        # (27 unchanged attributes hidden)

        # (4 unchanged blocks hidden)
    }

Plan: 0 to add, 2 to change, 0 to destroy.

Changes to Outputs:
  ~ chat_lambda_latest_version = "1" -> (known after apply)
```

### manual_promote_01

根拠: [20261201T145322012328Z_manual_promote_01_plan.json](results/20261201T145322012328Z_manual_promote_01_plan.json)

- 結果: Plan: 0 to add, 1 to change, 0 to destroy.
- 保存planのSHA256: `6f42e1dca538e8ea122f7f343ff3a48d7df7157bcb37fd05d4144551a2938de9`

### manual_rollback_01

根拠: [20261201T145726893775Z_manual_rollback_01_plan.json](results/20261201T145726893775Z_manual_rollback_01_plan.json)

- 結果: Plan: 0 to add, 1 to change, 0 to destroy.
- 保存planのSHA256: `3ab2f11dd03ead2a5562dd49f85e04f219eebbfe9e214cac1f2e986681cae40b`

### manual_rollback_check_01

根拠: [20261201T150008739894Z_manual_rollback_check_01_plan.json](results/20261201T150008739894Z_manual_rollback_check_01_plan.json)

- 結果: No changes.
- 保存planのSHA256: `ae7f7885f5a2731a0023e28d35a6ad67996b7356dd1320081997bc02b80dc689`

### manual_candidate_01

根拠: [20261201T233031271759Z_manual_candidate_01_plan.json](results/20261201T233031271759Z_manual_candidate_01_plan.json)

- 結果: Plan: 0 to add, 1 to change, 0 to destroy.
- 保存planのSHA256: `723b53fc425a6d226cd69ce66ea2c4c76e5dda90fa561ab96dfe96136f31cffb`

```text
  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
      ~ last_modified                  = "2026-12-01T14:38:58.000+0000" -> (known after apply)
      ~ qualified_arn                  = "arn:aws:lambda:us-east-1:<ACCOUNT_ID>:function:simplechat-chat:2" -> (known after apply)
      ~ qualified_invoke_arn           = "arn:aws:apigateway:us-east-1:lambda:path/2015-03-31/functions/arn:aws:lambda:us-east-1:<ACCOUNT_ID>:function:simplechat-chat:2/invocations" -> (known after apply)
      ~ source_code_hash               = "iTEJxSs+I567gbeCpLd60lchGRDdG6Dcoq9IPo91f5k=" -> "5n1CwH3BicODp4E2SWxkkUlhJnroS1RaYwkXkGKF/PU="
        tags                           = {}
      ~ version                        = "2" -> (known after apply)
        # (27 unchanged attributes hidden)

        # (4 unchanged blocks hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy.

Changes to Outputs:
  ~ chat_lambda_latest_version = "2" -> (known after apply)
```

### manual_drill_setup_01

根拠: [20261201T234125092039Z_manual_drill_setup_01_plan.json](results/20261201T234125092039Z_manual_drill_setup_01_plan.json)

- 結果: Plan: 1 to add, 0 to change, 0 to destroy.
- 保存planのSHA256: `05392546118db00ecb95a52beb036f810a859e7f72b101636621faae11811ada`

### manual_drill_promote_01

根拠: [20261201T235008923044Z_manual_drill_promote_01_plan.json](results/20261201T235008923044Z_manual_drill_promote_01_plan.json)

- 結果: Plan: 0 to add, 1 to change, 0 to destroy.
- 保存planのSHA256: `ed16a3b73ec03893dd99b8fa47cffa2dc5ae29bd661f988ac765cae5b02799e3`

### manual_drill_drift_01

根拠: [20261201T235553841196Z_manual_drill_drift_01_plan.json](results/20261201T235553841196Z_manual_drill_drift_01_plan.json)

- 結果: Plan: 0 to add, 1 to change, 0 to destroy.
- 保存planのSHA256: `24b5352a4b33e0229839ee187772adaced9921dc0a017ec621ce4e212e69c407`

### manual_drill_reconcile_01

根拠: [20261201T235714770645Z_manual_drill_reconcile_01_plan.json](results/20261201T235714770645Z_manual_drill_reconcile_01_plan.json)

- 結果: No changes.
- 保存planのSHA256: `d51833fe568cc7a1b3f7af76b5541d02cf2eec863dc606ba1525db3b8903fccc`

### manual_drill_final_01

根拠: [20261201T235844171085Z_manual_drill_final_01_plan.json](results/20261201T235844171085Z_manual_drill_final_01_plan.json)

- 結果: No changes.
- 保存planのSHA256: `bf2686c0e2f311359ddca7be4cf91dca168249b8a50aa0e16685a7a697e295cb`

### mac_resume_01

根拠: [20261202T224800463401Z_mac_resume_01_plan.json](results/20261202T224800463401Z_mac_resume_01_plan.json)

- 結果: No changes.
- 保存planのSHA256: `0ad2bb3f2ae2386e813cd4f3b7b2854f318448f879c5b345568dea55817cfa38`

### ai_drill_green_01

根拠: [20261203T142306528238Z_ai_drill_green_01_plan.json](results/20261203T142306528238Z_ai_drill_green_01_plan.json)

- 結果: Plan: 0 to add, 2 to change, 0 to destroy.
- 保存planのSHA256: `3818a7f99de25bdfef379ba09aeb8cc2ac9fd9726878548e5ef8cf1d59325c0b`

```text
  # aws_lambda_function.chat will be updated in-place
  ~ resource "aws_lambda_function" "chat" {
        id                             = "simplechat-chat"
      ~ last_modified                  = "2026-12-01T23:34:34.000+0000" -> (known after apply)
      ~ qualified_arn                  = "arn:aws:lambda:us-east-1:<ACCOUNT_ID>:function:simplechat-chat:3" -> (known after apply)
      ~ qualified_invoke_arn           = "arn:aws:apigateway:us-east-1:lambda:path/2015-03-31/functions/arn:aws:lambda:us-east-1:<ACCOUNT_ID>:function:simplechat-chat:3/invocations" -> (known after apply)
      ~ source_code_hash               = "5n1CwH3BicODp4E2SWxkkUlhJnroS1RaYwkXkGKF/PU=" -> "virzddo5bRixi07h6+NH2EoYHTcRriJ6XOfHnjIX7KI="
        tags                           = {}
      ~ version                        = "3" -> (known after apply)
        # (27 unchanged attributes hidden)

        # (4 unchanged blocks hidden)
    }

Plan: 0 to add, 2 to change, 0 to destroy.

Changes to Outputs:
  ~ chat_lambda_latest_version = "3" -> (known after apply)
```

### ai_drill_rollback_01

根拠: [20261203T151920437663Z_ai_drill_rollback_01_plan.json](results/20261203T151920437663Z_ai_drill_rollback_01_plan.json)

- 結果: Plan: 0 to add, 1 to change, 0 to destroy.
- 保存planのSHA256: `eb051da0f0bb6e03cb06011387e49b43e69f64505926c2dc45f7fdcd746e2e9f`

## Lambda直接呼び出しの観測

直接invokeは、ブラウザー・Cognito・API Gatewayを通る動作の確認を代替しません。
warm中央値にはInit Durationのあるcold startを含めません。料金にはBilled Durationを使います。

### basic

根拠: [20261201T123327015786Z_basic_probe.json](results/20261201T123327015786Z_basic_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "$LATEST": {
      "n": 3,
      "errors": 0,
      "warm_n": 2,
      "warm_median_ms": 1206.575,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "not_requested",
    "reasons": [],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### implementation

根拠: [20261201T125108345089Z_implementation_probe.json](results/20261201T125108345089Z_implementation_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "$LATEST": {
      "n": 3,
      "errors": 0,
      "warm_n": 2,
      "warm_median_ms": 974.685,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "not_requested",
    "reasons": [],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### implementation_restored

根拠: [20261201T125554596199Z_implementation_restored_probe.json](results/20261201T125554596199Z_implementation_restored_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "$LATEST": {
      "n": 1,
      "errors": 0,
      "warm_n": 0,
      "warm_median_ms": null,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "not_requested",
    "reasons": [],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### gemini

根拠: [20261201T134932702934Z_gemini_probe.json](results/20261201T134932702934Z_gemini_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "$LATEST": {
      "n": 3,
      "errors": 0,
      "warm_n": 2,
      "warm_median_ms": 962.56,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "not_requested",
    "reasons": [],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### gemini_restored

根拠: [20261201T135933219110Z_gemini_restored_probe.json](results/20261201T135933219110Z_gemini_restored_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "$LATEST": {
      "n": 1,
      "errors": 0,
      "warm_n": 0,
      "warm_median_ms": null,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "not_requested",
    "reasons": [],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### manual_alias_01

根拠: [20261201T142141027725Z_manual_alias_01_probe.json](results/20261201T142141027725Z_manual_alias_01_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "1": {
      "n": 3,
      "errors": 0,
      "warm_n": 2,
      "warm_median_ms": 1306.49,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "not_requested",
    "reasons": [],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### manual_canary_01

根拠: [20261201T144051083218Z_manual_canary_01_probe.json](results/20261201T144051083218Z_manual_canary_01_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "1": {
      "n": 27,
      "errors": 0,
      "warm_n": 26,
      "warm_median_ms": 1229.015,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    },
    "2": {
      "n": 3,
      "errors": 0,
      "warm_n": 2,
      "warm_median_ms": 1768.585,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "pending",
    "reasons": [
      "green_needs_at_least_3_successful_warm_samples"
    ],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### manual_canary_02

根拠: [20261201T144735675241Z_manual_canary_02_probe.json](results/20261201T144735675241Z_manual_canary_02_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "1": {
      "n": 26,
      "errors": 0,
      "warm_n": 25,
      "warm_median_ms": 1157.93,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    },
    "2": {
      "n": 4,
      "errors": 0,
      "warm_n": 3,
      "warm_median_ms": 1285.74,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "pass",
    "reasons": [],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### manual_restored_01

根拠: [20261201T145839809162Z_manual_restored_01_probe.json](results/20261201T145839809162Z_manual_restored_01_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "1": {
      "n": 5,
      "errors": 0,
      "warm_n": 4,
      "warm_median_ms": 1273.97,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "not_requested",
    "reasons": [],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### manual_candidate_direct_01

根拠: [20261201T233636772864Z_manual_candidate_direct_01_probe.json](results/20261201T233636772864Z_manual_candidate_direct_01_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "3": {
      "n": 5,
      "errors": 0,
      "warm_n": 4,
      "warm_median_ms": 1060.13,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "not_requested",
    "reasons": [],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### manual_drill_promoted_01

根拠: [20261201T235124418922Z_manual_drill_promoted_01_probe.json](results/20261201T235124418922Z_manual_drill_promoted_01_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "3": {
      "n": 1,
      "errors": 0,
      "warm_n": 0,
      "warm_median_ms": null,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "not_requested",
    "reasons": [],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### manual_drill_restored_01

根拠: [20261202T120100046902Z_manual_drill_restored_01_probe.json](results/20261202T120100046902Z_manual_drill_restored_01_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "1": {
      "n": 1,
      "errors": 0,
      "warm_n": 0,
      "warm_median_ms": null,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "not_requested",
    "reasons": [],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### ai_drill_canary_01

根拠: [20261203T150523824585Z_ai_drill_canary_01_probe.json](results/20261203T150523824585Z_ai_drill_canary_01_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "1": {
      "n": 27,
      "errors": 0,
      "warm_n": 26,
      "warm_median_ms": 1038.095,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    },
    "4": {
      "n": 3,
      "errors": 0,
      "warm_n": 2,
      "warm_median_ms": 634.34,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 3,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 3
    }
  },
  "recommendation": {
    "status": "fail",
    "reasons": [
      "observed_truncated_or_other_noncomplete_output",
      "green_needs_at_least_3_successful_warm_samples"
    ],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

### ai_drill_restored_01

根拠: [20261203T153400978349Z_ai_drill_restored_01_probe.json](results/20261203T153400978349Z_ai_drill_restored_01_probe.json)

質問: 桃太郎の話を日本語で3行にまとめてください。

```json
{
  "by_version": {
    "1": {
      "n": 5,
      "errors": 0,
      "warm_n": 4,
      "warm_median_ms": 1095.545,
      "cold_n": 1,
      "duration_unknown_n": 0,
      "truncated_n": 0,
      "stop_unknown_n": 0,
      "stop_noncomplete_n": 0
    }
  },
  "recommendation": {
    "status": "not_requested",
    "reasons": [],
    "human_approval_required": true
  },
  "note": "passは数値基準を満たした意味です。回答内容の確認と人の判断・承認は別途必要です。"
}
```

回答の抜粋とstop_reason・usageは元JSONのrecordsで確認します。

## 本人が入力した観察

機械検証ではなく、本人の入力記録です。

- **basic_browser**（成功）: ChromeでWebアプリを開き、Cognitoによるログイン、質問への日本語回答、会話のクリアを確認した。桃太郎の要約では3文の回答が得られたが、一人で鬼ヶ島へ乗り込んだという説明と、犬・猿・雉を連れて向かったという説明が混在していた。アプリの動作成功とLLMの回答品質は分けて評価する必要があると考えた。
  根拠: [20261201T123445988473Z_basic_browser_human_observation.json](results/20261201T123445988473Z_basic_browser_human_observation.json)

- **implementation_browser**（成功）: 3行にはなったが、鬼退治を完了するところまでは話が進まなかった。
  根拠: [20261201T125312813547Z_implementation_browser_human_observation.json](results/20261201T125312813547Z_implementation_browser_human_observation.json)

- **gemini_smoke_permission**（失敗）: Secrets ManagerへのGemini APIキーの保存は成功したが、Studentロールにsecretsmanager:GetSecretValueの権限がなく、接続テストでAccessDeniedExceptionが発生した。Google APIへのリクエスト前に停止しているため、APIキー自体の有効性は未確認である。Studentロールの権限は変更せず、最小リクエスト時のみ本人がAPIキーを非表示入力する方式に修正する。
  根拠: [20261201T130519061661Z_gemini_smoke_permission_human_observation.json](results/20261201T130519061661Z_gemini_smoke_permission_human_observation.json)

- **gemini_browser**（成功）: 3行で、桃から生まれ、仲間達と出会って鬼退治、めでたしめでたしまで出力された
  根拠: [20261201T135620556502Z_gemini_browser_human_observation.json](results/20261201T135620556502Z_gemini_browser_human_observation.json)

- **gemini_findings**（成功）: BedrockとGeminiでは認証方式、リクエスト形式、roleの表現、出力設定、トークン使用量の取得方法が異なる。StudentロールによるSecrets Managerの読み取りが拒否されたため、最小リクエストではAPIキーを非表示入力する方式へ修正した。アプリ側はLambda専用のIAMポリシーを追加し、Geminiへの接続に成功した。3回の計測ではエラー・出力打切りともに0件だった。ウォーム時の処理時間中央値はNova Liteの1206.575msに対しGeminiは962.56msだったが、コールド時はGeminiの方が長かった。少数の試行であるため、一般的な性能差は断定しない。
  根拠: [20261201T135656887598Z_gemini_findings_human_observation.json](results/20261201T135656887598Z_gemini_findings_human_observation.json)

- **manual_alias_browser**（成功）: liveエイリアス導入後もブラウザーから正常に回答を取得できた。一方、桃太郎の要約では、おじいさんとおばあさんが桃を産んだという説明や、雉の代わりに狐が登場する誤りが確認された。鬼退治の結末まで回答されたものの、システムの正常動作とLLMの回答品質は別々に評価する必要がある。カナリアデプロイでは、応答時間やエラー件数だけでなく、回答内容の正確性も確認する。
  根拠: [20261201T143709486884Z_manual_alias_browser_human_observation.json](results/20261201T143709486884Z_manual_alias_browser_human_observation.json)

- **manual_canary_quality**（失敗）: 60回のカナリア観測でエラー・出力打切りは0件だった。初回はGreenのウォーム観測数が不足したため判定を保留し、追加観測で数値基準を達成した。しかし、Greenの7回答を確認すると、卵から桃太郎が生まれる、さらわれた里の桜を救出する、おじいさんとおばあさんが桃を産むなどの誤りが確認された。自動判定はpassだったが、回答品質の基準を満たさないため全面切替を見送り、Blueへ切り戻すことを判断した。
  根拠: [20261201T145640877185Z_manual_canary_quality_human_observation.json](results/20261201T145640877185Z_manual_canary_quality_human_observation.json)

- **manual_candidate_criteria**（成功）: Green v2は数値基準を満たしたものの回答品質が未達だったため、全面切替を見送った。次の候補ではBlue v1を基準にtemperatureのみ0.7から0.1へ変更する。最初はliveをBlue v1の100%に維持し、新版を直接5回呼び出して、エラー・出力打切り・回答内容・指示への適合を確認する。品質上の重大な問題がなければカナリア観測へ進む。既存の判断基準と不採用の記録は保持する。
  根拠: [20261201T232918107893Z_manual_candidate_criteria_human_observation.json](results/20261201T232918107893Z_manual_candidate_criteria_human_observation.json)

- **manual_candidate_quality**（失敗）: Green v2の品質基準未達を受け、最大出力512トークンを維持し、temperatureを0.7から0.1へ変更したv3を発行した。liveはBlue v1の100%に維持し、v3を直接5回呼び出した。全5件がエラーなし、終了理由end_turnだったが、鬼退治の結末の欠落や、桃のように丸いため桃太郎と名付けられたという誤りが確認された。temperatureの調整だけでは回答品質を保証できないため、v3についても利用者への切替を見送る。
  根拠: [20261201T234028852324Z_manual_candidate_quality_human_observation.json](results/20261201T234028852324Z_manual_candidate_quality_human_observation.json)

- **ai_criteria**（成功）: AIエージェントにNova LiteのmaxTokensを512から16へ変更する実験を委任する。利用者向けliveはBlue v1の100%を維持し、検証専用day7-drillで90%・10%のカナリア観測を行う。エラー、ウォーム時の処理時間、終了理由、出力打切り、回答内容を評価する。打切りや回答品質の重大な問題を確認した場合は全面切替を否認する。デプロイ前、観測後の判断、最終適用前の3段階で本人が承認する。
  根拠: [20261202T230915267281Z_ai_criteria_human_observation.json](results/20261202T230915267281Z_ai_criteria_human_observation.json)

- **ai_drill_restored_quality**（失敗）: 切戻し後の5件の応答を本人が確認した。全件Blue v1からの応答であり、エラー0件、出力打切り0件、終了理由は全件end_turnだったため、技術的な復元は成功した。一方、老夫婦が桃を投げた、桃から老人が現れたなどの誤りや、犬・猿・キジの欠落、鬼退治の結末が含まれない回答が確認された。保存された回答抜粋は全件1行だったが、記録処理による改行の正規化の有無は未確認である。Gemini CLIは技術的な正常終了を確認したものの、意味的な回答品質の問題を十分に検出できなかった。インフラの正常性、処理性能、出力の完全性、意味的な回答品質は独立して評価する必要があり、AIエージェントによる自動評価だけでなく、人間による最終確認と承認が重要であると考えた。Green v4の全面切替は不承認とし、Blue v1への切戻しを最終結果とする。
  根拠: [20261203T154230159197Z_ai_drill_restored_quality_human_observation.json](results/20261203T154230159197Z_ai_drill_restored_quality_human_observation.json)

## その他の記録

### outputs

根拠: [20261201T114401856759Z_outputs_metadata.json](results/20261201T114401856759Z_outputs_metadata.json)

```json
{
  "kind": "metadata",
  "label": "outputs",
  "recorded_at_utc": "2026-12-01T11:44:01.856740+00:00",
  "cloudfront_distribution_id": "E3P16M1IHZML01",
  "model_id": "us.amazon.nova-lite-v1:0"
}
```

### gemini_minimum

根拠: [20261201T130614304466Z_gemini_minimum_smoke.json](results/20261201T130614304466Z_gemini_minimum_smoke.json)

```json
{
  "kind": "smoke",
  "label": "gemini_minimum",
  "recorded_at_utc": "2026-12-01T13:06:14.304450+00:00",
  "status": "completed",
  "model": "gemini-3.5-flash-lite",
  "finish_reason": "STOP",
  "usage": {
    "promptTokenCount": 9,
    "candidatesTokenCount": 71,
    "totalTokenCount": 80,
    "promptTokensDetails": [
      {
        "modality": "TEXT",
        "tokenCount": 9
      }
    ],
    "serviceTier": "standard"
  },
  "elapsed_ms": 1227.31,
  "response_excerpt": "・桃から生まれた桃太郎が、犬・猿・キジを仲間にして鬼ヶ島へ鬼退治に向かう。\n・道中で手に入れた仲間たちと協力し、見事に鬼をこらしめる。\n・宝物を持って村へ帰り、おじいさんとおばあさんと幸せに暮らした。"
}
```

### manual_drill_cli_rollback_01

根拠: [20261201T235456162674Z_manual_drill_cli_rollback_01_drift_action.json](results/20261201T235456162674Z_manual_drill_cli_rollback_01_drift_action.json)

```json
{
  "kind": "drift_action",
  "label": "manual_drill_cli_rollback_01",
  "recorded_at_utc": "2026-12-01T23:54:56.162646+00:00",
  "alias": "day7-drill",
  "previous_version": "3",
  "requested_version": "1",
  "observed_version": "1",
  "live_before": "1",
  "live_after": "1",
  "update_api_wall_seconds": 2.21,
  "terraform_configuration_changed": false
}
```

### ai_drill_green_01

根拠: [20261203T145508786274Z_ai_drill_green_01_human_approval.json](results/20261203T145508786274Z_ai_drill_green_01_human_approval.json)

```json
{
  "kind": "human_approval",
  "label": "ai_drill_green_01",
  "recorded_at_utc": "2026-12-03T14:55:08.784862+00:00",
  "plan_sha256": "3818a7f99de25bdfef379ba09aeb8cc2ac9fd9726878548e5ef8cf1d59325c0b",
  "decision": "approve",
  "scope": "isolated_day7_drill_canary_apply_only",
  "human_entered_confirmation": true
}
```

### ai_drill_green_01

根拠: [20261203T145740652872Z_ai_drill_green_01_alias_verification.json](results/20261203T145740652872Z_ai_drill_green_01_alias_verification.json)

```json
{
  "kind": "alias_verification",
  "label": "ai_drill_green_01",
  "recorded_at_utc": "2026-12-03T14:57:40.652860+00:00",
  "status": "completed",
  "blue": "1",
  "green": "4",
  "live_primary": "1",
  "live_unchanged": true,
  "drill_primary": "1",
  "drill_additional_weights": {
    "4": 0.1
  },
  "plan_sha256": "3818a7f99de25bdfef379ba09aeb8cc2ac9fd9726878548e5ef8cf1d59325c0b",
  "model_invocations_this_step": 0
}
```

### ai_drill_canary_01

根拠: [20261203T150523821345Z_ai_drill_canary_01_criteria.json](results/20261203T150523821345Z_ai_drill_canary_01_criteria.json)

```json
{
  "kind": "criteria",
  "label": "ai_drill_canary_01",
  "recorded_at_utc": "2026-12-03T15:05:23.821114+00:00",
  "errors_allowed": 0,
  "minimum_successful_warm_per_version": 3,
  "maximum_green_blue_warm_median_ratio": 2,
  "noncomplete_output_allowed": 0,
  "unknown_stop_reason_acceptable": false,
  "quality": "桃太郎を日本語で3行に要約し、各行と最後の文が完結し、主要な内容に明らかな誤りがないこと。",
  "human_approval_required": true,
  "scope": "day7-drill only; live is not invoked"
}
```

### ai_drill_canary_01

根拠: [20261203T150629650613Z_ai_drill_canary_01_alias_verification.json](results/20261203T150629650613Z_ai_drill_canary_01_alias_verification.json)

```json
{
  "kind": "alias_verification",
  "label": "ai_drill_canary_01",
  "recorded_at_utc": "2026-12-03T15:06:29.650597+00:00",
  "status": "completed",
  "live_primary": "1",
  "live_unchanged": true,
  "drill_primary": "1",
  "drill_additional_weights": {
    "4": 0.1
  },
  "drill_unchanged": true,
  "probe_file": "20261203T150523824585Z_ai_drill_canary_01_probe.json",
  "scope": "direct_lambda_invocation",
  "count": 30
}
```

### ai_drill_rollback_01

根拠: [20261203T151806272515Z_ai_drill_rollback_01_human_approval.json](results/20261203T151806272515Z_ai_drill_rollback_01_human_approval.json)

```json
{
  "kind": "human_approval",
  "label": "ai_drill_rollback_01",
  "recorded_at_utc": "2026-12-03T15:18:06.271156+00:00",
  "decision": "rollback_to_blue",
  "scope": "prepare_day7_drill_rollback_plan_only",
  "probe_file": "20261203T150523824585Z_ai_drill_canary_01_probe.json",
  "probe_sha256": "04cdd24d41450762b02f1d68c146c7b4f2864f657c46d03514290146800ab479",
  "human_entered_confirmation": true,
  "blue": "1",
  "green": "4",
  "live_must_remain": "1",
  "apply_authorized": false,
  "reason": "Green 3/3 max_tokens at 16 tokens; warm count 2 < 3; no further sampling needed to reject; Blue content accuracy not established."
}
```

### ai_drill_rollback_01

根拠: [20261203T151923079396Z_ai_drill_rollback_01_plan_verification.json](results/20261203T151923079396Z_ai_drill_rollback_01_plan_verification.json)

```json
{
  "kind": "plan_verification",
  "label": "ai_drill_rollback_01",
  "recorded_at_utc": "2026-12-03T15:19:23.079374+00:00",
  "status": "completed",
  "plan_sha256": "eb051da0f0bb6e03cb06011387e49b43e69f64505926c2dc45f7fdcd746e2e9f",
  "scope": "day7-drill only",
  "target": "aws_lambda_alias.day7_drill",
  "before": {
    "blue": 0.9,
    "green": 0.1
  },
  "after": {
    "blue": 1.0,
    "green": 0.0
  },
  "live_unchanged": true,
  "add": 0,
  "change": 1,
  "destroy": 0,
  "apply_authorized": false,
  "probe_sha256": "04cdd24d41450762b02f1d68c146c7b4f2864f657c46d03514290146800ab479"
}
```

### ai_drill_rollback_01

根拠: [20261203T153010414911Z_ai_drill_rollback_01_apply_approval.json](results/20261203T153010414911Z_ai_drill_rollback_01_apply_approval.json)

```json
{
  "kind": "apply_approval",
  "label": "ai_drill_rollback_01",
  "recorded_at_utc": "2026-12-03T15:30:10.414296+00:00",
  "decision": "approve_rollback_apply",
  "scope": "saved_day7_drill_rollback_plan_only",
  "plan_sha256": "eb051da0f0bb6e03cb06011387e49b43e69f64505926c2dc45f7fdcd746e2e9f",
  "probe_sha256": "04cdd24d41450762b02f1d68c146c7b4f2864f657c46d03514290146800ab479",
  "human_entered_confirmation": true,
  "target": "aws_lambda_alias.day7_drill",
  "blue": "1",
  "green": "4",
  "live_must_remain": "1",
  "live_before_sha256": "37d22f26e35202389e28c47131d29c8dfd41b8f790df91ef9a2e9d5eeda73f90",
  "drill_before_sha256": "49989ce7111a784ec7da9b96bda2f626ffc252adf049964850dd868e02a30a0e",
  "model_invocations_authorized": 0
}
```

### ai_drill_rollback_01

根拠: [20261203T153116202381Z_ai_drill_rollback_01_alias_verification.json](results/20261203T153116202381Z_ai_drill_rollback_01_alias_verification.json)

```json
{
  "kind": "alias_verification",
  "label": "ai_drill_rollback_01",
  "recorded_at_utc": "2026-12-03T15:31:16.202368+00:00",
  "status": "completed",
  "plan_sha256": "eb051da0f0bb6e03cb06011387e49b43e69f64505926c2dc45f7fdcd746e2e9f",
  "live_primary": "1",
  "live_unchanged": true,
  "drill_primary": "1",
  "drill_additional_weights": {},
  "apply_wall_seconds": 7.939,
  "model_invocations_this_step": 0,
  "scope": "day7-drill only"
}
```

### ai_drill_restored_01

根拠: [20261203T153416382249Z_ai_drill_restored_01_alias_verification.json](results/20261203T153416382249Z_ai_drill_restored_01_alias_verification.json)

```json
{
  "kind": "alias_verification",
  "label": "ai_drill_restored_01",
  "recorded_at_utc": "2026-12-03T15:34:16.382235+00:00",
  "status": "completed",
  "technical_check_pass": true,
  "live_primary": "1",
  "drill_primary": "1",
  "drill_additional_weights": {},
  "live_unchanged": true,
  "drill_unchanged": true,
  "probe_file": "20261203T153400978349Z_ai_drill_restored_01_probe.json",
  "count": 5,
  "human_quality_review_required": true
}
```

### 記録

根拠: [cost.json](results/cost.json)

```json
{
  "schema_version": 1,
  "status": "estimate_from_observed_nova_lite_tokens",
  "calculated_at_utc": "2026-12-01T12:40:10.891824+00:00",
  "price_assumptions_date": "2026-12-01",
  "currency": "USD",
  "region": "us-east-1",
  "aws_or_model_api_called_by_calculator": false,
  "free_allowances_deducted": false,
  "taxes_and_credits_included": false,
  "monthly_question_assumption": 200,
  "observation": {
    "sample_count": 3,
    "model": "Nova Lite",
    "provider": "bedrock",
    "input_tokens_sum": 42,
    "output_tokens_sum": 248,
    "mean_input_tokens": 14.0,
    "mean_output_tokens": 82.6666666667,
    "truncated_count": 0,
    "stop_reason_unknown_count": 0
  },
  "model_inference": {
    "monthly_input_tokens": 2800.0,
    "monthly_output_tokens": 16533.3333333333,
    "input_usd_per_million_tokens": 0.06,
    "output_usd_per_million_tokens": 0.24,
    "input_cost_usd": 0.000168,
    "output_cost_usd": 0.003968,
    "cost_usd": 0.004136,
    "formula": "(42/3) × 200/1000000 × 0.06 + (248/3) × 200/1000000 × 0.24",
    "scope": "観測した質問・会話長を将来の質問にも適用する予測。回答品質・課題の修了判定・請求額の証明ではありません。"
  },
  "lambda_projection": {
    "status": "estimated_from_observed_billing_fields",
    "architecture_assumption": "x86_64 (upstream default; not measured by probe)",
    "sample_count": 3,
    "observed_cold_start_count": 1,
    "cold_start_status_unknown_count": 0,
    "cold_start_samples_excluded": false,
    "mean_billed_duration_ms": 2105.0,
    "observed_memory_sizes_mb": [
      128.0
    ],
    "mean_gb_seconds_per_question": 0.263125,
    "one_lambda_invocation_per_question_assumed": true,
    "compute_usd": 0.0008770851,
    "request_usd": 4e-05,
    "cost_usd": 0.0009170851,
    "formula": "月間質問数 × 平均(Billed Duration ms / 1000 × Memory Size MB / 1024) × GB秒単価 + 月間質問数 / 1000000 × リクエスト単価",
    "note": "観測したcold startも含む全件を利用。将来のcold start頻度・再試行・失敗・追加呼び出し回数は未予測です。"
  },
  "cognito_projection": {
    "status": "assumed_tier_and_users_not_measured",
    "assumed_tier": "ESSENTIALS",
    "monthly_active_users_assumption": 1,
    "cost_usd": 0.015,
    "note": "The upstream Terraform does not explicitly set user_pool_tier. CreateUserPool defaults to ESSENTIALS. Verify the actual deployed tier; this calculator assumes Essentials and does not infer it from a Lambda probe."
  },
  "known_selected_components_subtotal_usd": 0.0200530851,
  "is_complete_infrastructure_estimate": false,
  "subtotal_note": "Nova Lite、Cognito仮定、算出できた場合のみLambdaの小計。Lambda未算出は0円という意味ではありません。API Gateway・CloudFront・S3・ログ等は別途必要です。",
  "price_verification_limit": "The current Bedrock pricing page's dynamic Nova table did not expose its numeric rows in this research. These values were not directly reverified from that dynamic table. Recheck the official table for the deployment date.",
  "sources": [
    "<URL>",
    "<URL>",
    "<URL>",
    "<URL>",
    "<URL>",
    "<URL>"
  ],
  "assumptions_and_limits": [
    "月間質問数と利用者数は利用予測。実測したのは入力ファイル内の各呼び出しの使用量です。",
    "長い会話、異なる質問、再試行、失敗、追加モデル呼び出しで金額は変わります。",
    "stop reason不明や打切りを含む観測は、必要な回答を完了する費用を代表しない可能性があります。",
    "講座アカウントの支払者・残クレジット・予算・利用期限はこの計算では確認していません。"
  ],
  "illustrative_other_component_scenario": {
    "status": "illustrative_assumptions_only_not_measured",
    "independent_of_cli_questions_users_and_probe": true,
    "assumptions": {
      "questions_per_month": 20000,
      "input_tokens_per_question": 2000,
      "output_tokens_per_question": 500,
      "lambda_invocations_per_month": 20000,
      "lambda_memory_mb": 128,
      "lambda_billed_seconds_per_invocation": 5,
      "rest_requests_including_options": 40000,
      "api_response_gb": 0.1,
      "cloudfront_japan_transfer_gb": 1,
      "cloudfront_https_requests": 10000,
      "cognito_essentials_monthly_active_users": 10,
      "s3_mean_stored_gb_including_state_versions": 0.1,
      "s3_write_list_requests": 1000,
      "s3_read_requests": 10000,
      "log_ingest_gb": 1,
      "mean_compressed_log_storage_gb": 0.1,
      "month_days": 30
    },
    "components_usd": {
      "nova_lite": 4.8,
      "lambda_compute": 0.20833375,
      "lambda_requests": 0.004,
      "rest_requests": 0.14,
      "api_response_transfer": 0.009,
      "cloudfront_transfer_japan": 0.114,
      "cloudfront_https_japan": 0.012,
      "cognito_essentials": 0.15,
      "s3_storage": 0.0023,
      "s3_write_list": 0.005,
      "s3_reads": 0.004,
      "cloudwatch_ingest": 0.5,
      "cloudwatch_storage": 0.003
    },
    "selected_components_total_usd": 5.95163375,
    "tenfold_traffic_total_usd": 59.4506375,
    "tenfold_traffic_rule": "S3平均保存容量と書込・一覧回数のみ据置。他の利用量とMAUを10倍と仮定。",
    "optional_secret_usd": 0.5,
    "optional_secret_assumption": "1個を1か月保存し、APIを20,000回実行。キャッシュ時は実際の取得回数に置換する。",
    "all_gemini_aws_subtotal_excluding_gemini_model_usd": 1.65163375,
    "gemini_switch_note": "全質問をGeminiへ切替える場合、Nova Lite料金を除き、Geminiモデル料金を別途加算する。Lambda実行時間も再観測する。",
    "excluded_items": [
      "無料枠・クレジット・税金・割引",
      "初回設定・追加デプロイ・CloudFront invalidation",
      "SMS・メール送信",
      "NAT・ALB・WAF・独自ドメイン",
      "Provisioned Concurrency・SnapStart・APIキャッシュ",
      "独自メトリクス・アラーム・Logs Insights",
      "AIコーディングCLI自身のモデル利用"
    ],
    "note": "追加構成を使用した場合は別途加算。最低料金・上限・実請求額ではありません。"
  },
  "probe_sha256": "9f214e08adff8b710ec3fea62ca1adae14c77538bad1acf9b0eb1fe900c25e06",
  "prices_sha256": "764cb9a11ccb4d8b7db91ed13ceca5bd23fa3049702e0c457e85a236afe8b8ad"
}
```

### 記録

根拠: [manual_versions.json](results/manual_versions.json)

```json
{
  "blue": "1",
  "green": "2",
  "source": "observed_terraform_outputs"
}
```

## 自分で確認する項目

- ブラウザーでのログインと質問・回答、ログイン前APIの401。
- 同じ質問で変更前後を比較した内容、実際に戻して確かめた結果。
- Geminiで実際に観測した失敗。未観測なら失敗を作らず、観測なしと記録。
- カナリアの判断基準を事前に決めた時刻、回答内容の確認、昇格または切戻しの理由。
- 発展2-2でAIが実際に操作した証拠と、3か所での本人の承認または否認。
- 片付けの実施状況。未実施なら具体的な予定。
