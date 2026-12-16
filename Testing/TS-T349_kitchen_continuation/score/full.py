"""Kitchen 4000,5000,6000. Keep TS309 image scoring intact. Bind extended states separately."""
import argparse,copy,fcntl,hashlib,importlib.util,inspect,json,os,re,shutil,signal,subprocess,sys,time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path.cwd().resolve()
TOP=ROOT/'Testing/TS-T349_kitchen_continuation'
HERE=TOP/'score'
SELF=HERE/'full.py'
PRIOR=HERE/'resume.py'
TRAIN=TOP/'train/controller.py'
BIND=TOP/'train/rebind-01'
PINS={PRIOR:'f209ad8634724f1f9da169bb80dc8cc09f5eb49d91a1e4321171be797c360314',
      TRAIN:'3273b247373b54c33e66076fdd3cdd7db0011ecc2745a42eb048c52bb887207b',
      TRAIN.parent/'plan.py':'a610ce485fd50d8825be85008d31420c553e85320401864cb433b35a16a1e08a',
      TRAIN.parent/'runtime.py':'af547a9e3b9c98881bbded7bc7973b17f0672f7f0802538179fbf6f8f4345df2'}
if SELF!=Path(__file__).resolve() or not all(p.resolve(strict=True)==p and hashlib.sha256(p.read_bytes()).hexdigest()==pin for p,pin in PINS.items()):
    raise ValueError('Changed scorer binding')
spec=importlib.util.spec_from_file_location('ts349resume',PRIOR)
r=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
s,e,c=r.s,r.e,r.c
require,read,write,sha,usage=r.require,r.read,r.write,r.sha,r.usage
PROTOCOL,DETAILS,SCENE,ID,CACHE=r.PROTOCOL,r.DETAILS,r.SCENE,r.ID,r.CACHE
monitor_setup=r.monitor_setup
STEPS=('4000','5000','6000')

def projected(binding):
    b=copy.deepcopy(binding)
    i=b['recipe'].index('--iterations')+1
    require(b['recipe'][i]=='4000' and b['resolved_options']['iterations']==4000,'Source horizon differs')
    b['recipe'][i]='6001'
    b['resolved_options']['iterations']=6001
    return b

def report(result):
    x=result['4000']['per_camera']
    return {key:e.compare_quality(x,result[key]['per_camera'])|dict(delta_direction=key+' minus 4000')
            for key in STEPS[1:]}

# Rewrite only the nominal check on the two new steps and the final comparison dispatch.
def bind(fn,anchor,replacement):
    src=inspect.getsource(fn)
    require(src.count(anchor)==1,'Evaluator anchor changed')
    ns=dict(vars(e),report=report,verify_states=verify_states)
    exec(compile(src.replace(anchor,replacement),str(s.SCORER)+' [TS349 comparisons]','exec'),ns)
    return ns[fn.__name__]

def verify_states(torch,inputs):
    check=bind(e.load_checkpoint,'binding["resolved_options"]["iterations"] == 4000','binding["resolved_options"]["iterations"] == 6001')
    states={k:(e.load_checkpoint if k=='4000' else check)(torch,inputs.checkpoints[k],inputs.map_pins) for k in STEPS}
    expect=projected(states['4000']['binding'])
    require(expect==inputs.binding and all(states[k]['binding']==expect for k in STEPS[1:]),'Horizon projection mismatch')
    return states

def evaluator():
    return bind(e.evaluate,'compare_quality(result["3000"]["per_camera"], result["4000"]["per_camera"])','report(result)')

def fixture():
    x=r.fixture()
    evaluator()
    return x

def checked(path,pin,status):
    require(sha(path)==pin,'Wrong approval digest')
    doc=read(path)
    require(doc['status']==status and doc['experiment_id']==ID and doc['scene']==SCENE,'Unapproved control')
    return doc

