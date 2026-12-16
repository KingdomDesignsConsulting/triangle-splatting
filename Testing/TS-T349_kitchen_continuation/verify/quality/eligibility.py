"""Independent live arm review and eligibility for the refill smoke only."""
from audit import *
import re,struct,copy,torch
torch.set_num_threads(1)
assert sha(top/'score/resume.py')=='f209ad8634724f1f9da169bb80dc8cc09f5eb49d91a1e4321171be797c360314'
assert sha(top/'bridge/controller.py')=='321e3d9ddcf7fd20906a8ea0d670b6a9fbf2a5763758d65a8e5115db28712842'
freshpin='55979644b556f5e94ec755845bbbe115536de3c17698d0ccd42d4ade3a83a07a'
ref=read(q/'fresh.json',freshpin)
assert ref['status']=='PASS' and ref['quality']['passed'] and ref['source_sha256']==START
seal(arm,FRESH);seal(ev,SCORE,True)
def exact(a,b):
    if type(a)!=type(b):return False
    if isinstance(a,dict):return set(a)==set(b) and all(exact(v,b[k]) for k,v in a.items())
    if isinstance(a,(tuple,list)):return len(a)==len(b) and all(exact(v,w) for v,w in zip(a,b))
    if isinstance(a,torch.Tensor):
        return a.shape==b.shape and a.stride()==b.stride() and a.dtype==b.dtype and a.numpy().tobytes()==b.numpy().tobytes()
    if isinstance(a,float):return struct.pack('d',a)==struct.pack('d',b)
    return a==b
def projected(binding):
    b=copy.deepcopy(binding)
    pos=b['recipe'].index('--iterations')+1
    assert b['recipe'][pos]=='4000' and b['resolved_options']['iterations']==4000
    b['recipe'][pos]='6001'
    b['resolved_options']['iterations']=6001
    return b
def ck(p,h):
    assert sha(p)==h
    return torch.load(p,map_location='cpu',weights_only=True)
def control():
    br=top/'bridge'
    proof=read(br/'bridge-review.json')
    assert proof['source_sha256']==START and proof['training_receipt_sha256']==FRESH and proof['scene']=='kitchen'
    assert proof['controller_sha256']==sha(br/'controller.py') and proof['protocol_sha256']==sha(top/'PROTOCOL.md')
    receipts=proof['receipts']
    runs=proof['runs']
    expected=read(train/'steps_complete.json')
    resources={};peak=[];evidence={}
    for role,start,end,deadline,steps in [('replay',3000,3999,570,999),('skip',3999,4000,300,0),('call',3999,4000,300,1)]:
        assert re.fullmatch(role+r'-[0-9]{2}',runs[role])
        run=br/runs[role]
        out=run/'training'
        ctl,r=seal(run,receipts[role])
        assert r['scene']=='kitchen' and r['step']==end and r['role']==role and r['optimizer_calls']==steps
        assert r['split_sha256']==SPLIT and r['summary_sha256']==SUMMARY and r['controller_sha256']==proof['controller_sha256']
        assert r['protocol_sha256']==sha(top/'PROTOCOL.md')
        assert r['source_sha256']==(BASE if start==3000 else rp) and r['predecessor_sha256']==(FRESH if start==3000 else receipts['replay'])
        restore=read(out/'restore_exact.json')
        assert restore['status']=='PASS' and restore['iteration']==start and restore['tensors_exact']==35
        calls=read(out/'optimizer-calls.json')
        assert [k['iteration'] for k in calls['calls']]==list(range(start+1,start+1+steps)) and calls['terminal_skip']==(role=='skip')
        if role=='call': assert len(calls['calls'][0]['no_gradient'])==6
        tr=read(out/'steps_complete.json')
        assert len(tr)==end-start and all(row['iteration']==k+start+1 and row['camera']==expected[k+start]['camera'] and math.isfinite(row['loss']) for k,row in enumerate(tr))
        evidence[role]=gates(run,out)
        stat=read(out/'summary.json')
        sec=stat['wall_seconds']
        assert 0<sec==r['resources']['wall_seconds']<=deadline and 0<ctl['worker_seconds']<=deadline
        peak.append(stat['rss_peak_bytes'])
        assert 0<peak[-1]==r['resources']['rss_peak_bytes']<=12*2**30
        resources[role]=dict(training=sec,worker=ctl['worker_seconds'],peak=peak[-1])
        p=out/f'resume_{end}.pt'
        state=ck(p,r['files_sha256'][p.name])
        assert state['iteration']==end and len(state['optimizer']['state'])==6
        assert all(int(g['step'])==3996 and all(torch.isfinite(x).all() for x in g.values()) for g in state['optimizer']['state'].values())
        assert all(torch.isfinite(x).all() for x in state['arrays'].values())
        if role=='replay':
            rp=sha(p)
            replay=state
        elif role=='skip':
            skip=state
            skiphash=sha(p)
            mask=r['prune']['keep_sha256']
        else:
            source=ck(run/'resume_3999.pt',r['active_source_sha256'])
            assert exact(source,replay|dict(binding=projected(replay['binding'])))
            assert state['binding']==projected(skip['binding'])
            match=exact(skip,state|dict(binding=skip['binding'])) and r['prune']['keep_sha256']==mask
            assert match==proof['all_exact']==(proof['status']=='PASS')
    return proof,resources,peak,evidence,skiphash
