#!/usr/bin/env python3
"""Day7 isolated AI exercise, approval gate 1. No apply or model invocations."""
import argparse
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import shlex
import sys

ROOT = Path(__file__).resolve().parents[1]
LABEL = 'ai_drill_green_01'
MODEL = 'us.amazon.nova-lite-v1:0'
FUNCTION = 'simplechat-chat'
PROMPT = '''Day7発展2-2、承認①まで。あなた自身がツールを実行する。
今回許可候補のコマンドは ./day7-step inspect と ./day7-step plan の2つだけ。
まず inspect を実行し、講座アカウント・Studentロール・live/day7-drillがv1であることを確認。
次に plan を実行。Blue v1の基準コードからmaxTokensのみ512→16の候補を作る。
現在の作業コードv3からはtemperatureも0.1→0.7へ戻す。liveはv1の100%を維持する。
day7-drillだけでBlue v1を90%、新しい公開版を10%にする計画を作る。
各コマンドは本人が今回限り承認する。別のシェルコマンド、ファイル読取・編集ツール、MCP、サブエージェントは使わない。
AWSの構成変更、apply、Lambda呼出し、Git操作、資格情報の読取や表示をしない。
秘密情報・私有ログ・実URLは要求しない。失敗や想定外の差分は報告して停止。再試行しない。
実行後、照合結果、変更内容、planのラベル・SHA256・対象・件数、live維持、未確認事項を報告し、承認①で停止。
計画は実測結果ではない。承認①を得る前にapplyしない。実行していないことは実行したと書かない。
'''

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def setup():
    require(ROOT == Path.home() / 'aie2026-day7', '想定した作業フォルダではありません。')
    require((ROOT / 'scripts/day7_workflow.py').is_file(), '既存のworkflowがありません。')
    workspace = Path.home() / 'aie2026-day7-agent'
    cli_home = Path.home() / 'aie2026-day7-agent-home'
    for p in (workspace, cli_home, ROOT / 'lectures/07/AI_AGENT_DRILL_PROMPT.md'):
        require(not p.exists() and not p.is_symlink(), '既存ファイルを保護するため停止: ' + p.name)
    os.umask(0o077)
    workspace.mkdir(mode=0o700)
    cli_home.mkdir(mode=0o700)
    settings_dir = cli_home / '.gemini'
    settings_dir.mkdir(mode=0o700)
    settings = {
        'general': {'defaultApprovalMode': 'default', 'enableAutoUpdate': False},
        'hooksConfig': {'enabled': False}, 'skills': {'enabled': False},
        'mcpServers': {},
        'tools': {'core': ['run_shell_command'], 'allowed': [],
                  'confirmationRequired': ['run_shell_command']},
        'security': {'disableYoloMode': True, 'disableAlwaysAllow': True,
                     'enablePermanentToolApproval': False},
    }
    (settings_dir / 'settings.json').write_text(json.dumps(settings, indent=2)+'\n')
    wrapper = workspace / 'day7-step'
    wrapper.write_text('#!/bin/bash\nset -eu\n'
        'if [[ $# -ne 1 || ( "$1" != inspect && "$1" != plan ) ]]; then\n'
        '  echo "Only inspect or plan is available at approval gate 1."; exit 2\nfi\n'
        f'cd {shlex.quote(str(ROOT))}\n'
        'source scripts/day7_env.sh\n'
        f'exec {shlex.quote(sys.executable)} scripts/day7_agent_drill.py "$1"\n')
    wrapper.chmod(0o700)
    (ROOT / 'lectures/07/AI_AGENT_DRILL_PROMPT.md').write_text(PROMPT, encoding='utf-8')
    print('Day7専用Gemini環境と承認①用の2操作を準備しました。')
    print('グローバルなGemini設定は変更していません。AWS操作なし。')

def load_one(directory, pattern):
    files = sorted(directory.glob(pattern))
    require(len(files) == 1, '必要な既存記録が1件に特定できません: ' + pattern)
    return json.loads(files[0].read_text(encoding='utf-8'))

def inspect(w):
    require(os.environ.get('AWS_PROFILE') == 'lecture-practical-ai-engineering', '講座用AWS_PROFILEではありません。')
    require((w.PRIVATE / 'config.json').is_file(), '私有設定がありません。')
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        w.identity(w.config()['account_id'])
        data = w.outputs()
    require(data.get('aws_region') == 'us-east-1' and data.get('model_id') == MODEL and data.get('chat_lambda_function_name') == FUNCTION, 'リージョン、モデル、関数が想定外です。')
    require(str(data.get('chat_lambda_live_version')) == '1' and str(data.get('chat_lambda_latest_version')) == '3', 'Terraform出力のバージョンが想定外です。')
    for name in ('live', 'day7-drill'):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            alias = w.aws('lambda', 'get-alias', '--function-name', FUNCTION, '--name', name)
        require(alias.get('FunctionVersion') == '1' and not (alias.get('RoutingConfig') or {}).get('AdditionalVersionWeights'), name+' がBlue v1 100%ではありません。')
    record = load_one(w.RESULTS, '*_mac_resume_01_plan.json')
    require(record.get('summary') == 'No changes.' and record.get('changes') == [], 'Mac移行時の差分なし記録を確認できません。')
    probe = load_one(w.RESULTS, '*_manual_drill_restored_01_probe.json')
    rows = probe.get('records', [])
    require(len(rows)==1 and str(rows[0].get('version'))=='1' and rows[0].get('error') is False, '切戻し後の実測記録を確認できません。')
    print('講座アカウント・Studentロール一致 / us-east-1 / '+MODEL)
    print('live: v1 100% / day7-drill: v1 100% / 最新公開版: v3')
    print('Mac移行時のNo changesと、検証エイリアス復元後のv1応答記録を確認。')
    print('今回のinspectではモデルを呼び出していません。')

