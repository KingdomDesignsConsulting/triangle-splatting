"""TS-T345 isolated diagnostic. Run with Testing/run.py under a fresh directory."""
import argparse
from contextlib import ExitStack
from datetime import datetime, timezone
import fcntl
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import random
import shutil
import signal
import subprocess
import sys
import time
from unittest.mock import patch

ROOT = Path.cwd().resolve()
TOP = ROOT / 'Testing/TS-T345_bonsai_signed_edge_smoke'
HERE = TOP / 'train'
SELF = HERE / 'controller.py'
PREV = ROOT / 'Testing/TS-T338_bonsai-update-replay/train/controller.py'
PROTOCOL = TOP / 'PROTOCOL.md'
PRIOR=ROOT/'Testing/TS-T339_training-stage-profile/train/controller.py'
LOSS=ROOT/'Production/utils/loss_utils.py'
POINT=ROOT/'Production/utils/point_utils.py'
BASELINE=ROOT/'Testing/TS-T341_custom-ssim-training/train/controller.py'
HISTORY={'TS315':ROOT/'Testing/TS-T315_stock-round-attribution/continuous-train-02/training/steps_complete.json',
         'TS338':ROOT/'Testing/TS-T338_bonsai-update-replay/train/continuous-train-01/training/steps_complete.json'}
PINS = {BASELINE:'ce2e51c517e25d44e8f9f2289e8adaf14a724c6e4a5c01550d8f1056f894442d',
        HISTORY['TS315']:'766d51dca1fbd5df6bd6a39ee7d8d096369be027ee0f309ba9416a18c9d0d59b',
        HISTORY['TS338']:'4624b6eb6746aceb8baf006d08559108190031fdd655e82b5fbe4cdf3c30b2c3',
        PRIOR:'524a09fd4c7e123b157a4cbed4a612ad34c0899c63e9f8c38111428a3e69e089',
        LOSS:'22fe01b659e7f7515ac08014b776a11018c4e9392c920521b7ebb6bfe96f7848',
        POINT:'94c856d5f1c5e5c980e1fc443294ff9315f08b26a0fc137e0a5521400f0cf5ad',
        PREV:'dccd74495ff2813975705c96d9fb1cbcebdc027a69891d59b46e24fcb6a3bcf6',
        PROTOCOL:'025ddd987cb5eae4f66d7f741266e50768eb5dde69837844c6950394ba7e5e4a'}
PREVIOUS = ROOT / 'Testing/TS-T343_bonsai_first_divergence/train'
OBSERVER = TOP/'lead/observer.py'
MODES = ('A1-edge1','A1-edge2')
STOCK = ROOT/'Testing/TS-T344_bonsai_operation_isolation'
ADAPTER = PREVIOUS.parent/'lead/candidate/edge_adapter.py'
TARGET = ROOT/'Testing/ResearchRuns/TS-T242_dec04_reconstruction_v2/images_2/DSCF5835.JPG'
PINS[HERE/'target.py']='a9cc6566c45df8f2492fbc329be24c5e1817d262f8a9b289cf5e4bcd9ea8a0c9'
PINS[ADAPTER]='3963a91e2bf1ad2bcf6877f9d61c296adb369e335867f0fa4f616d286169ed5c'
PINS[TARGET]='9abeb565def7ec6ad917981a69c4ef5fce7ebce1ba7f2be4b615bdcb39748ad7'
PINS[STOCK/'train/controller.py']='a3081ae0b6f4967ad8f538c6c9e4e3dd59907c241c4a10415cb1b5a7ab51fb20'
PINS[STOCK/'PROTOCOL.md']=PINS.pop(PROTOCOL)
PINS[PROTOCOL]='cd0ecd685b4fe195a04dc33b3df66f45e282704a2905259b24a9dafa6c44d0eb'
STOCK_PINS = {'A1-1': 'eec8170a27218a9f84228ef3f979ca75e10fb9e7f9ab7a4cd344ce5798b9ae32', 'A1-2': 'e6cc1ad58fec5a204a199465e0677d0d7d59c8a8b82ab97f752cf550d9076f94'}
PINS[PREVIOUS/'controller.py']='97bf0146bc82060169a79f2f66a6d4795c53999235a7a0430604202f5b95432f'
PINS[OBSERVER]='95465a32aa8694d073f8317688fdbd0f1d3e4200893cdca92e60a113a2600488'
SEALS={'A1':'71deb8cb6defb4374d9a2e522d165ab562e624c3a77fef6a557b2e81168735ea',
       }

