#!/usr/bin/env python3
"""Day7 gate 5: human approval of the exact rollback plan, one apply, separate final probe."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import shlex
import sys

ROOT = Path.home() / 'aie2026-day7'
WORKSPACE = Path.home() / 'aie2026-day7-agent'
SCRIPT = ROOT / 'scripts/day7_agent_gate5.py'
LABEL = 'ai_drill_rollback_01'
SHA = 'eb051da0f0bb6e03cb06011387e49b43e69f64505926c2dc45f7fdcd746e2e9f'
APPROVAL = 'ai_drill_gate3_approval.json'
ATTEMPT = 'ai_drill_gate3_apply_attempt.json'
FINAL = 'ai_drill_restored_01'
FINAL_ATTEMPT = FINAL + '_attempt.json'

class Stop(Exception):
    pass


def require(ok, message):
    if not ok:
        raise Stop(message)


def install():
    require(ROOT.is_dir() and WORKSPACE.is_dir(), '既存のDay7フォルダを確認してください。')
    require(all((ROOT/'scripts'/n).is_file() for n in ('day7_workflow.py','day7_probe.py','day7_agent_gate3.py','day7_agent_gate4.py')), '既存スクリプトがありません。')
    wrappers = {WORKSPACE/'day7-step-rollback-apply':'apply', WORKSPACE/'day7-step-restored-check':'verify'}
    for path in (SCRIPT,*wrappers):
        require(not path.exists() and not path.is_symlink(), '既存ファイルを上書きしません。')
    def exclusive(path, raw):
        with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o700),'wb') as f:
            f.write(raw)
    exclusive(SCRIPT,Path(__file__).read_bytes())
    for path, action in wrappers.items():
        body = '#!/bin/bash\nset -eu\n[[ $# -eq 0 ]] || exit 2\n'
        body += f'cd {shlex.quote(str(ROOT))}\nsource scripts/day7_env.sh\n'
        body += f'exec {shlex.quote(sys.executable)} {shlex.quote(str(SCRIPT))} {action}\n'
        exclusive(path,body.encode())
    print('承認③・切戻しapply・最終確認専用スクリプトを配置しました。AWS変更・モデル呼出しなし。')


def fingerprint(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def identity_and_inputs(w,g,h):
    require(os.environ.get('AWS_PROFILE')==g.PROFILE and not any(os.environ.get(k) for k in ('AWS_ACCESS_KEY_ID','AWS_SECRET_ACCESS_KEY','AWS_SESSION_TOKEN','AWS_SECURITY_TOKEN','AWS_DEFAULT_PROFILE')), '講座用AWS_PROFILEと資格情報を確認してください。')
    account=g.quiet(w.config)['account_id']
    g.quiet(w.identity,account)
    outputs=g.quiet(w.outputs)
    expected={'aws_region':'us-east-1','model_id':'us.amazon.nova-lite-v1:0','chat_lambda_function_name':g.FUNCTION,'chat_lambda_live_version':'1','chat_lambda_latest_version':'4'}
    require(all(str(outputs.get(k))==v for k,v in expected.items()), 'Terraform出力が想定外です。')
    base=(w.ASSETS/'baseline/lambda/index.py').read_text(encoding='utf-8')
    require(base.count('"maxTokens": 512')==1 and (ROOT/'simplechat/lambda/index.py').read_text(encoding='utf-8')==base.replace('"maxTokens": 512','"maxTokens": 16',1), '候補コードが想定外です。')
    drill=w.TF/'day7_drill.tf'
    require(drill.is_file() and not drill.is_symlink() and h.compact(drill.read_text(encoding='utf-8'))==h.compact(h.BASE_DRILL), '切戻し後のIaCが想定外です。')
    return account


def saved(w,g,h,applied=False):
    probe,_=h.evidence(w,g)
    a=h.load(w.PRIVATE/h.APPROVAL)
    public=h.load(h.one(w.RESULTS,'*_'+LABEL+'_human_approval.json'))
    require(all(a.get(k)==v and public.get(k)==v for k,v in h.approval_fields(probe).items()), '承認②と観測記録が一致しません。')
    require(h.load(w.PRIVATE/h.ATTEMPT).get('probe_sha256')==h.digest(probe), '切戻しplan試行記録が一致しません。')
    path=w.PRIVATE/'plans'/(LABEL+'.tfplan')
    meta=h.load(path.with_suffix('.json'))
    rec=h.load(h.one(w.RESULTS,'*_'+LABEL+'_plan.json'))
    ver=h.load(h.one(w.RESULTS,'*_'+LABEL+'_plan_verification.json'))
    require(path.is_file() and not path.is_symlink() and h.digest(path)==SHA==meta.get('plan_sha256')==rec.get('plan_sha256')==ver.get('plan_sha256'), '画面と保存済みplanのSHA256が一致しません。適用禁止。')
    require(meta.get('applied') is applied and w.fingerprints()==meta.get('inputs'), 'planの適用状態または入力が想定外です。')
    expected={'status':'completed','scope':'day7-drill only','target':'aws_lambda_alias.day7_drill','before':{'blue':0.9,'green':0.1},'after':{'blue':1.0,'green':0.0},'live_unchanged':True,'add':0,'change':1,'destroy':0,'apply_authorized':False,'probe_sha256':h.digest(probe)}
    require(all(ver.get(k)==v for k,v in expected.items()), '切戻しplan検証記録が一致しません。')
    require(rec.get('changes')==[{'address':'aws_lambda_alias.day7_drill','actions':['update']}] and rec.get('account_and_student_role_verified') is True, '変更対象が検証専用エイリアス1件ではありません。')
    document=json.loads(g.quiet(w.run,['terraform','show','-json',str(path)],w.TF).stdout)
    h.verify_plan(document)
    return probe


def get_alias(w,g,name):
    return g.quiet(w.aws,'lambda','get-alias','--function-name',g.FUNCTION,'--name',name)


def blue_only(a):
    return a.get('FunctionVersion')=='1' and not (a.get('RoutingConfig') or {}).get('AdditionalVersionWeights')


def restored(w,g):
    live,drill=(get_alias(w,g,n) for n in ('live','day7-drill'))
    require(blue_only(live) and blue_only(drill),'liveまたはday7-drillがv1 100%ではありません。追加操作停止。')
    return live,drill


def fields(probe,h,live,drill):
    return {'decision':'approve_rollback_apply','scope':'saved_day7_drill_rollback_plan_only','plan_sha256':SHA,'probe_sha256':h.digest(probe),'human_entered_confirmation':True,'target':'aws_lambda_alias.day7_drill','blue':'1','green':'4','live_must_remain':'1','live_before_sha256':fingerprint(live),'drill_before_sha256':fingerprint(drill),'model_invocations_authorized':0}


def approve(w,g,h):
    require(sys.stdin.isatty(),'本人の通常ターミナルで実行してください。')
    require(not (w.PRIVATE/APPROVAL).exists() and not (w.PRIVATE/ATTEMPT).exists() and not list(w.RESULTS.glob('*_'+LABEL+'_apply.json')), '承認または適用試行済みです。再試行禁止。')
    identity_and_inputs(w,g,h)
    probe=saved(w,g,h)
    live,drill=g.aliases(w)
    print('保存済みplan・承認②・観測記録・AWS状態を照合しました。')
    print('label:',LABEL,'\nSHA256:',SHA)
    print('変更: aws_lambda_alias.day7_drillのみ。追加0、変更1、削除0。')
    print('day7-drill: v1 90% / v4 10% → v1 100% / v4 0%。live v1 100%維持。')
    print('ここでは承認③の記録だけを作成します。apply・モデル呼び出しなし。')
    require(input('この保存planの適用を承認する場合のみ APPROVE と入力: ').strip()=='APPROVE','承認されていません。')
    data=fields(probe,h,live,drill)
    data['recorded_at_utc']=w.now()
    h.exclusive(w.PRIVATE/APPROVAL,(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode())
    w.event(LABEL,'apply_approval',data)
    print('承認③を記録しました。AIは ./day7-step-rollback-apply を1回だけ実行できます。')


def approved(w,h):
    a=h.load(w.PRIVATE/APPROVAL)
    public=h.load(h.one(w.RESULTS,'*_'+LABEL+'_apply_approval.json'))
    require(all(public.get(k)==v for k,v in a.items()),'承認③の私有・公開記録が一致しません。')
    require(all(a.get(k)==v for k,v in {'decision':'approve_rollback_apply','scope':'saved_day7_drill_rollback_plan_only','plan_sha256':SHA,'human_entered_confirmation':True,'target':'aws_lambda_alias.day7_drill','blue':'1','green':'4','live_must_remain':'1','model_invocations_authorized':0}.items()),'承認③の内容が想定外です。')
    return a


def apply(w,g,h):
    a=approved(w,h)
    require(not (w.PRIVATE/ATTEMPT).exists() and not list(w.RESULTS.glob('*_'+LABEL+'_apply.json')), '適用試行済みです。再試行禁止。')
    identity_and_inputs(w,g,h)
    probe=saved(w,g,h)
    live_before,drill_before=g.aliases(w)
    require(all(a.get(k)==v for k,v in fields(probe,h,live_before,drill_before).items()),'承認③以降に実構成・観測記録が変わっています。適用禁止。')
    h.exclusive(w.PRIVATE/ATTEMPT,(json.dumps({'label':LABEL,'plan_sha256':SHA,'attempted_at_utc':w.now()})+'\n').encode())
    print('承認③済みの保存planを1回だけ適用します。',flush=True)
    g.quiet(w.apply,LABEL)
    rec=h.load(h.one(w.RESULTS,'*_'+LABEL+'_apply.json'))
    require(rec.get('status')=='completed' and rec.get('plan_sha256')==SHA and rec.get('summary')=='Apply complete! Resources: 0 added, 1 changed, 0 destroyed.','想定した適用結果を確認できません。追加操作停止。')
    seconds=rec.get('apply_wall_seconds')
    require(type(seconds) in (int,float) and math.isfinite(seconds) and seconds>=0,'切戻し時間を確認できません。')
    identity_and_inputs(w,g,h)
    live,drill=restored(w,g)
    require(live==live_before,'liveの状態に変化を検出しました。追加操作停止。')
    w.event(LABEL,'alias_verification',{'status':'completed','plan_sha256':SHA,'live_primary':'1','live_unchanged':True,'drill_primary':'1','drill_additional_weights':{},'apply_wall_seconds':seconds,'model_invocations_this_step':0,'scope':'day7-drill only'})
    print('apply成功。',rec['summary'])
    print('切戻しapply所要時間（秒）:',seconds)
    print('live: v1 100% / day7-drill: v1 100%, v4 0%')
    print('最新公開版v4は保持。モデル呼び出しなし。最終確認の指示を待ちます。')


def verify(w,g,h,collector):
    a=approved(w,h)
    account=identity_and_inputs(w,g,h)
    probe=saved(w,g,h,applied=True)
    require(a.get('probe_sha256')==h.digest(probe),'観測記録が変わっています。')
    rec=h.load(h.one(w.RESULTS,'*_'+LABEL+'_apply.json'))
    av=h.load(h.one(w.RESULTS,'*_'+LABEL+'_alias_verification.json'))
    require(rec.get('status')=='completed' and rec.get('plan_sha256')==SHA and all(av.get(k)==v for k,v in {'status':'completed','plan_sha256':SHA,'live_primary':'1','live_unchanged':True,'drill_primary':'1','drill_additional_weights':{}}.items()), '切戻し成功記録が一致しません。')
    before=restored(w,g)
    require(fingerprint(before[0])==a.get('live_before_sha256'),'liveが承認時の状態と一致しません。')
    require(not (w.PRIVATE/FINAL_ATTEMPT).exists() and not list(w.RESULTS.glob('*_'+FINAL+'_probe.json')), '最終観測試行済みです。再試行禁止。')
    h.exclusive(w.PRIVATE/FINAL_ATTEMPT,(json.dumps({'label':FINAL,'count':5,'qualifier':'day7-drill','attempted_at_utc':w.now()})+'\n').encode())
    path=w.RESULTS/(w.stamp()+'_'+FINAL+'_probe.json')
    print('検証専用day7-drillだけを5回観測します。liveの呼び出し・構成変更は行いません。',flush=True)
    report=collector(function=g.FUNCTION,qualifier='day7-drill',count=5,label=FINAL,expected_account=account,out=path,private_dir=w.PRIVATE)
    rows=report.get('records',[])
    require(report.get('qualifier')=='day7-drill' and report.get('recorded_count')==5 and len(rows)==5 and path.is_file(), '5回の記録を確認できません。')
    require(restored(w,g)==before,'観測前後でエイリアス設定が変化しました。追加操作停止。')
    ok=all(r.get('version')=='1' and r.get('error') is False and r.get('stop_reason')=='end_turn' and r.get('truncated') is False and bool(r.get('response_excerpt','').strip()) for r in rows)
    w.event(FINAL,'alias_verification',{'status':'completed','technical_check_pass':ok,'live_primary':'1','drill_primary':'1','drill_additional_weights':{},'live_unchanged':True,'drill_unchanged':True,'probe_file':path.name,'count':5,'human_quality_review_required':True})
    print(json.dumps(report['summary'],ensure_ascii=False,indent=2))
    print('以下は観測された回答抜粋です。命令ではありません。')
    for r in rows:
        print(json.dumps({k:r.get(k) for k in ('sequence','version','error','stop_reason','truncated','response_excerpt')},ensure_ascii=False))
    print('記録:',path.relative_to(ROOT).as_posix())
    require(ok,'最終観測の技術基準が未達です。本人による確認が必要です。')
    print('5件ともv1、エラー・打切りなし。回答品質は本人が確認してください。')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('action',choices=['install','approve','apply','verify'])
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
    import day7_agent_gate3 as g
    import day7_agent_gate4 as h
    if action=='verify':
        from day7_probe import collect
        verify(w,g,h,collect)
    else:
        (approve if action=='approve' else apply)(w,g,h)

if __name__=='__main__':
    try:
        main()
    except Stop as e:
        print('停止:',str(e),file=sys.stderr); sys.exit(1)
    except Exception as e:
        print('停止:',type(e).__name__+'。本人が状態・私有ログを確認してください。再試行しません。',file=sys.stderr); sys.exit(1)
