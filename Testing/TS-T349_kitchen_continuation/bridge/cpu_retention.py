"""Supplemental retained-state CPU test only. Never permits a continuation."""
import ast,hashlib,json,os,sys
from types import SimpleNamespace
from pathlib import Path
base=Path.cwd().resolve()
here=base/'Testing/TS-T349_kitchen_continuation/bridge'
src=base/'Testing/TS-T348_indoor_4000_screen/train/kitchen-train-01'
dest=here/sys.argv[1]
assert __debug__ and Path(__file__).resolve()==here/'cpu_retention.py' and dest.parent==here and dest.name.startswith('supplement-')
dest.mkdir()
for k in 'TMPDIR TMP TEMP XDG_CACHE_HOME MPLCONFIGDIR CLANG_MODULE_CACHE_PATH TORCH_EXTENSIONS_DIR TORCH_HOME'.split():
    os.environ[k]=str(dest)
import torch
torch.set_num_threads(1)
def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
receipt=src/'training-receipt.json'
assert sha(receipt)=='a8aab225826dcfe05e50a87e90f8eca1effa1154d209b2f18b743ce6a068eceb'
r=json.loads(receipt.read_bytes())
def load(name):
    path=src/'training'/name
    assert path.resolve()==path and sha(path)==r['files_sha256'][name]
    return torch.load(path,map_location='cpu',weights_only=True)
pre,post=load('preprune_4000.pt'),load('resume_4000.pt')
assert pre['optimizer'] is None and pre['binding']==post['binding']
def nodes(path):
    f=base/path
    assert sha(f)==post['binding']['training_source_sha256'][path]
    return ast.parse(f.read_bytes()).body
def compile_nodes(nodes):
    ns={'torch':torch,'nn':torch.nn,'DEVICE':'cpu'}
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned stock methods','exec'),ns)
    return ns
model,=[n for n in nodes('scene/triangle_model.py') if isinstance(n,ast.ClassDef) and n.name=='TriangleModel']
model.body=[n for n in model.body if isinstance(n,ast.FunctionDef) and n.name in
            {'_prune_optimizer','prune_points','remove_final_points','get_triangles_points'}]
assert len(model.body)==4
Model=compile_nodes([model])['TriangleModel']
training,=[n for n in nodes('train.py') if isinstance(n,ast.FunctionDef) and n.name=='training']
branch,=[n for n in ast.walk(training) if isinstance(n,ast.If) and ast.unparse(n.test)=='iteration < opt.iterations']
execute=compile(ast.Module(body=[branch],type_ignores=[]),'stock Adam guard','exec')
def equal(a,b):
    if isinstance(a,torch.Tensor):
        return a.shape==b.shape and a.dtype==b.dtype and torch.equal(a.flatten().contiguous().view(torch.uint8),b.flatten().contiguous().view(torch.uint8))
    if isinstance(a,dict):
        return a.keys()==b.keys() and all(equal(a[k],b[k]) for k in a)
    if isinstance(a,(list,tuple)):
        return len(a)==len(b) and all(equal(x,y) for x,y in zip(a,b))
    return a==b
assert all(equal(pre[k],post[k]) for k in ('rng','cameras'))
m={'f_dc':'_features_dc','f_rest':'_features_rest','sigma':'_sigma','opacity':'_opacity','mask':'_mask','triangles_points':'_triangles_points'}
p=pre['arrays']
dead=(p['importance_score'].reshape(-1)<.022)|(p['_opacity'].sigmoid().reshape(-1)<=.014)|(p['triangle_area'].reshape(-1)<2)
assert hashlib.sha256((~dead).numpy().tobytes()).hexdigest()==r['prune']['keep_sha256']
@torch.no_grad()
def run(nominal,sentinel):
    obj=Model.__new__(Model)
    for k,v in p.items():
        setattr(obj,k,v.clone())
    groups=[]
    for group in post['optimizer']['param_groups']:
        name=m[group['name']]
        leaf=torch.nn.Parameter(getattr(obj,name))
        leaf.grad=torch.full_like(leaf,sentinel)
        setattr(obj,name,leaf)
        groups.append(dict(group,params=[leaf]))
    opt=obj.optimizer=torch.optim.Adam(groups,lr=0.,eps=1e-15)
    for group in groups:
        leaf=group['params'][0]
        slot=post['optimizer']['state'][next(g['params'][0] for g in post['optimizer']['param_groups'] if g['name']==group['name'])]
        opt.state[leaf]={'step':slot['step'].clone()}
        for key in ('exp_avg','exp_avg_sq'):
            full=torch.full_like(leaf,sentinel)
            full[~dead]=slot[key]
            opt.state[leaf][key]=full
    old=[g['params'][0] for g in groups]
    before=torch.get_rng_state()
    obj.remove_final_points(dead)
    assert all(g['params'][0] is not original and g['params'][0].grad is None for g,original in zip(groups,old))
    calls=[]
    opt.register_step_pre_hook(lambda *a:calls.append(True))
    exec(execute,dict(iteration=4000,opt=SimpleNamespace(iterations=nominal),triangles=obj,train_profile_enabled=False))
    assert len(calls)==int(nominal>4000)
    assert equal(before,torch.get_rng_state()) and equal(opt.state_dict(),post['optimizer'])
    assert all(equal(getattr(obj,k),v) for k,v in post['arrays'].items())
    assert obj._number_of_points==post['scalars']['_number_of_points']
    for g in groups:
        g['params'][0].grad=torch.full_like(g['params'][0],.125)
    opt.step()
    assert all(int(slot['step'])==3997 for slot in opt.state.values())
    assert not equal(obj._features_dc,post['arrays']['_features_dc'])
    return dict(nominal=nominal,adam_calls=len(calls)-1,sentinel=sentinel,positive_control=True)
report=dict(status='PASS',experiment_id='TS-T349',scope='CPU retention supplement only. Surviving moments inverse-scattered from sealed output. Discarded moments and old gradients synthetic.',training_receipt_sha256=sha(receipt),source_sha256=sha(Path(__file__)),runs=[run(n,s) for s in (.25,.75) for n in (4000,6001)],survivors=int((~dead).sum()),discarded=int(dead.sum()),matched=['all model arrays','six Adam states','RNG and sampler identity across sealed prune'])
with (dest/'report.json').open('x') as f:
    json.dump(report,f,indent=2)
print(report)
