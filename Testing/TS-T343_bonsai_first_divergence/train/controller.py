"""TS-T343 isolated diagnostic. Run with Testing/run.py under a fresh directory."""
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
TOP = ROOT / 'Testing/TS-T343_bonsai_first_divergence'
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
        PROTOCOL:'224ca0cabf832a65be599a2cf03d0e9b86ed0ba89d539e605ac32265e8fadac0'}
MODES = ('A1','A2')
ROLE = 'continuous'
FIRST, LAST = 3062, 3065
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
    return c.reference(ROLE)[:LAST-FIRST+1]

def expected_sampler(source,rows):
    random_state=random.Random()
    random_state.setstate(source['rng']['python'])
    pending=source['cameras'][:]
    require(len(pending)==len(set(pending))==254,'Restore queue')
    for step,row in zip(STEPS,rows,strict=True):
        camera=pending.pop(random_state.randint(0,len(pending)-1))
        require(row['iteration']==step and camera==row['camera'],'Unexpected camera draw')
        yield step,pending[:],random_state.getstate()

class StopBeforeGate(Exception):
    pass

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
    require(sha(c.source(ROLE))==c.STATES[ROLE],'Changed restore source')
    out=folder/'training'
    args=['horizon.py','run','--nominal-iterations','4000','--until',str(LAST),'--checkpoint-step',*map(str,STEPS[:-1]),'--resume',str(c.source(ROLE)),
          '--dataset',str(c.DATASET),'--split',str(c.SPLIT),'--output',str(out),'--stability',str(calm),
          '--cache',str(folder/'cache'),'--wall-limit-seconds',str(WALL)]
    calls=[]
    with ExitStack() as stack:
        stack.enter_context(patch.object(sys,'argv',args))
        stack.enter_context(patch.object(torch.optim.Adam,'step',c.observe_adam(torch,calls,schedule())))
        horizon.main()
    require(calls==STEPS,'Unexpected optimizer calls')
    write(out/'optimizer-calls.json',dict(iterations=calls,terminal_skip=False))

def protocol(out,mode,binding):
    require(read(out/'protocol.json')==dict(binding=binding,profile="none",until=LAST,
             resume_sha256=c.STATES[ROLE],checkpoint_steps=STEPS,wall_limit_seconds=WALL),'Runtime binding mismatch')

def verify(folder,mode,binding,calm):
    import torch
    out=physical(folder/'training')
    protocol(out,mode,binding)
    c.gates(out,calm)
    files={'protocol.json','manifest.json','summary.json','completion.json','restore_exact.json','loader.json',
           'gpu_slow_gate.json','gpu_gate.json','steps_complete.json','steps.jsonl','optimizer-calls.json'}
    for n in STEPS:
        files.update({f'steps_through_{n}.json',f'resume_{n}.pt',f'resume_{n}.json'})
    pins={f:sha(out/f) for f in sorted(files)}
    restored=read(out/'restore_exact.json')
    loader=read(out/'loader.json')
    require(restored['status']=='PASS' and restored['iteration']==3061 and restored['tensors_exact']==35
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
    _,source=horizon.checkpoint(torch,c.source(ROLE),c.STATES[ROLE])
    for n,pending,rng in expected_sampler(source,rows):
        require(read(out/f'steps_through_{n}.json')==rows[:n-FIRST+1],'Prefix mismatches')
        side,state=horizon.checkpoint(torch,out/f'resume_{n}.pt',pins[f'resume_{n}.pt'])
        require(side['iteration']==n and side['population']==127919 and state['binding']==binding
                and state.keys()==source.keys() and state['parameters']==source['parameters']
                and state['scalars']==source['scalars'] and state['cameras']==pending
                and set(pending)<=set(loader['cameras']),'Checkpoint mismatch')
        require(horizon.exact(torch,state['rng'],dict(source['rng'],python=rng)),'Unexpected RNG state')
        arrays=state['arrays']
        require(arrays.keys()==source['arrays'].keys(),'State key mismatch')
        for key,v in arrays.items():
            old=source['arrays'][key]
            require(v.shape==old.shape and v.dtype==old.dtype and torch.isfinite(v).all()
                    and (v.is_floating_point() or torch.equal(v,old)), 'Array mismatch: '+key)
        opt=state['optimizer']['state']
        require(len(opt)==6 and opt.keys()==source['optimizer']['state'].keys()
                and all(int(v['step'])==n-3 and torch.isfinite(v['exp_avg']).all()
                and torch.isfinite(v['exp_avg_sq']).all() for v in opt.values()),'Adam mismatch')
        del state,arrays,opt
    stats=read(out/'summary.json')
    require(stats['status']=='PASS' and stats['final_iteration']==LAST and stats['steps']==len(STEPS)
            and stats['population']==127919 and stats['rss_peak_bytes']>0 and 0<stats['wall_seconds']<=WALL
            and [(s['iteration'],s['stage']) for s in stats['checkpoint_serialization']]==[(n,'completed_step') for n in STEPS],
            'Summary mismatch')
    return dict(status='PASS',experiment_id='TS-T343',run=folder.parent.name,role=mode,source_role=ROLE,
                files_sha256=pins,source_sha256=c.STATES[ROLE],reference_trace_sha256=c.TRACES[ROLE],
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
    require(sha(SELF)==os.environ['TS343_PIN'],'Changed controller')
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
              controller_sha256=sha(SELF),protocol_sha256=sha(PROTOCOL),
              runtime={m:sha(run/m/'training/protocol.json') for m in MODES}))
        print('CPU rehearsal PASS',sha(run/'dry.json'))
        return
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGALRM):
        signal.signal(sig,interrupt)
    readiness=c.module(c.READINESS)
    with physical(c.LOCK).open('rb') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for mode in MODES:
            folder=run/mode
            folder.mkdir()
            (folder/'cache').mkdir()
            (folder/'calm').mkdir()
            start=time.monotonic()
            result=dict(status='INCOMPLETE',experiment_id='TS-T343',role=mode,run=run.name)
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
