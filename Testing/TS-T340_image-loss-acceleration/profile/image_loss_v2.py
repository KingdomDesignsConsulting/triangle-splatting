"""TS-T340. Run with physical Testing/run.py and a pinned SHA argument."""
import argparse
from datetime import datetime,timezone
import fcntl
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path.cwd().resolve(strict=True)
TOP = ROOT/"Testing/TS-T340_image-loss-acceleration"
HERE = TOP/"profile"
SELF = HERE/"image_loss_v2.py"
PREVIOUS = ROOT/"Testing/TS-T338_bonsai-update-replay"
CTRL = PREVIOUS/"train/controller.py"
LOSS = ROOT/"Production/utils/loss_utils.py"
FIXTURE = PREVIOUS/"score/continuous-score-01/evaluation"
PINS = {
    TOP/"PROTOCOL.md": "4dd50ab832d9a08679ff64ed672e8d6c1eb54a3184c377504c4db03c5b89a450",
    CTRL: "dccd74495ff2813975705c96d9fb1cbcebdc027a69891d59b46e24fcb6a3bcf6",
    LOSS: "22fe01b659e7f7515ac08014b776a11018c4e9392c920521b7ebb6bfe96f7848",
    ROOT/"train.py": "9756c14451478f2be37013f47b31a3dc6e5397b3d9685592d68972d10b6b8570",
    FIXTURE/"evaluation.json": "28a721d352473671e82a8579e4b882a66c982bc651df6f2c1da5cf72e3d0b5b5",
    FIXTURE/"DSCF5566.npz": "d85202d99a1834bb8c4df01f4825709787be88980b19bd83a03b7aaeb913ec14",
}
KEYS = ("3061","post_4000")
VARIANTS = ("fused","custom")
ORDER = ("stock1","test1","test2","stock2")
WARMUP, SAMPLES = 12, 100
CAP = 512*1024**2
CACHE = ("TMPDIR","TMP","TEMP","MPLCONFIGDIR","XDG_CACHE_HOME",
         "PYTHONPYCACHEPREFIX","TORCH_HOME","TORCH_EXTENSIONS_DIR","TORCHINDUCTOR_CACHE_DIR","CLANG_MODULE_CACHE_PATH")


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load(path):
    require(path.resolve(strict=True)==path and digest(path.read_bytes())==PINS[path],"Dependency mismatch")
    spec=importlib.util.spec_from_file_location("screen_"+path.stem,path)
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


c=load(CTRL)


def verify(pin):
    require(Path(__file__).resolve(strict=True)==SELF and c.sha(SELF)==pin,"Benchmark pin mismatch")
    require(all(c.sha(p)==v for p,v in PINS.items()),"Source or fixture mismatch")
    require(not any(k.startswith("TRIANGLE_") for k in os.environ),"Inherited renderer overrides")
    for file in [c.READINESS,ROOT/"diagnostics/metal_native_child_sort_v1/monitor.py",
                 ROOT/"diagnostics/metal_contributor_trace_v1/run_common.py"]:
        require(c.sha(file)==c.PINS[file],"Gate source mismatch")
    historic=c.read(FIXTURE/"evaluation.json")
    require(historic["scope"]=="train_fixed_12" and historic["status"]=="FAIL"
            and historic["rgb_sha256"]==PINS[FIXTURE/"DSCF5566.npz"],"Unexpected provenance")


def usage():
    charged=0
    for folder,dirs,files in os.walk(c.physical(TOP)):
        for name in dirs+files:
            path=Path(folder)/name
            try:
                charged+=c.physical(path).stat().st_size
            except FileNotFoundError:
                require(not path.is_symlink(),"Output alias")
    require(charged<CAP,"Output cap exceeded")
    return charged


def select(mode):
    require(mode in ("stock",*VARIANTS),"Bad variant")
    os.environ.update(TRIANGLE_SSIM_CUSTOM_AUTOGRAD=str(int(mode=="custom")),
                      TRIANGLE_SSIM_FUSED=str(int(mode=="fused")))


def snapshot(proc,torch,mps):
    return dict(rss_bytes=proc.memory_info().rss,
                driver_bytes=torch.mps.driver_allocated_memory() if mps else 0,
                tensor_bytes=torch.mps.current_allocated_memory() if mps else 0)


def metrics(arm):
    values=sorted(row["ms"] for row in arm["rows"][WARMUP:])
    require(len(values)==SAMPLES and all(v>0 for v in values),"Incomplete timing")
    def q(p):
        index=p*(len(values)-1)
        lo=int(index)
        return values[lo]+(values[math.ceil(index)]-values[lo])*(index-lo)
    return dict(median=q(.5),p95=q(.95),
                **{key:max(row[key] for row in [arm["initial"],*arm["rows"]])
                   for key in ("rss_bytes","driver_bytes","tensor_bytes")})


