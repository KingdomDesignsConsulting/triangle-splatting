"""Scoped TS349 stock training hooks, never imported by Production."""
import inspect, json, math, os, random, resource, sys
from contextlib import ExitStack
from unittest.mock import patch
from plan import t, c, ext, read, write, sha, require

ATOMIC=ext.load_pinned('ts349_atomic',ext.ATOMIC)
LIMIT=12*1024**3
WINDOWS={'producer':(4000,[4148,4149],420),'cold':(4148,[4149],420),'full':(4149,[5000,6000],900)}

def projected(old):
    from copy import deepcopy
    h=c.module(t.HORIZON)
    with patch.object(ext,'SPLIT_SHA',t.read(t.TOP/'input/kitchen/summary.json')['split_sha256']):
        result=ext.projected_binding(h,old)
    check=deepcopy(old)
    check['recipe'][check['recipe'].index('--iterations')+1]='6001'
    check['resolved_options']['iterations']=6001
    require(result==check and result!=old,'Only two horizon fields may change')
    return result

def snapshot(torch, path, digest, binding, row):
    h=c.module(t.HORIZON)
    side,s=h.checkpoint(torch,path,digest)
    require(s['binding']==binding and s['iteration']==row['iteration'] and
        ext.canonical(s['cameras'])==row['queue_sha256'] and ext.canonical(s['rng']['python'])==row['rng_sha256']
        and all(int(s['loop'][k])==v for k,v in row['flags'].items()) and
        s['scalars']['active_sh_degree']==3,'Checkpoint schedule')
    opt=s['optimizer']
    require({g['name'] for g in opt['param_groups']}==ext.GROUPS and len(opt['state'])==6 and
        all(int(v['step'])==row['adam_counter'] for v in opt['state'].values()) and
        all(torch.isfinite(v).all() for v in s['arrays'].values()) and
        all(torch.isfinite(v).all() for group in opt['state'].values() for v in group.values()),'Nonfinite or inconsistent state')
    return s

def protocol(mode,binding,pin):
    _,milestones,wall=WINDOWS[mode]
    return dict(binding=binding,profile='none',until=milestones[-1],resume_sha256=pin,
                checkpoint_steps=milestones,wall_limit_seconds=wall)

