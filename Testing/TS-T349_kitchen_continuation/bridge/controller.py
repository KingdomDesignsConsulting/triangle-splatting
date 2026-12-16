"""TS-T349 Kitchen fixed-input live bridge. Invoke only through Testing/run.py."""
import argparse, copy, fcntl, hashlib, importlib.util, json, math, os, random, re
import shutil, signal, sys, time
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

ROOT=Path.cwd().resolve()
TOP=ROOT/'Testing/TS-T349_kitchen_continuation'
HERE=TOP/'bridge'
SELF=HERE/'controller.py'
OLD=ROOT/'Testing/TS-T348_indoor_4000_screen'
BASE=OLD/'train/kitchen-train-01'
PRIOR=OLD/'train/controller.py'
PROTOCOL=TOP/'PROTOCOL.md'
PEER=ROOT/'Testing/TS-T310_6k-continuation-protocol/extended_horizon.py'
ID='TS-T349'
BUDGET={'replay':570,'skip':300,'call':300}
PINS={PRIOR:'44235b2b86a921a68c3f21d4ff3ac2b7a4add8ef01707f32010c6e2a70b96088',
      PROTOCOL:'25c70770c52c0a7e0c1f24752e7deb63f341a36d0b1595b07eed0ed75192bd25',
      TOP/'GATE-DETAILS.md':'dd5f8fcf753393fa92b00140cdcd30d33e31024be223548dc0fba32eeb7bb1e8',
      PEER:'e505da6f8effbfc558262fe58c8997a4e5cdc225558b49b8da0ea27095e4ebb0',
      BASE/'training-receipt.json':'a8aab225826dcfe05e50a87e90f8eca1effa1154d209b2f18b743ce6a068eceb',
      OLD/'verify/paired-01.json':'e5b33de45d9cad784364fd8b05a45a66f04f93070a49f75ceec029ac236411d3'}
def module(path):
    if path.resolve()!=path or hashlib.sha256(path.read_bytes()).hexdigest()!=PINS[path]:
        raise ValueError('Unexpected dependency')
    spec=importlib.util.spec_from_file_location('ts349_'+path.stem,path)
    obj=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj
t=module(PRIOR)
c=t.c
sha,read,write,require,physical=c.sha,c.read,c.write,c.require,c.physical
require(Path(__file__).resolve()==SELF,'Wrong bridge controller')

def usage(_=None):
    total=0
    for root,dirs,files in os.walk(physical(TOP)):
        for name in dirs+files:
            file=Path(root)/name
            try:
                total+=physical(file).stat().st_size
            except FileNotFoundError:
                require(not file.is_symlink(),'Aliased output')
    require(total<c.CAP,'Combined 2 GiB exhausted')
    return total

def sealed(run,pin):
    require(sha(run/'training-receipt.json')==pin,'Changed producer receipt')
    result=read(run/'controller-result.json')
    r=read(run/'training-receipt.json')
    require(result['status']=='COMPLETED' and result['receipt_sha256']==pin and
            r['status']=='PASS' and r['scene']=='kitchen' and r['run']==run.name and
            all(sha(run/'training'/name)==s for name,s in r['files_sha256'].items()),'Unsealed producer')
    return r

def eligibility():
    require(all(sha(p)==s for p,s in PINS.items()),'Changed dependency')
    review=read(OLD/'verify/paired-01.json')['scenes']['kitchen']
    r=sealed(BASE,review['training_receipt_sha256'])
    score=OLD/'score/kitchen-score-01'
    require(sha(score/'score-receipt.json')==review['score_receipt_sha256'] and
            sha(score/'evaluation/evaluation.json')==review['evaluation_sha256'] and
            review['quality']['passed'] is True and len(review['quality']['checks'])==8 and
            all(review['quality']['checks'].values()) and review['prune']==r['prune'] and
            r['optimizer_calls']==3999 and r['resources']['segment_seconds']<=570,'Kitchen eligibility')
    return t.inputs('kitchen')

def projected(binding):
    peer=module(PEER)
    peer.SPLIT_SHA=binding['split_sha256']
    return peer.projected_binding(c.module(t.HORIZON),binding)