def source(mode):
    return PREVIOUS/'attempt-01'/mode[:2]/'training/resume_3064.pt'

for arm,pin in SEALS.items():
    folder=source(arm).parent.parent
    receipt=folder/'training-receipt.json'
    PINS[receipt]=pin
    if receipt.resolve(strict=True)!=receipt or hashlib.sha256(receipt.read_bytes()).hexdigest()!=pin:
        raise ValueError('Changed entry receipt')
    record=json.loads(receipt.read_bytes())
    if (record['status'],record['role'],record['controller_sha256'])!=('PASS',arm,PINS[PREVIOUS/'controller.py']):
        raise ValueError('Incorrect entry receipt')
    for suffix in ('.pt','.json'):
        path=source(arm).with_suffix(suffix)
        PINS[path]=record['files_sha256'][path.name]
ROLE = 'continuous'
FIRST, LAST = 3065, 3065
STEPS=list(range(FIRST,LAST+1))
WALL = 300
CACHE = ('TMPDIR','TMP','TEMP','XDG_CACHE_HOME','MPLCONFIGDIR',
         'CLANG_MODULE_CACHE_PATH','PYTHONPYCACHEPREFIX','TORCH_EXTENSIONS_DIR','TORCH_HOME')
def require(ok, message):
    if not ok:
        raise ValueError(message)
require(Path(__file__).resolve() == SELF and all(p.resolve(strict=True) == p and
        hashlib.sha256(p.read_bytes()).hexdigest()==pin for p,pin in PINS.items()), 'Controller dependencies')
spec = importlib.util.spec_from_file_location('ts338',PREV)
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
physical, read, write, sha = c.physical, c.read, c.write, c.sha

def usage():
    total=0
    for root,dirs,files in os.walk(physical(TOP)):
        for name in dirs+files:
            path=Path(root)/name
            try:
                total+=physical(path).stat().st_size
            except FileNotFoundError:
                require(not path.is_symlink(),'Broken alias')
    require(total<c.CAP,'2 GiB total experiment cap')
    return total

def directory(name):
    require(re.fullmatch(r'(attempt|rehearsal)-[0-9]{2}',name),'Unexpected run name')
    return physical(HERE)/name

def schedule():
    rows=c.reference(ROLE)[3:4]
    require([(r['iteration'],r['camera']) for r in rows]==[(3065,'DSCF5835')],'Fixed schedule')
    return rows

def expected_sampler(source,rows):
    random_state=random.Random()
    random_state.setstate(source['rng']['python'])
    pending=source['cameras'][:]
    require(len(pending)==len(set(pending))==251,'Restore queue')
    for step,row in zip(STEPS,rows,strict=True):
        camera=pending.pop(random_state.randint(0,len(pending)-1))
        require(row['iteration']==step and camera==row['camera'],'Unexpected camera draw')
        yield step,pending[:],random_state.getstate()

class StopBeforeGate(Exception):
    pass

def adapter():
    require(sha(ADAPTER)==PINS[ADAPTER],'Objective adapter changed')
    spec=importlib.util.spec_from_file_location('edge345',ADAPTER)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    for path in module.PINS:
        module.verified(path)
    return module

def target_digest():
    import target
    require(Path(target.__file__).resolve()==HERE/'target.py','Wrong helper')
    result=target.fingerprint(target.expected(TARGET))
    require(result['sha256']=='b0d1d581c1a8e8b5f2c765c08d6296326092482af4130cf0d574b3c710af8c5b','Target mismatch')
    return result

def objective(records,targets):
    edge=adapter()
    return dict(mode='edge',calls=records,diagnostic_only=True,adapter_sha256=sha(ADAPTER),
                dependencies={str(p.relative_to(ROOT)):v for p,v in edge.PINS.items()},
                target_sha256=sha(TARGET),target_helper_sha256=sha(HERE/'target.py'),training_targets=targets,stock_receipts=STOCK_PINS)

