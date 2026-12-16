"""CPU-only independent validation of completed Kitchen endpoints and paired comparisons."""
from endpoints import *
def full(runname,pin):
    initial=ck(train/'resume_4000.pt',START)
    expected=rollout(initial)
    go=read(top/'verify/smoke-go.json')
    assert go['status']=='GO' and go['campaign_sha256']==sha(GEN/'campaign.json')
    producer=read(T/go['producer_run']/'training-receipt.json',go['producer_receipt_sha256'])
    out,r,derived=verify('full',runname,pin,producer['files_sha256']['resume_4149.pt'],expected,range(4150,6001))
    assert r['smoke_sha256']==sha(top/'verify/smoke-go.json') and r['cold_receipt_sha256']==go['cold_receipt_sha256']
    assert r['producer_receipt_sha256']==go['producer_receipt_sha256']
    prev=79719
    endpoints={}
    for n in (5000,6000):
        pre=ck(out/f'preprune_{n}.pt',r['files_sha256'][f'preprune_{n}.pt'])
        h=r['files_sha256'][f'resume_{n}.pt']
        post=check_state(out/f'resume_{n}.pt',h,n,expected)
        assert pre['iteration']==n and pre['binding']==post['binding'] and pre['optimizer'] is None
        assert pre['cameras']==post['cameras']
        a,b=pre['arrays'],post['arrays']
        assert all(torch.isfinite(x).all() for x in a.values())
        keep=(a['importance_score'].flatten()>=.022)&(a['_opacity'].sigmoid().flatten()>.014)&(a['triangle_area'].flatten()>=2)
        count=int(keep.sum())
        proof=r['prune'][str(n)]
        assert len(keep)==prev==proof['population_before'] and count==proof['population_after']
        assert hashlib.sha256(keep.numpy().tobytes()).hexdigest()==proof['keep_sha256']
        for k in ['_triangles_points','_features_dc','_features_rest','_opacity','_sigma','_mask']:
            assert a[k][keep].numpy().tobytes()==b[k].numpy().tobytes()
        assert all(not b[k].any() for k in ['importance_score','triangle_area','image_size'])
        assert (b['_num_points_per_triangle']==3).all() and torch.equal(b['_cumsum_of_points_per_triangle'],torch.arange(count,dtype=torch.int32)*3)
        endpoints[str(n)]=dict(before=prev,after=count,camera=expected[n]['camera'],pending=expected[n]['pending'],counter=n-n//1000,sha256=h)
        prev=count
    print(derived,endpoints)
    put(q/'full-training.json',dict(status='PASS',scope='sampler, restore, normal schedule, Adam and prune',evidence=derived,endpoints=endpoints))
def score(runname,pin):
    assert re.fullmatch('full-score-[0-9]{2}',runname)
    run=top/'score'/runname
    done,s=seal(run,pin,True)
    assert s['scorer_sha256']==sha(top/'score/full.py') and s['trainer_sha256']==sha(T/'controller.py')
    assert s['protocol_sha256']==sha(top/'PROTOCOL.md') and s['gate_sha256']==sha(top/'GATE-DETAILS.md')
    assert 0<s['worker_seconds']<=300 and 0<s['rss_peak_bytes']<=12*2**30 and done['charged_bytes']<2**31
    gates_ok=gates(run,run/'evaluation')
    tr=read(q/'full-training.json')
    assert tr['status']=='PASS' and tr['evidence']['receipt_sha256']==s['training_receipt_sha256']
    doc=read(run/'evaluation/evaluation.json',s['evaluation_sha256'])
    assert doc['lineage']==read(run/'lineage.json',s['lineage_sha256']) and doc['lineage_sha256']==s['lineage_sha256']
    assert doc['plan_sha256']==s['plan_sha256']==sha(run/'plan.json')
    assert all(doc[k]==historical[k] for k in ('scope','status','runtime_sha256','evaluator_sha256','checkpoint_phase','original_engine_sha256','weight_sha256','split_sha256','development_cameras','map_hashes'))
    ckpts=doc['checkpoints']
    assert set(ckpts)=={'4000','5000','6000'} and ckpts['4000']['checkpoint_sha256']==START
    old=metrics(historical['checkpoints']['4000'])
    x=metrics(ckpts['4000'])
    repeat=read(run/'repeat.json',s['repeat_sha256'])
    drift={k:max(abs(old[cam][k]-x[cam][k]) for cam in views) for k in keys}
    assert drift==repeat['baseline']['max_abs']
    stable=all(value<=(.001 if key=='psnr' else .0001) for key,value in drift.items())
    assert stable==s['comparator_passed']==done['comparator_passed']
    reports={}
    for k in ('5000','6000'):
        endpoint=ckpts[k]
        assert endpoint['checkpoint_sha256']==tr['endpoints'][k]['sha256'] and endpoint['population']==tr['endpoints'][k]['after']
        values,quality=compare(x,metrics(endpoint),doc['comparison'][k])
        assert quality==s['quality'][k]==done['quality'][k]
        reports[k]=dict(measurements=values,quality=quality)
        print(k,values,quality)
    passed=all(r['quality']['passed'] for r in reports.values())
    assert passed==s['quality']['passed']==done['quality']['passed']
    print('comparator',stable,'peak',max(drift.values()))
    put(q/'full-score.json',dict(verified=True,score_receipt_sha256=pin,comparator_stable=stable,comparator_drift=drift,
      quality=reports,overall=passed and stable,gates=gates_ok,scoring_seconds=s['worker_seconds'],score_rss=s['rss_peak_bytes']))
if __name__=='__main__':{'train':full,'score':score}[sys.argv[1]](*sys.argv[2:])
