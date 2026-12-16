from common import *
import sys
name=sys.argv[1]
run=top/'train'/name
def read(mode):
    review=get(q/f'{name}-{mode}.json')
    assert review['status']=='VERIFIED'
    d=run/mode/'training'
    obs=get(check(d/'observation.json',review['observation']))
    return obs,load(check(d/'observation.pt',obs['raw_sha256'])),load(check(d/'resume_3065.pt',review['checkpoint'])),review
def changed(f,g):
    assert set(f)==set(g)
    return [k for k in f if any(f[k][v]!=g[k][v] for v in ('sha256','dtype','shape'))]
def checkpoint(a,b):
    diffs={}
    for k in a['arrays']:
        diffs['arrays/'+k]=stats(a['arrays'][k],b['arrays'][k])
    for k,group in groups(a).items():
        for m,t in group.items():diffs['adam/'+k+'/'+m]=stats(t,groups(b)[k][m])
    return {k:r for k,r in diffs.items() if r['changed']}
def pair(left,right):
    x,f,a,rx=read(left)
    y,g,b,ry=read(right)
    hashed={k:changed(x[k],y[k]) for k in ('forward','native_inputs','native_outputs','gradients','parameters','before_parameters')}
    same=x['route']==y['route'] and x['native_scalars']==y['native_scalars'] and not hashed['native_inputs']
    assert x['route']==y['route'] and x['native_scalars']==y['native_scalars']
    deltas={k:stats(f[k],g[k],k!='rgb') for k in f}
    for k,d in deltas.items():
        section='forward' if k in ('image_gradient','rgb') else 'gradients' if k=='triangles_points' else 'native_outputs'
        assert (k in hashed[section])==bool(d['changed'])
    if left[:2]==right[:2]:assert not hashed['before_parameters'] and x['before_moments']==y['before_moments']
    cp=checkpoint(a,b)
    d={}
    for stage in ('before','after'):
        d[stage]={k:y['indexed'][stage][k]-value for k,value in x['indexed'][stage].items()}
    d['gradient']=y['indexed']['gradient']-x['indexed']['gradient']
    d['native']={k:float(np.max(np.abs(np.subtract(y['indexed']['native'][k],v)))) for k,v in x['indexed']['native'].items()}
    d['gradient_outside']=abs(d['gradient'])>1e-6+1e-5*abs(x['indexed']['gradient'])
    d['parameter_outside']=abs(d['after']['parameter'])>2e-6+2e-5*abs(x['indexed']['after']['parameter'])
    print(left,right,'native inputs matched',same,'changed',hashed,'outside',{k:v['outside'] for k,v in (cp|deltas).items() if v['outside']},'coordinate',d['gradient'],d['after']['parameter'])
    return dict(same_state=left[:2]==right[:2],same_native_inputs=same,hash_mismatches=hashed,available=deltas,different_checkpoint=cp,coordinate=d,loss_delta=ry['loss']-rx['loss'],hash_only_unknown={k:sorted(set(hashed[k])-set(f)) for k in ['native_outputs','gradients']})
if len(sys.argv)==3:
    assert sys.argv[2]=='A1'
    put(q/f'{name}-A1-same-state.json',pair('A1-1','A1-2'))
    sys.exit(0)
out=dict(experiment_id='TS-T344',attempt=name,reference='first member in pair',reviews={m:sha(q/f'{name}-{m}.json') for m in names},pairs={},historical={})
for a,b in [(0,1),(2,3),(0,2),(1,3),(0,3),(1,2)]:out['pairs'][names[a]+' vs '+names[b]]=pair(names[a],names[b])
for m in names:
    o,r,s,v=read(m)
    hist=baseline(m[:2],3065)
    diff=checkpoint(hist,s)
    delta=float(s['arrays']['_triangles_points'][coord])-float(hist['arrays']['_triangles_points'][coord])
    out['historical'][m]=dict(delta=delta,diffs=diff)
    print(m,'vs prior',delta,sum(v['outside'] for v in diff.values()))
put(q/f'{name}-paired.json',out)