def score(arms):
    stats=[metrics(a) for a in arms]
    a,b=stats[0],stats[3]
    spread={k:abs(a[k]-b[k]) for k in ("median","p95")}
    stable=all(spread[k]<=0.05*min(a[k],b[k]) for k in spread)
    pairs=[]
    for i,j in [(0,1),(3,2)]:
        stock,test=stats[i],stats[j]
        saving=stock["median"]-test["median"]
        growth={k:test[k]-min(a[k],b[k]) for k in ("rss_bytes","driver_bytes")}
        ok=(saving>=.05*stock["median"] and saving>spread["median"] and
            test["p95"]<=1.05*stock["p95"] and max(growth.values())<=128*1024**2)
        pairs.append(dict(stock=stock,test=test,growth=growth,median_gain_ms=saving,
                          median_gain_percent=100*saving/stock["median"],passes=ok))
    return dict(spread=spread,stable=stable,pairs=pairs,
                passes=stable and all(pair["passes"] for pair in pairs))


def benchmark(folder,cpu):
    import numpy as np
    import torch
    import psutil
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)
    proc=psutil.Process(os.getpid())
    loss=load(LOSS)
    device="cpu" if cpu else "mps"
    sync=(lambda: None) if cpu else torch.mps.synchronize
    inputs={}
    hashes={}
    with np.load(FIXTURE/"DSCF5566.npz",allow_pickle=False) as data:
        for key in (*KEYS,"target"):
            value=data[key]
            require(value.dtype==np.float32 and value.shape==(520,780,3) and np.isfinite(value).all()
                    and value.min()>=0 and value.max()<=1,"Input mismatch")
            hashes[key]=digest(value.tobytes())
            if cpu:
                value=value[250:263,383:400,:]
            inputs[key]=torch.from_numpy(value).permute(2,0,1).contiguous().to(device)
    target=inputs["target"]
    require(not target.requires_grad and inputs[KEYS[0]].device.type==device,"Wrong device")
    sync()
    arms=[]
    report=dict(status="INCOMPLETE",experiment_id="TS-T340",device=device,
                source_sha256=c.sha(SELF),protocol_sha256=PINS[TOP/"PROTOCOL.md"],
                loss_sha256=PINS[LOSS],fixture_sha256=PINS[FIXTURE/"DSCF5566.npz"],input_sha256=hashes,
                torch_version=str(torch.__version__),shape=list(target.shape),warmups=WARMUP,
                timed=SAMPLES,arms=arms,results={})
    try:
        for variant in VARIANTS:
            refs={}
            for slot in ORDER:
                name=variant+"_"+slot
                mode="stock" if slot.startswith("stock") else variant
                select(mode)
                sync()
                arm=dict(name=name,variant=variant,mode=mode,initial=snapshot(proc,torch,not cpu),rows=[])
                arms.append(arm)
                for index in range(WARMUP+SAMPLES):
                    key=KEYS[index%2]
                    image=inputs[key].detach().requires_grad_(True)
                    require(image.grad is None and image.is_leaf,"Dirty input gradient")
                    sync()
                    begin=time.perf_counter_ns()
                    l1=loss.l1_loss(image,target)
                    similarity=loss.ssim(image,target)
                    objective=(1.0-.2)*l1+.2*(1.0-similarity)
                    objective.backward()
                    sync()
                    end=time.perf_counter_ns()
                    mem=snapshot(proc,torch,not cpu)
                    require(image.grad is not None and target.grad is None and not target.requires_grad
                            and image.grad.shape==image.shape and image.grad.dtype==torch.float32,
                            "Incorrect gradient path")
                    value=float(objective.detach().item())
                    scalar=float(similarity.detach().item())
                    grad=image.grad.detach().cpu().numpy().copy()
                    require(math.isfinite(value) and math.isfinite(scalar) and np.isfinite(grad).all(),
                            "Nonfinite loss or gradient")
                    if key not in refs:
                        require(slot=="stock1" and index<2,"Missing stock reference")
                        refs[key]=(value,scalar,grad.copy())
                    stock,stock_ssim,reference=refs[key]
                    diff=np.abs(grad-reference)
                    linf=float(diff.max())
                    loss_abs=abs(value-stock)
                    row=dict(key=key,index=index,begin_ns=begin,end_ns=end,ms=(end-begin)/1e6,
                             loss=value,ssim=scalar,gradient_sha256=digest(grad.tobytes()),
                             loss_abs=loss_abs,ssim_abs=abs(scalar-stock_ssim),linf=linf,
                             relative_linf=linf/float(np.abs(reference).max()),
                             relative_l2=math.sqrt(float(np.sum(np.square(diff),dtype=np.float64))/
                                                   float(np.sum(np.square(reference),dtype=np.float64))),
                             **mem)
                    arm["rows"].append(row)
                    valid=(loss_abs<=2e-6+2e-5*abs(stock) and
                           bool(np.all(diff<=1e-6+1e-5*np.abs(reference))))
                    if index in (WARMUP,WARMUP+1) or (slot=="stock1" and index<2) or not valid:
                        path=folder/f"{name}-{index}.npy"
                        with path.open("xb") as stream:
                            np.save(stream,grad,allow_pickle=False)
                        row["saved_sha256"]=c.sha(path)
                    require(valid,"Stock mismatch "+name+" "+str(index))
                    image.grad=None
                    del image,l1,similarity,objective,grad,diff
                usage()
            if not cpu:
                report["results"][variant]=score(arms[-4:])
            del refs,reference
        require(len(arms)==8 and all(len(a["rows"])==112 for a in arms),"Missing arms")
        for key,tensor in inputs.items():
            if not cpu:
                require(digest(tensor.permute(1,2,0).cpu().numpy().tobytes())==hashes[key],"Mutated input")
        report["status"]="CPU_REHEARSAL" if cpu else "COMPLETED"
    finally:
        c.write(folder/"report.json",report)
    return report["status"]