def arm(mode,name,pin):
    require(mode in ('full','cold','producer') and re.fullmatch(mode+r'-train-[0-9]{2}',name),'Wrong training mode')
    folder=c.physical(TRAIN.parent/name)
    out=folder/'training'
    rec=checked(folder/'training-receipt.json',pin,'PASS')
    done=read(folder/'controller-result.json')
    require(done['status']=='COMPLETED' and done['receipt_sha256']==pin and rec['controller_sha256']==sha(TRAIN)
            and rec['protocol_sha256']==sha(PROTOCOL) and rec['readiness_sha256']==sha(c.READINESS)
            and rec['mode']==mode and rec['run']==name and (rec['split_sha256'],rec['summary_sha256'])==s.INPUT_PINS[SCENE]
            and rec['campaign_sha256']==sha(BIND/'campaign.json') and rec['forecast_sha256']==sha(folder/'forecast.json'),
            'Training binding')
    require(all((out/k).is_relative_to(out) and sha(out/k)==v for k,v in rec['files_sha256'].items()),'Changed training file')
    begin,end,budget={'full':(4149,6000,900),'producer':(4000,4149,420),'cold':(4148,4149,420)}[mode]
    restore=read(out/'restore_exact.json')
    require(rec['step']==end and rec['optimizer_calls']==end-begin and restore['status']=='PASS'
            and restore['iteration']==begin and restore['tensors_exact']==35
            and 0<rec['resources']['rss_peak_bytes']<=12*2**30 and 0<rec['resources']['wall_seconds']<=budget
            and 0<done['worker_seconds']<=budget,'Schedule or resource miss')
    matches=[p for p in (folder/'calm').glob('*.json') if read(p)==read(out/'gpu_slow_gate.json')]
    require(len(matches)==1,'Missing readiness')
    c.gates(out,matches[0])
    return out,rec

def prepare(a,run,create):
    x=fixture()
    out,full=arm('full',a.training_run,a.receipt_sha256)
    cam=checked(BIND/'campaign.json',full['campaign_sha256'],'PASS')
    source=x.lineage['checkpoints']['4000']
    require(cam['source_sha256']==source and cam['controller_sha256']==sha(TRAIN) and
            cam['plan_sha256']==sha(BIND/'plan.json'),'Wrong Kitchen rebind')
    doc=read(BIND/'plan.json')
    elig=checked(TOP/'verify/eligibility.json',doc['eligibility_sha256'],'GO')
    bridge=checked(TOP/'bridge/bridge-review.json',doc['bridge_sha256'],'PASS')
    go=checked(TOP/'verify/smoke-go.json',full['smoke_sha256'],'GO')
    require(bridge['all_exact'] and bridge['source_sha256']==source==elig['source_sha256']
            and go['campaign_sha256']==full['campaign_sha256'] and go['controller_sha256']==sha(TRAIN)
            and all(go[k]==full[k] for k in ['cold_run','cold_receipt_sha256','producer_run','producer_receipt_sha256']),'Broken smoke review')
    _,producer=arm('producer',full['producer_run'],full['producer_receipt_sha256'])
    _,cold=arm('cold',full['cold_run'],full['cold_receipt_sha256'])
    require(producer['source_sha256']==cam['payload_sha256'] and full['source_sha256']==producer['files_sha256']['resume_4149.pt']
            and cold['source_sha256']==producer['atomic']['payload_sha256'],'Wrong continuation lineage')
    x.binding=doc['binding']
    x.lineage.update(experiment_id=ID,id=a.training_run,training_receipt_sha256=a.receipt_sha256,
        protocol_sha256=full['files_sha256']['protocol.json'],trace_sha256=full['files_sha256']['steps_complete.json'],
        baseline_receipt_sha256=r.PINS[r.FRESH/'training-receipt.json'],campaign_sha256=full['campaign_sha256'],
        smoke_sha256=full['smoke_sha256'],producer_receipt_sha256=full['producer_receipt_sha256'],
        nominal_iterations=6001,checkpoints={'4000':source})
    del x.checkpoints['3000']
    for k in STEPS[1:]:
        p=out/('resume_'+k+'.pt')
        side=read(p.with_suffix('.json'))
        require(side['iteration']==int(k) and side['resumable'] and side['population']==full['prune'][k]['population_after']
                and side['sha256']==full['files_sha256'][p.name]!=full['files_sha256']['preprune_'+k+'.pt']
                and 0<side['bytes']==p.stat().st_size<=256*2**20,'Wrong post-prune checkpoint')
        x.checkpoints[k]=(p,side)
        x.lineage['checkpoints'][k]=side['sha256']
    x.plan.update(experiment_id=ID,steps=list(STEPS),reference='4000')
    if run:
        if create:write(run/'lineage.json',x.lineage)
        x.plan['lineage']=dict(id=a.training_run,sha256=sha(run/'lineage.json'))
        if create:write(run/'plan.json',x.plan)
        require(read(run/'lineage.json')==x.lineage and read(run/'plan.json')==x.plan,'Changed scoring plan')
    return x
