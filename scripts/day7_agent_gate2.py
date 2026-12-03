#!/usr/bin/env python3
"""Day7 gate 2: approve and apply only the reviewed isolated canary plan."""
import argparse
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import shlex
import sys

ROOT = Path.home() / 'aie2026-day7'
WORKSPACE = Path.home() / 'aie2026-day7-agent'
LABEL = 'ai_drill_green_01'
SHA = '3818a7f99de25bdfef379ba09aeb8cc2ac9fd9726878548e5ef8cf1d59325c0b'
PROFILE = 'lecture-practical-ai-engineering'
FUNCTION = 'simplechat-chat'
APPROVAL = 'ai_drill_gate1_approval.json'
ATTEMPT = 'ai_drill_gate1_apply_attempt.json'
SCRIPT = ROOT / 'scripts/day7_agent_gate2.py'
WRAPPER = WORKSPACE / 'day7-step-apply'

class Stop(Exception):
    pass

def require(condition, message):
    if not condition:
        raise Stop(message)

def load(path):
    require(path.is_file() and not path.is_symlink(), '必要な記録が存在しません。')
    return json.loads(path.read_text(encoding='utf-8'))

def unique(directory, pattern):
    paths = list(directory.glob(pattern))
    require(len(paths) == 1, '記録を1件に特定できません。')
    return load(paths[0])

def exclusive(path, data, mode=0o600):
    # Never overwrite earlier records or allow a repeated apply attempt.
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, mode)
    with os.fdopen(fd, 'wb') as f:
        f.write(data)

def install():
    require(ROOT.is_dir() and WORKSPACE.is_dir(), 'Day7の既存フォルダを確認してください。')
    require((ROOT/'scripts/day7_agent_drill.py').is_file(), '承認①用スクリプトがありません。')
    for path in (SCRIPT, WRAPPER):
        require(not path.exists() and not path.is_symlink(), '既存の追加ファイルを上書きしません。')
    exclusive(SCRIPT, Path(__file__).read_bytes(), 0o700)
    wrapper = '#!/bin/bash\nset -eu\n[[ $# -eq 0 ]] || exit 2\n'
    wrapper += f'cd {shlex.quote(str(ROOT))}\nsource scripts/day7_env.sh\n'
    wrapper += f'exec {shlex.quote(sys.executable)} {shlex.quote(str(SCRIPT))} apply\n'
    exclusive(WRAPPER, wrapper.encode(), 0o700)
    print('承認①の記録・適用専用スクリプトを配置しました。AWS変更・モデル呼出しなし。')

def quiet(fn, *args):
    # Terraform JSON and AWS diagnostics can contain personal data. Do not echo them.
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(*args)

def get_alias(w, name):
    return quiet(w.aws, 'lambda', 'get-alias', '--function-name', FUNCTION, '--name', name)

def is_blue(alias):
    return alias.get('FunctionVersion') == '1' and not (alias.get('RoutingConfig') or {}).get('AdditionalVersionWeights')

def check_saved(w):
    require(os.environ.get('AWS_PROFILE') == PROFILE, '講座用AWS_PROFILEではありません。')
    # Check known identity and current state, using gate 1's existing guards.
    import day7_agent_drill as gate1
    quiet(gate1.inspect, w)
    plan = w.PRIVATE / 'plans' / (LABEL + '.tfplan')
    require(plan.is_file() and not plan.is_symlink(), '保存planがありません。')
    meta = load(plan.with_suffix('.json'))
    rec = unique(w.RESULTS, '*_'+LABEL+'_plan.json')
    require(hashlib.sha256(plan.read_bytes()).hexdigest() == meta.get('plan_sha256') == rec.get('plan_sha256') == SHA,
            '画面で確認したSHA256と保存planが一致しません。適用禁止。')
    require(meta.get('applied') is False and not list(w.RESULTS.glob('*_'+LABEL+'_apply.json')), '適用記録があります。再試行禁止。')
    require(w.fingerprints() == meta.get('inputs'), 'plan作成後に入力ファイルが変更されています。適用禁止。')
    base = (w.ASSETS/'baseline/lambda/index.py').read_text(encoding='utf-8')
    require(base.count('"maxTokens": 512') == 1 and base.count('"temperature": 0.7') == 1,
            'Blue基準コードが想定外です。')
    require((ROOT/'simplechat/lambda/index.py').read_text(encoding='utf-8') == base.replace('"maxTokens": 512','"maxTokens": 16',1), '候補コードが想定外です。')
    expected = '''resource "aws_lambda_alias" "day7_drill" {
      name = "day7-drill"
      description = "Day7 isolated deployment exercise"
      function_name = aws_lambda_function.chat.function_name
      function_version = "1"
      routing_config {
        additional_version_weights = {
          (aws_lambda_function.chat.version) = 0.1
        }
      }
    }'''
    compact = lambda s: re.sub(r'\s+', '', s)
    require(compact((w.TF/'day7_drill.tf').read_text(encoding='utf-8')) == compact(expected), '検証側の設定が想定外です。')
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        document = json.loads(w.run(['terraform','show','-json',str(plan)], cwd=w.TF).stdout)
    changes = {x['address']: x['change'] for x in document.get('resource_changes',[]) if x.get('mode')=='managed' and x['change']['actions'] != ['no-op']}
    require(set(changes) == {'aws_lambda_function.chat','aws_lambda_alias.day7_drill'} and all(c['actions']==['update'] for c in changes.values()), 'planの変更対象・操作が想定外です。')
    alias = changes['aws_lambda_alias.day7_drill']
    require(alias.get('before',{}).get('function_version') == alias.get('after',{}).get('function_version') == '1', '検証側の主バージョン変更を検出しました。')
    live, drill = get_alias(w,'live'), get_alias(w,'day7-drill')
    require(is_blue(live) and is_blue(drill), 'エイリアスの実状態が想定外です。')
    return live

