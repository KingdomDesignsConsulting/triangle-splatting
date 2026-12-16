"""Kitchen resumed 4000 vs sealed fresh 3000. Fixed TS348 training views only."""
import argparse,fcntl,hashlib,importlib.util,json,os,re,shutil,signal,subprocess,sys,time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path.cwd().resolve()
TOP=ROOT/'Testing/TS-T349_kitchen_continuation'
HERE=TOP/'score'
SELF=HERE/'resume.py'
OLD=ROOT/'Testing/TS-T348_indoor_4000_screen'
PREV=OLD/'score/eval348.py'
TRAIN=TOP/'bridge/controller.py'
PROTOCOL=TOP/'PROTOCOL.md'
DETAILS=TOP/'GATE-DETAILS.md'
FRESH=OLD/'train/kitchen-train-01'
BASE=OLD/'score/kitchen-score-01'
ID='TS-T349'
SCENE='kitchen'
PINS={PREV:'4d4097e52bb5888da9e8aee0633ec3bf71ed964236f13d660cea89292ae41d0d',
      TRAIN:'321e3d9ddcf7fd20906a8ea0d670b6a9fbf2a5763758d65a8e5115db28712842',
      PROTOCOL:'25c70770c52c0a7e0c1f24752e7deb63f341a36d0b1595b07eed0ed75192bd25',
      DETAILS:'dd5f8fcf753393fa92b00140cdcd30d33e31024be223548dc0fba32eeb7bb1e8',
      FRESH/'training-receipt.json':'a8aab225826dcfe05e50a87e90f8eca1effa1154d209b2f18b743ce6a068eceb',
      BASE/'score-receipt.json':'3c20f7fcea2bf4df1249b10e2f07c0a473b4cab8112817b862a6e98d0acbae5f',
      BASE/'evaluation/evaluation.json':'f06fab4758e801a766ccc67dc954f5b5da8b6a9407ad82a98033f65599392ad2',
      TOP/'verify/quality/fresh.json':'55979644b556f5e94ec755845bbbe115536de3c17698d0ccd42d4ade3a83a07a'}
if SELF!=Path(__file__).resolve() or not all(p.resolve(strict=True)==p and hashlib.sha256(p.read_bytes()).hexdigest()==pin for p,pin in PINS.items()):
    raise ValueError('Unverified scorer dependency')
spec=importlib.util.spec_from_file_location('ts348score',PREV)
s=importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
c,e=s.c,s.e
require,sha,read,write=s.require,s.sha,s.read,s.write
monitor_setup=s.monitor_setup
CACHE=s.CACHE

def usage():
    total=0
    for root,dirs,files in os.walk(c.physical(TOP)):
        for name in dirs+files:
            path=Path(root)/name
            try:total+=c.physical(path).stat().st_size
            except FileNotFoundError:require(not path.is_symlink(),'Invalid output path')
    require(total<2**31,'Combined 2 GiB cap')
    return total

def fixture():
    x=s.prepare(SimpleNamespace(scene=SCENE,training_run=FRESH.name,receipt_sha256=PINS[FRESH/'training-receipt.json']),None,False)
    x.plan['lineage']=dict(id=FRESH.name,sha256=sha(BASE/'lineage.json'))
    require(read(BASE/'controller-result.json')['receipt_sha256']==PINS[BASE/'score-receipt.json'] and
            read(BASE/'score-receipt.json')['quality']==s.validate(BASE,x) and s.validate(BASE,x)['passed']
            and read(TOP/'verify/quality/fresh.json')['status']=='PASS','Unverified reference')
    return x