def run_worker(args,run):
    require(args.lock_fd is not None and os.path.samestat(os.fstat(args.lock_fd),c.physical(c.LOCK).stat())
            and c.physical(args.calm).parent==run/"calm","Invalid project lease")
    fcntl.flock(args.lock_fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
    c.calm_check(c.read(args.calm),datetime.now(timezone.utc))
    ready=c.module(c.READINESS)
    sys.path.insert(0,str(ROOT/"diagnostics/metal_native_child_sort_v1"))
    from monitor import NativeRun,Deferred
    try:
        with NativeRun(run/"worker") as job:
            ready.qualified_gpu(job.path,args.calm)
            benchmark(job.path,False)
    except Deferred:
        return 75
    return 0


def launch(args,run,calm,lock):
    c.calm_check(c.read(calm),datetime.now(timezone.utc))
    command=[sys.executable,"-B",str(SELF),"worker",args.name,"--pin",args.pin,
             "--lock-fd",str(lock.fileno()),"--calm",str(calm)]
    deadline=time.monotonic()+180
    with (run/"worker.log").open("x") as log, subprocess.Popen(
            command,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,pass_fds=(lock.fileno(),)) as proc:
        try:
            while proc.poll() is None:
                left=deadline-time.monotonic()
                require(left>0,"Worker timed out")
                usage()
                try:
                    proc.wait(timeout=min(left,1))
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid,signal.SIGTERM)
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid,signal.SIGKILL)
                    proc.wait()
    folder=run/"worker"
    if proc.returncode==75 and c.read(folder/"completion.json")["status"]=="DEFERRED":
        return dict(status="DEFERRED",reason="immediate gate")
    require(proc.returncode==0,"Worker failed")
    c.gates(folder,calm)
    report=c.read(folder/"report.json")
    require(report["status"]=="COMPLETED" and report["device"]=="mps"
            and report["source_sha256"]==args.pin==c.sha(SELF)
            and all(report["results"][mode]==score(report["arms"][4*i:4*i+4])
                    for i,mode in enumerate(VARIANTS)),"Report mismatch")
    return dict(status="COMPLETED",worker_seconds=180+time.monotonic()-deadline,
                report_sha256=c.sha(folder/"report.json"),charged_bytes=usage(),
                passes={mode:report["results"][mode]["passes"] for mode in VARIANTS})


def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("action",choices=("cpu","launch","worker"))
    cli.add_argument("name")
    cli.add_argument("--pin",required=True)
    cli.add_argument("--lock-fd",type=int)
    cli.add_argument("--calm",type=Path)
    args=cli.parse_args()
    verify(args.pin)
    dry=args.action=="cpu"
    require(re.fullmatch(("rehearsal" if dry else "attempt")+r"-[0-9]{2}",args.name),"Invalid run name")
    run=c.physical(HERE)/args.name
    if args.action=="worker":
        return run_worker(args,c.physical(run))
    require(shutil.disk_usage(TOP).free>CAP and usage()<CAP-192*1024**2,"Insufficient headroom")
    run.mkdir()
    for name in ("cache","calm"):
        (run/name).mkdir()
    for key in CACHE:
        os.environ[key]=str(run/"cache")
    if dry:
        print(benchmark(run,True),c.sha(run/"report.json"))
        return 0
    sys.path.insert(0,str(ROOT/"diagnostics/metal_native_child_sort_v1"))
    ready=c.module(c.READINESS)
    for sig in (signal.SIGALRM,signal.SIGTERM,signal.SIGINT):
        signal.signal(sig,c.interrupted)
    result=dict(status="INCOMPLETE")
    start=time.monotonic()
    try:
        with c.physical(c.LOCK).open("rb") as lock:
            try:
                fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                signal.alarm(500)
                try:
                    calm=ready.observe(run,time.time()+500,"image-loss",0)
                finally:
                    signal.alarm(0)
            except (BlockingIOError,TimeoutError):
                result=dict(status="DEFERRED",reason="lease or spaced gate")
                return 75
            result=launch(args,run,calm,lock)
            return 0 if result["status"]=="COMPLETED" else 75
    finally:
        result.update(experiment_id="TS-T340",run=run.name,pin=args.pin,elapsed_seconds=time.monotonic()-start)
        c.write(run/"controller-result.json",result)
        print(json.dumps(result),flush=True)


if __name__=="__main__":
    sys.exit(main())

