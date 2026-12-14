"""TS-T338 development replay. Launch through physical Testing/run.py."""
import argparse
import copy
from datetime import datetime, timezone
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import resource
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path.cwd().resolve(strict=True)
EXP = ROOT / "Testing/TS-T338_bonsai-update-replay"
HERE = EXP / "score"
OLD = ROOT / "Testing/worktrees/overnight-4k-to-6k-20261211/Testing/TS-T315_stock-round-attribution"
PROTOCOL = "7f6464f1b114be870c74656ade1d61f2426d145588c7087b8b654eacc9e3584c"
SCORER = "eaccf9b55112eb55ccf84801c07f506e62df6ef9a74757ffe91332b37d82d089"
READINESS = "5acc322c88036ed26d266577c15d049dcf03469ed6dce5ec1849bfee134bc303"
PINS = {"continuous":"76f1d4655d83358c5bb3c0275958800094c9865fb6448e9511f09bff2d98b961",
        "resumed":"8d2f5c47bad16adff385f19544bec7d791a857b08f7bcaea7f9bb597ac66b4d8"}
SAMPLES = ("3061","3098","3099","3100","3207","3315","3415","3416","3417","3475","3570","pre_4000")
ANCHORS = ("3000","3061","3315","3570","pre_4000","post_4000")
HERE_FILE = HERE / "score.py"


def require(test, reason):
    if not test:
        raise ValueError(reason)


def exact(path):
    require(path.is_relative_to(ROOT) and path.resolve(strict=True) == path, "Aliased path")
    return path


def digest(path):
    with exact(path).open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()


