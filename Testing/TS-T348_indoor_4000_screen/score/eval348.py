"""TS-T348 scene adapter for the sealed TS-T309 fixed-view evaluator. Run via Testing/run.py."""
import argparse, fcntl, hashlib, importlib.util, json, os, re, shutil, signal, subprocess, sys, time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path.cwd().resolve()
TOP=ROOT/'Testing/TS-T348_indoor_4000_screen'
HERE=TOP/'score'
SELF=HERE/'eval348.py'
BASE=ROOT/'Testing/TS-T309_4k-structural-resume-bridge'
CAMPAIGN=BASE/'campaign-4000-20261211'
PLAN=CAMPAIGN/'continuous-evaluation-plan.json'
OLD=CAMPAIGN/'evaluate-continuous-attempt-01'
TRAIN=TOP/'train/controller.py'
SCORER=BASE/'evaluate_training_quality.py'
PRIOR=ROOT/'Testing/TS-T338_bonsai-update-replay/train/controller.py'
PINS={PRIOR:'dccd74495ff2813975705c96d9fb1cbcebdc027a69891d59b46e24fcb6a3bcf6',
      SCORER:'df1921fbba85ff5847fd3e2fbda8517aee60d410401ff67d85535152b4d5c668',
      PLAN:'b814a5fe66b3a0d25f24c8e62569366845d6925d0a230a0e02116560fed91b2a',
      OLD/'evaluation.json':'fe812a1646e9727d27c3a93480fad92faee069c4227d8613647af54217710611',
      TOP/'PROTOCOL.md':'fe21fc95b305e8d0c13341d43174171e36f971189dc856732c4f451e71aba3e1'}

def require(ok,why):
    if not ok: raise ValueError(why)

def load(path):
    spec=importlib.util.spec_from_file_location('ts348_'+path.stem,path)
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

require(Path(__file__).resolve()==SELF and all(p.resolve(strict=True)==p and
        hashlib.sha256(p.read_bytes()).hexdigest()==h for p,h in PINS.items()),'Unverified scoring dependency')
c,e=load(PRIOR),load(SCORER)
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


ID='TS-T348'
COUNTS={'counter':(210,30),'kitchen':(244,35),'room':(272,39)}
PROTOCOL=TOP/'PROTOCOL.md'
CACHE=('TMPDIR','TMP','TEMP','XDG_CACHE_HOME','MPLCONFIGDIR','CLANG_MODULE_CACHE_PATH',
       'PYTHONPYCACHEPREFIX','TORCH_EXTENSIONS_DIR','TORCH_HOME')
INPUT_PINS={
    'counter':('9d9f332b9f933501a32a15f92f0903a583424c1bedf0f68ec786088d0e09892c',
               '62c6c7d362267ee66a19543e481567ba8561aaf3ab1f4b530d1eccfb8a921150'),
    'kitchen':('9f760656aba8b8851e0c13cac08fa04375157d5fbec32fc61370e92dad285939',
               'f54c9a093fc36a94bacd02dc4ef4c59ef9cb849505ef6a412859bb1fcfbdf3c6'),
    'room':('3c1854c6cb37d4a8b4d172beb111da9da0abb21dfbb535d267ba7ad09ea78f7c',
            '299cc0d2f819aa3d8bd81d4f017c08d51de28602a06db73d831b383107fb9dbf')}
TRAINER_SHA='44235b2b86a921a68c3f21d4ff3ac2b7a4add8ef01707f32010c6e2a70b96088'
require(sha(TRAIN)==TRAINER_SHA,'Unexpected trainer')

def usage():
    total=0
    for folder in [TOP/'score',TOP/'train']:
        for root,dirs,files in os.walk(c.physical(folder)):
            for name in dirs+files:
                path=Path(root)/name
                try:total+=c.physical(path).stat().st_size
                except FileNotFoundError:require(not path.is_symlink(),'Bad alias')
    require(total<2**31,'Training and scoring budget')
    return total