def plan(w):
    inspect(w)
    require(not list(w.RESULTS.glob('*_'+LABEL+'_plan.json')) and not (w.PRIVATE/'plans'/(LABEL+'.tfplan')).exists(), '同名planが既にあります。再試行しません。')
    source = ROOT / 'simplechat/lambda/index.py'
    baseline = w.ASSETS / 'baseline/lambda/index.py'
    drill = w.TF / 'day7_drill.tf'
    base = baseline.read_text(encoding='utf-8')
    current = source.read_text(encoding='utf-8')
    original_drill = drill.read_text(encoding='utf-8')
    require(base.count('"temperature": 0.7') == 1 and base.count('"maxTokens": 512') == 1, '基準コードが想定外です。')
    require(current == base.replace('"temperature": 0.7','"temperature": 0.1',1), '現在のv3コードに別の変更があります。')
    expected_drill = '''resource "aws_lambda_alias" "day7_drill" {
  name             = "day7-drill"
  description      = "Day7 isolated deployment exercise"
  function_name    = aws_lambda_function.chat.function_name
  function_version = "1"
}'''
    require(original_drill.strip() == expected_drill, '検証専用エイリアスのコードが想定外です。')
    new = base.replace('"maxTokens": 512','"maxTokens": 16',1)
    compile(new, str(source), 'exec')
    new_drill = expected_drill[:-1] + '''
  routing_config {
    additional_version_weights = {
      (aws_lambda_function.chat.version) = 0.1
    }
  }
}
'''
    backup = w.PRIVATE/'ai_drill_gate1_backup'
    require(not backup.exists() and not backup.is_symlink(), '既存のバックアップを保護して停止。')
    backup.mkdir(mode=0o700)
    w.write(backup/'index.py', current, private=True)
    w.write(backup/'day7_drill.tf', original_drill, private=True)
    w.write(source, new)
    w.write(drill, new_drill)
    print('Blue基準との差分: maxTokens 512 -> 16のみ。v3のtemperature 0.1 -> 0.7。', flush=True)
    print('検証専用day7-drillだけをBlue 90% / 新版10%とする計画を生成中。', flush=True)
    # Raw plan output may contain private fields; do not send it to the agent.
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        w.plan(LABEL)
        plan_path = w.PRIVATE/'plans'/(LABEL+'.tfplan')
        document = json.loads(w.run(['terraform','show','-json',str(plan_path)], cwd=w.TF).stdout)
    changes = {x['address']: x['change'] for x in document.get('resource_changes',[]) if x.get('mode')=='managed' and x['change']['actions'] != ['no-op']}
    require(set(changes) == {'aws_lambda_function.chat','aws_lambda_alias.day7_drill'} and all(c['actions']==['update'] for c in changes.values()), '変更対象または件数が想定外です。適用禁止。')
    alias = changes['aws_lambda_alias.day7_drill']
    require(alias.get('before',{}).get('function_version')=='1' and alias.get('after',{}).get('function_version')=='1', 'Blueの主バージョン変更が含まれています。適用禁止。')
    for name in ('live','day7-drill'):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            state = w.aws('lambda','get-alias','--function-name',FUNCTION,'--name',name)
        require(state.get('FunctionVersion')=='1' and not (state.get('RoutingConfig') or {}).get('AdditionalVersionWeights'), '実際の振り分けが想定外です。適用禁止。')
    rec = load_one(w.RESULTS,'*_'+LABEL+'_plan.json')
    sha = hashlib.sha256(plan_path.read_bytes()).hexdigest()
    require(sha == rec.get('plan_sha256'), 'planハッシュ不一致。')
    print('plan label:', LABEL)
    print('plan SHA256:', sha)
    print('変更対象: aws_lambda_function.chat / aws_lambda_alias.day7_drill')
    print('Plan: 0 to add, 2 to change, 0 to destroy.')
    print('liveへの変更なし。検証側の新公開版番号はapplyまで未確定。')
    print('実際のlive/day7-drillはともにv1 100%のまま。')
    print('承認①待ち。apply・モデル呼出し未実施。')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['setup','inspect','plan'])
    action=parser.parse_args().action
    if action=='setup':
        setup()
        return
    os.chdir(ROOT)
    import day7_workflow as w
    # Avoid echoing secrets from underlying tools on errors.
    # Keep existing raw logs private; the agent receives only curated summaries.
    (inspect if action=='inspect' else plan)(w)

if __name__=='__main__':
    try:
        main()
    except Exception as e:
        # RuntimeError from our own guards is safe, but upstream errors may
        # contain sensitive values. Do not expose arbitrary exception strings.
        tb = e.__traceback__
        while tb and tb.tb_next: tb = tb.tb_next
        if tb and tb.tb_frame.f_code.co_name == 'require' and tb.tb_frame.f_code.co_filename == __file__:
            print('停止:', str(e), file=sys.stderr)
        else:
            print('停止: '+type(e).__name__+'。本人が私有ログと状態を確認してください。再試行しません。', file=sys.stderr)
        sys.exit(1)
