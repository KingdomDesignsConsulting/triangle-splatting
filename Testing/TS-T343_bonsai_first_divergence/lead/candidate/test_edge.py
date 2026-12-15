"""Test only image-term arithmetic of the staged adapter on CPU. Never import the trainer."""
import ast
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import torch
import edge_adapter as a

torch.set_num_threads(1)
torch.set_num_interop_threads(1)
require=a.require
OUT=Path(__file__).resolve().parent
require(OUT == a.ROOT/"Testing/TS-T343_bonsai_first_divergence/lead/candidate","Unexpected destination")
source=a.verified(a.LOSS)
spec=spec_from_file_location("pinned_loss",a.LOSS)
loss=module_from_spec(spec)
spec.loader.exec_module(loss)
signed=a.edge_function()
stock=SimpleNamespace(__file__=str(a.TRAIN),ssim=loss.ssim,l1_loss=loss.l1_loss)
trace=SimpleNamespace(image_name="DSCF5566")
expected=[dict(iteration=0,camera=trace.image_name)]
model=SimpleNamespace(lambda_dssim=.2)
archive=a.ROOT/"Testing/TS-T315_stock-round-attribution/continuous-score-01/evaluation"
pix=archive/"DSCF5566.npz"
def pin(path,identity):
    require(path.resolve(strict=True)==path and sha256(path.read_bytes()).hexdigest()==identity,"Bad input identity")
    return identity
pix_id=pin(pix,"452d23d29100e4b314c196497c84c580a96e0b1ae582ba5c721e39fcc027dab6")
receipt=archive/"evaluation.json"
pin(receipt,"76f1d4655d83358c5bb3c0275958800094c9865fb6448e9511f09bff2d98b961")
audit=a.ROOT/"Testing/TS-T342_bonsai-fidelity-audit/objective-probe.json"
pin(audit,"c0361a02bd9629896ff6fa13d0f1893abc73a0683d0d9a5606a9ef8a05b1ed7b")
probe=json.loads(audit.read_bytes())
require(probe["source_sha256"]==a.PINS[a.EDGE] and probe["fixture_sha256"]==pix_id,"Wrong probe")
meta=json.loads(receipt.read_bytes())
require(meta["rgb_sha256"]==pix_id and meta["scope"]=="train_fixed_12","Wrong inventory")

# Recompile only four verbatim stock assignments, using the same frame and
# namespace convention as the launcher. Other trainer operations are not run.
tree=ast.parse(a.verified(a.TRAIN))
body=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="training")
keys=("pixel_loss","loss_pixel_component","loss_ssim_component","loss_image")
nodes=[]
for key in keys:
    node,=[x for x in ast.walk(body) if isinstance(x,ast.Assign) and len(x.targets)==1
           and isinstance(x.targets[0],ast.Name) and x.targets[0].id==key]
    nodes.append(node)
mini=ast.parse("def training(image,gt_image,loss_fn,opt,iteration,viewpoint_cam):\n    return loss_image\n")
mini.body[0].body=nodes+mini.body[0].body
code=compile(mini,a.HOOK_SOURCE,"exec")
def run(mode,pred,target):
    image=pred.clone().requires_grad_()
    args=(image,target,loss.l1_loss,model,0,trace)
    records=[]
    if mode in ("explicit","baseline"):
        metric=0.8*loss.l1_loss(image,target)+0.2*(1.0-loss.ssim(image,target))
        if mode=="explicit":
            metric=metric+0.1*signed(image,target,1)
    else:
        with a.staged(stock,loss,mode,expected,records):
            namespace=dict(vars(stock))
            exec(code,namespace)
            metric=namespace["training"](*args)
            require(len(records)==1 and records[0]["mode"]==mode,"Dispatch mismatch")
            # An unrelated caller must still receive the original, unadjusted SSIM.
            with torch.no_grad():
                tiny=image[:,:7,:9]
                truth=target[:,:7,:9]
                require(torch.equal(stock.ssim(tiny,truth),loss.ssim(tiny,truth)),"Reporting changed")
        require(stock.ssim is loss.ssim,"Wrapper leaked")
    grad,=torch.autograd.grad(metric,image)
    require(torch.isfinite(metric) and torch.isfinite(grad).all() and not target.requires_grad
            and target.grad is None and grad.shape==pred.shape and grad.dtype==torch.float32,"Invalid result")
    return metric.detach(),grad

