#!/usr/bin/env python3
"""Day7 gate 4: human decision after observed canary, then isolated rollback plan ONLY."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import sys

ROOT = Path.home() / 'aie2026-day7'
WORKSPACE = Path.home() / 'aie2026-day7-agent'
SCRIPT = ROOT / 'scripts/day7_agent_gate4.py'
WRAPPER = WORKSPACE / 'day7-step-rollback-plan'
LABEL = 'ai_drill_rollback_01'
APPROVAL = 'ai_drill_gate2_approval.json'
ATTEMPT = 'ai_drill_gate2_plan_attempt.json'
BASE_DRILL = '''resource "aws_lambda_alias" "day7_drill" {
  name             = "day7-drill"
  description      = "Day7 isolated deployment exercise"
  function_name    = aws_lambda_function.chat.function_name
  function_version = "1"
}
'''
CANARY_DRILL = BASE_DRILL.rstrip()[:-1] + '''  routing_config {
    additional_version_weights = {
      (aws_lambda_function.chat.version) = 0.1
    }
  }
}
'''

class Stop(Exception):
    pass

def require(ok, message):
    if not ok:
        raise Stop(message)

def exclusive(path, data, mode=0o600):
    fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, mode)
    with os.fdopen(fd, 'wb') as f:
        f.write(data)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def one(directory, pattern):
    paths = list(directory.glob(pattern))
    require(len(paths)==1 and paths[0].is_file() and not paths[0].is_symlink(), '必要な記録が1件に特定できません。')
    return paths[0]

def load(path):
    require(path.is_file() and not path.is_symlink(), '必要な記録がありません。')
    return json.loads(path.read_text(encoding='utf-8'))

def install():
    require(ROOT.is_dir() and WORKSPACE.is_dir(), '既存Day7フォルダを確認してください。')
    require(all((ROOT/'scripts'/n).is_file() for n in ('day7_workflow.py','day7_probe.py','day7_agent_gate3.py')), '既存スクリプトがありません。')
    for path in (SCRIPT,WRAPPER):
        require(not path.exists() and not path.is_symlink(), '既存ファイルを上書きしません。')
    exclusive(SCRIPT, Path(__file__).read_bytes(),0o700)
    wrapper = '#!/bin/bash\nset -eu\n[[ $# -eq 0 ]] || exit 2\n'
    wrapper += f'cd {shlex.quote(str(ROOT))}\nsource scripts/day7_env.sh\n'
    wrapper += f'exec {shlex.quote(sys.executable)} {shlex.quote(str(SCRIPT))} plan\n'
    exclusive(WRAPPER,wrapper.encode(),0o700)
    print('承認②・切戻しplan専用スクリプトを配置しました。AWS変更・モデル呼出しなし。')

def compact(s):
    return re.sub(r'\s+', '', s)

def evidence(w,g):
    from day7_probe import summarize
    g.verify_records(w)
    probe = one(w.RESULTS, '*_'+g.LABEL+'_probe.json')
    data = load(probe)
    rows = data.get('records',[])
    require(data.get('label') == g.LABEL and data.get('qualifier')=='day7-drill' and data.get('region')=='us-east-1' and data.get('expected_account_and_student_role_verified') is True and data.get('configuration_mutated') is False, '観測条件が一致しません。')
    require(all(data.get(k)==30 for k in ('requested_count','recorded_count','lambda_invocations_attempted')) and len(rows)==30 and {r.get('sequence') for r in rows}==set(range(1,31)), '30件の観測を確認できません。')
    require(summarize(rows,'1','4') == data.get('summary'), '集計と観測行が一致しません。')
    blue = [r for r in rows if r.get('version')=='1']
    green = [r for r in rows if r.get('version')=='4']
    require(len(blue)==27 and len(green)==3 and all(r.get('error') is False for r in rows), '画面で確認した27/3件・エラー0件と一致しません。')
    require(all(r.get('stop_reason')=='max_tokens' and r.get('truncated') is True and r.get('usage',{}).get('output_tokens')==16 for r in green), 'Greenの3件の打切りを確認できません。')
    require(all(r.get('stop_reason')=='end_turn' and r.get('truncated') is False for r in blue), 'Blueの終了理由が想定外です。')
    summary = data['summary']
    require(summary['recommendation']['status']=='fail' and summary['by_version']['4']['warm_n']==2, 'failまたはウォーム観測不足の記録を確認できません。')
    v = load(one(w.RESULTS, '*_'+g.LABEL+'_alias_verification.json'))
    require(v.get('status')=='completed' and v.get('probe_file')==probe.name and v.get('count')==30 and v.get('live_unchanged') is True and v.get('drill_unchanged') is True and v.get('drill_primary')=='1' and v.get('drill_additional_weights')=={'4':0.1}, '観測前後の構成一致を確認できません。')
    return probe, summary

def check_current(w,g):
    require(os.environ.get('AWS_PROFILE')==g.PROFILE and not any(os.environ.get(k) for k in ('AWS_ACCESS_KEY_ID','AWS_SECRET_ACCESS_KEY','AWS_SESSION_TOKEN','AWS_SECURITY_TOKEN','AWS_DEFAULT_PROFILE')), '講座用AWS_PROFILEと資格情報を確認してください。')
    g.quiet(w.identity,g.quiet(w.config)['account_id'])
    outputs = g.quiet(w.outputs)
    require(outputs.get('aws_region')=='us-east-1' and outputs.get('model_id')=='us.amazon.nova-lite-v1:0' and outputs.get('chat_lambda_function_name')==g.FUNCTION and str(outputs.get('chat_lambda_live_version'))=='1' and str(outputs.get('chat_lambda_latest_version'))=='4', 'Terraform出力が想定外です。')
    base = (w.ASSETS/'baseline/lambda/index.py').read_text(encoding='utf-8')
    require(base.count('"maxTokens": 512')==1 and (ROOT/'simplechat/lambda/index.py').read_text(encoding='utf-8')==base.replace('"maxTokens": 512','"maxTokens": 16',1), '候補コードが想定外です。')
    drill = w.TF/'day7_drill.tf'
    require(drill.is_file() and not drill.is_symlink() and compact(drill.read_text(encoding='utf-8'))==compact(CANARY_DRILL), '検証側のIaCが想定外です。')
    return g.aliases(w)

def approval_fields(probe):
    return {'decision':'rollback_to_blue','scope':'prepare_day7_drill_rollback_plan_only','probe_file':probe.name,'probe_sha256':digest(probe),'human_entered_confirmation':True,'blue':'1','green':'4','live_must_remain':'1','apply_authorized':False,'reason':'Green 3/3 max_tokens at 16 tokens; warm count 2 < 3; no further sampling needed to reject; Blue content accuracy not established.'}

def approve(w,g):
    require(sys.stdin.isatty(), '本人の通常ターミナルで実行してください。')
    require(not (w.PRIVATE/APPROVAL).exists() and not (w.PRIVATE/ATTEMPT).exists(), '承認またはplan試行済みです。再実行しません。')
    probe, summary = evidence(w,g)
    check_current(w,g)
    print('観測記録:',probe.name)
    print('SHA256:',digest(probe))
    print(json.dumps(summary,ensure_ascii=False,indent=2))
    print('AIの報告と実測記録を照合し、Green全3件の打切りを確認。')
    print('判断: 全面切替は不承認。day7-drillをBlue v1 100%へ戻すplanの作成のみ承認。')
    print('liveは維持。apply・モデル呼び出しは許可しません。')
    require(input('本人が上記を確認し、切戻し方針に同意する場合のみ ROLLBACK と入力: ').strip()=='ROLLBACK','承認されていません。')
    a = approval_fields(probe)
    a['recorded_at_utc']=w.now()
    exclusive(w.PRIVATE/APPROVAL,(json.dumps(a,ensure_ascii=False,indent=2)+'\n').encode())
    w.event(LABEL,'human_approval',a)
    print('承認②を記録しました。AIは ./day7-step-rollback-plan を1回だけ実行できます。')

def routing_weights(obj):
    rc=obj.get('routing_config')
    if not rc: return {}
    if isinstance(rc,list) and len(rc)==1: rc=rc[0]
    require(isinstance(rc,dict),'planのrouting_config形式が想定外です。')
    weights=rc.get('additional_version_weights') or {}
    require(isinstance(weights,dict),'planの重み形式が想定外です。')
    return weights

def verify_plan(document):
    changes={x['address']:x['change'] for x in document.get('resource_changes',[]) if x.get('mode')=='managed' and x['change']['actions']!=['no-op']}
    require(set(changes)=={'aws_lambda_alias.day7_drill'},'変更対象が検証専用エイリアス1件ではありません。適用禁止。')
    c=changes['aws_lambda_alias.day7_drill']
    require(c.get('actions')==['update'],'置換・追加・削除は許可しません。')
    b,a=c['before'],c['after']
    require(all(b.get(k)==a.get(k)==v for k,v in {'function_version':'1','name':'day7-drill','function_name':'simplechat-chat'}.items()), '主バージョンまたは対象エイリアスが想定外です。')
    require(routing_weights(b)=={'4':0.1} and routing_weights(a)=={}, 'Green 10%の解除だけではありません。')
    require(not (c.get('after_unknown') or {}).get('routing_config'), '適用後の重みが未確定です。')
    require({k:v for k,v in b.items() if k!='routing_config'}=={k:v for k,v in a.items() if k!='routing_config'}, '重み以外の属性変更を検出しました。')
    require(all(x.get('actions')==['no-op'] for x in document.get('output_changes',{}).values()), '出力の変更が含まれます。')

def plan(w,g):
    probe,_=evidence(w,g)
    a=load(w.PRIVATE/APPROVAL)
    public=load(one(w.RESULTS,'*_'+LABEL+'_human_approval.json'))
    require(all(a.get(k)==v and public.get(k)==v for k,v in approval_fields(probe).items()),'承認②または観測記録のハッシュが一致しません。')
    require(not (w.PRIVATE/ATTEMPT).exists() and not list(w.RESULTS.glob('*_'+LABEL+'_plan.json')) and not (w.PRIVATE/'plans'/(LABEL+'.tfplan')).exists(), 'plan試行済みです。再試行しません。')
    before=check_current(w,g)
    exclusive(w.PRIVATE/ATTEMPT,(json.dumps({'label':LABEL,'probe_sha256':digest(probe),'attempted_at_utc':w.now()})+'\n').encode())
    drill=w.TF/'day7_drill.tf'
    exclusive(w.PRIVATE/'ai_drill_gate2_before.tf',drill.read_bytes())
    w.write(drill,BASE_DRILL)
    print('検証専用day7-drillの重みのみ変更するplanを作成中。',flush=True)
    g.quiet(w.plan,LABEL)
    path=w.PRIVATE/'plans'/(LABEL+'.tfplan')
    document=json.loads(g.quiet(w.run,['terraform','show','-json',str(path)],w.TF).stdout)
    verify_plan(document)
    require(g.aliases(w)==before,'plan中に実構成が変わりました。適用禁止。')
    rec=load(one(w.RESULTS,'*_'+LABEL+'_plan.json'))
    meta=load(path.with_suffix('.json'))
    sha=digest(path)
    require(sha==rec.get('plan_sha256')==meta.get('plan_sha256') and meta.get('applied') is False and w.fingerprints()==meta.get('inputs'), '保存planのハッシュまたは入力が一致しません。')
    w.event(LABEL,'plan_verification',{'status':'completed','plan_sha256':sha,'scope':'day7-drill only','target':'aws_lambda_alias.day7_drill','before':{'blue':0.9,'green':0.1},'after':{'blue':1.0,'green':0.0},'live_unchanged':True,'add':0,'change':1,'destroy':0,'apply_authorized':False,'probe_sha256':digest(probe)})
    print('plan label:',LABEL)
    print('plan SHA256:',sha)
    print('変更対象: aws_lambda_alias.day7_drill のみ')
    print('Plan: 0 to add, 1 to change, 0 to destroy.')
    print('day7-drill: v1 90% / v4 10% → v1 100% / v4 0%（計画）')
    print('live: v1 100% 維持。Lambdaコード・公開版v4は変更しません。')
    print('実際のAWS構成は変更前のまま。apply・モデル呼出しなし。承認③待ち。')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['install','approve','plan'])
    action=p.parse_args().action
    os.umask(0o077)
    if action=='install': install(); return
    require(Path(__file__).resolve()==SCRIPT.resolve(),'配置済みスクリプトを使ってください。')
    os.chdir(ROOT)
    os.environ['AWS_MAX_ATTEMPTS']='1'
    os.environ['AWS_RETRY_MODE']='standard'
    sys.path.insert(0,str(ROOT/'scripts'))
    import day7_workflow as w
    import day7_agent_gate3 as g
    (approve if action=='approve' else plan)(w,g)

if __name__=='__main__':
    try:
        main()
    except Stop as e:
        print('停止:',str(e),file=sys.stderr); sys.exit(1)
    except Exception as e:
        print('停止:',type(e).__name__+'。本人が状態・私有ログを確認してください。再試行しません。',file=sys.stderr); sys.exit(1)
