"""Run a verified nominal-4000 bridge using the published TS-T306 trace hooks."""
import argparse
from datetime import datetime
import fcntl
import hashlib
import inspect
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from unittest.mock import patch

import horizon


EXP, ROOT = horizon.EXP, horizon.ROOT
REPLAY = ROOT / "Testing/TS-T307_resume-repeat-atomic"
DATASET = ROOT / "Testing/ResearchRuns/dec04_dataset_v2"
SPLIT = ROOT / "Testing/ResearchRuns/dec04_split_v1/split.json"
sys.path.insert(0, str(REPLAY))
import controller as gpu

require, sha, read, write = horizon.require, gpu.sha, gpu.read, gpu.emit


def adapt_worker(worker, seed, seed_sha):
    """Keep the audited trace logic and replace only the frozen schedule anchors."""
    source = inspect.getsource(worker.arm)
    replacements = (
        ('"resume_2000.pt"', '"resume_3000.pt"'),
        ('"resume_2061.pt"', '"resume_3061.pt"'),
        ('opt.iterations == 3000', 'opt.iterations == 4000'),
        ('counter = i - (1 if i < PRUNE else 2)', 'counter = i - (2 if i < PRUNE else 3)'),
        ('== active["boundary_degree"] == 2', '== active["boundary_degree"] == 3'),
        ('degree == (1 if i < PRUNE else 2)', 'degree == (2 if i < PRUNE else 3)'),
        ('180268 if i < PRUNE', '142192 if i < PRUNE'),
        ('train_run.main()', 'horizon.successor_main(train_run, 4000)()'),
    )
    for old, new in replacements:
        for _ in range(2 if old == '"resume_2000.pt"' else 1):
            require(old in source, "Unexpected trace hook anchor: " + old)
            source = source.replace(old, new, 1)
        require(old not in source, "Ambiguous trace hook anchor: " + old)
    namespace = dict(vars(worker), horizon=horizon, RESUME=seed, START_SHA=seed_sha, START=2500, PRUNE=3000, END=3061)
    exec(compile(source, "TS-T309 verified TS-T306 trace adapter", "exec"), namespace)
    return namespace["arm"]


def setup(campaign):
    import torch
    import prune_resume as worker
    import verify_bridge

    require(read(EXP / "experiment.json")["id"] == "TS-T309", "Experiment registration missing")
    require(campaign.parent == EXP and campaign.resolve() == campaign, "Wrong physical experiment directory")
    require(sha(gpu.BASE_CAMPAIGN) == gpu.BASE_SHA, "Source campaign changed")
    campaign.mkdir()
    for name in ("calm", "logs", "cache"):
        (campaign / name).mkdir()
    horizon.rebind_2500(campaign / "rebound")
    fixture = campaign / "rebound/resume_2500.pt"
    seed_sha = sha(fixture)
    seed = verify_bridge.check_rebound(ROOT, fixture, seed_sha)
    plan, _ = verify_bridge.plan(seed, read(SPLIT))
    adapt_worker(worker, fixture, seed_sha)
    base = read(gpu.BASE_CAMPAIGN)
    write(campaign / "campaign.json", base | {
        "campaign":campaign.name,"experiment_id":"TS-T309","checkpoint_sha256":seed_sha,
        "nominal_iterations":4000,"plan":list(plan.values()),
        "bridge_inputs":{p.name:sha(p) for p in EXP.glob("*.py")},
        "acceptance":"Independent exact live post-prune restore and development PSNR",
        "bridge_mean_floor_db":-0.01,"bridge_camera_floor_db":-0.05,
    })
    print(sha(campaign / "campaign.json"),flush=True)


def verify_campaign(campaign, expected):
    require(sha(campaign / "campaign.json") == expected, "TS-T309 frozen manifest changed")
    cfg = read(campaign / "campaign.json")
    require(cfg["experiment_id"] == "TS-T309" and cfg["nominal_iterations"] == 4000
            and all(sha(EXP / n) == v for n,v in cfg["bridge_inputs"].items())
            and all(sha(ROOT / n) == v for n,v in cfg["runtime"].items()), "Bridge inputs changed")
    return cfg


