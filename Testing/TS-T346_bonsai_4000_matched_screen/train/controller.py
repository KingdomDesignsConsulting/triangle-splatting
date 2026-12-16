"""Bounded one-pair 4,000-step training screen. Invoke via Testing/run.py."""
import argparse
from datetime import datetime, timezone
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import signal
import sys
import time
from unittest.mock import patch

ROOT = Path.cwd().resolve(strict=True)
TOP = ROOT / 'Testing/TS-T346_bonsai_4000_matched_screen'
HERE = TOP / 'train'
SELF = HERE / 'controller.py'
PROTOCOL = TOP / 'PROTOCOL.md'
PRIOR = ROOT / 'Testing/TS-T338_bonsai-update-replay/train/controller.py'
ADAPTER = ROOT / 'Testing/TS-T343_bonsai_first_divergence/lead/candidate/edge_adapter.py'
PINS = {
    PRIOR:'dccd74495ff2813975705c96d9fb1cbcebdc027a69891d59b46e24fcb6a3bcf6',
    ADAPTER:'3963a91e2bf1ad2bcf6877f9d61c296adb369e335867f0fa4f616d286169ed5c',
    PROTOCOL:'43ad3e80def7e3be5138e9bccf8ea13a68ece825758f83d924146cafa9979644',
}
ROLE = 'continuous'
ID = 'TS-T346'
COEF = {'stock':0.0,'edge':0.1}
CACHE = ('TMPDIR','TMP','TEMP','XDG_CACHE_HOME','MPLCONFIGDIR','CLANG_MODULE_CACHE_PATH',
         'PYTHONPYCACHEPREFIX','TORCH_EXTENSIONS_DIR','TORCH_HOME')

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def load(path):
    import hashlib
    require(path.resolve(strict=True)==path and hashlib.sha256(path.read_bytes()).hexdigest()==PINS[path],
            'Unbound dependency')
    spec=importlib.util.spec_from_file_location('ts346_'+path.stem,path)
    mod=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

require(Path(__file__).resolve()==SELF,'Wrong controller')
c=load(PRIOR)
sha,physical,read,write=c.sha,c.physical,c.read,c.write
# Only this private module instance changes. Keep the original preflight root.
c.STEPS=[4000]
c.FILES={f for f in c.FILES if not f.startswith('resume_') or f.startswith('resume_4000.')}
FILES=c.FILES | {'objective-calls.json','steps_through_4000.json','manifest.json'}

def directory(mode, name):
    require(mode in COEF and re.fullmatch(mode+r'-train-[0-9]{2}',name),'Unexpected arm')
    return physical(HERE)/name

def usage(_=None):
    total=0
    for root,dirs,files in os.walk(physical(TOP)):
        for name in dirs+files:
            p=Path(root)/name
            try:
                total+=physical(p).stat().st_size
            except FileNotFoundError:
                require(not p.is_symlink(),'Unexpected alias')
    require(total<c.CAP,'Combined experiment cap')
    return total

def inputs():
    for path,pin in PINS.items():
        require(sha(path)==pin,'Dependency changed')
    binding=c.preflight(ROLE)
    options=binding['resolved_options']
    require(options['iterations']==4000 and options['lambda_dssim']==.2,'Objective binding')
    adapter=load(ADAPTER)
    for path in adapter.PINS:
        adapter.verified(path)
    adapter.edge_function()
    return binding

def objective(mode, records):
    history=c.reference(ROLE)
    require(len(records)==939,'Expected exactly 939 calls')
    for r,h in zip(records,history,strict=True):
        require((r['iteration'],r['camera'],r['mode'],r['edge_coefficient'],r['detail_boost'])==
                (h['iteration'],h['camera'],mode,COEF[mode],1),'Objective trace')
        require(r['gradient_node'].startswith('SubBackward' if mode=='edge' else 'MeanBackward'),
                'Unexpected gradient path')

class Stop(Exception):
    pass

def train(run, mode, calm, dry=False):
    import torch
    horizon=c.module(c.BASE/'horizon.py')
    horizon.EXP=run
    legacy=horizon.legacy_module()
    readiness=c.module(c.READINESS)
    readiness.install()
    def stop(*args):
        raise Stop()
    legacy.qualified_gpu=stop if dry else readiness.qualified_gpu
    import train as stock
    import utils.loss_utils as loss
    adapter=load(ADAPTER)
    schedule=c.reference(ROLE)
    require(sha(c.source(ROLE))==c.STATES[ROLE],'Changed restore')
    out=run/'training'
    args=['horizon.py','run','--nominal-iterations','4000','--until','4000',
          '--resume',str(c.source(ROLE)),'--dataset',str(c.DATASET),'--split',str(c.SPLIT),
          '--output',str(out),'--stability',str(calm),'--cache',str(run/'cache'),
          '--wall-limit-seconds',str(c.BUDGET['train'])]
    records,calls=[],[]
    with patch.object(sys,'argv',args),adapter.staged(stock,loss,mode,schedule,records), \
            patch.object(torch.optim.Adam,'step',c.observe_adam(torch,calls,schedule)):
        horizon.main()
    require(calls==list(range(3062,4000)),'Adam trace')
    objective(mode,records)
    write(out/'optimizer-calls.json',dict(iterations=calls,terminal_skip=True))
    write(out/'objective-calls.json',records)

