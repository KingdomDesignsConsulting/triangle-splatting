from common import *
import sys
from datetime import datetime
def review(run,mode,prior=None):
    out=run/mode/'training'
    arm=mode[:2]
    src=baseline(arm)
    original=old/'train/attempt-01'/arm
    binding=src['binding']
    f=out.parent/'training-receipt.json'
    r=get(f)
    result=get(out.parent/'controller-result.json')
    assert result['status']=='COMPLETED' and result['receipt_sha256']==sha(f) and 0<result['worker_seconds']<=300 and result['charged_bytes']<2**31
    assert r['source_role']=='continuous' and r['role']==mode and r['status']=='PASS' and r['run']==run.name and r['experiment_id']=='TS-T347'
    assert r['source_sha256']==sha(entry) and r['entry_receipt_sha256']==sha(entry.with_suffix('.json'))
    assert r['controller_sha256']==sha(top/'train/controller.py')=='8fe078747652ff3d4df41d7b2288bab8f9fee0455bb3d2eacd59bdd7cbc438c9'
    assert r['observer_sha256']==sha(top/'lead/observer.py')=='12a77e3f382967c2c39c6f58ac69ac261b656b290f322eecf25cfd65c671475d'
    assert r['protocol_sha256']==sha(top/'PROTOCOL.md')=='b834d80477e7b8eebb2f3fe23360caa2cf9bbf57683ef6ed4b52560ec13e4ab3'
    assert r['readiness_sha256']=='5acc322c88036ed26d266577c15d049dcf03469ed6dce5ec1849bfee134bc303'
    assert len(r['files_sha256'])==16 and all(sha(out/k)==pin for k,pin in r['files_sha256'].items())
    assert get(out/'protocol.json')==dict(binding=binding,profile='none',until=3062,resume_sha256=r['source_sha256'],checkpoint_steps=[3062],wall_limit_seconds=300)
    assert get(out/'completion.json')['status']=='PASSED'
    assert get(out/'loader.json')['cameras']==get(original/'training/loader.json')['cameras'] and get(out/'loader.json')['final_count']==0
    restore=get(out/'restore_exact.json')
    assert restore['status']=='PASS' and restore['iteration']==3061 and restore['tensors_exact']==35
    slow,fast=[get(out/k) for k in ['gpu_slow_gate.json','gpu_gate.json']]
    assert any(get(x)==slow for x in (out.parent/'calm').glob('*.json'))
    assert slow['policy']==fast['policy']=='gpu-utilization-only-lt35-20261214' and slow['status']=='CALM' and fast['passed']
    assert len(slow['samples'])==4 and 8<=len(fast['samples'])<=40
    for gate,count,gap in [(slow,4,30),(fast,8,.99)]:
        times=[datetime.fromisoformat(v['utc']) for v in gate['samples']]
        if prior:assert times[0]>prior
        if count==8:assert (times[0]-prior).total_seconds()<=300
        assert all((b-a).total_seconds()>=gap for a,b in zip(times,times[1:]))
        streak=0
        for v in gate['samples']:
            assert 0<=v['percent']<=100 and streak<count
            streak=streak+1 if v['percent']<35 else 0
        assert streak==count
        prior=times[-1]
    rows=get(out/'steps_complete.json')
    assert rows==get(out/'steps_through_3062.json')==[get(out/'steps.jsonl')]
    row,=rows
    assert row['iteration']==3062 and row['camera']=='DSCF5771' and row['population']==127919 and math.isfinite(row['loss'])
    assert get(out/'optimizer-calls.json')==dict(iterations=[3062],terminal_skip=False)
    cp=out/'resume_3062.pt'
    assert cp.stat().st_nlink==1 and not cp.with_suffix('.tmp').exists()
    assert get(cp.with_suffix('.json'))==dict(iteration=3062,sha256=sha(cp),bytes=cp.stat().st_size,population=127919,resumable=True)
    state=load(cp)
    queue,rng=sampler(src)
    assert state['iteration']==3062 and state['binding']==binding and state['cameras']==queue and state['rng']['python']==rng
    assert state['rng']['numpy']==src['rng']['numpy'] and all(torch.equal(state['rng'][k],src['rng'][k]) for k in ('cpu','mps'))
    assert state['parameters']==src['parameters'] and state['scalars']==src['scalars']
    assert state['loop']==dict(src['loop'],ema_loss_for_log=.4*row['loss']+.6*src['loop']['ema_loss_for_log'])
    assert state['arrays'].keys()==src['arrays'].keys()
    for k,x in state['arrays'].items():
        orig=src['arrays'][k]
        assert x.shape==orig.shape and x.dtype==orig.dtype and torch.isfinite(x).all()
        if not x.is_floating_point():assert torch.equal(x,orig)
    o=get(out/'observation.json')
    assert o['route']==dict(calls=['build_tilelist','raster_forward_tilelist','raster_backward_full_tilelist_simd'],engine_sha256=binding['renderer_sha256'])
    assert o['iteration']==3062 and o['camera']=='DSCF5771' and o['native_scalars']==dict(width=780,height=520,total_points=127919)
    assert len(o['native_inputs'])==18 and len(o['native_outputs'])==9
    assert set(o['gradients'])==set(groups(src)) and len(o['gradients'])==6
    ix=o['indexed']
    assert ix['index']==list(coord)
    for stage,st in [('before',src),('after',state)]:
        actual=o['before_parameters' if stage=='before' else 'parameters']
        moments=o[stage+'_moments']
        for k,g in groups(st).items():
            x=st['arrays'][key(k)]
            matches(x,actual[k])
            assert o['gradients'][k]['shape']==list(x.shape)
            assert g['step'].item()==st['iteration']-3
            for m,t in g.items():
                assert torch.isfinite(t).all()
                matches(t,moments[k][m])
                if k=='triangles_points':assert ix[stage][m]==(t.item() if m=='step' else t[coord].item())
            if k=='triangles_points':assert ix[stage]['parameter']==x[coord].item()
    raw=load(check(out/'observation.pt',o['raw_sha256']))
    assert set(raw)=={'rgb','image_gradient','triangles_points','edge_normals','edge_offsets','phi_center'}
    for k,t in raw.items():
        m='forward' if k in ('rgb','image_gradient') else 'gradients' if k=='triangles_points' else 'native_outputs'
        matches(t,o[m][k])
        assert t.dtype==torch.float32 and torch.isfinite(t).all()
        if m=='forward':assert t.shape==(3,520,780)
        if m=='native_outputs':assert ix['native'][k]==t[coord[0]].tolist()
    assert raw['triangles_points'][coord].item()==ix['gradient']
    report=dict(status='VERIFIED',mode=mode,run=run.name,receipt=sha(f),observation=sha(out/'observation.json'),checkpoint=sha(cp),gates=[[v['percent'] for v in gate['samples']] for gate in (slow,fast)],loss=row['loss'])
    put(q/f'{run.name}-{mode}.json',report)
    return prior
if __name__=='__main__':
    prior=None
    for m in names[:int(sys.argv[2]) if len(sys.argv)>2 else 4]:
        prior=review(top/'train'/sys.argv[1],m,prior)