def arm(role,name,pin):
    require(role in ('replay','skip') and re.fullmatch(role+r'-[0-9]{2}',name),'Unexpected 4K arm')
    folder=c.physical(TOP/'bridge'/name)
    out=folder/'training'
    seal=folder/'training-receipt.json'
    require(sha(seal)==pin,'Changed training receipt')
    r=read(seal)
    result=read(folder/'controller-result.json')
    require(result['status']=='COMPLETED' and result['receipt_sha256']==pin and
            r['status']=='PASS' and r['run']==name and r['scene']==SCENE and r['role']==role and
            r['experiment_id']==ID and r['controller_sha256']==sha(TRAIN) and r['protocol_sha256']==sha(PROTOCOL) and
            (r['split_sha256'],r['summary_sha256'])==s.INPUT_PINS[SCENE] and r['readiness_sha256']==sha(c.READINESS)
            and r['nominal']==4000 and r['source_sha256']==r['active_source_sha256'],'Unexpected training identity')
    pins=r['files_sha256']
    require(all(Path(k).name==k and sha(out/k)==h for k,h in pins.items()),'Changed producer data')
    start,end,wall,calls=(3000,3999,570,999) if role=='replay' else (3999,4000,300,0)
    restore=read(out/'restore_exact.json')
    require(r['step']==end and r['optimizer_calls']==calls and restore['status']=='PASS'
            and restore['iteration']==start and restore['tensors_exact']==35
            and 0<r['resources']['rss_peak_bytes']<=12*2**30 and 0<r['resources']['wall_seconds']<=wall
            and 0<result['worker_seconds']<=wall,'Unsafe producer')
    ref=read(FRESH/'training/steps_complete.json')[start:end]
    rows=read(out/'steps_complete.json')
    require(len(rows)==end-start and all((v['iteration'],v['camera'])==(w['iteration'],w['camera']) for v,w in zip(rows,ref)),'Sampler drift')
    gate=read(out/'gpu_slow_gate.json')
    matches=[p for p in (folder/'calm').glob('*.json') if read(p)==gate]
    require(len(matches)==1,'Training window unavailable')
    c.gates(out,matches[0])
    return out,r

def prepare(a,run,create):
    x=fixture()
    out,r=arm('skip',a.training_run,a.receipt_sha256)
    _,prev=arm('replay',r['predecessor_run'],r['predecessor_sha256'])
    require(prev['predecessor_sha256']==PINS[FRESH/'training-receipt.json'] and
            prev['source_sha256']==x.lineage['checkpoints']['3000'] and
            r['source_sha256']==prev['files_sha256']['resume_3999.pt'],'Broken chain')
    path=out/'resume_4000.pt'
    side=read(path.with_suffix('.json'))
    require(side['resumable'] and side['iteration']==4000 and side['sha256']==r['files_sha256'][path.name]
            and 0<side['bytes']==path.stat().st_size<=256*2**20 and side['population']==r['prune']['population_after'],'Wrong checkpoint')
    x.checkpoints['4000']=path,side
    x.lineage.update(experiment_id=ID,id=a.training_run,training_receipt_sha256=a.receipt_sha256,
        protocol_sha256=r['files_sha256']['protocol.json'],trace_sha256=r['files_sha256']['steps_complete.json'],
        predecessor_run=r['predecessor_run'],predecessor_sha256=r['predecessor_sha256'],
        baseline_receipt_sha256=PINS[FRESH/'training-receipt.json'])
    x.lineage['checkpoints']['4000']=side['sha256']
    x.plan.update(experiment_id=ID)
    if run:
        if create:write(run/'lineage.json',x.lineage)
        x.plan['lineage']=dict(id=a.training_run,sha256=sha(run/'lineage.json'))
        if create:write(run/'plan.json',x.plan)
        require(read(run/'lineage.json')==x.lineage and read(run/'plan.json')==x.plan,'Score plan changed')
    return x

def child(a,run):
    require(os.path.samestat(os.fstat(a.fd),c.physical(c.LOCK).stat()) and
            c.physical(a.calm).parent==run/'calm','Worker lease')
    fcntl.flock(a.fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
    inputs=prepare(a,run,False)
    monitor_setup()
    with patch.object(e,'EXPERIMENT',run):
        e.evaluate(SimpleNamespace(output=run/'evaluation',stability=a.calm,plan_sha256=sha(run/'plan.json')),inputs)

    import resource
    write(run/"score-memory.json",dict(rss_peak_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))

def launch(a,run,lock,calm):
    cmd=[sys.executable,'-B',str(SELF),'worker',*sys.argv[2:],'--fd',str(lock.fileno()),'--calm',str(calm)]
    deadline=time.monotonic()+300
    with (run/'worker.log').open('x') as log,subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,
           pass_fds=(lock.fileno(),),start_new_session=True) as p:
        try:
            while p.poll() is None:
                left=deadline-time.monotonic()
                require(left>0,'Scoring timeout')
                usage()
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


def delta(ref,new):
    require(set(ref)==set(new)==set(e.VIEWS),'Comparator camera mismatch')
    require(all(set(ref[k])==set(new[k]) for k in ref),'Comparator metric mismatch')
    diff={k:{m:new[k][m]-ref[k][m] for m in ref[k]} for k in ref}
    peaks={m:max(abs(diff[k][m]) for k in ref) for m in ref[e.VIEWS[0]]}
    passed=all(v<=(.001 if m=='psnr' else .0001) for m,v in peaks.items())
    return dict(passed=passed,max_abs=peaks,per_camera_delta=diff)

