"""TS-T315 development-only round scoring. Launch GPU mode through controller.py."""
import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import re

ROOT = Path.cwd().resolve()
HERE = Path(__file__).resolve().parent
EXP = ROOT / "Testing/TS-T315_stock-round-attribution"
PIN = "7b80df0426f16714b392421538facb989a2320139c9f6ad5ec77f4972d3dd67a"
REFERENCE = "c587809450d8f5ce99cebe44f857a20f467c9d9374718bd6296fdc112662e20a"
PROTOCOL = "4ebd5a6f1f0d008a571e1f4d85c5a19786f6b7da701f92f0bee44a85e6cd912c"
SAMPLES = ("3061", "3315", "3570", "3825", "pre_4000")
FLOOR = -0.25


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def exact(path):
    require(path.resolve(strict=True) == path, f"Aliased path: {path.name}")
    return path


def dependencies():
    require(EXP.name == HERE.name and HERE.is_relative_to(ROOT / "Testing/worktrees"),
            "Expected registered worktree and physical runtime")
    exact(EXP)
    source = exact(HERE.parent / "TS-T314_3061-quality-attribution/evaluate_3061_quality.py")
    require(hashlib.sha256(source.read_bytes()).hexdigest() == PIN and
            hashlib.sha256(exact(HERE / "PROTOCOL.md").read_bytes()).hexdigest() == PROTOCOL,
            "Frozen scoring dependencies changed")
    spec = importlib.util.spec_from_file_location("refill", source)
    refill = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(refill)
    prune = refill.evaluator()
    return refill, prune, prune.evaluator()


def bind(receipt, role, name):
    require(re.fullmatch(role + r"-train-[0-9]{2}", name) and
            receipt["experiment_id"] == "TS-T315" and receipt["status"] == "PASS"
            and receipt["role"] == role and receipt["run"] == name, "Training receipt mismatch")


def training_states(audit, args):
    train = exact(args.training)
    require(train.parent.parent == EXP and train.name == "training", "Wrong training path")
    receipt = audit.document(exact(train.parent / "training-receipt.json"), args.receipt_sha256)
    bind(receipt, args.role, train.parent.name)
    pins = receipt["files_sha256"]
    result = {}
    for label in (*SAMPLES[1:], "post_4000"):
        step = int(label.split("_")[-1])
        pre = label == "pre_4000"
        file = exact(train / ("preprune_4000.pt" if pre else f"resume_{step}.pt"))
        meta = exact(file.with_suffix(".json"))
        side = audit.document(meta, pins[meta.name])
        require(side["iteration"] == step and side["resumable"] is (not pre)
                and side["sha256"] == pins[file.name] and side["bytes"] == file.stat().st_size
                and 0 < side["bytes"] <= 256 * 1024**2 and 0 < side["population"] <= 127919
                and (label == "post_4000" or side["population"] == 127919),
                f"Wrong checkpoint metadata for {label}")
        result[label] = file, side
    return result


def classify(deltas):
    misses = [label for label in SAMPLES if deltas[label] < FLOOR]
    recoveries = [b for a, b in zip(SAMPLES, SAMPLES[1:])
                  if deltas[a] < FLOOR <= deltas[b]]
    return dict(first_miss=next(iter(misses), None), missed_samples=misses,
                recoveries=recoveries, endpoint_reproduced="pre_4000" in misses)


def compare(audit, prune, results, rgb, refs, target):
    import numpy as np

    require(np.array_equal(rgb["target"], target), "Changed DSCF5566 target")
    replay = {}
    for label, old in refs.items():
        new = results[label]
        require(old["checkpoint_sha256"] == new["checkpoint_sha256"], "Wrong reference state")
        rows = audit.compare_quality(old["per_camera"], new["per_camera"])["per_camera_delta"]
        replay[label] = {k: max(abs(row[k]) for row in rows.values()) for k in next(iter(rows.values()))}
        for metric, diff in replay[label].items():
            require(diff <= prune.TOLERANCE.get(metric, prune.TOLERANCE["other_metrics"]),
                    f"Reference mismatch at {label} for {metric}")
    comparisons = {}
    last = "3000"
    for label in (*SAMPLES, "post_4000"):
        row = results[label]["per_camera"]
        tiles = prune.tile_changes(target, rgb["3000"], rgb[last], rgb[label])
        def interval(start, key):
            changes = audit.compare_quality(results[start]["per_camera"], row)
            changes["delta_direction"] = f"{label} minus {start}"
            mse = lambda name: 10 ** (-results[name]["per_camera"][prune.ELIGIBLE]["psnr"] / 10)
            require(math.isclose(mse(label) - mse(start), tiles["full_frame_mse_delta"][key],
                                 abs_tol=1e-12), "Pixel and metric deltas disagree")
            return dict(start=start, comparison=changes, mse_delta=tiles["full_frame_mse_delta"][key],
                        tiles=[dict(xyxy=t["xyxy"], contribution=t["full_frame_mse_contribution"][key])
                               for t in tiles["tiles"]])
        comparisons[label] = dict(baseline=interval("3000", "total"),
                                  adjacent=interval(last, "during_prune"))
        last = label
    decisions = {cam: classify({k: comparisons[k]["baseline"]["comparison"]["per_camera_delta"][cam]["psnr"]
                                for k in SAMPLES}) for cam in audit.VIEWS}
    return dict(reference_max_abs=replay, comparisons=comparisons, observations=decisions,
                primary=decisions[prune.ELIGIBLE])


