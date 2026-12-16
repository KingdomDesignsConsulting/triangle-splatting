"""TS-T346 adapter for the sealed TS-T309 fixed-view evaluator. Run via Testing/run.py."""
import argparse, fcntl, hashlib, importlib.util, json, os, re, shutil, signal, subprocess, sys, time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path.cwd().resolve()
TOP=ROOT/'Testing/TS-T346_bonsai_4000_matched_screen'
HERE=TOP/'score'
SELF=HERE/'evaluate.py'
BASE=ROOT/'Testing/TS-T309_4k-structural-resume-bridge'
CAMPAIGN=BASE/'campaign-4000-20261211'
PLAN=CAMPAIGN/'continuous-evaluation-plan.json'
OLD=CAMPAIGN/'evaluate-continuous-attempt-01'
TRAIN=TOP/'train/controller.py'
SCORER=BASE/'evaluate_training_quality.py'
PINS={TRAIN:'8717cf60d5271de70c5617de37c12294cce0bfbf60a9cfc2e37c5664f7f85d52',
      SCORER:'df1921fbba85ff5847fd3e2fbda8517aee60d410401ff67d85535152b4d5c668',
      PLAN:'b814a5fe66b3a0d25f24c8e62569366845d6925d0a230a0e02116560fed91b2a',
      OLD/'evaluation.json':'fe812a1646e9727d27c3a93480fad92faee069c4227d8613647af54217710611',
      TOP/'PROTOCOL.md':'43ad3e80def7e3be5138e9bccf8ea13a68ece825758f83d924146cafa9979644'}

def require(ok,why):
    if not ok: raise ValueError(why)

def load(path):
    spec=importlib.util.spec_from_file_location('ts346_'+path.stem,path)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

require(Path(__file__).resolve()==SELF and all(p.resolve(strict=True)==p and
        hashlib.sha256(p.read_bytes()).hexdigest()==h for p,h in PINS.items()),'Unverified scoring dependency')
t,e=load(TRAIN),load(SCORER)
c=t.c
sha,read,write=c.sha,c.read,c.write

def quality(a,b):
    metrics=e.compare_quality(a,b)
    mean,relative=metrics['mean_delta'],metrics['mean_relative_delta']
    worst=max(b[k]['detail_mae']/a[k]['detail_mae']-1 for k in e.VIEWS)
    checks=dict(detail=relative['detail_mae']<=-.05,fine=relative['fine_relative_error']<=-.03,
        views=metrics['cameras_with_detail_improvement']>=8,mean_psnr=mean['psnr']>=-.05,
        worst_psnr=metrics['worst_psnr_delta']>=-.25,ssim=mean['ssim']>=-.001,
        lpips=mean['lpips']<=.002,worst_detail=worst<=.10)
    return dict(checks=checks,worst_detail_increase=worst,passed=all(checks.values()))

def archive():
    import torch
    inputs=e.prepare(PLAN,PINS[PLAN])
    e.verify_states(torch,inputs)
    c.gates(OLD,OLD/'gpu_slow_gate.json')
    result=read(OLD/'evaluation.json')
    x,y=[result['checkpoints'][k]['per_camera'] for k in e.STEPS]
    status=quality(x,y)
    require(result['plan_sha256']==PINS[PLAN] and result['evaluator_sha256']==PINS[SCORER]
            and e.compare_quality(x,y)==result['comparison']
            and {k for k,v in status['checks'].items() if not v}=={'detail','worst_psnr'},'Archive replay')
    return status

def folder(mode,name):
    require(mode in t.COEF and re.fullmatch(mode+r'-score-[0-9]{2}',name),'Score name')
    return c.physical(HERE)/name

