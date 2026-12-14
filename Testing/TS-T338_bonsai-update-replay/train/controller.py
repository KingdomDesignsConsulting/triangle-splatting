"""TS-T338 Bonsai stock replay controller. Invoke via physical Testing/run.py."""
import argparse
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
from datetime import datetime, timezone
from unittest.mock import patch

ROOT = Path.cwd().resolve()
HERE = Path(__file__).resolve().parent
TOP = ROOT / "Testing/TS-T338_bonsai-update-replay"
EXP = TOP / "train"
PRIOR = ROOT / "Testing/worktrees/overnight-4k-to-6k-20261211/Testing/TS-T315_stock-round-attribution"
PROTOCOL = TOP / "PROTOCOL.md"
READINESS = PRIOR / "gpu_readiness.py"
SHARED = ROOT / "Testing/TS-T307_resume-repeat-atomic"
LOCK = SHARED / "gpu-controller.lock"
BASE = ROOT / "Testing/TS-T309_4k-structural-resume-bridge"
CAMPAIGN = BASE / "campaign-4000-20261211"
DATASET = ROOT / "Testing/ResearchRuns/TS-T228_dec04_dataset_v2"
SPLIT = ROOT / "Testing/ResearchRuns/TS-T248_dec04_split_v1/split.json"
WITNESS = PRIOR.parent / "TS-T311_4k-prune-quality-attribution/verify_prune_witness.py"
PREVIOUS = PRIOR.parent / "TS-T314_3061-quality-attribution/evaluate_3061_quality.py"
STEPS = [3098, 3099, 3100, 3207, 3315, 3415, 3416, 3417, 3475, 3570, 4000]
CAP = 2 * 1024**3
BUDGET = {"train": 570, "score": 300}
PINS = {
    PROTOCOL: "7f6464f1b114be870c74656ade1d61f2426d145588c7087b8b654eacc9e3584c",
    PRIOR / "controller.py": "fd2d39d34eb9cd0e833fc09c2cd4d21ba552d19d2449060ae4fa048a96cb10db",
    PRIOR / "PROTOCOL.md": "4ebd5a6f1f0d008a571e1f4d85c5a19786f6b7da701f92f0bee44a85e6cd912c",
    READINESS: "5acc322c88036ed26d266577c15d049dcf03469ed6dce5ec1849bfee134bc303",
    BASE / "horizon.py": "6bab7ff199ec1e8eb16bed7200b860b387b0c9a346b0cf188e122b5132846f3a",
    WITNESS: "c5c0f5692eb43b5cd0da8d5933da06bfc1c9a61881b599ca4f4957a83bb2cd9a",
    PREVIOUS: "7b80df0426f16714b392421538facb989a2320139c9f6ad5ec77f4972d3dd67a",
    ROOT / "Testing/TS-T314_3061-quality-attribution/diagnostic-attempt-01/evaluation/evaluation.json":
        "c587809450d8f5ce99cebe44f857a20f467c9d9374718bd6296fdc112662e20a",
    ROOT / "diagnostics/metal_native_child_sort_v1/monitor.py":
        "1c6726adcf9d8c4a461eb806c1d756efe0f56ac3b0232f75821cff2743612a59",
    ROOT / "diagnostics/metal_contributor_trace_v1/run_common.py":
        "e2c92e9eeeeeb237147bd46bd7263a454d9602700c728e89b279cb96c1b1f0fd",
}
TRACES = {
    "continuous": "e3f73391bb25643643145f54747f62658fde2fb5c98be4965a56252e324e9ee0",
    "resumed": "48cbc61d7d76435796c03b873eac070f806d5c4e849bdb4e155e3e96789c709e",
}
STATES = {
    "continuous": "21a87dd375ef97371f9c44e6b410fac19de9904f206ae0d09b7caff2a4f33014",
    "resumed": "b6875981d60d0912f7afe4b40b4e2898cc5a2033e4e5c098f2ac0ce5d4458fa7",
}
FILES = {"protocol.json", "summary.json", "completion.json", "restore_exact.json",
         "loader.json", "gpu_slow_gate.json", "gpu_gate.json", "steps_complete.json",
         "steps.jsonl", "optimizer-calls.json"}
FILES.update(f"{stem}.{ext}" for stem in ["preprune_4000", *(f"resume_{n}" for n in STEPS)]
             for ext in ("pt", "json"))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def physical(path):
    require(path.is_relative_to(ROOT) and path.resolve(strict=True) == path, "Unexpected path or alias")
    return path