def run_arm(campaign, expected, role, attempt, calm):
    import prune_resume as worker
    from atomic_generation import publish, verify_exact
    from monitor import Deferred

    cfg = verify_campaign(campaign, expected)
    seed = campaign / "rebound/resume_2500.pt"
    require(sha(seed)==cfg["checkpoint_sha256"],"Rebound fixture changed")
    arm = adapt_worker(worker, seed, cfg["checkpoint_sha256"])
    legacy = horizon.legacy_module()
    horizon.checked_stock(legacy)
    binding = {"source_sha256":cfg["checkpoint_sha256"],"campaign_sha256":expected}
    baseline_save = legacy.save_checkpoint

    def save(path, model, step, cameras, state, bindings, *, resumable=True):
        if step != 3000 or not resumable:
            return baseline_save(path, model, step, cameras, state, bindings, resumable=resumable)
        target = path.parent / "generations"
        target.mkdir()
        seal = publish(target,step,binding=binding,
            writer=lambda staged:baseline_save(staged,model,step,cameras,state,bindings))
        path.symlink_to(seal.payload.relative_to(path.parent))
        path.with_suffix(".json").symlink_to(seal.sidecar.relative_to(path.parent))
        write(path.parent / "generation-seal.json", {"manifest_sha256":seal.manifest_sha256,
                                                     "payload_sha256":seal.payload_sha256})

    if role == "resumed":
        producer = read(campaign / "continuous-sealed.json")
        source = campaign / producer["output"]
        generation = read(source / "generation-seal.json")
        seal = verify_exact(source / "generations",3000,binding=binding,
                            manifest_sha256=generation["manifest_sha256"])
        require(seal.payload_sha256 == generation["payload_sha256"] == producer["boundary_sha256"]
                and seal.payload == (source / "resume_3000.pt").resolve(strict=True), "Live atomic generation changed")
    try:
        with patch.object(legacy,"save_checkpoint",save):
            arm(campaign,expected,role,attempt,calm)
    except Deferred:
        return 75
    return 0


def bridge_eval(campaign, expected, output, calm):
    import torch
    from monitor import NativeRun, Deferred, qualified_gpu
    from native import verify_engine

    cfg = verify_campaign(campaign,expected)
    os.environ.update(TRIANGLE_METAL_TRAIN="1",TRIANGLE_METAL_TILELIST="1",
                      TRIANGLE_METAL_TILELIST_SIMD_BACKWARD="1",TRIANGLE_METAL_TILELIST_BACKWARD="0",
                      TRIANGLE_METAL_SAVEDSTATE_BACKWARD="0",TRIANGLE_PROFILE="0",TRIANGLE_PROFILE_DEEP="0")
    require(verify_engine()==cfg["engine"],"Wrong bridge evaluator engine")
    from triangle_renderer import render
    sys.path.insert(0,str(gpu.EVAL))
    from evaluate_campaign import evaluate
    sys.path.insert(0,str(ROOT / "Testing/dec07-expanded-simd"))
    from expanded_parity import heldout
    try:
        with NativeRun(output) as run:
            qualified_gpu(run.path,calm)
            model,pipe,background,cameras=heldout(torch)
            pipe.depth_ratio=1.0
            require([c.image_name for c in cameras] == ["DSCF5592","DSCF5750","DSCF5828"],"Wrong bridge cameras")
            result={}
            for role in ("continuous","resumed"):
                seal=read(campaign / f"{role}-sealed.json")
                _,state=horizon.checkpoint(torch,campaign / seal["output"] / "resume_3061.pt",seal["final_sha256"])
                result[role]={"checkpoint_sha256":seal["final_sha256"],
                              "psnr_db":evaluate(torch,render,model,pipe,background,cameras,state)}
            torch.mps.synchronize()
            delta={k:result["resumed"]["psnr_db"][k]-v for k,v in result["continuous"]["psnr_db"].items()}
            mean=sum(delta.values())/len(delta)
            verdict={"status":"PASS" if mean > cfg["bridge_mean_floor_db"] and min(delta.values()) >=
                cfg["bridge_camera_floor_db"] else "HOLD", "campaign_sha256":expected,
                "scores":result,"delta_psnr_db":delta,"mean_psnr_delta_db":mean}
            write(output / "bridge-quality.json",verdict)
    except Deferred:
        return 75
    write(campaign / "bridge-quality-sealed.json",verdict)
    return 0