def child(a,run):
    require(os.path.samestat(os.fstat(a.fd),c.physical(c.LOCK).stat()) and
            c.physical(a.calm).parent==run/'calm','Worker lease')
    fcntl.flock(a.fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
    inputs=prepare(a,run,False)
    monitor_setup()
    with patch.object(e,'EXPERIMENT',run):
        evaluator()(SimpleNamespace(output=run/'evaluation',stability=a.calm,plan_sha256=sha(run/'plan.json')),inputs)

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


def validate(run,inputs):
    x=read(run/'evaluation/evaluation.json')
    old=read(r.BASE/'evaluation/evaluation.json')
    require(all(x[k]==old[k] for k in ('status','experiment_id','scope','runtime_sha256','evaluator_sha256','checkpoint_phase',
        'map_hashes','original_engine_sha256','split_sha256','weight_sha256','development_cameras'))
        and x['lineage']==inputs.lineage and x['lineage_sha256']==sha(run/'lineage.json')
        and x['plan_sha256']==sha(run/'plan.json') and x['gate_hashes']=={k:sha(run/'evaluation'/k) for k in ('gpu_gate.json','gpu_slow_gate.json')},
        'Score provenance')
    require(set(x['checkpoints'])==set(STEPS) and all(x['checkpoints'][k]['checkpoint_sha256']==side['sha256']
        and x['checkpoints'][k]['population']==side['population'] for k,(_,side) in inputs.checkpoints.items()),'Score checkpoint mismatch')
    ck=x['checkpoints']
    require(x['comparison']==report(ck),'Unexpected arithmetic')
    baseline=ck['4000']['per_camera']
    repeat=r.delta(old['checkpoints']['4000']['per_camera'],baseline)
    write(run/'repeat.json',dict(baseline=repeat,reference_sha256=r.PINS[r.BASE/'evaluation/evaluation.json']))
    verdict={k:s.quality(baseline,ck[k]['per_camera']) for k in STEPS[1:]}
    verdict['passed']=all(v['passed'] for v in verdict.values())
    peak=read(run/'score-memory.json')['rss_peak_bytes']
    require(0<peak<=12*2**30,'Score RSS')
    return verdict,repeat['passed'],peak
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
            verify_states(torch,inputs)
        else:
            inputs=fixture()
        print(json.dumps(dict(status='PASS',scene=a.scene,adapter_sha256=sha(SELF),
                              receipt_sha256=a.receipt_sha256,cameras=inputs.cameras,train=len(inputs.train))))
        return
    require(a.action and a.training_run and re.fullmatch(r'full-score-[0-9]{2}',a.run)
            and sha(SELF)==os.environ['TS349_FULL_SCORE_PIN'],'Launch identity')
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
        verify_states(torch,inputs)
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