def comparator(arm):
    folder=STOCK/'train/attempt-01'/arm
    seal=folder/'training-receipt.json'
    require(sha(seal)==STOCK_PINS[arm],'Wrong stock seal')
    r=read(seal)
    result=read(folder/'controller-result.json')
    require(r['status']=='PASS' and r['role']==arm and r['experiment_id']=='TS-T344'
            and r['source_sha256']==PINS[source('A1')] and r['observer_sha256']==PINS[OBSERVER]
            and r['controller_sha256']==PINS[STOCK/'train/controller.py']
            and r['protocol_sha256']==PINS[STOCK/'PROTOCOL.md']
            and result['status']=='COMPLETED' and result['receipt_sha256']==STOCK_PINS[arm],
            'Changed reference')
    for name,pin in r['files_sha256'].items():
        require(sha(folder/'training'/name)==pin,'Changed reference artifact')
    return folder/'training'

def check_sources(binding):
    adapter()
    target_digest()
    require((c.DATASET/'images_2/DSCF5835.JPG').resolve(strict=True)==TARGET,'Changed target')
    for arm in STOCK_PINS:
        comparator(arm)
    import torch
    horizon=c.module(c.BASE/'horizon.py')
    for arm in SEALS:
        side,state=horizon.checkpoint(torch,source(arm),PINS[source(arm)])
        require(side['iteration']==3064 and side['population']==127919 and state['binding']==binding
                and len(state['optimizer']['state'])==6 and all(int(g['step'])==3061
                for g in state['optimizer']['state'].values()),'Fixed entry mismatch')
        require(len(list(expected_sampler(state,schedule())))==1,'Entry sampler')
        del state

def train(folder,mode,calm,rehearse=False):
    import torch
    horizon=c.module(c.BASE/'horizon.py')
    horizon.EXP=folder
    legacy=horizon.legacy_module()
    readiness=c.module(c.READINESS)
    readiness.install()
    def stop(*_):
        raise StopBeforeGate()
    legacy.qualified_gpu=stop if rehearse else readiness.qualified_gpu
    require(sha(source(mode))==PINS[source(mode)],'Changed restore source')
    out=folder/'training'
    args=['horizon.py','run','--nominal-iterations','4000','--until',str(LAST),'--resume',str(source(mode)),
          '--dataset',str(c.DATASET),'--split',str(c.SPLIT),'--output',str(out),'--stability',str(calm),
          '--cache',str(folder/'cache'),'--wall-limit-seconds',str(WALL)]
    calls=[]
    with ExitStack() as stack:
        stack.enter_context(patch.object(sys,'argv',args))
        require(sha(OBSERVER)==PINS[OBSERVER],'Observer changed')
        spec=importlib.util.spec_from_file_location('observer344',OBSERVER)
        observer=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(observer)
        stack.enter_context(observer.observe(out,schedule()))
        import train as stock
        import utils.loss_utils as loss
        import target
        require(Path(target.__file__).resolve()==HERE/'target.py','Wrong helper')
        records,targets=[],[]
        edge=adapter()
        stack.enter_context(patch.object(edge,'adjusted_ssim',target.observed_adjustment(edge.adjusted_ssim,targets)))
        stack.enter_context(edge.staged(stock,loss,'edge',schedule(),records))
        stack.enter_context(patch.object(torch.optim.Adam,'step',c.observe_adam(torch,calls,schedule())))
        horizon.main()
    require(calls==STEPS,'Unexpected optimizer calls')
    write(out/'objective.json',objective(records,targets))
    write(out/'optimizer-calls.json',dict(iterations=calls,terminal_skip=False))

def protocol(out,mode,binding):
    require(read(out/'protocol.json')==dict(binding=binding,profile="none",until=LAST,
             resume_sha256=PINS[source(mode)],checkpoint_steps=STEPS,wall_limit_seconds=WALL),'Runtime binding mismatch')

