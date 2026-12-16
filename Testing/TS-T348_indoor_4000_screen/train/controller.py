"""TS-T348. Fresh, sealed, stock nominal-4000 indoor workers via Testing/run.py."""
import argparse, fcntl, hashlib, importlib.util, inspect, json, math, os, random, re
import shutil, signal, sys, time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT=Path.cwd().resolve()
TOP=ROOT/'Testing/TS-T348_indoor_4000_screen'
HERE=TOP/'train'
SELF=HERE/'controller.py'
PRIOR=ROOT/'Testing/TS-T338_bonsai-update-replay/train/controller.py'
PROTOCOL=TOP/'PROTOCOL.md'
ID='TS-T348'
SCENES={'counter':'62c6c7d362267ee66a19543e481567ba8561aaf3ab1f4b530d1eccfb8a921150',
        'kitchen':'f54c9a093fc36a94bacd02dc4ef4c59ef9cb849505ef6a412859bb1fcfbdf3c6',
        'room':'299cc0d2f819aa3d8bd81d4f017c08d51de28602a06db73d831b383107fb9dbf'}
PINS={PRIOR:'dccd74495ff2813975705c96d9fb1cbcebdc027a69891d59b46e24fcb6a3bcf6',
      PROTOCOL:'fe21fc95b305e8d0c13341d43174171e36f971189dc856732c4f451e71aba3e1'}
if (Path(__file__).resolve()!=SELF or PRIOR.resolve()!=PRIOR or
        hashlib.sha256(PRIOR.read_bytes()).hexdigest()!=PINS[PRIOR]):
    raise ValueError('Unexpected controller or helper')
spec=importlib.util.spec_from_file_location('ts338',PRIOR)
c=importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
sha,read,write,require,physical=c.sha,c.read,c.write,c.require,c.physical
HORIZON=c.BASE/'horizon.py'
ARCHIVE=c.CAMPAIGN/'extend-continuous-attempt-01/protocol.json'
PINS[ARCHIVE]='1062d619c1dfbf65502f32a2a7b58c430fe90850e5ace749c228b58d8f416bb6'
PINS.update({p:c.PINS[p] for p in [HORIZON,c.READINESS,c.WITNESS,
    ROOT/'diagnostics/metal_native_child_sort_v1/monitor.py',
    ROOT/'diagnostics/metal_contributor_trace_v1/run_common.py']})
EXTRA={'diagnostics/dec04_heldout/split.py':'5ab969a3c223bd59d7610f2b80e568e1ff6f13b4ea1ea44d63496ea9115fca76',
       'diagnostics/metal_native_child_sort_v1/native.py':'e6930c5f920b287f5747cb17f3306220b67da270eb92fc78fce055b590b584c1',
       'scene/dataset_readers.py':'baf5409069793bdcb82797c7b5e436f4cd956585cab15776b771820680ec1a68',
       'scene/colmap_loader.py':'afc907a95905b4a2b0be2e41fa27fd2def747db4c229ddc31bfb43265c6a898f',
       'utils/camera_utils.py':'e4d10477c939deaa3caebecf981f80d7b73ddbb3681ca5e12e006c1a6fac41eb',
       'utils/loss_utils.py':'22fe01b659e7f7515ac08014b776a11018c4e9392c920521b7ebb6bfe96f7848'}
CACHE='TMPDIR TMP TEMP XDG_CACHE_HOME MPLCONFIGDIR CLANG_MODULE_CACHE_PATH PYTHONPYCACHEPREFIX TORCH_EXTENSIONS_DIR TORCH_HOME'.split()

def usage(_=None):
    total=0
    for folder in (HERE,TOP/'score'):
        for root,dirs,files in os.walk(physical(folder)):
            for name in dirs+files:
                item=Path(root)/name
                try:
                    total+=physical(item).stat().st_size
                except FileNotFoundError:
                    require(not item.is_symlink(),'Alias in output')
    require(total<c.CAP,'Screen exceeded combined 2 GiB')
    return total

