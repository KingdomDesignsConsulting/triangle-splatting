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
from PIL import Image
base=root/'Testing/TS-T344_bonsai_operation_isolation'
pins={'A1-1':'eec8170a27218a9f84228ef3f979ca75e10fb9e7f9ab7a4cd344ce5798b9ae32','A1-2':'e6cc1ad58fec5a204a199465e0677d0d7d59c8a8b82ab97f752cf550d9076f94'}
tgt=check(root/'Testing/ResearchRuns/TS-T242_dec04_reconstruction_v2/images_2/DSCF5835.JPG','9abeb565def7ec6ad917981a69c4ef5fce7ebce1ba7f2be4b615bdcb39748ad7')
with Image.open(tgt) as im:
    assert im.size==(1559,1039) and im.mode=='RGB'
    target=np.asarray(im.resize((780,520),Image.Resampling.BICUBIC),np.float32).transpose(2,0,1).copy()/np.float32(255)
fp=encoded(torch.from_numpy(target))
assert fp['sha256']=='b0d1d581c1a8e8b5f2c765c08d6296326092482af4130cf0d574b3c710af8c5b'
def oracle(rgb):
    w=np.array([.2126,.7152,.0722],np.float32)[:,None,None]
    p=(rgb*w).sum(axis=0)
    y=(target*w).sum(axis=0)
    loss=0.
    adj=np.zeros_like(p,dtype=np.float64)
    for ax in (0,1):
        gt=np.diff(y,axis=ax)
        r=(np.diff(p,axis=ax)-gt).astype(float)
        weight=1.+np.clip(abs(gt.astype(float))/.04,0,3)
        fac=.05*weight/weight.sum()
        loss+=(fac*abs(r)).sum()
        g=fac*np.sign(r)
        u=np.swapaxes(adj,ax,0)
        u[:-1]-=np.swapaxes(g,ax,0)
        u[1:]+=np.swapaxes(g,ax,0)
    return float(loss),adj[None]*w
def test(j,mode):
    ref='A1-'+str(j)
    src=base/'train/attempt-01'/ref
    stamp=get(check(src/'training-receipt.json',pins[ref]))
    assert all(sha(src/'training'/f)==s for f,s in stamp['files_sha256'].items())
    sx=get(src/'training/observation.json')
    raw=load(src/'training/observation.pt')
    loss=get(src/'training/steps_complete.json')[0]['loss']
    m,g,cp,report=read(mode)
    r=get(check(run/mode/'training-receipt.json',report['receipt']))
    obj=get(check(run/mode/'training/objective.json',r['files_sha256']['objective.json']))
    assert r['stock_receipts']==obj['stock_receipts']==pins and obj['diagnostic_only'] and obj['mode']==r['objective']=='edge'
    assert obj['adapter_sha256']==r['adapter_sha256']==sha(old/'lead/candidate/edge_adapter.py')=='3963a91e2bf1ad2bcf6877f9d61c296adb369e335867f0fa4f616d286169ed5c'
    assert len(obj['dependencies'])==4 and all(sha(root/f)==s for f,s in obj['dependencies'].items())
    assert obj['training_targets']==[fp] and obj['target_sha256']==sha(tgt) and obj['target_helper_sha256']==sha(top/'train/target.py')
    assert obj['calls']==[dict(mode='edge',iteration=3065,camera='DSCF5835',edge_coefficient=.1,detail_boost=1,gradient_node='SubBackward0')]
    for k in ('route','before_parameters','before_moments','native_scalars'):assert sx[k]==m[k]
    assert changed(sx['native_inputs'],m['native_inputs'])==['grad_color']
    assert changed(sx['forward'],m['forward'])==['image_gradient']
    delta=report['loss']-loss
    expected_loss,expected=oracle(raw['rgb'].numpy())
    observed=g['image_gradient'].numpy().astype(float)-raw['image_gradient'].numpy().astype(float)
    norm=lambda x:float(np.sqrt((x*x).sum()))
    denominator=norm(expected)
    cosine=float((expected*observed).sum()/(denominator*norm(observed)))
    rel=norm(observed-expected)/denominator
    vals=dict(loss=report['loss'],loss_delta=delta,expected=expected_loss,loss_residual=delta-expected_loss,cosine=cosine,relative_l2=rel,max_abs=float(abs(observed-expected).max()),l2_observed=norm(observed),l2_expected=denominator,gradient_changed=int(np.count_nonzero(observed)),leaf_changed=changed(sx['gradients'],m['gradients']),parameters_changed=changed(sx['parameters'],m['parameters']))
    print(mode,vals)
    ok=abs(delta-expected_loss)<=2e-6+2e-5*abs(expected_loss) and cosine>.999 and rel<.05 and np.all(abs(observed-expected)<=1e-6+1e-5*abs(expected)) and 'triangles_points' in vals['leaf_changed']
    return vals, bool(ok)
if len(sys.argv)==3:
    if sys.argv[2]=='first':
        print(test(1,names[0])[1])
        sys.exit(0)
    raw=load(base/'train/attempt-01/A1-1/training/observation.pt')
    print(oracle(raw['rgb'].numpy())[0])
    sys.exit(0)
candidate=pair(*names)
stock=get(check(base/'verify/attempt-01-A1-same-state.json','530a7eae08d047b16569b558d1818d4430cf840a69c3830314277b6dd3147b74'))
def repeated(r):
    return r['same_native_inputs'] and not r['hash_mismatches']['forward'] and not any(z['outside'] for z in (r['available']|r['different_checkpoint']).values())
cases={m:test(i,m) for i,m in enumerate(names,1)}
connected=all(x[1] for x in cases.values())
repeatable=repeated(candidate) and repeated(stock)
put(q/'arm-review.json',dict(experiment_id='TS-T345',status='PASS' if connected and repeatable else 'MISS',objective_connected=connected,candidate_run=name,candidate_receipts={m:get(q/f'{name}-{m}.json')['receipt'] for m in names},stock_receipts=pins,repeatable_available=repeatable,candidate=candidate,stock=stock,cases={m:x[0] for m,x in cases.items()},scope='Image gradient and signed loss connectivity only, available raw gradients and all checkpoint arrays. Hash-only tensor drift has no numeric bound. No fidelity claim.'))