def verify(folder,mode,binding,calm):
    import torch
    out=physical(folder/'training')
    protocol(out,mode,binding)
    c.gates(out,calm)
    files={'protocol.json','manifest.json','summary.json','completion.json','restore_exact.json','loader.json',
           'gpu_slow_gate.json','gpu_gate.json','steps_complete.json','steps.jsonl','optimizer-calls.json','objective.json','observation.json','observation.pt'}
    for n in STEPS:
        files.update({f'steps_through_{n}.json',f'resume_{n}.pt',f'resume_{n}.json'})
    pins={f:sha(out/f) for f in sorted(files)}
    require(read(out/'objective.json')==objective([dict(iteration=3065,camera='DSCF5835',mode='edge',
            edge_coefficient=0.1,detail_boost=1,gradient_node='SubBackward0')],[target_digest()]),'Unverified objective')
    obs=read(out/'observation.json')
    require(obs['raw_sha256']==pins['observation.pt'] and obs['route']['calls']==
            ['build_tilelist','raster_forward_tilelist','raster_backward_full_tilelist_simd'],'Observation mismatch')
    restored=read(out/'restore_exact.json')
    loader=read(out/'loader.json')
    require(restored['status']=='PASS' and restored['iteration']==3064 and restored['tensors_exact']==35
            and loader['status']=='PASS' and loader['final_count']==0 and len(set(loader['cameras']))==255,
            'Inexact restore or split')
    rows=read(out/'steps_complete.json')
    require(len(rows)==len(STEPS)
            and rows==[json.loads(line) for line in (out/'steps.jsonl').read_text().splitlines()],
            'Inconsistent logs')
    previous=0
    for row,ref in zip(rows,schedule(),strict=True):
        require((row['iteration'],row['camera'])==(ref['iteration'],ref['camera']) and row['population']==127919
                and math.isfinite(row['loss']) and previous<row['elapsed_seconds']<=WALL
                and 'timings' not in row,'Trace mismatch')
        previous=row['elapsed_seconds']
    require(read(out/'optimizer-calls.json')==dict(iterations=STEPS,terminal_skip=False),'Adam history')
    horizon=c.module(c.BASE/'horizon.py')
    _,entry=horizon.checkpoint(torch,source(mode),PINS[source(mode)])
    for n,pending,rng in expected_sampler(entry,rows):
        require(read(out/f'steps_through_{n}.json')==rows[:n-FIRST+1],'Prefix mismatches')
        side,state=horizon.checkpoint(torch,out/f'resume_{n}.pt',pins[f'resume_{n}.pt'])
        require(side['iteration']==n and side['population']==127919 and state['binding']==binding
                and state.keys()==entry.keys() and state['parameters']==entry['parameters']
                and state['scalars']==entry['scalars'] and state['cameras']==pending
                and set(pending)<=set(loader['cameras']),'Checkpoint mismatch')
        require(horizon.exact(torch,state['rng'],dict(entry['rng'],python=rng)),'Unexpected RNG state')
        arrays=state['arrays']
        require(arrays.keys()==entry['arrays'].keys(),'State key mismatch')
        for key,v in arrays.items():
            old=entry['arrays'][key]
            require(v.shape==old.shape and v.dtype==old.dtype and torch.isfinite(v).all()
                    and (v.is_floating_point() or torch.equal(v,old)), 'Array mismatch: '+key)
        opt=state['optimizer']['state']
        require(len(opt)==6 and opt.keys()==entry['optimizer']['state'].keys()
                and all(int(v['step'])==n-3 and torch.isfinite(v['exp_avg']).all()
                and torch.isfinite(v['exp_avg_sq']).all() for v in opt.values()),'Adam mismatch')
        del state,arrays,opt
    stats=read(out/'summary.json')
    require(stats['status']=='PASS' and stats['final_iteration']==LAST and stats['steps']==len(STEPS)
            and stats['population']==127919 and stats['rss_peak_bytes']>0 and 0<stats['wall_seconds']<=WALL
            and [(s['iteration'],s['stage']) for s in stats['checkpoint_serialization']]==[(n,'completed_step') for n in STEPS],
            'Summary mismatch')
    return dict(status='PASS',experiment_id='TS-T345',run=folder.parent.name,role=mode,objective='edge',adapter_sha256=sha(ADAPTER),stock_receipts=STOCK_PINS,source_role=mode[:2],observer_sha256=sha(OBSERVER),entry_receipt_sha256=SEALS[mode[:2]],
                files_sha256=pins,source_sha256=PINS[source(mode)],reference_trace_sha256=c.TRACES[ROLE],
                controller_sha256=sha(SELF),readiness_sha256=sha(c.READINESS),protocol_sha256=sha(PROTOCOL),
                prior_sha256=sha(PREV),reference_controller_sha256=sha(PRIOR),diagnostic_only=True,
                loss_sha256=sha(LOSS),point_sha256=sha(POINT),baseline_sha256=sha(BASELINE),wall_seconds=stats['wall_seconds'],rss_peak_bytes=stats['rss_peak_bytes'])