def validate(run,inputs):
    verdict=s.validate(run,inputs)
    old=read(BASE/'evaluation/evaluation.json')['checkpoints']
    now=read(run/'evaluation/evaluation.json')['checkpoints']
    baseline=delta(old['3000']['per_camera'],now['3000']['per_camera'])
    endpoint=delta(old['4000']['per_camera'],now['4000']['per_camera'])
    endpoint.pop('passed')
    peak=read(run/'score-memory.json')['rss_peak_bytes']
    require(0<peak<=12*2**30,'Scoring RSS')
    write(run/'repeat.json',dict(baseline=baseline,endpoint_drift=endpoint,reference_sha256=PINS[BASE/'evaluation/evaluation.json']))
    return verdict,baseline['passed'],peak
def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('action',choices=('score','worker'),nargs='?')
    cli.add_argument('--preflight',action='store_true')
    cli.set_defaults(scene=SCENE)
    for arg in ('run','training-run','receipt-sha256'):cli.add_argument('--'+arg)
    cli.add_argument('--fd',type=int)
    cli.add_argument('--calm',type=Path)
    a=cli.parse_args()
    require(not any(k.startswith('TRIANGLE_') for k in os.environ),'Inherited overrides')
    require(bool(a.training_run)==bool(a.receipt_sha256),'Supply complete training receipt')
    if a.preflight:
        require(not a.action and not a.run,'Unexpected launch')
        monitor_setup()
        if a.training_run:
            import torch
            inputs=prepare(a,None,False)
            e.verify_states(torch,inputs)
        else:
            inputs=fixture()
        print(json.dumps(dict(status='PASS',scene=a.scene,adapter_sha256=sha(SELF),
                              receipt_sha256=a.receipt_sha256,cameras=inputs.cameras,train=len(inputs.train))))
        return
    require(a.action and a.training_run and re.fullmatch(r'resumed-score-[0-9]{2}',a.run)
            and sha(SELF)==os.environ['TS349_SCORE_PIN'],'Launch identity')
    run=c.physical(HERE)/a.run
    if a.action=='worker':return child(a,run)
    require(a.fd is None and a.calm is None,'Worker parameters')
    for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGALRM):signal.signal(sig,c.interrupted)
    run.mkdir()
    (run/'cache').mkdir()
    (run/'calm').mkdir()
    os.environ.update({key:str(run/'cache') for key in CACHE})
    start=time.monotonic()
    result=dict(experiment_id=ID,status='INCOMPLETE',scene=a.scene,run=a.run)
    try:
        import torch
        inputs=prepare(a,run,True)
        e.verify_states(torch,inputs)
        require(usage()<2**31-64*1024**2 and shutil.disk_usage(TOP).free>=12*2**30,'Output headroom')
        r=monitor_setup()
        with c.physical(c.LOCK).open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            signal.alarm(500)
            try:calm=r.observe(run,time.time()+500,a.scene,0)
            finally:signal.alarm(0)
            worker=launch(a,run,lock,calm)
        verdict,stable,peak=validate(run,inputs)
        seal=dict(experiment_id=ID,status='PASS',scene=a.scene,run=a.run,training_run=a.training_run,
            training_receipt_sha256=a.receipt_sha256,scorer_sha256=sha(SELF),trainer_sha256=sha(TRAIN),
            protocol_sha256=sha(PROTOCOL),readiness_sha256=sha(c.READINESS),worker_seconds=worker,
            evaluation_sha256=sha(run/'evaluation/evaluation.json'),plan_sha256=sha(run/'plan.json'),
            lineage_sha256=sha(run/'lineage.json'),quality=verdict,comparator_passed=stable,gate_sha256=sha(DETAILS),rss_peak_bytes=peak,repeat_sha256=sha(run/'repeat.json'))
        write(run/'score-receipt.json',seal)
        result.update(status='COMPLETED',receipt_sha256=sha(run/'score-receipt.json'),quality=verdict,comparator_passed=stable,charged_bytes=usage())
    except (BlockingIOError,TimeoutError) as exc:
        result.update(status='DEFERRED',reason=str(exc))
        raise
    finally:
        result['elapsed_seconds']=time.monotonic()-start
        write(run/'controller-result.json',result)
        print(json.dumps(result))
if __name__=='__main__':main()