def approval_data(w):
    return {'label': LABEL, 'plan_sha256': SHA, 'decision':'approve', 'scope':'isolated_day7_drill_canary_apply_only', 'human_entered_confirmation':True, 'recorded_at_utc':w.now()}

def approve(w):
    require(sys.stdin.isatty(), '本人の通常ターミナルで実行してください。')
    require(not (w.PRIVATE/APPROVAL).exists() and not (w.PRIVATE/ATTEMPT).exists(), '承認または実行試行の記録があります。再承認しません。')
    check_saved(w)
    print('保存planのSHA256・入力・AWS状態を再確認しました。')
    print('label:', LABEL, '\nSHA256:', SHA)
    print('変更: Lambda関数とday7-drillのみ。追加0、変更2、削除0。live v1維持。')
    print('ここでは承認記録のみ作成します。applyはまだ行いません。')
    require(input('承認する場合のみ APPROVE と入力: ').strip() == 'APPROVE', '承認されていません。')
    data = approval_data(w)
    exclusive(w.PRIVATE/APPROVAL, (json.dumps(data,indent=2)+'\n').encode())
    w.event(LABEL, 'human_approval', data)
    print('承認①を記録しました。AIは ./day7-step-apply を1回だけ実行できます。')

def apply(w):
    a = load(w.PRIVATE/APPROVAL)
    public = unique(w.RESULTS,'*_'+LABEL+'_human_approval.json')
    require(all(public.get(k)==v for k,v in a.items()), '承認記録が一致しません。')
    require(all(a.get(k)==v for k,v in {'label':LABEL,'plan_sha256':SHA,'decision':'approve','scope':'isolated_day7_drill_canary_apply_only','human_entered_confirmation':True}.items()), '承認記録が一致しません。')
    require(not (w.PRIVATE/ATTEMPT).exists(), '適用試行済みです。再試行禁止。')
    live_before = check_saved(w)
    exclusive(w.PRIVATE/ATTEMPT, (json.dumps({'label':LABEL,'plan_sha256':SHA,'attempted_at_utc':w.now()})+'\n').encode())
    # Apply the exact saved plan. The original workflow also verifies its hashes.
    print('承認①済みの保存planを1回だけ適用します。', flush=True)
    quiet(w.apply, LABEL)
    rec = unique(w.RESULTS,'*_'+LABEL+'_apply.json')
    require(rec.get('status')=='completed' and rec.get('plan_sha256')==SHA, '適用成功記録を確認できません。')
    data = quiet(w.outputs)
    green = str(data.get('chat_lambda_latest_version'))
    require(re.fullmatch(r'[1-9][0-9]*', green) and int(green)>3, '新しい公開版番号を確認できません。')
    live, drill = get_alias(w,'live'), get_alias(w,'day7-drill')
    weights = (drill.get('RoutingConfig') or {}).get('AdditionalVersionWeights') or {}
    require(is_blue(live) and live == live_before, 'liveの状態が変わりました。追加操作を停止してください。')
    require(drill.get('FunctionVersion')=='1' and weights == {green:0.1}, '検証専用の実振り分けが想定外です。追加操作を停止してください。')
    w.event(LABEL,'alias_verification',{'status':'completed','blue':'1','green':green,'live_primary':'1','live_unchanged':True,'drill_primary':'1','drill_additional_weights':{green:0.1},'plan_sha256':SHA,'model_invocations_this_step':0})
    print('apply成功。', rec.get('summary'))
    print('apply所要時間（秒）:', rec.get('apply_wall_seconds'))
    print('Blue v1 / Green v'+green)
    print('live: v1 100% / day7-drill: v1 90%, v'+green+' 10%')
    print('モデル呼び出しは未実施。観測へ進む前に停止します。')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['install','approve','apply'])
    action=p.parse_args().action
    os.umask(0o077)
    if action=='install':
        install(); return
    require(Path(__file__).resolve()==SCRIPT.resolve(), '配置済みのスクリプトを使ってください。')
    os.chdir(ROOT)
    sys.path.insert(0,str(ROOT/'scripts'))
    import day7_workflow as w
    (approve if action=='approve' else apply)(w)

if __name__=='__main__':
    try:
        main()
    except Stop as e:
        print('停止:',str(e),file=sys.stderr); sys.exit(1)
    except Exception as e:
        print('停止:',type(e).__name__+'。本人が状態・私有ログを確認してください。再試行しません。',file=sys.stderr); sys.exit(1)