def seal(run,mode,binding,calm,approval,stock):
    # Pinned verifier still checks both prune stages, masks, 35 restored tensors and all 939 draws.
    report=c.verify_training(run,ROLE,binding,calm)
    out=run/'training'
    objective(mode,read(out/'objective-calls.json'))
    report['files_sha256'].update({f:sha(out/f) for f in FILES-c.FILES})
    report.update(experiment_id=ID,mode=mode,controller_sha256=sha(SELF),protocol_sha256=sha(PROTOCOL),
                  adapter_sha256=sha(ADAPTER),edge_coefficient=COEF[mode],detail_boost=1,objective_calls=939,
                  smoke_sha256=approval,stock_receipt_sha256=stock,legacy_controller_sha256=sha(PRIOR))
    write(run/'training-receipt.json',report)
    return sha(run/'training-receipt.json')

def receipt(run, mode, expected_sha):
    run=physical(Path(run))
    require(directory(mode,run.name)==run and sha(run/'training-receipt.json')==expected_sha,'Unbound receipt')
    result=read(run/'controller-result.json')
    report=read(run/'training-receipt.json')
    for path,pin in PINS.items():
        require(sha(path)==pin,'Dependency changed')
    for r in (result,report):
        require((r['experiment_id'],r['run'],r['mode'],r['role'])==(ID,run.name,mode,ROLE),'Wrong arm')
    require(result['status']=='COMPLETED' and result['receipt_sha256']==expected_sha and report['status']=='PASS'
            and report['source_sha256']==c.STATES[ROLE] and report['reference_trace_sha256']==c.TRACES[ROLE]
            and report['controller_sha256']==sha(SELF) and report['protocol_sha256']==sha(PROTOCOL)
            and report['legacy_controller_sha256']==sha(PRIOR) and report['readiness_sha256']==sha(c.READINESS)
            and report['adapter_sha256']==sha(ADAPTER) and report['edge_coefficient']==COEF[mode]
            and report['detail_boost']==1 and report['objective_calls']==939,'Invalid binding')
    pins=report['files_sha256']
    require(set(pins)==FILES and all(sha(run/'training'/f)==pin for f,pin in pins.items()),'Changed evidence')
    objective(mode,read(run/'training/objective-calls.json'))
    return report

def dryrun(run,mode,binding):
    calm=run/'unused.json'
    write(calm,{})
    try:
        train(run,mode,calm,True)
    except Stop:
        require(read(run/'training/protocol.json')==dict(binding=binding,profile='none',until=4000,
                resume_sha256=c.STATES[ROLE],checkpoint_steps=[4000],wall_limit_seconds=570),'Runtime mismatch')
        evidence=dict(status='PASS',experiment_id=ID,mode=mode,controller_sha256=sha(SELF),
                      protocol_sha256=sha(PROTOCOL),adapter_sha256=sha(ADAPTER),stop='before GPU gate',
                      runtime_sha256=sha(run/'training/protocol.json'))
        write(run/'dry.json',evidence)
        print('CPU rehearsal PASS',mode,sha(run/'dry.json'))
        return
    raise AssertionError('Gate not reached')

def setup(run):
    run.mkdir()
    (run/'cache').mkdir()
    (run/'calm').mkdir()
    os.environ.update({k:str(run/'cache') for k in CACHE})

SMOKE = ROOT/'Testing/TS-T345_bonsai_signed_edge_smoke'
STOCK = ROOT/'Testing/TS-T344_bonsai_operation_isolation'
CONTROLS = {'A1-1':'eec8170a27218a9f84228ef3f979ca75e10fb9e7f9ab7a4cd344ce5798b9ae32',
            'A1-2':'e6cc1ad58fec5a204a199465e0677d0d7d59c8a8b82ab97f752cf550d9076f94'}

