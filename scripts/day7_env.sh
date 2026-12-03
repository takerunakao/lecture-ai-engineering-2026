#!/usr/bin/env bash
# リポジトリ直下で source scripts/day7_env.sh
# 再作成できるprovider/npmキャッシュだけを一時領域に置く。
export PATH="${HOME}/.local/bin:${PATH}"
export AWS_REGION=us-east-1
export AWS_DEFAULT_REGION=us-east-1
export AWS_PAGER=""
export TF_IN_AUTOMATION=1
DAY7_WORKSPACE_KEY="$(pwd | cksum | awk '{print $1}')"
export TF_DATA_DIR="${TMPDIR:-/tmp}/aie2026-day7-terraform-${DAY7_WORKSPACE_KEY}"
export npm_config_cache="${TMPDIR:-/tmp}/aie2026-day7-npm-${DAY7_WORKSPACE_KEY}"
mkdir -p "${TF_DATA_DIR}" "${npm_config_cache}"
chmod 700 "${TF_DATA_DIR}" "${npm_config_cache}"
unset DAY7_WORKSPACE_KEY
printf '%s\n' 'Day7のリージョンとキャッシュ保存先を設定しました。'