def sha(path):
    with physical(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(physical(path).read_bytes())


def write(path, data):
    physical(path.parent)
    with path.open("x") as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def module(path):
    require(sha(path) == PINS[path], f"Changed module {path.name}")
    spec = importlib.util.spec_from_file_location("ts338_" + path.stem, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def directory(role, phase, name):
    require(role in STATES and phase in BUDGET and isinstance(name, str)
            and re.fullmatch(f"{role}-{phase}-[0-9]{{2}}", name), "Invalid attempt identity")
    return physical(TOP / phase) / name


def source(role):
    return CAMPAIGN / f"{role}-attempt-01/resume_3061.pt"


def reference(role):
    path = CAMPAIGN / f"extend-{role}-attempt-01/steps_complete.json"
    require(sha(path) == TRACES[role], "Historical trace changed")
    rows = read(path)
    require([r["iteration"] for r in rows] == list(range(3062, 4001))
            and rows[-1]["camera"] == "DSCF5834", "Historical schedule changed")
    return rows


def preflight(role):
    require(HERE == physical(EXP),
            "Expected TS-T338 physical training source")
    for f, pin in PINS.items():
        require(sha(f) == pin, f"Changed {f.name}")
    physical(LOCK)
    physical(SPLIT)
    physical(DATASET)
    reference(role)
    prev = module(PREVIOUS)
    older = prev.evaluator()
    audit = older.evaluator()
    inputs, _, _, _, baseline, endpoints = prev.prepare(older, audit)
    require(endpoints[role][0] == source(role) and sha(source(role)) == STATES[role],
            "Incorrect continuation state")
    import torch
    torch.set_num_threads(1)
    states = prev.load_states(older, audit, torch, inputs, baseline, endpoints)
    binding = states[role]["binding"]
    horizon = module(BASE / "horizon.py")
    legacy = horizon.legacy_module()
    horizon.successor_main(legacy, 4000)
    horizon.checked_stock(legacy)
    names, model = legacy.check_dataset(DATASET, SPLIT)
    require(model == binding["model"] and sha(SPLIT) == binding["split_sha256"]
            and binding["recipe"] == horizon.recipe(4000) and len(names) == 255,
            "Training dataset or schedule changed")
    for path, pin in binding["training_source_sha256"].items():
        require(sha((ROOT / path).resolve(strict=True)) == pin, "Training source changed")
    for f in physical((DATASET / "images_2").resolve(strict=True)).iterdir():
        physical(f)
    return binding


def calm_check(data, at, *, historical=False):
    rows = data["samples"]
    stamps = [datetime.fromisoformat(r["utc"]) for r in rows]
    if not historical:
        require(data.get("policy") == "gpu-utilization-only-lt35-20261214"
                and all(set(r) == {"percent", "utc"} for r in rows), "Wrong readiness policy")
    require(data["status"] == "CALM" and len(rows) == 4
            and all(0 <= r["percent"] < (30 if historical else 35) for r in rows)
            and all((b-a).total_seconds() >= 30 for a, b in zip(stamps, stamps[1:]))
            and 0 <= (at-stamps[-1]).total_seconds() <= 300, "Stale or invalid spaced readings")


def gates(out, calm):
    require(read(out / "completion.json")["status"] == "PASSED", "Incomplete worker")
    slow, fast = read(out / "gpu_slow_gate.json"), read(out / "gpu_gate.json")
    rows = fast["samples"]
    require(slow == read(calm) and fast["passed"] is True and 8 <= len(rows) <= 40,
            "Missing gate evidence")
    stamps = [datetime.fromisoformat(r["utc"]) for r in rows]
    historical = out.is_relative_to(CAMPAIGN)
    calm_check(slow, stamps[0], historical=historical)
    require(historical or fast.get("policy") == slow["policy"], "Immediate gate policy mismatch")
    streak = 0
    for i, row in enumerate(rows):
        require(0 <= row["percent"] <= 100 and (not i or (stamps[i]-stamps[i-1]).total_seconds() >= .99),
                "Invalid immediate sample")
        streak = streak + 1 if row["percent"] < (30 if historical else 35) else 0
        require(streak < 8 or i == len(rows)-1, "Late immediate gate termination")
    require(streak == 8, "Missing consecutive readings")


def validate_trace(rows, historical):
    require(len(rows) == len(historical) == 939, "Incomplete training trace")
    for row, expected in zip(rows, historical):
        require((row["iteration"], row["camera"]) == (expected["iteration"], expected["camera"])
                and math.isfinite(row["loss"]) and (row["iteration"] == 4000 or row["population"] == 127919),
                "Training schedule, population or loss diverged")


def observe_adam(torch, calls, historical):
    original_step = torch.optim.Adam.step

    def counted_step(optimizer, *a, **kw):
        caller = sys._getframe(1)
        # Optimizer.__init__ installs a profiling wrapper around Adam.step.
        if (caller.f_globals.get("__name__") == "torch.optim.optimizer"
                and caller.f_code.co_name == "wrapper" and caller.f_locals.get("self") is optimizer):
            caller = caller.f_back
        require(caller.f_code.co_name == "training" and caller.f_locals["triangles"].optimizer is optimizer,
                "Unexpected optimizer caller")
        i = caller.f_locals["iteration"]
        camera = caller.f_locals["viewpoint_cam"].image_name
        require(i < 4000 and (i, camera) == (historical[len(calls)]["iteration"],
                                            historical[len(calls)]["camera"]),
                "Unexpected Adam iteration or camera")
        calls.append(i)
        return original_step(optimizer, *a, **kw)

    return counted_step


def train(run, role, calm):
    """Load the verified launcher in isolation, rebasing only its output/cache root."""
    import torch
    horizon = module(BASE / "horizon.py")
    historical = reference(role)
    require(sha(source(role)) == STATES[role], "Restore bytes changed")
    require(physical(run).is_relative_to(EXP), "Training outputs must be under TS-T338")
    horizon.EXP = run
    legacy = horizon.legacy_module()
    readiness = module(READINESS)
    readiness.install()
    legacy.qualified_gpu = readiness.qualified_gpu
    out = run / "training"
    args = ["horizon.py", "run", "--nominal-iterations", "4000", "--until", "4000",
            "--checkpoint-step", *map(str, STEPS[:-1]), "--resume", str(source(role)),
            "--dataset", str(DATASET), "--split", str(SPLIT), "--output", str(out),
            "--stability", str(calm), "--cache", str(run / "cache"), "--wall-limit-seconds", "570"]
    calls = []
    counted_step = observe_adam(torch, calls, historical)
    # The actual caller supplies the iteration and camera, not a predicted counter.
    with patch.object(sys, "argv", args), patch.object(torch.optim.Adam, "step", counted_step):
        horizon.main()
    require(len(calls) == len(historical)-1, "Unexpected Adam call count")
    write(out / "optimizer-calls.json", {"iterations": calls, "terminal_skip": True})


def verify_training(run, role, binding, calm):
    import torch
    out = physical(run / "training")
    gates(out, calm)
    files = {name: sha(out / name) for name in sorted(FILES)}
    protocol = read(out / "protocol.json")
    require(protocol == dict(binding=binding, profile="none", until=4000, resume_sha256=STATES[role],
                            checkpoint_steps=STEPS, wall_limit_seconds=570), "Training protocol changed")
    restored = read(out / "restore_exact.json")
    require(restored["status"] == "PASS" and restored["tensors_exact"] == 35
            and restored["iteration"] == 3061, "Inexact restore")
    loader = read(out / "loader.json")
    require(loader["status"] == "PASS" and loader["final_count"] == 0
            and len(set(loader["cameras"])) == 255, "Unexpected training split")
    rows = read(out / "steps_complete.json")
    validate_trace(rows, reference(role))
    require(rows == [json.loads(s) for s in (out / "steps.jsonl").read_text().splitlines()],
            "Inconsistent training logs")
    stats = read(out / "summary.json")
    require(stats["status"] == "PASS" and stats["final_iteration"] == 4000 and stats["steps"] == 939
            and stats["population"] == rows[-1]["population"] and stats["rss_peak_bytes"] > 0
            and 0 < stats["wall_seconds"] <= 570 and read(out / "optimizer-calls.json")
            == {"iterations": list(range(3062, 4000)), "terminal_skip": True}, "Incomplete run or terminal mismatch")
    horizon = module(BASE / "horizon.py")
    expected_saves = [(n, "completed_step") for n in STEPS[:-1]]
    expected_saves.extend([(4000, "preprune_evaluation"), (4000, "completed_step")])
    require([(s["iteration"], s["stage"]) for s in stats["checkpoint_serialization"]] == expected_saves,
            "Wrong checkpoint order")
    require(all(rows[n-3062]["camera"] == "DSCF5566" for n in (3099, 3416)), "Wrong update cameras")
    for n in STEPS:
        side, state = horizon.checkpoint(torch, out / f"resume_{n}.pt", files[f"resume_{n}.pt"])
        pending = state["cameras"]
        count = (-n) % 255
        if n < 4000:
            expected_pending = {r["camera"] for r in rows[n-3061:n-3061+count]}
        else:
            expected_pending = set(loader["cameras"]) - {r["camera"] for r in rows[-(n % 255):]}
        require(set(pending) == expected_pending, "Saved camera set differs from trace")
        require(read(out / f"steps_through_{n}.json") == rows[:n-3061], "Incomplete prefix trace")
        require(state["iteration"] == n and state["binding"] == binding
                and len(set(pending)) == len(pending) == count and set(pending) <= set(loader["cameras"])
                and side["population"] == rows[n-3062]["population"], "Wrong checkpoint boundary")
        opt = state["optimizer"]
        require(len(opt["state"]) == 6 and all(int(v["step"]) == min(n, 3999)-3
                and torch.isfinite(v["exp_avg"]).all() and torch.isfinite(v["exp_avg_sq"]).all()
                for v in opt["state"].values()) and all(torch.isfinite(t).all() for t in state["arrays"].values()),
                "Invalid Adam or saved model state")
        del state, opt

    class Arm:
        # Redirect only the TS-T311 verifier's historical arm lookup.
        def __truediv__(self, name):
            require(name == f"extend-{role}-attempt-01", "Unexpected witness path")
            return out

    witness = module(WITNESS)
    prune, _ = witness.verify(role, {f: files[f] for f in witness.PINS[role]}, Arm())
    require(prune["population_before"] == 127919 and prune["population_after"] == stats["population"],
            "Unexpected prune population")
    memory = {key: max(row[key] for row in rows if key in row)
              for key in ("mps_tensor_bytes", "mps_driver_bytes")}
    return dict(status="PASS", experiment_id="TS-T338", role=role, run=run.name, files_sha256=files,
                controller_sha256=sha(Path(__file__).resolve()), protocol_sha256=PINS[PROTOCOL],
                readiness_sha256=PINS[READINESS],
                source_sha256=STATES[role], reference_trace_sha256=TRACES[role], prune=prune,
                resources=dict(wall_seconds=stats["wall_seconds"], rss_peak_bytes=stats["rss_peak_bytes"],
                               sampled_max=memory))


def receipt(run, role, expected):
    path = physical(run) / "training-receipt.json"
    require(sha(path) == expected, "Wrong training receipt hash")
    data = read(path)
    require(data["controller_sha256"] == sha(HERE / "controller.py")
            and data["experiment_id"] == "TS-T338" and data["role"] == role and data["run"] == run.name
            and data["status"] == "PASS" and data["source_sha256"] == STATES[role]
            and data["protocol_sha256"] == PINS[PROTOCOL]
            and data["reference_trace_sha256"] == TRACES[role], "Wrong training receipt identity")
    require(set(data["files_sha256"]) == FILES and all(sha(run / "training" / name) == pin
            for name, pin in data["files_sha256"].items()), "Missing or modified training artifact")
    return data


def check_review(path, pin):
    require(path and path.parent == TOP / "verify" and sha(path) == pin, "Independent review required")
    data = read(path)
    run = directory("continuous", "score", data["score_run"])
    result = run / "evaluation/evaluation.json"
    train_run = directory("continuous", "train", data["training_run"])
    receipt(train_run, "continuous", data["training_receipt_sha256"])
    require(path.name == run.name + "-review.json"
            and read(train_run / "controller-result.json")["status"] == "COMPLETED"
            and read(train_run / "controller-result.json")["receipt_sha256"] == data["training_receipt_sha256"]
            and read(result)["training_receipt_sha256"] == data["training_receipt_sha256"]
            and read(result)["training_run"] == train_run.name and read(result)["run"] == run.name
            and read(result)["experiment_id"] == "TS-T338" and read(result)["status"] == "PASS"
            and read(result)["role"] == "continuous", "Unsealed continuous predecessor")
    require(data["experiment_id"] == "TS-T338" and data["role"] == "continuous"
            and data["status"] == "PASS" and data["pre_prune_miss"] is True
            and data["evaluation_sha256"] == sha(result)
            and read(run / "controller-result.json")["status"] == "COMPLETED"
            and read(result)["primary"]["endpoint_reproduced"] is True,
            "Continuous endpoint not independently confirmed")


def usage(role):
    total = 0
    for attempt in [*EXP.glob(role + "-*"), *(TOP / "score").glob(role + "-*")]:
        for current, dirs, files in os.walk(physical(attempt)):
            for name in dirs + files:
                item = Path(current) / name
                try:
                    total += physical(item).stat().st_size
                except FileNotFoundError:
                    # Atomic publication can remove the transient name mid-walk.
                    if item.is_symlink():
                        raise ValueError("Unexpected dangling alias in output")
    require(total < CAP, "2 GiB arm cap reached")
    return total


def run_worker(args, run, calm, lock):
    physical(calm)
    calm_check(read(calm), datetime.now(timezone.utc))
    if args.phase == "train":
        # Child inherits the physical Testing/run.py search path and the held lease.
        cmd = [sys.executable, "-B", str(HERE / "controller.py"), "_train", "--role", args.role,
               "--run", run.name, "--calm", str(calm), "--lock-fd", str(lock.fileno())]
        out = run / "training"
    deadline = time.monotonic() + BUDGET[args.phase]
    with (run / "worker.log").open("x") as log, subprocess.Popen(
            cmd, stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
            pass_fds=(lock.fileno(),)) as proc:
        try:
            while proc.poll() is None:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("Worker budget expired")
                usage(args.role)
                try:
                    proc.wait(timeout=min(1, remaining))
                except subprocess.TimeoutExpired:
                    pass
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGTERM)
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
    if proc.returncode:
        done = out / "completion.json"
        if proc.returncode == 75 or (done.exists() and read(done)["status"] == "DEFERRED"):
            raise TimeoutError("Worker deferred before GPU execution")
        raise RuntimeError("Worker failed, inspect worker.log")
    gates(out, calm)


def launch(args, run):
    if args.role == "resumed":
        check_review(args.review, args.review_sha256)
    binding = preflight(args.role)
    require(shutil.disk_usage(EXP).free > CAP and usage(args.role) < CAP - 64 * 1024**2,
            "Insufficient output headroom")
    readiness = module(READINESS)
    with physical(LOCK).open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        # The shared observer reserves 100 s per new spaced window. The worker
        # gets a separate deadline. Bound the final 45 s backoff as well.
        signal.alarm(500)
        try:
            calm = readiness.observe(run, time.time()+500, args.phase, 0)
        finally:
            signal.alarm(0)
        run_worker(args, run, calm, lock)
    if args.phase == "train":
        record = verify_training(run, args.role, binding, calm)
        if args.role == "resumed":
            record["continuous_review_sha256"] = args.review_sha256
        write(run / "training-receipt.json", record)
        digest = sha(run / "training-receipt.json")
    return {"status": "COMPLETED", "receipt_sha256": digest, "arm_bytes": usage(args.role)}


def interrupted(*_):
    raise TimeoutError("Controller interrupted or readiness expired")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("phase", choices=("train", "preflight", "_train"))
    cli.add_argument("--role", choices=STATES, required=True)
    cli.add_argument("--run")
    cli.add_argument("--review", type=Path)
    cli.add_argument("--review-sha256")
    cli.add_argument("--calm", type=Path)
    cli.add_argument("--lock-fd", type=int)
    args = cli.parse_args()
    if args.phase != "preflight":
        require(sha(HERE / "controller.py") == os.environ.get("TS338_TRAIN_PIN"), "Training driver changed")
    if args.phase == "preflight":
        preflight(args.role)
        print(json.dumps(dict(status="INPUTS_VERIFIED", role=args.role, source_sha256=STATES[args.role],
                              trace_sha256=TRACES[args.role], controller_sha256=sha(Path(__file__).resolve()))))
        return 0
    if args.phase == "_train":
        run = physical(directory(args.role, "train", args.run))
        require(args.lock_fd is not None and os.path.samestat(os.fstat(args.lock_fd), physical(LOCK).stat())
                and physical(args.calm).parent == run / "calm", "Missing lease or misplaced gate")
        fcntl.flock(args.lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        calm_check(read(args.calm), datetime.now(timezone.utc))
        train(run, args.role, args.calm)
        return 0
    run = directory(args.role, args.phase, args.run)
    run.mkdir()
    cache = run / "cache"
    cache.mkdir()
    (run / "calm").mkdir()
    for key in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME", "MPLCONFIGDIR",
                "HOME", "CFFIXED_USER_HOME", "CLANG_MODULE_CACHE_PATH", "PYTHONPYCACHEPREFIX", "TORCH_EXTENSIONS_DIR", "TORCH_HOME"):
        os.environ[key] = str(cache)
    started = time.monotonic()
    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGALRM):
        signal.signal(sig, interrupted)
    result = {"status": "INCOMPLETE"}
    try:
        result = launch(args, run)
        return 0
    except (TimeoutError, BlockingIOError) as exc:
        result = {"status": "DEFERRED", "reason": str(exc)}
        return 75
    finally:
        result.update(experiment_id="TS-T338", role=args.role, run=run.name,
                      elapsed_seconds=time.monotonic()-started)
        write(run / "controller-result.json", result)
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    sys.exit(main())
