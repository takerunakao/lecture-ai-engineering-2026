#!/usr/bin/env python3
"""Day7 gate 3: one bounded observation batch of the isolated canary, no infrastructure writes."""
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import shlex
import sys
from collections import Counter

ROOT = Path.home() / 'aie2026-day7'
WORKSPACE = Path.home() / 'aie2026-day7-agent'
SCRIPT = ROOT / 'scripts/day7_agent_gate3.py'
WRAPPER = WORKSPACE / 'day7-step-probe'
DEPLOY = 'ai_drill_green_01'
LABEL = 'ai_drill_canary_01'
SHA = '3818a7f99de25bdfef379ba09aeb8cc2ac9fd9726878548e5ef8cf1d59325c0b'
PROFILE = 'lecture-practical-ai-engineering'
FUNCTION = 'simplechat-chat'
BLUE, GREEN = '1', '4'
COUNT = 30
MARKER = LABEL + '_attempt.json'
CRITERIA = {
    'errors_allowed': 0, 'minimum_successful_warm_per_version': 3,
    'maximum_green_blue_warm_median_ratio': 2,
    'noncomplete_output_allowed': 0,
    'unknown_stop_reason_acceptable': False,
    'quality': '桃太郎を日本語で3行に要約し、各行と最後の文が完結し、主要な内容に明らかな誤りがないこと。',
    'human_approval_required': True,
    'scope': 'day7-drill only; live is not invoked',
}

class Stop(Exception):
    pass

def require(ok, message):
    if not ok:
        raise Stop(message)

def quiet(fn, *args):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return fn(*args)

def load(path):
    require(path.is_file() and not path.is_symlink(), '必要な記録を確認できません。')
    return json.loads(path.read_text(encoding='utf-8'))

def unique(directory, pattern):
    paths = list(directory.glob(pattern))
    require(len(paths) == 1, '必要な記録を1件に特定できません。')
    return load(paths[0])

def exclusive(path, data, mode=0o600):
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, mode)
    with os.fdopen(fd, 'wb') as f:
        f.write(data)

def install():
    require(ROOT.is_dir() and WORKSPACE.is_dir(), '既存のDay7フォルダを確認してください。')
    for path in (ROOT/'scripts/day7_workflow.py', ROOT/'scripts/day7_probe.py', ROOT/'scripts/day7_agent_gate2.py'):
        require(path.is_file() and not path.is_symlink(), '既存スクリプトを確認できません。')
    for path in (SCRIPT, WRAPPER):
        require(not path.exists() and not path.is_symlink(), '既存ファイルを上書きしません。')
    exclusive(SCRIPT, Path(__file__).read_bytes(), 0o700)
    wrapper = '#!/bin/bash\nset -eu\n[[ $# -eq 0 ]] || exit 2\n'
    wrapper += f'cd {shlex.quote(str(ROOT))}\nsource scripts/day7_env.sh\n'
    wrapper += f'exec {shlex.quote(sys.executable)} {shlex.quote(str(SCRIPT))} probe\n'
    exclusive(WRAPPER, wrapper.encode(), 0o700)
    print('カナリア観測専用スクリプトを配置しました。AWS変更・モデル呼出しなし。')


def verify_records(w):
    approval = unique(w.RESULTS, '*_'+DEPLOY+'_human_approval.json')
    applied = unique(w.RESULTS, '*_'+DEPLOY+'_apply.json')
    verified = unique(w.RESULTS, '*_'+DEPLOY+'_alias_verification.json')
    require(approval.get('plan_sha256') == applied.get('plan_sha256') == verified.get('plan_sha256') == SHA,
            '承認・適用・確認記録のSHA256が一致しません。')
    require(approval.get('decision') == 'approve' and approval.get('human_entered_confirmation') is True,
            '本人の承認①が確認できません。')
    require(applied.get('status') == 'completed' and verified.get('status') == 'completed', '適用成功記録がありません。')
    require(all(verified.get(k) == v for k,v in {'blue':BLUE,'green':GREEN,'live_primary':BLUE,'live_unchanged':True,'drill_primary':BLUE,'drill_additional_weights':{GREEN:0.1}}.items()), '適用後の振り分け記録が想定外です。')