def prepare(a,run,create):
    arm=t.directory(a.mode,a.training_run)
    receipt=t.receipt(arm,a.mode,a.receipt_sha256)
    pins=receipt['files_sha256']
    endpoint=arm/'training/resume_4000.pt'
    lineage=run/'lineage.json'
    plan=read(PLAN)
    parent=e.document(c.physical(ROOT/plan['lineage']['path']),plan['lineage']['sha256'])
    plan['checkpoints']['4000']=dict(path=str(endpoint.relative_to(ROOT)),sha256=pins[endpoint.name])
    parent.update(id='TS-T346-'+arm.name,protocol_sha256=pins['protocol.json'],
                  trace_sha256=pins['steps_complete.json'],training_receipt_sha256=a.receipt_sha256)
    parent['checkpoints']['4000']=pins[endpoint.name]
    if create:write(lineage,parent)
    require(read(lineage)==parent,'Lineage mismatch')
    plan['lineage']=dict(id=parent['id'],path=str(lineage.relative_to(ROOT)),sha256=sha(lineage))
    path=run/'plan.json'
    if create:write(path,plan)
    require(read(path)==plan,'Plan mismatch')
    # Only these four physical plan inputs and the archived baseline sidecar may cross roots.
    baseline=ROOT/plan['checkpoints']['3000']['path']
    weights=ROOT/plan['torch_cache']
    def allowed(name,*,directory=False):
        p=ROOT/name
        require((p in (lineage,baseline,endpoint) and not directory) or (p==weights and directory),'Input outside plan')
        return c.physical(p)
    physical=e.physical
    def restricted(p,*,inside=ROOT,directory=False):
        if inside==TOP:
            require(p in (path,baseline.with_suffix('.json'),endpoint.with_suffix('.json')),'Unapproved plan path')
            return c.physical(p)
        return physical(p,inside=inside,directory=directory)
    with patch.object(e,'EXPERIMENT',TOP),patch.object(e,'relative_input',allowed),patch.object(e,'physical',restricted):
        return e.prepare(path,sha(path))

def monitor_setup():
    sys.path.insert(0,str(ROOT/'diagnostics/metal_native_child_sort_v1'))
    import monitor
    require(Path(monitor.__file__).resolve()==ROOT/'diagnostics/metal_native_child_sort_v1/monitor.py'
            and sha(Path(monitor.__file__))==c.PINS[Path(monitor.__file__)],'Monitor changed')
    r=c.module(c.READINESS)
    r.install()
    return r

def child(a,run):
    require(os.path.samestat(os.fstat(a.fd),c.physical(c.LOCK).stat()) and
            c.physical(a.calm).parent==run/'calm','Worker lease')
    fcntl.flock(a.fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
    inputs=prepare(a,run,False)
    monitor_setup()
    with patch.object(e,'EXPERIMENT',run):
        e.evaluate(SimpleNamespace(output=run/'evaluation',stability=a.calm,plan_sha256=sha(run/'plan.json')),inputs)

def launch(a,run,lock,calm):
    cmd=[sys.executable,'-B',str(SELF),'worker',*sys.argv[2:],'--fd',str(lock.fileno()),'--calm',str(calm)]
    deadline=time.monotonic()+300
    with (run/'worker.log').open('x') as log,subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,
           pass_fds=(lock.fileno(),),start_new_session=True) as p:
        try:
            while p.poll() is None:
                left=deadline-time.monotonic()
                require(left>0,'Scoring timeout')
                t.usage()
                try:p.wait(timeout=min(left,1))
                except subprocess.TimeoutExpired:pass
        finally:
            if p.poll() is None:
                os.killpg(p.pid,signal.SIGTERM)
                try:p.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid,signal.SIGKILL)
                    p.wait()
    done=run/'evaluation/completion.json'
    if done.exists() and read(done)['status']=='DEFERRED':raise TimeoutError('Immediate GPU check deferred')
    require(p.returncode==0,'Score worker failed')
    c.gates(run/'evaluation',calm)
    return time.monotonic()+300-deadline