def source(role):
    if role=='replay':
        return BASE,PINS[BASE/'training-receipt.json'],BASE/'training/resume_3000.pt'
    name=os.environ['TS349_REPLAY_RUN']
    pin=os.environ['TS349_REPLAY_PIN']
    require(re.fullmatch('replay-[0-9]{2}',name),'Bad replay identity')
    run=physical(HERE/name)
    r=sealed(run,pin)
    require(r['role']=='replay' and r['step']==3999 and r['experiment_id']==ID and
            r['controller_sha256']==sha(SELF) and r['protocol_sha256']==sha(PROTOCOL) and
            r['predecessor_sha256']==PINS[BASE/'training-receipt.json'],'Wrong replay')
    return run,pin,run/'training/resume_3999.pt'

def project(run,path,binding,create):
    import torch
    h=c.module(t.HORIZON)
    side,raw=h.checkpoint(torch,path)
    require(raw['binding']==binding and raw['iteration']==3999,'Wrong projection source')
    planned=raw|dict(binding=projected(binding))
    target=run/'resume_3999.pt'
    if create:
        with target.open('xb') as f:
            torch.save(planned,f)
            f.flush()
            os.fsync(f.fileno())
        write(target.with_suffix('.json'),side|dict(bytes=target.stat().st_size,sha256=sha(target)))
    _,actual=h.checkpoint(torch,target)
    require(h.exact(torch,planned,actual),'Rebound payload differs')
    return target

def window(role):
    return (3000,3999,4000) if role=='replay' else (3999,4000,6001 if role=='call' else 4000)

def plan(run,role,binding,create=False):
    prev,pin,src=source(role)
    start,end,nominal=window(role)
    active=src
    if role=='call':
        active=project(run,src,binding,create)
        binding=projected(binding)
    proto=dict(binding=binding,profile='none',until=end,resume_sha256=sha(active),
               checkpoint_steps=[end],wall_limit_seconds=BUDGET[role])
    return active,proto,dict(predecessor_run=prev.name,predecessor_sha256=pin,source_sha256=sha(src),
                             active_source_sha256=sha(active),nominal=nominal)

class Stop(Exception):
    pass

def train(run,role,calm,dry=False):
    import torch
    data,names,binding=eligibility()
    start,end,nominal=window(role)
    active,proto,info=plan(run,role,binding,create=dry)
    h,legacy=t.launcher(run,data,names)
    h.HORIZONS=(*h.HORIZONS,6001)
    readiness=c.module(c.READINESS)
    readiness.install()
    def gate(folder,stability):
        require(read(folder/'protocol.json')==proto,'Different runtime')
        if dry:
            raise Stop()
        return readiness.qualified_gpu(folder,stability)
    legacy.qualified_gpu=gate
    out=run/'training'
    args=['horizon.py','run','--nominal-iterations',str(nominal),'--until',str(end),
          '--dataset',str(data),'--split',str(data/'split.json'),'--output',str(out),'--resume',str(active),
          '--stability',str(calm),'--cache',str(run/'cache'),'--wall-limit-seconds',str(BUDGET[role])]
    history,_=t.schedule(names)
    original=torch.optim.Adam.step
    calls=[]
    def observe(opt,*a,**kw):
        frame=sys._getframe(1)
        if frame.f_globals.get('__name__')=='torch.optim.optimizer' and frame.f_code.co_name=='wrapper':
            frame=frame.f_back
        local=frame.f_locals
        i=local['iteration']
        require(frame.f_code.co_name=='training' and local['triangles'].optimizer is opt and
                start+len(calls)+1==i and i<nominal and history[i-1]['camera']==local['viewpoint_cam'].image_name,
                'Unexpected optimizer call')
        missing=[g['name'] for g in opt.param_groups if g['params'][0].grad is None]
        if i==4000:
            require(len(missing)==len(opt.param_groups)==6,'Gradients survived final prune')
        calls.append(dict(iteration=i,no_gradient=missing))
        return original(opt,*a,**kw)
    with patch.object(sys,'argv',args),patch.object(torch.optim.Adam,'step',observe):
        h.main()
    require([x['iteration'] for x in calls]==list(range(start+1,min(end+1,nominal))),'Wrong Adam schedule')
    write(out/'optimizer-calls.json',dict(calls=calls,terminal_skip=role=='skip'))