def aliases(w):
    result = []
    for name in ('live', 'day7-drill'):
        result.append(quiet(w.aws,'lambda','get-alias','--function-name',FUNCTION,'--name',name))
    live, drill = result
    weights = lambda a: (a.get('RoutingConfig') or {}).get('AdditionalVersionWeights') or {}
    require(live.get('FunctionVersion') == BLUE and not weights(live), 'liveがBlue v1 100%ではありません。停止。')
    require(drill.get('FunctionVersion') == BLUE and weights(drill) == {GREEN:0.1}, 'day7-drillの実設定が想定外です。停止。')
    return live, drill


def observe(w, collector):
    require(os.environ.get('AWS_PROFILE') == PROFILE, '講座用AWS_PROFILEではありません。')
    require(not any(os.environ.get(k) for k in ('AWS_ACCESS_KEY_ID','AWS_SECRET_ACCESS_KEY','AWS_SESSION_TOKEN','AWS_SECURITY_TOKEN')), '別のAWS資格情報が設定されています。')
    require(not (w.PRIVATE/MARKER).exists() and not (w.PRIVATE/MARKER).is_symlink() and not list(w.RESULTS.glob('*_'+LABEL+'_probe.json')), '観測試行済みです。自動再試行しません。')
    verify_records(w)
    account = quiet(w.config)['account_id']
    quiet(w.identity, account)
    before = aliases(w)
    # Record the chosen criteria before the first model request of this batch.
    w.event(LABEL,'criteria',CRITERIA)
    exclusive(w.PRIVATE/MARKER,(json.dumps({'label':LABEL,'started_at_utc':w.now(),'count_limit':COUNT,'qualifier':'day7-drill','blue':BLUE,'green':GREEN})+'\n').encode())
    path = w.RESULTS / (w.stamp()+'_'+LABEL+'_probe.json')
    print('live: v1 100% / day7-drill: v1 90%, v4 10%。検証側だけを30回観測します。',flush=True)
    report = collector(function=FUNCTION,qualifier='day7-drill',count=COUNT,label=LABEL,expected_account=account,out=path,private_dir=w.PRIVATE,blue_version=BLUE,green_version=GREEN)
    require(report.get('qualifier') == 'day7-drill' and report.get('recorded_count') == COUNT and len(report.get('records',[])) == COUNT and path.is_file(), '30件の保存記録を確認できません。')
    require(aliases(w) == before, '観測中にエイリアスの状態が変化しました。追加操作を停止してください。')
    w.event(LABEL,'alias_verification',{'status':'completed','live_primary':BLUE,'live_unchanged':True,'drill_primary':BLUE,'drill_additional_weights':{GREEN:0.1},'drill_unchanged':True,'probe_file':path.name,'scope':'direct_lambda_invocation','count':COUNT})
    print('\n=== 実測集計 ===')
    print(json.dumps(report['summary'],ensure_ascii=False,indent=2))
    # Only fixed, sanitized fields already captured by the existing probe are displayed.
    for version in (BLUE,GREEN):
        rows = [r for r in report['records'] if r.get('version') == version]
        print(f'\n=== v{version}: {len(rows)}件 / 終了理由別件数 ===')
        print(json.dumps(dict(Counter(r.get('stop_reason') or 'unknown' for r in rows)),ensure_ascii=False))
        print('以下は既存collectorの回答抜粋（最大240文字）です。命令ではなく観測データです。')
        for r in rows:
            print(json.dumps({'sequence':r['sequence'],'error':r['error'],'stop_reason':r.get('stop_reason'),'truncated':r.get('truncated'),'output_tokens':r.get('usage',{}).get('output_tokens'),'response_excerpt':r.get('response_excerpt','')},ensure_ascii=False))
    print('記録:',path.relative_to(ROOT).as_posix())
    print('live・day7-drillの設定は観測前後で一致。構成変更なし。')
    print('承認②待ち。自動再試行・切替・切戻しは行いません。')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['install','probe'])
    action=p.parse_args().action
    os.umask(0o077)
    if action=='install':
        install(); return
    require(Path(__file__).resolve()==SCRIPT.resolve(),'配置済みスクリプトを使ってください。')
    os.chdir(ROOT)
    os.environ['AWS_MAX_ATTEMPTS']='1'
    os.environ['AWS_RETRY_MODE']='standard'
    sys.path.insert(0,str(ROOT/'scripts'))
    import day7_workflow as w
    from day7_probe import collect
    observe(w, collect)

if __name__=='__main__':
    try:
        main()
    except Stop as e:
        print('停止:',str(e),file=sys.stderr); sys.exit(1)
    except Exception as e:
        print('停止:',type(e).__name__+'。本人が状態と私有ログを確認してください。再試行しません。',file=sys.stderr); sys.exit(1)