def archive():
    original=read(OLD/'evaluation.json')
    x,y=[original['checkpoints'][k]['per_camera'] for k in e.STEPS]
    with patch.object(e,'VIEWS',tuple(x)):
        status=quality(x,y)
        require(e.compare_quality(x,y)==original['comparison'] and
                {k for k,v in status['checks'].items() if not v}=={'detail','worst_psnr'},'Archive replay')
    require(e.runtime_pins()==read(PLAN)['runtime_sha256'],'Metric runtime changed')
    cache=c.physical(ROOT/read(PLAN)['torch_cache'])
    weights={}
    for url,h in e.WEIGHTS.items():
        path=cache/'hub/checkpoints'/url.split('/')[-1]
        require(sha(path)==h,'Offline criterion mismatch')
        weights[url]=path
    return cache,weights

def inventory(scene,data):
    rows=data['images']
    names=[r['name'] for r in rows]
    n,m=COUNTS[scene]
    require(len(rows)==len(set(names))==len({Path(x).stem for x in names})==n+m and names==sorted(names),'Inventory')
    require(all(Path(x).name==x and x.lower().endswith('.jpg') for x in names),'Image path')
    require(all(r['split']==('final' if i%8==0 else 'train') for i,r in enumerate(rows)),'Stride-8 split')
    train={r['name']:r['sha256'] for r in rows if r['split']=='train'}
    require(len(train)==n and all(e.is_sha(h) for h in train.values()),'Train image pins')
    views=tuple(sorted(train)[i*(n-1)//11] for i in range(12))
    require([Path(v).stem for v in views]==data['development'],'Fixed development view selection changed')
    return train,views

def fixture(scene):
    from PIL import Image
    from io import BytesIO
    cache,weights=archive()
    colmap=load(ROOT/'Production/scene/colmap_loader.py')
    folder=c.physical(TOP/'input'/scene)
    split=folder/'split.json'
    summary=folder/'summary.json'
    require((sha(split),sha(summary))==INPUT_PINS[scene],'Scene identities changed')
    train,views=inventory(scene,read(split))
    meta=read(summary)
    require(meta['scene']==scene and meta['registered']==len(train) and meta['status']=='PASS'
            and meta['split_sha256']==sha(split),'Summary identity')
    model=meta['model_hashes']
    sparse=c.physical(folder/'sparse/0')
    require(set(model)=={'images.bin','cameras.bin','points3D.bin','points3D.ply'} and
            all(sha(sparse/k)==h for k,h in model.items()),'Sparse model')
    poses=colmap.read_extrinsics_binary(sparse/'images.bin')
    intr=colmap.read_intrinsics_binary(sparse/'cameras.bin')
    require(len(poses)==len(train) and {p.name for p in poses.values()}==train.keys() and
            all(intr[p.camera_id].model=='PINHOLE' for p in poses.values()),'Training-only PINHOLE map')
    imgs={}
    cameras={}
    for name in views:
        raw=c.physical(folder/'images_2'/name).read_bytes()
        require(hashlib.sha256(raw).hexdigest()==train[name],'Changed training pixel source')
        imgs[name]=raw
        with Image.open(BytesIO(raw)) as im:
            require(im.mode=='RGB','Unexpected image format')
            w,h=[round(v/2) for v in im.size]
            require([w,h]==meta['training_dimensions'],'Training/evaluation resolution mismatch')
            im.verify()
        cameras[name]=dict(width=w,height=h,image_sha256=train[name])
    e.VIEWS=views
    e.SPLIT_SHA=sha(split)
    return SimpleNamespace(cache=cache,weights=weights,train=train,images=imgs,sparse=sparse,
                           map_pins=model,cameras=cameras)

def receipt(a):
    require(re.fullmatch(a.scene+r'-train-[0-9]{2}',a.training_run) and e.is_sha(a.receipt_sha256),'Unbound training run')
    root=c.physical(TOP/'train'/a.training_run)
    f=root/'training-receipt.json'
    done=read(root/'controller-result.json')
    require(done['status']=='COMPLETED' and done['receipt_sha256']==a.receipt_sha256==sha(f),'Missing completed training')
    r=read(f)
    require(r['status']=='PASS' and r['scene']==a.scene and r['step']==4000 and r['run']==a.training_run and
            r['experiment_id']==ID and r['controller_sha256']==sha(TRAIN)==TRAINER_SHA and
            r['protocol_sha256']==sha(PROTOCOL) and r['readiness_sha256']==sha(c.READINESS)
            and r['optimizer_calls']==3999 and 0<r['resources']['wall_seconds']<=1200
            and 0<r['resources']['segment_seconds']<=570 and done['worker_seconds']<=1200
            and (r['split_sha256'],r['summary_sha256'])==INPUT_PINS[a.scene],'Training identity')
    train=c.physical(root/'training')
    pins=r['files_sha256']
    required={'protocol.json','steps_complete.json','gpu_gate.json','gpu_slow_gate.json',
              'resume_3000.json','resume_3000.pt','resume_4000.json','resume_4000.pt','preprune_4000.pt','preprune_4000.json'}
    require(required<=pins.keys() and all(Path(k).name==k and sha(train/k)==h for k,h in pins.items()),'Training artifacts')
    rows=read(train/'steps_complete.json')
    require(len(rows)==4000 and all(row['iteration']==i and row['camera'] in a.train_stems
            for i,row in enumerate(rows,1)),'Missing step trace or out-of-split camera')
    identities=read(train/'protocol.json')
    require(identities['checkpoint_steps']==[3000,4000] and identities['until']==4000
            and identities['resume_sha256'] is None and identities['binding']['resolved_options']['iterations']==4000
            and identities['binding']['split_sha256']==e.SPLIT_SHA,'Unexpected schedule')
    matches=[p for p in (root/'calm').glob('*.json') if read(p)==read(train/'gpu_slow_gate.json')]
    require(len(matches)==1,'No unique training readiness window')
    c.gates(train,matches[0])
    return train,pins

def prepare(a,run,create):
    inputs=fixture(a.scene)
    a.train_stems={Path(x).stem for x in inputs.train}
    train,pins=receipt(a)
    lineage=dict(schema=1,experiment_id=ID,id=a.training_run,scene=a.scene,
            training_receipt_sha256=a.receipt_sha256,nominal_iterations=4000,phase=e.PHASE,
            protocol_sha256=pins['protocol.json'],trace_sha256=pins['steps_complete.json'],
            checkpoints={k:pins['resume_'+k+'.pt'] for k in e.STEPS})
    plan=dict(schema=1,experiment_id=ID,scope=e.SCOPE,scene=a.scene,
              checkpoint_phase=e.PHASE,development=list(e.VIEWS),split_sha256=e.SPLIT_SHA,
              runtime_sha256=e.runtime_pins(),map_hashes=inputs.map_pins)
    if create:write(run/'lineage.json',lineage)
    if run:
        plan['lineage']=dict(id=a.training_run,sha256=sha(run/'lineage.json'))
        if create:write(run/'plan.json',plan)
        require(read(run/'lineage.json')==lineage and read(run/'plan.json')==plan,'Score identity')
    inputs.lineage=lineage
    inputs.plan=plan
    inputs.checkpoints={}
    for k,h in lineage['checkpoints'].items():
        p=train/('resume_'+k+'.pt')
        side=read(p.with_suffix('.json'))
        require(side['resumable'] is True and side['iteration']==int(k) and side['sha256']==h and
                0<side['bytes']==p.stat().st_size<=256*2**20 and side['population']>0,'Checkpoint mismatch')
        inputs.checkpoints[k]=(p,side)
    require(pins['resume_4000.pt']!=pins['preprune_4000.pt'],'Prune phase')
    return inputs

def monitor_setup():
    sys.path.insert(0,str(ROOT/'diagnostics/metal_native_child_sort_v1'))
    import monitor, run_common
    require(Path(monitor.__file__).resolve()==ROOT/'diagnostics/metal_native_child_sort_v1/monitor.py'
            and sha(Path(monitor.__file__))==c.PINS[Path(monitor.__file__)],'Monitor changed')
    require(Path(run_common.__file__).resolve()==ROOT/'diagnostics/metal_contributor_trace_v1/run_common.py'
            and sha(Path(run_common.__file__))==c.PINS[Path(run_common.__file__)],'Monitor helper changed')
    r=c.module(c.READINESS)
    r.install()
    require(monitor.qualified_gpu is r.qualified_gpu,'Readiness binding changed')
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
    doc=read(run/'evaluation/evaluation.json')
    require(doc['status']=='PASS' and doc['experiment_id']=='TS-T309' and doc['scope']==e.SCOPE
            and doc['evaluator_sha256']==sha(SCORER) and doc['checkpoint_phase']==e.PHASE
            and doc['development_cameras']==inputs.cameras and doc['map_hashes']==inputs.map_pins
            and doc['original_engine_sha256']==e.ENGINE_SHA and doc['split_sha256']==e.SPLIT_SHA
            and doc['lineage']==inputs.lineage and doc['lineage_sha256']==sha(run/'lineage.json')
            and doc['plan_sha256']==sha(run/'plan.json') and doc['runtime_sha256']==e.runtime_pins()
            and doc['weight_sha256']=={p.name:e.WEIGHTS[u] for u,p in inputs.weights.items()},'Wrong scoring identity')
    require(set(doc['checkpoints'])==set(e.STEPS) and all(doc['checkpoints'][k]['checkpoint_sha256']==s['sha256']
            and doc['checkpoints'][k]['population']==s['population'] for k,(_,s) in inputs.checkpoints.items()),'Step binding')
    require(doc['gate_hashes']=={k:sha(run/'evaluation'/k) for k in ('gpu_slow_gate.json','gpu_gate.json')}
            and read(run/'evaluation/completion.json')['status']=='PASSED','Incomplete scoring')
    x,y=[doc['checkpoints'][k]['per_camera'] for k in e.STEPS]
    require(doc['comparison']==e.compare_quality(x,y),'Arithmetic mismatch')
    return quality(x,y)

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('action',choices=('score','worker'),nargs='?')
    cli.add_argument('--preflight',action='store_true')
    cli.add_argument('--scene',required=True,choices=COUNTS)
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
            inputs=fixture(a.scene)
        print(json.dumps(dict(status='PASS',scene=a.scene,adapter_sha256=sha(SELF),
                              receipt_sha256=a.receipt_sha256,cameras=inputs.cameras,train=len(inputs.train))))
        return
    require(a.action and a.training_run and re.fullmatch(a.scene+r'-score-[0-9]{2}',a.run)
            and sha(SELF)==os.environ['TS348_SCORE_PIN'],'Launch identity')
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
        require(usage()<2**31-64*1024**2 and shutil.disk_usage(TOP).free>2**31,'Output headroom')
        r=monitor_setup()
        with c.physical(c.LOCK).open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            signal.alarm(500)
            try:calm=r.observe(run,time.time()+500,a.scene,0)
            finally:signal.alarm(0)
            worker=launch(a,run,lock,calm)
        verdict=validate(run,inputs)
        seal=dict(experiment_id=ID,status='PASS',scene=a.scene,run=a.run,training_run=a.training_run,
            training_receipt_sha256=a.receipt_sha256,scorer_sha256=sha(SELF),trainer_sha256=sha(TRAIN),
            protocol_sha256=sha(PROTOCOL),readiness_sha256=sha(c.READINESS),worker_seconds=worker,
            evaluation_sha256=sha(run/'evaluation/evaluation.json'),plan_sha256=sha(run/'plan.json'),
            lineage_sha256=sha(run/'lineage.json'),quality=verdict)
        write(run/'score-receipt.json',seal)
        result.update(status='COMPLETED',receipt_sha256=sha(run/'score-receipt.json'),quality=verdict,charged_bytes=usage())
    except (BlockingIOError,TimeoutError) as exc:
        result.update(status='DEFERRED',reason=str(exc))
        raise
    finally:
        result['elapsed_seconds']=time.monotonic()-start
        write(run/'controller-result.json',result)
        print(json.dumps(result))
if __name__=='__main__':main()