def job(campaign, deadline, name, budget, command):
    for attempt in range(1,4):
        stem=f"{name}-attempt-{attempt:02d}"
        calm=gpu.observe(campaign,deadline,stem,budget)
        out=campaign/stem
        argv,result=command(out,calm,f"attempt-{attempt:02d}")
        end=min(deadline,time.time()+budget)
        with (campaign / "logs" / f"{stem}.log").open("x") as log:
            with subprocess.Popen([sys.executable,"-B","Testing/run.py",*map(str,argv)],cwd=ROOT,
                                  stdout=log,stderr=subprocess.STDOUT,start_new_session=True) as proc:
                while True:
                    try:
                        code=proc.wait(timeout=5)
                        break
                    except subprocess.TimeoutExpired:
                        if time.time() < end and not gpu.splat_apple_active():
                            continue
                        os.killpg(proc.pid,signal.SIGTERM)
                        try:
                            proc.wait(timeout=25)
                        except subprocess.TimeoutExpired:
                            os.killpg(proc.pid,signal.SIGKILL)
                            proc.wait()
                        code=75
                        break
        if code==0:
            return result
        if code!=75 and not ((result/"completion.json").is_file()
                             and read(result/"completion.json").get("status")=="DEFERRED"):
            raise RuntimeError(f"{name} failed; see registered log")
        print(stem,"DEFERRED",flush=True)
    raise TimeoutError(f"{name} exhausted contention retries")