def main():
    proof,res,peaks,evidence,skiphash=control()
    script=top/'score/resume.py'
    score_name=sys.argv[1]
    assert re.fullmatch('resumed-score-[0-9]{2}',score_name)
    run=top/'score'/score_name
    out=run/'evaluation'
    pin=sys.argv[2]
    c,s=seal(run,pin,True)
    evidence['resumed_score']=gates(run,out)
    assert s['scene']=='kitchen' and s['training_run']==proof['runs']['skip'] and s['training_receipt_sha256']==proof['receipts']['skip']
    assert s['trainer_sha256']==proof['controller_sha256'] and s['scorer_sha256']==sha(script)
    assert s['gate_sha256']==sha(top/'GATE-DETAILS.md') and s['protocol_sha256']==sha(top/'PROTOCOL.md')
    assert 0<s['worker_seconds']<=300 and 0<s['rss_peak_bytes']==read(run/'score-memory.json')['rss_peak_bytes']<=12*2**30
    peaks.extend([ref['resources']['rss_peak_bytes'],s['rss_peak_bytes']])
    doc=read(out/'evaluation.json',s['evaluation_sha256'])
    assert doc['plan_sha256']==sha(run/'plan.json')==s['plan_sha256'] and doc['lineage_sha256']==sha(run/'lineage.json')==s['lineage_sha256']
    assert doc['lineage']==read(run/'lineage.json') and doc['lineage']['training_receipt_sha256']==proof['receipts']['skip']
    assert all(doc[k]==historical[k] for k in ('scope','status','runtime_sha256','evaluator_sha256','checkpoint_phase','original_engine_sha256','weight_sha256','split_sha256','development_cameras','map_hashes'))
    aa,bb=[doc['checkpoints'][k] for k in ('3000','4000')]
    assert aa['checkpoint_sha256']==BASE and bb['checkpoint_sha256']==skiphash
    a,b=metrics(aa),metrics(bb)
    x,y=map(metrics,historical['checkpoints'].values())
    original,fo=compare(x,y,historical['comparison'])
    assert fo==ref['quality'] and original==ref['metrics']
    stats,new=compare(a,b,doc['comparison'])
    assert new==s['quality']==c['quality']
    rep=read(run/'repeat.json',s['repeat_sha256'])
    for key,refmetric,now in [('baseline',x,a),('endpoint_drift',y,b)]:
        deltas={cam:{k:now[cam][k]-refmetric[cam][k] for k in keys} for cam in views}
        assert deltas==rep[key]['per_camera_delta'] and {k:max(abs(deltas[v][k]) for v in views) for k in keys}==rep[key]['max_abs']
    stable=all(v<=(.001 if k=='psnr' else .0001) for k,v in rep['baseline']['max_abs'].items())
    assert stable==s['comparator_passed']==rep['baseline']['passed']
    rate=max(ref['resources']['segment_seconds']/1000,res['replay']['training']/999)
    overhead=max(60.,res['replay']['worker']-res['replay']['training'],ref['worker_seconds']-ref['resources']['wall_seconds'])
    forecast=dict(smoke=overhead+2*149*rate,cold=overhead+2*rate,full=overhead+2*1851*rate)
    disk=shutil.disk_usage(top).free
    total=size()
    allowance=12*max((train/'resume_4000.pt').stat().st_size,(train/'resume_3000.pt').stat().st_size)+128*2**20
    ok=disk>=12*2**30 and max(peaks)<=12*2**30 and total+allowance<2**31 and max(forecast['smoke'],forecast['cold'])<=420 and forecast['full']<=900
    passed=fo['passed'] and new['passed'] and stable and proof['all_exact'] and ok
    answer=dict(status='GO' if passed else 'HOLD',experiment_id='TS-T349',scene='kitchen',scope='refill smoke only',source_sha256=START,
      training_receipt_sha256=FRESH,score_receipt_sha256=SCORE,fresh_review_sha256=freshpin,bridge_review_sha256=sha(top/'bridge/bridge-review.json'),
      bridge_receipts=proof['receipts'],bridge_exact=proof['all_exact'],resumed_score_run=score_name,resumed_score_receipt_sha256=pin,
      fresh=fo,resumed=new,resumed_metrics=stats,comparator_passed=stable,comparator_drift=rep['baseline']['max_abs'],endpoint_drift=rep['endpoint_drift']['max_abs'],
      forecast_seconds=forecast,observed_max_rss_bytes=max(peaks),free_bytes=disk,charged_bytes=total,additional_disk_allowance=allowance,
      resources=res,resource_pass=ok,gates=evidence,protocol_sha256=sha(top/'PROTOCOL.md'),gate_sha256=sha(top/'GATE-DETAILS.md'))
    put(top/'verify/eligibility.json',answer)
    print(answer['status'],stats,new,forecast,total+allowance)
if __name__=='__main__':main()