def score(args):
    refill, prune, audit = dependencies()
    inputs, prior, images, _, baseline, middle = refill.prepare(prune, audit)
    past = exact(refill.EXPERIMENT / "diagnostic-attempt-01/evaluation/evaluation.json")
    sealed = audit.document(past, REFERENCE)
    refs = {"3000": prior["checkpoints"][prune.BASELINE], "3061": sealed["checkpoints"][args.role]}
    checks = {"3000": baseline, "3061": middle[args.role]}
    if args.training:
        checks.update(training_states(audit, args))
    import torch
    torch.set_num_threads(1)
    named = {prune.BASELINE if k == "3000" else k: v for k, v in checks.items()}
    loaded = prune.load_states(audit, torch, inputs, named)
    states = {"3000" if k == prune.BASELINE else k: v for k, v in loaded.items()}
    require(all(state["iteration"] == item[1]["iteration"] for state, item in
                zip(states.values(), checks.values(), strict=True)), "Unexpected state iteration")
    info = dict(experiment_id="TS-T315", role=args.role, scope=audit.SCOPE,
                training_receipt_sha256=args.receipt_sha256, evaluator_sha256=audit.digest(Path(__file__)),
                protocol_sha256=PROTOCOL, ts_t311_sha256=refill.T311_RECEIPT_SHA, ts_t314_sha256=REFERENCE,
                original_engine_sha256=audit.ENGINE_SHA, split_sha256=audit.SPLIT_SHA,
                runtime_sha256=inputs.plan["runtime_sha256"], development_cameras=sealed["development_cameras"])
    if args.preflight:
        prune.check_synthetic_tiles()
        print(json.dumps(dict(status="INPUTS_VERIFIED", samples=list(states), **info)))
        return 0
    output = args.output
    run = os.environ.get("TS315_SCORE_RUN", "")
    require(re.fullmatch(args.role + r"-score-[0-9]{2}", run) and output == EXP / run / "evaluation"
            and exact(output.parent) and not output.exists() and not output.is_symlink()
            and exact(args.stability).parent == output.parent / "calm", "Controller path mismatch")
    with exact(ROOT / "Testing/TS-T307_resume-repeat-atomic/gpu-controller.lock").open("rb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            pass
        else:
            raise ValueError("Controller must hold shared lease")
    calm = audit.document(args.stability)
    require(calm["status"] == "CALM" and calm["policy"] == "gpu-utilization-only-lt35-20261214"
            and len(calm["samples"]) == 4 and all(0 <= r["percent"] < 35 for r in calm["samples"]),
            "Invalid GPU readiness record")
    prune.load_render_modules()
    from monitor import Deferred, NativeRun
    import gpu_readiness
    require(exact(Path(gpu_readiness.__file__)) == HERE / "gpu_readiness.py"
            and audit.digest(HERE / "gpu_readiness.py") ==
            "5acc322c88036ed26d266577c15d049dcf03469ed6dce5ec1849bfee134bc303",
            "GPU policy changed")
    from native import verify_engine
    from run_common import atomic_json
    import numpy as np
    require(verify_engine() == audit.ENGINE_SHA, "Engine changed")
    start = datetime.now(timezone.utc)
    try:
        with NativeRun(output) as job, torch.no_grad():
            gpu_readiness.qualified_gpu(job.path, args.stability)
            results, rgb = prune.render_states(audit, torch, inputs, checks, states)
            for label in SAMPLES[:-1]:
                results[label]["phase"] = "completed-step"
            analysis = compare(audit, prune, results, rgb, refs, images["target"])
            pixels = job.path / "DSCF5566.npz"
            with pixels.open("xb") as f:
                np.savez_compressed(f, **rgb)
            atomic_json(job.path / "evaluation.json", dict(
                **info, **analysis, status="PASS", run=run, training_run=args.training.parent.name,
                checkpoints=results, rgb_sha256=audit.digest(pixels), floor_db=FLOOR,
                started_utc=start.isoformat(), finished_utc=datetime.now(timezone.utc).isoformat(),
                gate_hashes={k: audit.digest(job.path / k) for k in ("gpu_gate.json", "gpu_slow_gate.json")}))
    except Deferred:
        return 75
    return 0


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--role", choices=("continuous", "resumed"), required=True)
    cli.add_argument("--training", type=Path)
    cli.add_argument("--receipt-sha256")
    cli.add_argument("--stability", type=Path)
    cli.add_argument("--output", type=Path)
    cli.add_argument("--preflight", action="store_true")
    options = cli.parse_args()
    if bool(options.training) != bool(options.receipt_sha256) or (not options.preflight and
            not (options.training and options.output and options.stability)):
        cli.error("Pass a sealed training run and receipt digest, plus controller arguments for GPU scoring")
    raise SystemExit(score(options))