def run(campaign, expected, deadline, torch_cache):
    cfg=verify_campaign(campaign,expected)
    def self_args(mode):
        return [str(Path(__file__).resolve()),mode,campaign,"--manifest-sha256",expected]

    with (REPLAY / "gpu-controller.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        for role,budget in (("continuous",260),("resumed",120)):
            if not (campaign / f"{role}-sealed.json").exists():
                job(campaign,deadline,"bridge-"+role,budget,lambda out,calm,attempt:
                    (self_args("arm")+["--role",role,"--attempt",attempt,"--calm",calm],
                     campaign/f"{role}-{attempt}"))
        pins={"rebound":{"path":"rebound/resume_2500.pt","sha256":cfg["checkpoint_sha256"]}}
        for role in ("continuous","resumed"):
            pins[role]=read(campaign/f"{role}-sealed.json")
            arm=campaign/pins[role]["output"]
            pins[role].update(protocol_sha256=sha(arm/"protocol.json"),
                              steps_sha256=sha(arm/"steps_complete.json"),restore_sha256=sha(arm/"restore_exact.json"))
        arm=campaign/pins["continuous"]["output"]
        pins["continuous"]["preprune_sha256"]=sha(arm/"preprune_3000.pt")
        pin_path=campaign/"readback-pins.json"
        write(pin_path,pins)
        with (campaign/"verified-bridge.json").open("x") as log:
            subprocess.run([sys.executable,"-B",str(EXP/"verify_bridge.py"),str(campaign),"--pins-sha256",sha(pin_path)],
                           cwd=ROOT,stdout=log,check=True)
        require(read(campaign/"verified-bridge.json")["status"]=="PASS","Independent structure readback failed")
        job(campaign,deadline,"bridge-development",200,lambda out,calm,_:
            (self_args("bridge-eval")+["--output",out,"--calm",calm],out))
        if read(campaign/"bridge-quality-sealed.json")["status"]!="PASS":
            return {"status":"HOLD","reason":"3K bridge endpoint image screen did not pass"}
        evaluator=EXP/"evaluate_training_quality.py"
        runtime=json.loads(subprocess.check_output([sys.executable,"-B","Testing/run.py",str(evaluator),"--runtime-pins"],cwd=ROOT))
        baseline=arm/"resume_3000.pt"
        reports={}
        for role in ("continuous","resumed"):
            start=campaign/pins[role]["output"]/"resume_3061.pt"
            require(sha(start)==pins[role]["final_sha256"],"Unsealed 4K continuation input")
            extended=job(campaign,deadline,"extend-"+role,620,lambda out,calm,_:
                ([str(EXP/"horizon.py"),"run","--nominal-iterations","4000","--until","4000",
                  "--dataset",DATASET,"--split",SPLIT,"--resume",start,"--cache",campaign/"cache",
                  "--stability",calm,"--output",out,"--wall-limit-seconds","570"],out))
            _,summary=read(extended/"protocol.json"),read(extended/"summary.json")
            require(summary["status"]=="PASS","4K arm lacks completed training receipt")
            final=extended/"resume_4000.pt"
            receipt=campaign/f"{role}-lineage.json"
            write(receipt,{"schema":1,"experiment_id":"TS-T309","id":role,"nominal_iterations":4000,
                "phase":"post-prune-completed","protocol_sha256":sha(extended/"protocol.json"),
                "trace_sha256":sha(extended/"steps_complete.json"),"checkpoints":{"3000":sha(baseline),"4000":sha(final)}})
            plan=campaign/f"{role}-evaluation-plan.json"
            write(plan,{"schema":1,"experiment_id":"TS-T309","scope":"train_fixed_12","checkpoint_phase":"post-prune-completed",
                "runtime_sha256":runtime,"lineage":{"id":role,"path":str(receipt.relative_to(ROOT)),"sha256":sha(receipt)},
                "checkpoints":{str(step):{"path":str(p.relative_to(ROOT)),"sha256":sha(p)} for step,p in ((3000,baseline),(4000,final))},
                "torch_cache":str(torch_cache.relative_to(ROOT))})
            evaluated=job(campaign,deadline,"evaluate-"+role,550,lambda out,calm,_:
                ([str(evaluator),"--plan",plan,"--plan-sha256",sha(plan),"--stability",calm,"--output",out],out))
            reports[role]={"checkpoint_4000_sha256":sha(final),"evaluation_dir":evaluated.name,"plan_sha256":sha(plan)}
        return {"status":"COMPLETED_4000","evaluations":reports}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("freeze","arm","bridge-eval","run"))
    p.add_argument("campaign",type=Path)
    p.add_argument("--manifest-sha256")
    p.add_argument("--deadline-utc")
    p.add_argument("--torch-cache",type=Path)
    p.add_argument("--role",choices=("continuous","resumed"))
    p.add_argument("--attempt")
    p.add_argument("--output",type=Path)
    p.add_argument("--calm",type=Path)
    a=p.parse_args()
    campaign=a.campaign.absolute()
    gpu.dependencies()
    if a.mode=="freeze":
        setup(campaign)
        return 0
    verify_campaign(campaign,a.manifest_sha256)
    for key in ("TMPDIR","TMP","TEMP","MPLCONFIGDIR","XDG_CACHE_HOME","PYTHONPYCACHEPREFIX"):
        os.environ[key]=str(campaign/"cache")
    if a.mode in ("arm","bridge-eval") and gpu.splat_apple_active():
        return 75
    if a.mode=="arm":
        return run_arm(campaign,a.manifest_sha256,a.role,a.attempt,a.calm)
    if a.mode=="bridge-eval":
        return bridge_eval(campaign,a.manifest_sha256,a.output,a.calm)
    try:
        result=run(campaign,a.manifest_sha256,datetime.fromisoformat(a.deadline_utc).timestamp(),a.torch_cache.absolute())
    except (RuntimeError, OSError, KeyError, ValueError, subprocess.CalledProcessError) as exc:
        write(campaign/"bridge-issue.json",{"status":"INCOMPLETE","reason":str(exc).replace(str(ROOT),".")})
        raise
    write(campaign/"bridge-result.json",result)
    return 0


if __name__=="__main__":
    sys.exit(main())
