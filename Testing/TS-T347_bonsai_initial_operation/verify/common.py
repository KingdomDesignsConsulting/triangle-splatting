from pathlib import Path
import hashlib,torch,numpy as np,json,random,math
torch.set_num_threads(1)
q=Path(__file__).resolve().parent
top=q.parent
root=Path.cwd().resolve()
assert __debug__ and q==root/'Testing/TS-T347_bonsai_initial_operation/verify'
old=root/'Testing/TS-T343_bonsai_first_divergence'
names=['A1-1','A1-2']
coord=(55486,1,2)
def sha(p):
    assert p.resolve(strict=True)==p and root in p.parents
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(p,h):
    assert sha(p)==h,p.name
    return p
def get(p):return json.loads(p.read_bytes())
def load(p):return torch.load(p,map_location='cpu',weights_only=True)
def put(p,r):
    if p.exists():
        assert get(p)==r
        print(p.name,sha(p))
        return
    with p.open('x') as f:json.dump(r,f,indent=2,allow_nan=False)
    print(p.name,sha(p))
def digest(t):return hashlib.sha256(t.detach().cpu().contiguous().numpy().tobytes()).hexdigest()
def encoded(t):return dict(dtype=str(t.dtype),shape=list(t.shape),sha256=digest(t))
def matches(t,r):
    assert all(r[k]==v for k,v in encoded(t).items())
def key(k):return {'f_dc':'_features_dc','f_rest':'_features_rest'}.get(k,'_'+k)
def groups(state):return {g['name']:state['optimizer']['state'][g['params'][0]] for g in state['optimizer']['param_groups']}
entry=root/'Testing/TS-T309_4k-structural-resume-bridge/campaign-4000-20261211/continuous-attempt-01/resume_3061.pt'
def baseline(arm,i=3061):
    if i==3061:
        check(entry,'21a87dd375ef97371f9c44e6b410fac19de9904f206ae0d09b7caff2a4f33014')
        check(entry.with_suffix('.json'),'53b4ee0b3e99cdb56ecfdaec2006bb78cb781524401845b9c3875203d7c4be1f')
        x=load(entry)
        assert x['iteration']==i and len(x['cameras'])==254 and x['binding']['resolved_options']['iterations']==4000
        assert all(g['step'].item()==3058 for g in groups(x).values())
        return x
    r=get(check(old/'verify'/f'attempt-01-{arm}-review.json',dict(A1='5c0c819560f704b18389c416ec8a51db2f0f48569200e334ca9b4f7fe4bd5a94',A2='9a2d411253616cc140404e1f3f39be4563802f9a3d24b3597410582d21f134ee')[arm]))
    p=check(old/'train/attempt-01'/arm/'training'/f'resume_{i}.pt',r['checkpoints'][str(i)])
    assert get(p.with_suffix('.json'))==dict(iteration=i,resumable=True,population=127919,bytes=p.stat().st_size,sha256=sha(p))
    x=load(p)
    assert x['iteration']==i and x['binding']['resolved_options']['iterations']==4000
    assert len(x['cameras'])==3315-i
    for k,group in groups(x).items():
        assert group['step'].item()==i-3
        assert x['arrays'][key(k)].shape==group['exp_avg'].shape==group['exp_avg_sq'].shape
    return x
def sampler(x):
    py=random.Random()
    py.setstate(x['rng']['python'])
    queue=x['cameras'][:]
    assert queue.pop(py.randrange(len(queue)))=='DSCF5771'
    return queue,py.getstate()
def stats(a,b,grad=False):
    assert a.shape==b.shape and a.dtype==b.dtype and torch.isfinite(a).all() and torch.isfinite(b).all()
    x,y=a.numpy(),b.numpy()
    n=int((x.reshape(-1).view('u'+str(x.itemsize))!=y.reshape(-1).view('u'+str(y.itemsize))).sum())
    if not n:return dict(changed=0,max_abs=0.,outside=0)
    d=abs(y.astype(float)-x.astype(float))
    atol,rtol=(1e-6,1e-5) if grad else (2e-6,2e-5)
    return dict(changed=n,max_abs=float(d.max()),outside=int((d>(atol+rtol*abs(x.astype(float)) if x.dtype.kind=='f' else 0)).sum()))
if __name__=='__main__':
    a,b=map(baseline,['A1','A2'])
    assert a['binding']==b['binding'] and sampler(a)==sampler(b)
    assert a['arrays']['_triangles_points'][coord]==b['arrays']['_triangles_points'][coord]
    print('PASS',list(groups(a)),sha(top/'PROTOCOL.md'),{k:stats(a['arrays'][key(k)],b['arrays'][key(k)])['outside'] for k in groups(a)})