def compare(ref,cand):
    m,g=ref
    q,d=cand
    delta=(g.double()-d.double()).abs()
    require(torch.allclose(q,m,atol=2e-6,rtol=2e-5) and torch.allclose(d,g,atol=1e-6,rtol=1e-5),"Tolerance miss")
    return dict(value=float(q),reference=float(m),loss_abs=float(abs(q-m)),gradient_max_abs=float(delta.max()),
                gradient_relative_l2=float(delta.norm()/g.double().norm()),gradient_unequal=int((d!=g).sum()),
                scalar_bits_exact=q.numpy().tobytes()==m.numpy().tobytes(),
                gradient_bits_exact=d.numpy().tobytes()==g.numpy().tobytes())

def reject(name,fn):
    try:
        fn()
    except ValueError:
        return name
    raise AssertionError("Accepted "+name)

x=torch.rand(3,11,13,generator=torch.Generator().manual_seed(343),requires_grad=True)
y=x.detach().clone()
def exercise(p=x,t=y,edge=signed):
    return a.adjusted_ssim(loss.ssim,edge,p,t,"edge")
bad=[
    reject("wrong_channels",lambda:exercise(x[:2],y[:2])),
    reject("missing_width",lambda:exercise(x[:,:,:1],y[:,:,:1])),
    reject("missing_height",lambda:exercise(x[:,:1],y[:,:1])),
    reject("wrong_rank",lambda:exercise(x[None],y[None])),
    reject("wrong_type",lambda:exercise(x.double(),y.double())),
    reject("target_size",lambda:exercise(t=y[:,:,:9])),
    reject("target_grad",lambda:exercise(t=y.clone().requires_grad_())),
    reject("detached_prediction",lambda:exercise(p=x.detach())),
    reject("edge_shape",lambda:exercise(edge=lambda p,t,b:p[0])),
    reject("edge_type",lambda:exercise(edge=lambda p,t,b:p.mean().double())),
    reject("edge_graph",lambda:exercise(edge=lambda p,t,b:p.mean().detach()))]
called=[]
untouched=a.adjusted_ssim(loss.ssim,lambda *_:called.append(1),x,y,"stock")
require(not called and torch.equal(untouched,loss.ssim(x,y)),"Stock edge call")
pattern=torch.zeros((3,20,20))
pattern[:,:,6:]=.6
for p,zero in [(pattern,True),(pattern.roll(1,-1),False),(1-pattern,False)]:
    raw=signed(p,pattern,1)
    require(float(raw)==0.0 if zero else float(raw)>0,"Edge sign check")
rows={}
with np.load(pix,allow_pickle=False) as z:
    require(set(z)=={"target",*meta["checkpoints"]},"Unexpected camera states")
    def chw(k):
        v=z[k]
        require(v.shape==(520,780,3) and v.dtype==np.float32 and np.isfinite(v).all(),"Bad pixels")
        return torch.from_numpy(v).permute(2,0,1).contiguous()
    target=chw("target")
    for label in meta["checkpoints"]:
        pred=chw(label)
        base=run("baseline",pred,target)
        control=compare(base,run("stock",pred,target))
        require(control["scalar_bits_exact"] and control["gradient_bits_exact"],"Stock changed")
        explicit=run("explicit",pred,target)
        edge=compare(explicit,run("edge",pred,target))
        value=float(signed(pred,target,1))
        if label in probe["measurements"]:
            require(abs(value-probe["measurements"][label]["signed_edge_loss"])<1e-7,"Probe mismatch")
        require(value>0 and edge["value"]>control["value"] and not torch.equal(base[1],explicit[1]),"Absent intervention")
        rows[label]=dict(stock=control,edge=edge,raw_signed_edge=value)
        print(label,edge["loss_abs"],edge["gradient_max_abs"],edge["gradient_unequal"],flush=True)
report=dict(status="CPU_VERIFIED",scope="Image objective and input gradients only",
            source_sha256={p.name:d for p,d in a.PINS.items()},fixture_sha256=pix_id,
            adapter_sha256=sha256(Path(a.__file__).read_bytes()).hexdigest(),
            test_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),torch=str(torch.__version__),
            rejects=bad,target_grad=False,reporting_unchanged=True,states=rows)
with (OUT/"screen-01.json").open("x") as f:
    json.dump(report,f,indent=2,allow_nan=False)