def worker(folder,mode,calm,lock):
    c.calm_check(read(calm),datetime.now(timezone.utc))
    args=[sys.executable,'-B',str(SELF),'worker',folder.parent.name,
          '--mode',mode,'--calm',str(calm),'--lock-fd',str(lock.fileno())]
    env=dict(os.environ)
    env.update({k:str(folder/'cache') for k in CACHE})
    deadline=time.monotonic()+WALL
    with (folder/'worker.log').open('x') as log,subprocess.Popen(
            args,stdout=log,stderr=subprocess.STDOUT,env=env,start_new_session=True,
            pass_fds=(lock.fileno(),)) as proc:
        try:
            while proc.poll() is None:
                left=deadline-time.monotonic()
                require(left>0,'Worker deadline expired')
                usage()
                try:
                    proc.wait(timeout=min(1,left))
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid,signal.SIGTERM)
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid,signal.SIGKILL)
                    proc.wait()
    if proc.returncode:
        done=folder/'training/completion.json'
        if done.exists() and read(done)['status']=='DEFERRED':
            raise TimeoutError('Immediate gate deferred')
        raise RuntimeError('Worker failed')
    return time.monotonic()+WALL-deadline

def interrupt(*_):
    raise TimeoutError('Controller interrupted or readiness expired')

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('action',choices=['rehearse','launch','worker'])
    cli.add_argument('run')
    cli.add_argument('--mode',choices=MODES)
    cli.add_argument('--calm',type=Path)
    cli.add_argument('--lock-fd',type=int)
    args=cli.parse_args()
    run=directory(args.run)
    require(sha(SELF)==os.environ['TS345_PIN'],'Changed controller')
    require(not any(k.startswith('TRIANGLE_') for k in os.environ),'Unexpected inherited overrides')
    if args.action=='worker':
        require(args.run.startswith('attempt-') and args.mode and args.lock_fd is not None,'Wrong worker')
        folder=physical(run/args.mode)
        require(os.path.samestat(os.fstat(args.lock_fd),physical(c.LOCK).stat())
                and physical(args.calm).parent==folder/'calm','Invalid project lease')
        fcntl.flock(args.lock_fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        c.calm_check(read(args.calm),datetime.now(timezone.utc))
        train(folder,args.mode,args.calm)
        return
    dry=args.action=='rehearse'
    require(args.run.startswith('rehearsal-' if dry else 'attempt-'),'Wrong launch type')
    run.mkdir()
    binding=c.preflight(ROLE)
    check_sources(binding)
    require(shutil.disk_usage(TOP).free>c.CAP and usage()<c.CAP-900*1024**2,'Headroom')
    if dry:
        for mode in MODES:
            folder=run/mode
            folder.mkdir()
            (folder/'cache').mkdir()
            calm=folder/'unused.json'
            write(calm,{})
            try:
                train(folder,mode,calm,True)
            except StopBeforeGate:
                protocol(folder/'training',mode,binding)
            else:
                raise AssertionError('Expected pre-gate stop')
        write(run/'dry.json',dict(status='PASS',modes=MODES,stop='before GPU gate',
              controller_sha256=sha(SELF),protocol_sha256=sha(PROTOCOL),observer_sha256=sha(OBSERVER),
              runtime={m:sha(run/m/'training/protocol.json') for m in MODES}))
        print('CPU rehearsal PASS',sha(run/'dry.json'))
        return
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGALRM):
        signal.signal(sig,interrupt)
    readiness=c.module(c.READINESS)
    with physical(c.LOCK).open('rb') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for mode in MODES[MODES.index(args.mode) if args.mode else 0:]:
            folder=run/mode
            folder.mkdir()
            (folder/'cache').mkdir()
            (folder/'calm').mkdir()
            start=time.monotonic()
            result=dict(status='INCOMPLETE',experiment_id='TS-T345',role=mode,run=run.name)
            try:
                signal.alarm(500)
                try:
                    calm=readiness.observe(folder,time.time()+500,mode,0)
                finally:
                    signal.alarm(0)
                result['worker_seconds']=worker(folder,mode,calm,lock)
                record=verify(folder,mode,binding,calm)
                write(folder/'training-receipt.json',record)
                result.update(status='COMPLETED',receipt_sha256=sha(folder/'training-receipt.json'))
            except TimeoutError as err:
                result.update(status='DEFERRED',reason=str(err))
                raise
            finally:
                result.update(elapsed_seconds=time.monotonic()-start,charged_bytes=usage())
                write(folder/'controller-result.json',result)
                print(json.dumps(result),flush=True)
if __name__=='__main__':
    main()