def check_smoke(pin):
    path=SMOKE/'verify/arm-review.json'
    require(sha(path)==pin,'Unexpected live approval')
    review=read(path)
    require(review['experiment_id']=='TS-T345' and review['status']=='PASS'
            and review['objective_connected'] is True and review['stock_receipts']==CONTROLS
            and set(review['candidate_receipts'])=={'A1-edge1','A1-edge2'}
            and re.fullmatch('attempt-[0-9]{2}',review['candidate_run']),'Unqualified live objective')
    for top,run,ids in [(STOCK,'attempt-01',CONTROLS),(SMOKE,review['candidate_run'],review['candidate_receipts'])]:
        for mode,seal in ids.items():
            folder=top/'train'/run/mode
            require(sha(folder/'training-receipt.json')==seal,'Unsealed smoke receipt')
            result=read(folder/'controller-result.json')
            report=read(folder/'training-receipt.json')
            require(result['status']=='COMPLETED' and result['receipt_sha256']==seal
                    and report['experiment_id']==top.name.split('_')[0] and report['role']==mode
                    and report['status']=='PASS' and report['run']==run
                    and report['controller_sha256']==sha(top/'train/controller.py')
                    and report['protocol_sha256']==sha(top/'PROTOCOL.md')
                    and report['observer_sha256']==sha(top/'lead/observer.py')
                    and all(sha(folder/'training'/f)==s for f,s in report['files_sha256'].items()),
                    'Changed smoke evidence')
            if top==SMOKE:
                require(report['stock_receipts']==CONTROLS and report['objective']=='edge'
                        and report['adapter_sha256']==sha(ADAPTER),'Different smoke treatment')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('phase',choices=['rehearse','train','_train'])
    p.add_argument('--run',required=True)
    p.add_argument('--role',choices=[ROLE],default=ROLE)
    p.add_argument('--stock-run')
    p.add_argument('--stock-sha256')
    p.add_argument('--calm',type=Path)
    p.add_argument('--lock-fd',type=int)
    a=p.parse_args()
    mode=a.run.split('-')[0]
    require(sha(SELF)==os.environ.get('TS346_PIN') and not any(k.startswith('TRIANGLE_') for k in os.environ),
            'Unexpected controller or overrides')
    if a.phase=='rehearse':
        require(re.fullmatch(r'(stock|edge)-dry-[0-9]{2}',a.run),'Invalid dry name')
        run=physical(HERE)/a.run
        setup(run)
        dryrun(run,mode,inputs())
        return
    run=directory(mode,a.run)
    if a.phase=='_train':
        require(a.lock_fd is not None and os.path.samestat(os.fstat(a.lock_fd),physical(c.LOCK).stat())
                and physical(a.calm).parent==physical(run)/'calm','Missing launch controls')
        fcntl.flock(a.lock_fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        c.calm_check(read(a.calm),datetime.now(timezone.utc))
        require(all(sha(path)==pin for path,pin in PINS.items()),'Changed inputs')
        train(run,mode,a.calm)
        return
    started=time.monotonic()
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGALRM):
        signal.signal(sig,c.interrupted)
    setup(run)
    result=dict(experiment_id=ID,role=ROLE,mode=mode,run=run.name,status='INCOMPLETE')
    try:
        binding=inputs()
        approval=os.environ['TS346_SMOKE_PIN']
        check_smoke(approval)
        if mode=='edge':
            stock=receipt(directory('stock',a.stock_run),'stock',a.stock_sha256)
            require(stock['smoke_sha256']==approval and stock['stock_receipt_sha256'] is None,
                    'Stock smoke approval mismatch')
        else:
            require(not a.stock_run and not a.stock_sha256,'Wrong predecessor')
        require(shutil.disk_usage(TOP).free>c.CAP and usage()<c.CAP-400*1024**2,'Insufficient headroom')
        readiness=c.module(c.READINESS)
        with physical(c.LOCK).open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            signal.alarm(500)
            try:
                calm=readiness.observe(run,time.time()+500,mode,0)
            finally:
                signal.alarm(0)
            # Reuse the inherited descriptor, timeout, process-group kill and gate readback.
            with patch.object(c,'HERE',HERE),patch.object(c,'usage',usage):
                c.run_worker(a,run,calm,lock)
        digest=seal(run,mode,binding,calm,approval,a.stock_sha256)
        result.update(status='COMPLETED',receipt_sha256=digest,charged_bytes=usage())
    except (TimeoutError,BlockingIOError) as exc:
        result.update(status='DEFERRED' if not (run/'training/steps.jsonl').exists() else 'INCOMPLETE',
                      reason=str(exc))
        raise
    finally:
        result['elapsed_seconds']=time.monotonic()-started
        write(run/'controller-result.json',result)
        print(json.dumps(result),flush=True)

if __name__=='__main__':
    main()