def module(path, pin):
    require(digest(path) == pin, "Changed module " + path.name)
    spec = importlib.util.spec_from_file_location("ts338_" + path.stem,path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def states_for_training(c, role, run_name, receipt_sha):
    require(re.fullmatch(role + r"-train-[0-9]{2}", run_name), "Bad training name")
    run = exact(EXP / "train" / run_name)
    receipt = c.receipt(run, role, receipt_sha)
    ctrl = c.read(run / "controller-result.json")
    require(ctrl["status"] == "COMPLETED" and ctrl["receipt_sha256"] == receipt_sha
            and ctrl["role"] == role and ctrl["run"] == run.name and ctrl["experiment_id"] == "TS-T338",
            "Training controller mismatch")
    states = {}
    for label in (*SAMPLES[1:],"post_4000"):
        step = int(label.split("_")[-1])
        pre = label == "pre_4000"
        payload = exact(run / "training" / ("preprune_4000.pt" if pre else f"resume_{step}.pt"))
        side = payload.with_suffix(".json")
        pins = receipt["files_sha256"]
        meta = c.read(side)
        require(meta["iteration"] == step and meta["resumable"] is (not pre)
                and digest(side) == pins[side.name] and meta["sha256"] == pins[payload.name]
                and 0 < meta["bytes"] == payload.stat().st_size <= 256*1024**2
                and 0 < meta["population"] <= 127919 and (label == "post_4000" or meta["population"] == 127919),
                "Invalid sidecar " + label)
        states[label] = payload, meta
    return states


def references(audit, prune, results, anchors):
    report, violations = {}, []
    for label in ANCHORS:
        old, new = anchors[label], results[label]
        require(old["iteration"] == new["iteration"] and (label == "post_4000" or old["population"] == new["population"]),
                "Anchor step/population mismatch " + label)
        identical = old["checkpoint_sha256"] == new["checkpoint_sha256"]
        require(identical or label not in ("3000","3061"), "Changed seed identity")
        rows = audit.compare_quality(old["per_camera"],new["per_camera"])["per_camera_delta"]
        worst = {k:max(abs(row[k]) for row in rows.values()) for k in next(iter(rows.values()))}
        report[label] = dict(checkpoint_identical=identical, per_camera_delta=rows, max_abs=worst)
        for camera, metrics in rows.items():
            for metric, delta in metrics.items():
                limit = prune.TOLERANCE.get(metric,prune.TOLERANCE["other_metrics"])
                if abs(delta) > limit:
                    violations.append(dict(label=label,camera=camera,metric=metric,delta=delta,limit=limit))
    return report, violations


def prepare(args, c):
    require(Path(__file__) == exact(HERE_FILE) and digest(EXP / "PROTOCOL.md") == PROTOCOL,
            "Wrong source location or protocol")
    score = module(OLD / "score.py",SCORER)
    refill, prune, audit = score.dependencies()
    score.SAMPLES = SAMPLES
    inputs, prior, images, _, baseline, middle = refill.prepare(prune,audit)
    past = exact(refill.EXPERIMENT / "diagnostic-attempt-01/evaluation/evaluation.json")
    seal = audit.document(past,score.REFERENCE)
    previous = exact(score.EXP / f"{args.role}-score-01/evaluation/evaluation.json")
    old = audit.document(previous,PINS[args.role])
    require(old["status"] == "PASS" and old["role"] == args.role and old["evaluator_sha256"] == SCORER
            and old["original_engine_sha256"] == audit.ENGINE_SHA and old["split_sha256"] == audit.SPLIT_SHA
            and old["runtime_sha256"] == inputs.plan["runtime_sha256"] and old["scope"] == audit.SCOPE
            and old["development_cameras"] == seal["development_cameras"] == prior["development_cameras"]
            and len(audit.VIEWS) == 12, "TS315 controls differ")
    refs = {"3000":prior["checkpoints"][prune.BASELINE],"3061":seal["checkpoints"][args.role]}
    checks = {"3000":baseline, "3061":middle[args.role]}
    if args.training_run:
        checks.update(states_for_training(c,args.role,args.training_run,args.receipt_sha256))
    import torch
    torch.set_num_threads(1)
    raw = prune.load_states(audit,torch,inputs,{prune.BASELINE if k == "3000" else k:v for k,v in checks.items()})
    states = {"3000" if k == prune.BASELINE else k:v for k,v in raw.items()}
    require(list(states) == list(checks) and all(states[k]["iteration"] == item[1]["iteration"]
            and states[k]["scalars"]["active_sh_degree"] == 3 for k,item in checks.items()), "State identity")
    info = dict(experiment_id="TS-T338",role=args.role,scope=audit.SCOPE,
                training_receipt_sha256=args.receipt_sha256,evaluator_sha256=digest(HERE_FILE),
                protocol_sha256=PROTOCOL,ts_t311_sha256=refill.T311_RECEIPT_SHA,
                ts_t314_sha256=score.REFERENCE,ts_t315_sha256=PINS[args.role],ts_t315_scorer_sha256=SCORER,
                original_engine_sha256=audit.ENGINE_SHA,split_sha256=audit.SPLIT_SHA,
                runtime_sha256=inputs.plan["runtime_sha256"],development_cameras=seal["development_cameras"])
    if args.phase == "preflight":
        prune.check_synthetic_tiles()
        records = old["checkpoints"]
        _, issues = references(audit,prune,records,records)
        require(not issues,"Self-comparison")
        bad = copy.deepcopy(records)
        bad["post_4000"]["population"] -= 1
        _, issues = references(audit,prune,bad,records)
        require(not issues,"Post-prune population should be reported separately")
        bad["3315"]["population"] -= 1
        try:
            references(audit,prune,bad,records)
        except ValueError:
            pass
        else:
            raise ValueError("Pre-prune population mismatch accepted")
        bad = copy.deepcopy(records)
        bad["3315"]["per_camera"][prune.ELIGIBLE]["psnr"] += 0.0011
        _, issues = references(audit,prune,bad,records)
        require(len(issues)==1 and issues[0]["label"]=="3315","Tolerance test")
        require(score.classify(dict.fromkeys(SAMPLES,-0.25))["first_miss"] is None,"Floor equality")
        print(json.dumps(dict(status="INPUTS_VERIFIED",samples=list(states),**info)))
        return
    run = exact(HERE / args.run)
    require(args.lock_fd is not None and os.path.samestat(os.fstat(args.lock_fd),exact(c.LOCK).stat())
            and exact(args.calm).parent == run / "calm" and list(checks) == ["3000",*SAMPLES,"post_4000"],
            "Missing lease or invalid run")
    fcntl.flock(args.lock_fd,fcntl.LOCK_EX | fcntl.LOCK_NB)
    c.calm_check(c.read(args.calm),datetime.now(timezone.utc))
    out = run / "evaluation"
    require(not out.exists() and not out.is_symlink(),"Evaluation already exists")
    prune.load_render_modules()
    from monitor import Deferred, NativeRun
    from native import verify_engine
    from run_common import atomic_json
    import numpy as np
    ready = module(OLD / "gpu_readiness.py",READINESS)
    require(verify_engine() == audit.ENGINE_SHA, "Engine changed")
    start = datetime.now(timezone.utc)
    try:
        with NativeRun(out) as job, torch.no_grad():
            ready.qualified_gpu(job.path,args.calm)
            results, rgb = prune.render_states(audit,torch,inputs,checks,states)
            for label in SAMPLES[:-1]:
                results[label]["phase"] = "completed-step"
            analysis = score.compare(audit,prune,results,rgb,refs,images["target"])
            shared, violations = references(audit,prune,results,old["checkpoints"])
            analysis["population_comparison"] = {
                k:dict(reference=old["checkpoints"][k]["population"],current=results[k]["population"],
                       delta=results[k]["population"]-old["checkpoints"][k]["population"]) for k in ANCHORS}
            analysis["sealed_reference_max_abs"] = analysis.pop("reference_max_abs")
            analysis["reference_max_abs"] = {k:v["max_abs"] for k,v in shared.items()}
            pixels = job.path / "DSCF5566.npz"
            with pixels.open("xb") as stream:
                np.savez_compressed(stream, **rgb)
            report = dict(**info,**analysis,status="FAIL" if violations else "PASS",
                          run=args.run,training_run=args.training_run,checkpoints=results,
                          rgb_sha256=digest(pixels),floor_db=score.FLOOR,ts_t315_comparison=shared,
                          repeatability_violations=violations,absolute_tolerances=prune.TOLERANCE,
                          started_utc=start.isoformat(),finished_utc=datetime.now(timezone.utc).isoformat(),
                          gate_hashes={k:digest(job.path / k) for k in ("gpu_gate.json","gpu_slow_gate.json")},
                          peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                          mps_tensor_bytes=torch.mps.current_allocated_memory(),
                          mps_driver_bytes=torch.mps.driver_allocated_memory())
            atomic_json(job.path / "evaluation.json",report)

    except Deferred:
        return 75
    return 0


CONTROLLER = "dccd74495ff2813975705c96d9fb1cbcebdc027a69891d59b46e24fcb6a3bcf6"


def worker(args,c,run,calm,lock):
    c.calm_check(c.read(calm),datetime.now(timezone.utc))
    require(digest(HERE_FILE) == args.scorer_sha256,"Scorer drift")
    cmd = [sys.executable,"-B",str(HERE_FILE),"_worker","--run",args.run,"--role",args.role,
           "--training-run",args.training_run,"--receipt-sha256",args.receipt_sha256,
           "--scorer-sha256",args.scorer_sha256,"--lock-fd",str(lock.fileno()),"--calm",str(calm)]
    deadline = time.monotonic()+300
    with (run/"worker.log").open("x") as log, subprocess.Popen(
            cmd,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,pass_fds=(lock.fileno(),)) as proc:
        try:
            while proc.poll() is None:
                remaining = deadline-time.monotonic()
                require(remaining > 0,"Worker exceeded 300 seconds")
                c.usage(args.role)
                try:
                    proc.wait(timeout=min(1,remaining))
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
    out = run/"evaluation"
    if proc.returncode == 75 and c.read(out/"completion.json")["status"] == "DEFERRED":
        return {"status":"DEFERRED","reason":"immediate gate"}
    require(proc.returncode == 0,"Worker failed")
    c.gates(out,calm)
    result = c.read(out/"evaluation.json")
    repeated = not result["repeatability_violations"]
    require(result["experiment_id"] == "TS-T338" and result["role"] == args.role and result["run"] == run.name
            and result["training_run"] == args.training_run and result["training_receipt_sha256"] == args.receipt_sha256
            and result["evaluator_sha256"] == args.scorer_sha256 == digest(HERE_FILE)
            and result["status"] == ("PASS" if repeated else "FAIL")
            and result["rgb_sha256"] == digest(out/"DSCF5566.npz")
            and set(result["checkpoints"]) == {"3000",*SAMPLES,"post_4000"}, "Score receipt mismatch")
    return dict(status="COMPLETED" if repeated else "NONREPEATABLE",receipt_sha256=digest(out/"evaluation.json"),arm_bytes=c.usage(args.role))


def launch(args,c,run):
    states_for_training(c,args.role,args.training_run,args.receipt_sha256)
    c.preflight(args.role)
    require(shutil.disk_usage(HERE).free > c.CAP and c.usage(args.role) < c.CAP - 128*1024**2,
            "Insufficient space")
    ready = module(OLD/"gpu_readiness.py",READINESS)
    with exact(c.LOCK).open("rb") as lock:
        try:
            fcntl.flock(lock,fcntl.LOCK_EX | fcntl.LOCK_NB)
            signal.alarm(500)
            try:
                calm = ready.observe(run,time.time()+500,"score",0)
            finally:
                signal.alarm(0)
        except (BlockingIOError,TimeoutError):
            return {"status":"DEFERRED","reason":"lease or spaced gate"}
        return worker(args,c,run,calm,lock)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("phase",choices=("preflight","score","_worker"))
    parser.add_argument("--role",choices=tuple(PINS),required=True)
    parser.add_argument("--run")
    parser.add_argument("--training-run")
    parser.add_argument("--receipt-sha256")
    parser.add_argument("--scorer-sha256")
    parser.add_argument("--calm",type=Path)
    parser.add_argument("--lock-fd",type=int)
    args = parser.parse_args()
    c = module(EXP/"train/controller.py",CONTROLLER)
    require(all(digest(p) == pin for p,pin in c.PINS.items()),"Training or gate pin mismatch")
    require(bool(args.training_run) == bool(args.receipt_sha256),"Incomplete training identity")
    if args.phase == "preflight":
        return prepare(args,c)
    require(args.training_run and digest(HERE_FILE) == args.scorer_sha256,"Missing training or scorer pin")
    run = c.directory(args.role,"score",args.run)
    require(run.parent == HERE,"Unexpected score path")
    if args.phase == "_worker":
        return prepare(args,c)
    run.mkdir()
    cache = run/"cache"
    cache.mkdir()
    (run/"calm").mkdir()
    for key in ("HOME","CFFIXED_USER_HOME","TMPDIR","TMP","TEMP","XDG_CACHE_HOME","MPLCONFIGDIR",
                "PYTHONPYCACHEPREFIX","TORCH_EXTENSIONS_DIR","TORCH_HOME"):
        os.environ[key] = str(cache)
    start = time.monotonic()
    for sig in (signal.SIGALRM,signal.SIGTERM,signal.SIGINT):
        signal.signal(sig,c.interrupted)
    result = {"status":"INCOMPLETE"}
    try:
        result = launch(args,c,run)
        return {"COMPLETED":0,"NONREPEATABLE":1,"DEFERRED":75}[result["status"]]
    finally:
        result.update(experiment_id="TS-T338",role=args.role,run=run.name,elapsed_seconds=time.monotonic()-start,
                      scorer_sha256=args.scorer_sha256)
        c.write(run/"controller-result.json",result)
        print(json.dumps(result),flush=True)


if __name__ == "__main__":
    sys.exit(main())