def run_job(run,mode,calm,inputs,source,pin,generation,dry=False):
    import torch
    data,names,binding,refill,plan=inputs
    start,milestones,wall=WINDOWS[mode]
    end=milestones[-1]
    out=run/'training'
    h,legacy=t.launcher(run,data,names)
    # Use TS348's 244-camera count check but restore TS309's periodic pre-prune saves.
    original=c.module(t.HORIZON)
    exec(compile(inspect.getsource(original.successor_main),'TS349 periodic milestones','exec'),vars(h))
    readiness=c.module(c.READINESS)
    readiness.install()
    save_base=legacy.save_checkpoint
    trace=[]
    atomic={}
    def gate(path,stability):
        require(read(path/'protocol.json')==protocol(mode,binding,pin),'Resolved training binding')
        if dry:
            raise t.Stop()
        require(path==out and sha(source)==pin,'Input changed')
        return readiness.qualified_gpu(path,stability)
    def save(path, model, step, cameras, state, active_binding, *, resumable=True):
        require(active_binding==binding and step in milestones,'Unexpected save')
        if step!=4148:
            return save_base(path,model,step,cameras,state,active_binding,resumable=resumable)
        require(resumable and mode=='producer' and not cameras,'Expected drained live queue')
        store=out/'generations'
        store.mkdir()
        seal=ATOMIC.publish(store,step,binding=generation,
            writer=lambda p:save_base(p,model,step,cameras,state,active_binding))
        atomic.update(manifest_sha256=seal.manifest_sha256,payload_sha256=seal.payload_sha256)
    def counts(model):
        opt=model.optimizer
        require(len(opt.param_groups)==6 and {g['name'] for g in opt.param_groups}==ext.GROUPS,'Parameter groups')
        return {int(opt.state[g['params'][0]]['step']) for g in opt.param_groups}
    def installed(code,ns):
        begin,gradient,step=(ns[k] for k in ('dec04_begin','dec04_grad','dec04_step'))
        calls=[]
        def begin_check(model,scene,opt):
            first,q,loop=begin(model,scene,opt)
            require(first==start+1 and opt.iterations==6001 and [cam.image_name for cam in scene.getTrainCameras()]==refill
                    and counts(model)=={start-start//1000},'Restore identity')
            def pre(opt,args,kwargs):
                i=first+len(trace)
                require(len(calls)==len(trace),'Duplicate Adam call')
                if i%1000==0:
                    require(all(p.grad is None for g in opt.param_groups for p in g['params']),'Prune gradient')
                calls.append(i)
            stack.callback(model.optimizer.register_step_pre_hook(pre).remove)
            return first,q,loop
        def grad_check(i,model,loss):
            local=sys._getframe(1).f_locals
            expected=plan[i-4001]
            require(local['lambda_normal']==expected['normal_weight'] and local['lambda_dist']==0
                 and counts(model)=={expected['adam_counter']-int(i%1000!=0)},'Objective or Adam counter drift')
            gradient(i,model,loss)
        def step_check(i,cam,queue,model,loss,scope):
            row=plan[i-4001]
            pop=len(model.get_opacity)
            previous=trace[-1]['population'] if trace else 79719
            require(i==start+len(trace)+1 and len(calls)==len(trace)+1 and calls[-1]==i
                    and row['camera']==cam.image_name and ext.canonical([x.image_name for x in queue])==row['queue_sha256']
                    and ext.canonical(random.getstate())==row['rng_sha256'] and counts(model)=={row['adam_counter']}
                    and all(int(scope[k])==v for k,v in row['flags'].items()) and model.active_sh_degree==3
                    and (0<pop<previous if i%1000==0 else pop==previous),'Live draw or population drift')
            if i%1000==0:
                require(all(not bool(getattr(model,k).any()) for k in ('triangle_area','image_size','importance_score')),'Statistics reset')
            trace.append(dict(row,population=pop,adam_calls=1))
            return step(i,cam,queue,model,loss,scope)
        ns.update(dec04_begin=begin_check,dec04_grad=grad_check,dec04_step=step_check)
        exec(code,ns)
    argv=['horizon.py','--dataset',str(data),'--split',str(data/'split.json'),'--output',str(out),
          '--until',str(end),'--stability',str(calm),'--wall-limit-seconds',str(wall)]
    if source is not None: argv+=['--resume',str(source)]
    if len(milestones)>1: argv+=['--checkpoint-step',str(milestones[0])]
    with ExitStack() as stack:
        for ctx in (patch.object(legacy,'exec',installed,create=True),patch.object(legacy,'save_checkpoint',save),
                    patch.object(legacy,'qualified_gpu',gate),patch.object(sys,'argv',argv),patch.dict(os.environ,ext.ENV)):
            stack.enter_context(ctx)
        ext.successor(h,legacy)()
    require(len(trace)==end-start and bool(atomic)==(mode=='producer'),'Incomplete execution')
    write(out/'trace.json',trace)
    write(out/'worker.json',dict(atomic=atomic,peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))

def prune_verify(out,n,pins):
    # Reuse the audited witness with step, horizon and update counts set to this boundary.
    w=c.module(c.WITNESS)
    source=inspect.getsource(w.load_checkpoint)+'\n'+inspect.getsource(w.verify)
    require(source.count('4000')==7 and source.count('3996')==1,'Prune verifier changed')
    source=source.replace('(4000, 0.022','(6001, 0.022').replace('4000',str(n)).replace('3996',str(n-n//1000))
    exec(compile(source,'TS349 prune witness','exec'),vars(w))
    class Arm:
        def __truediv__(self,k):
            require(k=='extend-kitchen-attempt-01','Arm alias')
            return out
    proof,_=w.verify('kitchen',{k:pins[k] for k in ('protocol.json',f'preprune_{n}.pt',f'resume_{n}.pt')},Arm())
    return proof

def verify(run,mode,calm,inputs,pin,generation,producer):
    import torch
    data,names,binding,refill,plan=inputs
    start,milestones,wall=WINDOWS[mode]
    end=milestones[-1]
    out=run/'training'
    c.gates(out,calm)
    files={'manifest.json','protocol.json','completion.json','trace.json','worker.json','summary.json','steps_complete.json',
           'steps.jsonl','gpu_gate.json','gpu_slow_gate.json','restore_exact.json','loader.json'}
    require(read(out/'protocol.json')==protocol(mode,binding,pin),'Runtime binding changed')
    stats=read(out/'summary.json')
    rows=read(out/'steps_complete.json')
    trace=read(out/'trace.json')
    loader=read(out/'loader.json')
    restore=read(out/'restore_exact.json')
    worker=read(out/'worker.json')
    require(loader['status']=='PASS' and loader['cameras']==names and loader['final_count']==0
            and restore['status']=='PASS' and restore['tensors_exact']==35 and restore['iteration']==start,'Restore verification')
    require(len(trace)==len(rows)==end-start and rows==[json.loads(s) for s in (out/'steps.jsonl').read_text().splitlines()]
            and stats['status']=='PASS' and stats['final_iteration']==end and stats['steps']==len(trace)
            and stats['population']==rows[-1]['population'] and 0<stats['wall_seconds']<=wall
            and 0<stats['rss_peak_bytes']<=worker['peak_rss_bytes']<=LIMIT,'Completion or RSS')
    for r,q,exp in zip(rows,trace,plan[start-4000:end-4000],strict=True):
        require(q==dict(exp,adam_calls=1,population=r['population']) and r['iteration']==q['iteration']
                and r['camera']==q['camera'] and math.isfinite(r['loss']),'Schedule mismatch')
    expected=[]
    for n in milestones:
        if n%1000==0:
            expected.append((n,'preprune_evaluation'))
            files.update({f'preprune_{n}.pt',f'preprune_{n}.json'})
        expected.append((n,'completed_step'))
        files.add(f'steps_through_{n}.json')
        require(read(out/f'steps_through_{n}.json')==rows[:n-start],'Prefix mismatch')
        if n==4148:
            seal=ATOMIC.verify_exact(out/'generations',n,binding=generation,manifest_sha256=worker['atomic']['manifest_sha256'])
            require(seal.payload_sha256==worker['atomic']['payload_sha256'],'Boundary hash')
            path=seal.payload
            files.add(str((path.parent/'manifest.json').relative_to(out)))
        else:
            path=out/f'resume_{n}.pt'
        files.update(str(p.relative_to(out)) for p in (path,path.with_suffix('.json')))
        state=snapshot(torch,path,sha(path),binding,plan[n-4001])
        require(len(state['arrays']['_triangles_points'])==rows[n-start-1]['population'],'Saved population')
    require([(r['iteration'],r['stage']) for r in stats['checkpoint_serialization']]==expected,'Unexpected serialization')
    compare=None
    if mode=='cold':
        require(trace==read(producer/'training/trace.json')[-1:],'Fresh cold trajectory differs')
        path=producer/'training/resume_4149.pt'
        gold=snapshot(torch,path,sha(path),binding,plan[148])
        h=c.module(t.HORIZON)
        compare={k:h.exact(torch,gold[k],state[k]) for k in gold}
        require(all(compare[k] for k in ['rng','binding','cameras','parameters','scalars']),'Cold discrete state differs')
    pins={f:sha(out/f) for f in sorted(files)}
    return dict(files_sha256=pins,step=end,optimizer_calls=len(trace),atomic=worker['atomic'],exact_fields=compare,
        prune={str(n):prune_verify(out,n,pins) for n in milestones if n%1000==0},
        resources=dict(wall_seconds=stats['wall_seconds'],rss_peak_bytes=worker['peak_rss_bytes'],
        sampled_max={k:max(r[k] for r in rows if k in r) for k in ('mps_tensor_bytes','mps_driver_bytes')}))