def inputs(scene):
    require(all(sha(p)==s for p,s in PINS.items()),'Dependency changed')
    data=physical(TOP/'input'/scene)
    require(sha(data/'summary.json')==SCENES[scene],'Unsealed summary')
    meta=read(data/'summary.json')
    require(meta['split_sha256']==sha(data/'split.json') and meta['scene']==scene and
            meta['prepare_sha256']==sha(TOP/'input/prepare.py'),'Changed scene manifest')
    split=read(data/'split.json')
    rows=split['images']
    train=[r for r in rows if r['split']=='train']
    names=[Path(r['name']).stem for r in train]
    require(split['scene']==scene and len(names)==len(set(names))==meta['registered']==split['counts']['train']
            and names==sorted(names) and all(r['split']==('final' if i%8==0 else 'train') for i,r in enumerate(rows))
            and [names[i*(len(names)-1)//11] for i in range(12)]==split['development'],'Invalid split')
    require(all(sha(data/'images_2'/r['name'])==r['sha256'] for r in train),'Changed image')
    model=meta['model_hashes']
    require(set(model)=={'images.bin','cameras.bin','points3D.bin','points3D.ply'} and
            all(sha(data/'sparse/0'/f)==s for f,s in model.items()),'Unsealed sparse model')
    binding=read(ARCHIVE)['binding'] | dict(model=model,split_sha256=meta['split_sha256'])
    for f,s in (EXTRA|binding['training_source_sha256']).items():
        require(sha((ROOT/f).resolve(strict=True))==s,'Changed source '+f)
    h=c.module(HORIZON)
    require(sha(h.LEGACY)==h.LEGACY_SHA,'Changed launcher')
    return data,names,binding

def schedule(names):
    rng=random.Random(0)
    cams=names.copy()
    rng.shuffle(cams)
    history,remaining,boundaries=[],[],{}
    for i in range(1,4001):
        if not remaining:
            remaining=cams.copy()
        history.append(dict(iteration=i,camera=remaining.pop(rng.randint(0,len(remaining)-1))))
        if i in (3000,4000):
            boundaries[i]=(remaining.copy(),rng.getstate())
    return history,boundaries

def launcher(run,data,names):
    h=c.module(HORIZON)
    h.EXP=run
    legacy=h.legacy_module()
    h.checked_stock(legacy)
    count=str(len(names))
    code=inspect.getsource(legacy.check_dataset)
    for target in ("summary['registered']","len(train)"):
        code=h.replace_once(code,target+'!=255',target+'!='+count)
    ns=dict(vars(legacy))
    exec(compile(code,'TS348 dataset counts','exec'),ns)
    legacy.check_dataset=ns['check_dataset']
    require(legacy.check_dataset(data,data/'split.json')[0]==set(names),'Train inventory')
    # Only the private launcher's population check changes. No stock function edits.
    main_source=h.replace_once(inspect.getsource(legacy.main),'len(cams)!=255','len(cams)!='+count)
    def getsource(fn):
        require(fn is legacy.main,'Unexpected source lookup')
        return main_source
    h.inspect=SimpleNamespace(getsource=getsource)
    # Suppress only the unused 3000 pre-prune snapshot. Keep both completed steps.
    successor=inspect.getsource(h.successor_main)
    successor=h.replace_once(successor,'if i >= 2000 and i % 1000 == 0 and i in milestones:',
                              'if i == 4000 and i in milestones:')
    exec(compile(successor,'TS348 terminal witness','exec'),vars(h))
    h.successor_main(legacy,4000)
    return h,legacy

class Stop(Exception):
    pass

def protocol(binding):
    return dict(binding=binding,profile='none',until=4000,resume_sha256=None,
                checkpoint_steps=[3000,4000],wall_limit_seconds=1200)

def train(run,scene,calm,dry=False):
    data,names,binding=inputs(scene)
    import torch
    h,legacy=launcher(run,data,names)
    readiness=c.module(c.READINESS)
    readiness.install()
    def gate(folder,stability):
        require(read(folder/'protocol.json')==protocol(binding),'Wrong resolved binding')
        if dry:
            raise Stop()
        return readiness.qualified_gpu(folder,stability)
    legacy.qualified_gpu=gate
    out=run/'training'
    args=['horizon.py','run','--nominal-iterations','4000','--until','4000','--checkpoint-step','3000',
          '--dataset',str(data),'--split',str(data/'split.json'),'--output',str(out),
          '--stability',str(calm),'--cache',str(run/'cache'),'--wall-limit-seconds','1200']
    history,_=schedule(names)
    calls=[]
    with patch.object(sys,'argv',args),patch.object(torch.optim.Adam,'step',c.observe_adam(torch,calls,history)):
        h.main()
    require(calls==list(range(1,4000)),'Wrong Adam calls')
    write(out/'optimizer-calls.json',dict(iterations=calls,terminal_skip=True))

def verify(run,scene,calm):
    import torch
    torch.set_num_threads(1)
    _,names,binding=inputs(scene)
    history,boundaries=schedule(names)
    out=physical(run/'training')
    c.gates(out,calm)
    files=(c.FILES-{'restore_exact.json'}-{f'resume_{i}.{ext}' for i in c.STEPS[:-1] for ext in ('pt','json')})
    files.update({'resume_3000.pt','resume_3000.json','steps_through_3000.json','steps_through_4000.json','manifest.json'})
    pins={p:sha(out/p) for p in sorted(files)}
    require(read(out/'protocol.json')==protocol(binding),'Training binding')
    loader=read(out/'loader.json')
    require(loader['status']=='PASS' and loader['final_count']==0 and loader['cameras']==names,'Wrong loader')
    rows=read(out/'steps_complete.json')
    require(len(rows)==4000 and rows==[json.loads(line) for line in (out/'steps.jsonl').read_text().splitlines()],
            'Training trace incomplete')
    for expected,row in zip(history,rows,strict=True):
        require(all(row[k]==v for k,v in expected.items()) and math.isfinite(row['loss']) and row['population']>0,
                'Unexpected training draw')
    require(read(out/'optimizer-calls.json')==dict(iterations=list(range(1,4000)),terminal_skip=True),
            'Unexpected Adam schedule')
    stats=read(out/'summary.json')
    wall=stats['wall_seconds']
    segment=wall-rows[2999]['elapsed_seconds']
    require(stats['status']=='PASS' and stats['steps']==stats['final_iteration']==4000
            and stats['population']==rows[-1]['population'] and stats['rss_peak_bytes']>0
            and 0<segment<=570 and segment<wall<=1200 and
            all(a['elapsed_seconds']<b['elapsed_seconds'] for a,b in zip(rows,rows[1:])),
            'Training time or completion')
    require([(s['iteration'],s['stage']) for s in stats['checkpoint_serialization']]==[
        (3000,'completed_step'),(4000,'preprune_evaluation'),(4000,'completed_step')],'Wrong saves')
    counters={}
    h=c.module(HORIZON)
    for n,(pending,rng) in boundaries.items():
        name=f'resume_{n}.pt'
        side,state=h.checkpoint(torch,out/name,pins[name])
        require(state['iteration']==n and state['binding']==binding and state['cameras']==pending
                and state['rng']['python']==rng and side['population']==rows[n-1]['population']
                and read(out/f'steps_through_{n}.json')==rows[:n],'Boundary discrepancy')
        opt=state['optimizer']
        counts={g['name']:int(opt['state'][g['params'][0]]['step']) for g in opt['param_groups']}
        require(counts==dict.fromkeys(('f_dc','f_rest','opacity','triangles_points','sigma','mask'),min(n,3999)-3)
                and len(opt['state'])==len(opt['param_groups'])==6 and
                all(torch.isfinite(t).all() for t in state['arrays'].values()) and
                all(torch.isfinite(t).all() for v in opt['state'].values() for t in v.values()),
                'Optimizer counter or finite check')
        counters[n]=counts
        del state,opt
    class Arm:
        def __truediv__(self,key):
            require(key==f'extend-{scene}-attempt-01','Unexpected witness path')
            return out
    witness=c.module(c.WITNESS)
    prune,_=witness.verify(scene,{k:pins[k] for k in witness.PINS['continuous']},Arm())
    require(prune['population_before']==rows[3998]['population'] and
            prune['population_after']==stats['population'],'Wrong prune population')
    memory={k:max(r[k] for r in rows if k in r) for k in ('mps_tensor_bytes','mps_driver_bytes')}
    return dict(status='PASS',experiment_id=ID,run=run.name,scene=scene,step=4000,files_sha256=pins,
                controller_sha256=sha(SELF),protocol_sha256=sha(PROTOCOL),readiness_sha256=sha(c.READINESS),
                summary_sha256=SCENES[scene],split_sha256=binding['split_sha256'],optimizer_calls=3999,
                counters=counters,prune=prune,resources=dict(wall_seconds=wall,segment_seconds=segment,
                rss_peak_bytes=stats['rss_peak_bytes'],sampled_max=memory))

def monitor_setup():
    monitor_file=ROOT/'diagnostics/metal_native_child_sort_v1/monitor.py'
    common_file=ROOT/'diagnostics/metal_contributor_trace_v1/run_common.py'
    require(sha(monitor_file)==PINS[monitor_file] and sha(common_file)==PINS[common_file],'Changed monitor')
    sys.path.insert(0,str(physical(monitor_file.parent)))
    import monitor,run_common
    require(Path(monitor.__file__).resolve()==monitor_file and Path(run_common.__file__).resolve()==common_file
            and monitor.sample.__module__=='monitor' and run_common.atomic_json.__module__=='run_common',
            'Wrong monitor imports')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('phase',choices=['rehearse','train','_train'])
    p.add_argument('--run',required=True)
    p.add_argument('--role',required=True,choices=SCENES)
    p.add_argument('--calm',type=Path)
    p.add_argument('--lock-fd',type=int)
    a=p.parse_args()
    scene=a.role
    dry=a.phase=='rehearse'
    require(sha(SELF)==os.environ['TS348_PIN'] and not any(k.startswith('TRIANGLE_') for k in os.environ),
            'Changed trainer or inherited overrides')
    require(re.fullmatch(scene+('-dry-' if dry else '-train-')+r'[0-9]{2}',a.run),'Invalid attempt')
    run=physical(HERE)/a.run
    if a.phase=='_train':
        require(a.lock_fd is not None and os.path.samestat(os.fstat(a.lock_fd),physical(c.LOCK).stat())
                and physical(a.calm).parent==physical(run)/'calm','Wrong lease')
        fcntl.flock(a.lock_fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        c.calm_check(read(a.calm),datetime.now(timezone.utc))
        train(run,scene,a.calm)
        return
    run.mkdir()
    (run/'cache').mkdir()
    (run/'calm').mkdir()
    os.environ.update({k:str(run/'cache') for k in CACHE})
    monitor_setup()
    if dry:
        # Exercise the same parent imports, with zero budget so no sampling is possible.
        try:
            c.module(c.READINESS).observe(run,0,scene,0)
        except TimeoutError as exc:
            require(str(exc)=='No usable GPU window remains before the campaign deadline','Unexpected readiness result')
        else:
            raise RuntimeError('Expired readiness did not stop')
        try:
            train(run,scene,PROTOCOL,True)
        except Stop:
            write(run/'dry.json',dict(status='PASS',scene=scene,experiment_id=ID,controller_sha256=sha(SELF),
                 summary_sha256=SCENES[scene],runtime_sha256=sha(run/'training/protocol.json'),stop='before GPU gate'))
            print('CPU rehearsal PASS',scene,sha(run/'dry.json'))
            return
        raise RuntimeError('Failed rehearsal')
    started=time.monotonic()
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGALRM):
        signal.signal(sig,c.interrupted)
    result=dict(experiment_id=ID,scene=scene,run=run.name,status='INCOMPLETE')
    try:
        inputs(scene)
        require(shutil.disk_usage(TOP).free>c.CAP and usage()<c.CAP-400*1024**2,'Insufficient disk')
        readiness=c.module(c.READINESS)
        with physical(c.LOCK).open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            signal.alarm(500)
            try:
                calm=readiness.observe(run,time.time()+500,scene,0)
            finally:
                signal.alarm(0)
            with patch.object(c,'HERE',HERE),patch.object(c,'usage',usage),patch.dict(c.BUDGET,train=1200):
                begin=time.monotonic()
                c.run_worker(a,run,calm,lock)
                result['worker_seconds']=time.monotonic()-begin
        receipt=verify(run,scene,calm)
        write(run/'training-receipt.json',receipt)
        result.update(status='COMPLETED',receipt_sha256=sha(run/'training-receipt.json'),charged_bytes=usage())
    except (TimeoutError,BlockingIOError) as e:
        result.update(status='INCOMPLETE' if (run/'training/gpu_gate.json').exists() and
                      read(run/'training/gpu_gate.json')['passed'] else 'DEFERRED',reason=str(e))
        raise
    finally:
        result['elapsed_seconds']=time.monotonic()-started
        write(run/'controller-result.json',result)
        print(json.dumps(result),flush=True)

if __name__=='__main__':
    main()