def verify(run,role,calm):
    import torch
    torch.set_num_threads(1)
    _,names,binding=eligibility()
    start,end,nominal=window(role)
    active,proto,info=plan(run,role,binding)
    out=physical(run/'training')
    c.gates(out,calm)
    files={f for f in c.FILES if not f.startswith(('resume_','preprune_'))}
    files.update({'manifest.json',f'resume_{end}.pt',f'resume_{end}.json',f'steps_through_{end}.json'})
    if end==4000:
        files.update({'preprune_4000.json','preprune_4000.pt'})
    pins={f:sha(out/f) for f in sorted(files)}
    restored=read(out/'restore_exact.json')
    loader=read(out/'loader.json')
    require(read(out/'protocol.json')==proto and restored['status']=='PASS' and restored['iteration']==start and
            restored['tensors_exact']==35 and loader['status']=='PASS' and loader['cameras']==names and
            loader['final_count']==0,'Binding or restore mismatch')
    history,_=t.schedule(names)
    rows=read(out/'steps_complete.json')
    require(rows==read(out/f'steps_through_{end}.json') and
            rows==[json.loads(x) for x in (out/'steps.jsonl').read_text().splitlines()] and len(rows)==end-start,
            'Incomplete trace')
    for row,draw in zip(rows,history[start:end],strict=True):
        require(all(row[k]==v for k,v in draw.items()) and math.isfinite(row['loss']) and
                (row['iteration']==4000 or row['population']==84762),'Bad trajectory')
    calls=read(out/'optimizer-calls.json')
    require(calls['terminal_skip']==(role=='skip') and [x['iteration'] for x in calls['calls']]==
            list(range(start+1,min(end+1,nominal))) and (role!='call' or len(calls['calls'][0]['no_gradient'])==6),
            'Unexpected Adam activity')
    h=c.module(t.HORIZON)
    _,state=h.checkpoint(torch,out/f'resume_{end}.pt')
    rng=random.Random(0)
    cams=names.copy()
    rng.shuffle(cams)
    queue=[]
    for i in range(end):
        if not queue:
            queue=cams.copy()
        require(queue.pop(rng.randrange(len(queue)))==history[i]['camera'],'Sampler disagreement')
    opt=state['optimizer']
    counts={g['name']:int(opt['state'][g['params'][0]]['step']) for g in opt['param_groups']}
    require(state['binding']==proto['binding'] and state['iteration']==end and state['cameras']==queue and
            state['rng']['python']==rng.getstate() and len(opt['state'])==len(opt['param_groups'])==6 and
            counts==dict.fromkeys(('f_dc','f_rest','opacity','triangles_points','sigma','mask'),3996)
            and all(torch.isfinite(x).all() for x in state['arrays'].values()) and
            all(torch.isfinite(x).all() for slot in opt['state'].values() for x in slot.values()),
            'State or sampler mismatch')
    prune=None
    baseline=None
    if end==4000:
        class Arm:
            def __truediv__(self,k):
                require(k==f'extend-{role}-attempt-01','Witness alias')
                return out
        witness=c.module(c.WITNESS)
        # The witness checks iterations in addition to prune thresholds. Scope only that assertion.
        if nominal==6001:
            import inspect
            code=h.replace_once(inspect.getsource(witness.verify),'(4000, 0.022, 0.014)','(6001, 0.022, 0.014)')
            exec(compile(code,'TS349 extended prune verification','exec'),vars(witness))
        prune,keep=witness.verify(role,{f:pins[f] for f in witness.PINS['continuous']},Arm())
        _,prior=h.checkpoint(torch,active)
        require(prune['population_before']==84762 and prune['population_after']==rows[-1]['population'],
                'Wrong retained population')
        for index,slot in prior['optimizer']['state'].items():
            for k,v in slot.items():
                expected=v if k=='step' else v[keep]
                require(h.exact(torch,expected,opt['state'][index][k]),'Adam survivor rows changed')
        _,old=h.checkpoint(torch,BASE/'training/resume_4000.pt')
        baseline=dict(population_delta=rows[-1]['population']-79719,
                      loss_delta=rows[-1]['loss']-read(BASE/'training/steps_complete.json')[-1]['loss'],
                      exact_fields={k:h.exact(torch,old[k],state[k]) for k in old if k!='binding'})
    stats=read(out/'summary.json')
    require(stats['status']=='PASS' and stats['steps']==end-start and stats['final_iteration']==end and
            stats['population']==rows[-1]['population']==state['arrays']['_opacity'].shape[0]
            and 0<stats['wall_seconds']<=BUDGET[role] and 0<stats['rss_peak_bytes']<=12*1024**3,'Worker resource')
    return dict(experiment_id=ID,status='PASS',scene='kitchen',role=role,run=run.name,step=end,
                files_sha256=pins,controller_sha256=sha(SELF),protocol_sha256=sha(PROTOCOL),**info,
                readiness_sha256=sha(c.READINESS),summary_sha256=t.SCENES['kitchen'],split_sha256=binding['split_sha256'],
                prune=prune,baseline=baseline,counters=counts,optimizer_calls=len(calls['calls']),
                resources=dict(wall_seconds=stats['wall_seconds'],rss_peak_bytes=stats['rss_peak_bytes'],
                sampled_max={k:max(r[k] for r in rows if k in r) for k in ('mps_tensor_bytes','mps_driver_bytes')}))