def validate(run):
    doc=read(run/'evaluation/evaluation.json')
    plan=read(run/'plan.json')
    old=read(OLD/'evaluation.json')
    require(all(doc[k]==old[k] for k in ('status','scope','experiment_id','checkpoint_phase','runtime_sha256',
            'evaluator_sha256','split_sha256','original_engine_sha256','map_hashes','weight_sha256','development_cameras'))
            and doc['plan_sha256']==sha(run/'plan.json') and doc['lineage_sha256']==sha(run/'lineage.json')
            and doc['lineage']==read(run/'lineage.json') and all(doc['checkpoints'][k]['checkpoint_sha256']
            ==plan['checkpoints'][k]['sha256'] for k in e.STEPS),'Score binding')
    x,y=[doc['checkpoints'][k]['per_camera'] for k in e.STEPS]
    require(doc['comparison']==e.compare_quality(x,y),'Changed score arithmetic')
    reference=old['checkpoints']['3000']['per_camera']
    require(all(abs(x[n][key]-v)<=(.001 if key=='psnr' else .0001)
            for n,metrics in reference.items() for key,v in metrics.items()),'3000 baseline drift')
    return quality(x,y)

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('action',choices=('score','worker'),nargs='?')
    cli.add_argument('--preflight',action='store_true')
    cli.add_argument('--mode',choices=t.COEF)
    for k in ('run','training-run','receipt-sha256'):cli.add_argument('--'+k)
    cli.add_argument('--fd',type=int)
    cli.add_argument('--calm',type=Path)
    a=cli.parse_args()
    require(not any(k.startswith('TRIANGLE_') for k in os.environ),'Unexpected renderer overrides')
    if a.preflight:
        require(not a.action,'Ambiguous command')
        print(json.dumps(dict(status='PASS',adapter_sha256=sha(SELF),archive=archive())))
        return
    require(a.action and sha(SELF)==os.environ.get('TS346_SCORE_PIN'),'Missing score pin')
    run=folder(a.mode,a.run)
    if a.action=='worker':return child(a,run)
    require(a.fd is None and a.calm is None,'Unexpected worker parameters')
    for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGALRM):signal.signal(sig,c.interrupted)
    t.setup(run)
    start=time.monotonic()
    result=dict(experiment_id=t.ID,status='INCOMPLETE',mode=a.mode,run=a.run)
    try:
        import torch
        inputs=prepare(a,run,True)
        e.verify_states(torch,inputs)
        require(t.usage()<c.CAP-64*1024**2 and shutil.disk_usage(TOP).free>c.CAP,'Output headroom')
        r=monitor_setup()
        with c.physical(c.LOCK).open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            signal.alarm(500)
            try:calm=r.observe(run,time.time()+500,a.mode,0)
            finally:signal.alarm(0)
            worker=launch(a,run,lock,calm)
        verdict=validate(run)
        receipt=dict(experiment_id=t.ID,status='PASS',mode=a.mode,run=a.run,training_run=a.training_run,
            training_receipt_sha256=a.receipt_sha256,scorer_sha256=sha(SELF),trainer_sha256=sha(TRAIN),
            protocol_sha256=sha(TOP/'PROTOCOL.md'),readiness_sha256=sha(c.READINESS),worker_seconds=worker,
            evaluation_sha256=sha(run/'evaluation/evaluation.json'),plan_sha256=sha(run/'plan.json'),
            lineage_sha256=sha(run/'lineage.json'),quality=verdict)
        write(run/'score-receipt.json',receipt)
        result.update(status='COMPLETED',receipt_sha256=sha(run/'score-receipt.json'),quality=verdict,charged_bytes=t.usage())
    except (BlockingIOError,TimeoutError) as exc:
        result.update(status='DEFERRED',reason=str(exc))
        raise
    finally:
        result['elapsed_seconds']=time.monotonic()-start
        write(run/'controller-result.json',result)
        print(json.dumps(result),flush=True)

if __name__=='__main__':main()
