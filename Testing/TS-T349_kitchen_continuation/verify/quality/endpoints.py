"""Independent checks of extended sampler, updates and scored training views."""
from eligibility import *
T=top/'train'
GEN=T/'rebind-01'
campaign=read(GEN/'campaign.json')
assert campaign['status']=='PASS' and campaign['source_sha256']==START and campaign['controller_sha256']==sha(T/'controller.py')=='3273b247373b54c33e66076fdd3cdd7db0011ecc2745a42eb048c52bb887207b'
plan=read(GEN/'plan.json',campaign['plan_sha256'])
assert plan['eligibility_sha256']==sha(top/'verify/eligibility.json')=='2a249c30403f33452fc13947832194bea34c8edd566edd79b6d2d1b9f1ac6ec9'
assert plan['bridge_sha256']==sha(top/'bridge/bridge-review.json') and read(top/'verify/eligibility.json')['status']=='GO'
assert sha(top/'score/full.py')=='c1a86845901b43de9f990f7daf159d0240d0402a4cbf4b79014a3c0de488fd47'
def rollout(seed):
    rng=random.Random()
    rng.setstate(seed['rng']['python'])
    queue=seed['cameras'][:]
    refill=[Path(n).stem for n in names]
    random.Random(0).shuffle(refill)
    markers={}
    active=False
    removed=True
    for step in range(4001,6001):
        fresh_draw=not queue
        if fresh_draw:
            queue=refill[:]
            if not active and removed:active,removed=True,False
            else:active=False
        camera=queue.pop(rng.randrange(len(queue)))
        if not step%1000:
            assert not active
            active,removed=False,True
        markers[step]=dict(iteration=step,camera=camera,pending=len(queue),refill=fresh_draw,
            flags=dict(has_densified=1,new_round=int(active),removed_them=int(removed)),
            adam_counter=step-step//1000,normal_weight=.0001 if step>5000 else 0.)
        if step in (4148,4149,5000,6000):markers[step].update(queue=queue[:],rng=rng.getstate())
    return markers
def verify(mode,name,pin,digest,expected,steps):
    assert re.fullmatch(mode+r'-train-[0-9]{2}',name)
    run=T/name
    out=run/'training'
    ctrl,record=seal(run,pin)
    assert record['mode']==mode and record['campaign_sha256']==sha(GEN/'campaign.json') and record['controller_sha256']==sha(T/'controller.py')
    assert record['source_sha256']==digest and record['step']==steps[-1] and record['optimizer_calls']==len(steps)
    assert record['split_sha256']==SPLIT and record['summary_sha256']==SUMMARY
    restore=read(out/'restore_exact.json')
    assert restore['iteration']==steps[0]-1 and restore['status']=='PASS' and restore['tensors_exact']==35
    limit=900 if mode=='full' else 420
    assert 0<ctrl['worker_seconds']<=limit and 0<record['resources']['wall_seconds']<=limit and 0<record['resources']['rss_peak_bytes']<=12*2**30
    assert read(out/'protocol.json')['binding']==plan['binding']
    rows=read(out/'steps_complete.json');trace=read(out/'trace.json')
    for n,row,s in zip(steps,rows,trace,strict=True):
        assert all(expected[n][k]==s[k] for k in ('iteration','camera','pending','refill','flags','adam_counter','normal_weight'))
        assert row['iteration']==n and row['camera']==s['camera'] and s['adam_calls']==1 and math.isfinite(row['loss'])
        assert row['population']==s['population']
    evidence=gates(run,out)
    return out,record,dict(receipt_sha256=pin,worker_seconds=ctrl['worker_seconds'],resources=record['resources'],gates=evidence)
def check_state(p,h,n,expected):
    state=ck(p,h)
    assert state['iteration']==n and state['binding']==plan['binding']
    assert state['cameras']==expected[n]['queue'] and state['rng']['python']==expected[n]['rng']
    assert all(state['loop'][k]==v for k,v in expected[n]['flags'].items())
    assert all(torch.isfinite(x).all() for x in state['arrays'].values())
    assert len(state['optimizer']['state'])==6 and all(int(g['step'])==n-n//1000 and all(torch.isfinite(x).all() for x in g.values()) for g in state['optimizer']['state'].values())
    return state
def bridge_smoke(producer,pp,cold,cp):
    start=ck(train/'resume_4000.pt',START)
    binding=projected(start['binding'])
    assert binding==plan['binding']
    rb=ck(GEN/'generations/step-000004000/resume_4000.pt',campaign['payload_sha256'])
    assert exact(rb,start|dict(binding=binding))
    expected=rollout(start)
    out,r,a=verify('producer',producer,pp,campaign['payload_sha256'],expected,range(4001,4150))
    boundary=out/'generations/step-000004148/resume_4148.pt'
    checkpoint=check_state(boundary,r['atomic']['payload_sha256'],4148,expected)
    assert not checkpoint['cameras']
    producer_state=check_state(out/'resume_4149.pt',r['files_sha256']['resume_4149.pt'],4149,expected)
    cold_out,s,b=verify('cold',cold,cp,r['atomic']['payload_sha256'],expected,[4149])
    restored=check_state(cold_out/'resume_4149.pt',s['files_sha256']['resume_4149.pt'],4149,expected)
    assert s['producer_receipt_sha256']==pp and exact(producer_state['rng'],restored['rng'])
    different={}
    def compare_state(x,y,key):
        assert x.shape==y.shape and x.dtype==y.dtype
        if exact(x,y):return
        d=(x.double()-y.double()).abs()
        out=d>(2e-6+2e-5*x.double().abs()) if x.is_floating_point() else d>0
        different[key]=dict(max_abs=float(d.max()),outside=int(out.sum()))
    for k,x in producer_state['arrays'].items():compare_state(x,restored['arrays'][k],k)
    for j,slots in producer_state['optimizer']['state'].items():
        for k,x in slots.items():compare_state(x,restored['optimizer']['state'][j][k],f'{j}/{k}')
    rate=max(a['resources']['wall_seconds']/149,ref['resources']['segment_seconds']/1000)
    res=dict(forecast_seconds=60+1.5*rate*1851,available_bytes=shutil.disk_usage(top).free,
        used_bytes=size(),forecast_increment=6*(train/'resume_4000.pt').stat().st_size+64*2**20)
    res['ok']=res['forecast_seconds']<900 and res['available_bytes']>=12*2**30 and res['used_bytes']+res['forecast_increment']<2**31
    print(res,'tensors changed',len(different),'outside',sum(x['outside'] for x in different.values()))
    put(q/'smoke.json',dict(verified='sampler, restore and resource readback',producer=a,cold=b,differences=different,resources=res))
if __name__=='__main__':bridge_smoke(*sys.argv[1:])