def main():
    p=argparse.ArgumentParser()
    p.add_argument('phase',choices=['rehearse','train','_train'])
    p.add_argument('--run',required=True)
    p.add_argument('--role',required=True,choices=BUDGET)
    p.add_argument('--calm',type=Path)
    p.add_argument('--lock-fd',type=int)
    a=p.parse_args()
    role=a.role
    dry=a.phase=='rehearse'
    require(sha(SELF)==os.environ['TS349_BRIDGE_PIN'] and not any(k.startswith('TRIANGLE_') for k in os.environ),
            'Changed bridge or inherited overrides')
    require(re.fullmatch(role+('-dry-' if dry else '-')+r'[0-9]{2}',a.run),'Invalid attempt')
    run=physical(HERE)/a.run
    t.monitor_setup()
    if a.phase=='_train':
        require(a.lock_fd is not None and os.path.samestat(os.fstat(a.lock_fd),physical(c.LOCK).stat())
                and physical(a.calm).parent==physical(run)/'calm','Wrong lease')
        fcntl.flock(a.lock_fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        c.calm_check(read(a.calm),datetime.now(timezone.utc))
        train(run,role,a.calm)
        return
    run.mkdir()
    (run/'cache').mkdir()
    (run/'calm').mkdir()
    os.environ.update({k:str(run/'cache') for k in t.CACHE})
    if dry:
        try:
            c.module(c.READINESS).observe(run,0,role,0)
        except TimeoutError as exc:
            require(str(exc)=='No usable GPU window remains before the campaign deadline','Readiness import')
        else:
            raise RuntimeError('Expired gate did not stop')
        try:
            train(run,role,PROTOCOL,True)
        except Stop:
            write(run/'dry.json',dict(status='PASS',role=role,experiment_id=ID,controller_sha256=sha(SELF),
                 runtime_sha256=sha(run/'training/protocol.json'),stop='before GPU gate'))
            print('CPU rehearsal PASS',role,sha(run/'dry.json'))
            return
        raise RuntimeError('Failed rehearsal')
    started=time.monotonic()
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGALRM):
        signal.signal(sig,c.interrupted)
    result=dict(experiment_id=ID,scene='kitchen',role=role,run=run.name,status='INCOMPLETE')
    try:
        _,_,binding=eligibility()
        require(shutil.disk_usage(TOP).free>12*1024**3 and usage()<c.CAP-300*1024**2,'Insufficient disk')
        plan(run,role,binding,create=True)
        readiness=c.module(c.READINESS)
        with physical(c.LOCK).open('rb') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            signal.alarm(500)
            try:
                calm=readiness.observe(run,time.time()+500,role,0)
            finally:
                signal.alarm(0)
            with patch.object(c,'HERE',HERE),patch.object(c,'usage',usage),patch.dict(c.BUDGET,train=BUDGET[role]):
                begin=time.monotonic()
                c.run_worker(a,run,calm,lock)
                result['worker_seconds']=time.monotonic()-begin
        report=verify(run,role,calm)
        write(run/'training-receipt.json',report)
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
