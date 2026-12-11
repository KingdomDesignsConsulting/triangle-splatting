"""Run the two frozen TS-T306 arms, then compare the exact-boundary continuations."""
import argparse
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import time

import prune_resume as worker


def output(path, item):
    with path.open("x") as f:
        json.dump(item, f, indent=2, allow_nan=False)
        f.write("\n")


def launch(c, label, argv, timeout):
    with (c / "logs" / (label + ".log")).open("x") as f, subprocess.Popen(
            [sys.executable, "-B", *argv], cwd=worker.ROOT, stdout=f, stderr=subprocess.STDOUT,
            start_new_session=True) as child:
        try:
            return child.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGTERM)
            try:
                child.wait(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()
            raise ValueError(f"Owned worker exceeded deadline: {label}") from None


def compare(c, expected):
    import torch
    ca, ra = (worker.read(c / f"{role}-sealed.json") for role in ("continuous", "resumed"))
    worker.require(ca["completed_iteration"] == 2000 and ca["next_iteration"] == 2001
                   and ca["boundary_sha256"] == ra["source_sha256"]
                   and ca["manifest_sha256"] == ra["manifest_sha256"] == expected,
                   "Resumed worker did not use the fresh continuous boundary")
    out_a, out_b = c / ca["output"], c / ra["output"]
    def trace(out, seal):
        p = out / "boundary-evidence.json"
        worker.require(worker.digest(p) == seal["trace_sha256"], "Boundary evidence changed")
        return worker.read(p)
    a, b = trace(out_a, ca), trace(out_b, ra)
    suffix = [r for r in a["rows"] if r["iteration"] > 2000]
    worker.require(len(a["rows"]) == 561 and len(b["rows"]) == len(suffix) == 61,
                   "Unexpected aligned suffix size")
    aligned = ("iteration", "camera", "pending", "queue_sha256", "flags",
               "population", "counter", "adam_calls", "active_sh_degree", "refill")
    worker.require(all(all(x[k] == y[k] for k in aligned) for x, y in zip(suffix, b["rows"], strict=True)),
                   "Uninterrupted and restored deterministic fields differ")
    _, x = worker.checkpoint(torch, out_a / "resume_2061.pt", ca["final_sha256"])
    _, y = worker.checkpoint(torch, out_b / "resume_2061.pt", ra["final_sha256"])
    worker.require(x["cameras"] == y["cameras"] and x["loop"].keys() == y["loop"].keys()
                   and x["scalars"] == y["scalars"] and x["binding"] == y["binding"],
                   "Terminal deterministic model/checkpoint fields differ")
    worker.require(x["rng"]["python"] == y["rng"]["python"] and x["rng"]["numpy"] == y["rng"]["numpy"]
                   and torch.equal(x["rng"]["cpu"], y["rng"]["cpu"])
                   and torch.equal(x["rng"]["mps"], y["rng"]["mps"]),
                   "Terminal RNG states differ")
    def metrics(t, u):
        worker.require(t.shape == u.shape and t.dtype == u.dtype, "Terminal tensor schemas differ")
        if t.is_floating_point():
            worker.require(bool(torch.isfinite(t).all()) and bool(torch.isfinite(u).all()),
                           "Nonfinite terminal value")
            delta = t.double() - u.double()
            return dict(exact=torch.equal(t,u),max_abs=float(delta.abs().max()),
                        rms=float(delta.square().mean().sqrt()))
        worker.require(torch.equal(t,u), "Nonfloating terminal arrays differ")
        return dict(exact=True)
    arrays = {k: metrics(v, y["arrays"][k]) for k,v in x["arrays"].items()}
    adam = {}
    for ag,bg in zip(x["optimizer"]["param_groups"], y["optimizer"]["param_groups"], strict=True):
        worker.require(ag == bg, "Terminal Adam group metadata differs")
        ax = x["optimizer"]["state"][ag["params"][0]]
        bx = y["optimizer"]["state"][bg["params"][0]]
        worker.require(int(ax["step"]) == int(bx["step"]) == 2059, "Terminal counter differs")
        adam[ag["name"]] = {k:metrics(ax[k],bx[k]) for k in ("exp_avg", "exp_avg_sq")}
    losses = [abs(a["loss"] - b["loss"]) for a,b in zip(suffix,b["rows"],strict=True)]
    result = dict(status="PASS",scope="Live legacy checkpoint restore and structural boundary; one paired suffix",
                  manifest_sha256=expected,continuous=ca,resumed=ra,structural=a["structural"],
                  restored=b["restore"],sampler_rows_matched=len(suffix),refill_iteration=2041,
                  exact_terminal_rng=True,max_suffix_loss_delta=max(losses),first_suffix_loss_delta=losses[0],
                  terminal_model_tensors=arrays,terminal_adam_moments=adam)
    output(c / "pair-result.json", result)
    print(json.dumps(result,indent=2),flush=True)


def main(c, expected, deadline):
    worker.require(c.parent == worker.EXP and c.resolve(strict=True)==c, "Wrong paired output root")
    worker.require(worker.digest(c / "campaign.json") == expected, "Frozen manifest changed")
    worker.require(shutil.disk_usage(c).free >= 4 * 1024**3, "Insufficient free space")
    worker.require(not any((c / "logs").iterdir()), "Pair requires a fresh campaign")
    for key in ("TMPDIR", "TMP", "TEMP", "MPLCONFIGDIR", "XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX"):
        os.environ[key] = str(c / "cache")
    sys.path.insert(0, str(worker.physical(worker.ROOT / "diagnostics/metal_native_child_sort_v1")))
    sys.path.insert(0, str(worker.physical(worker.ROOT / "diagnostics/metal_contributor_trace_v1")))
    from monitor import sample
    serial = 0

    def remaining():
        return (deadline - datetime.now(timezone.utc)).total_seconds()

    def fresh(minimum):
        nonlocal serial
        while remaining() >= minimum + 130:
            serial += 1
            path = c / "calm" / f"window-{serial:02d}.json"
            rows = []
            for i in range(4):
                if i:
                    time.sleep(30)
                row = sample()
                rows.append(row)
                if row["percent"] >= 30:
                    output(path, dict(status="DEFERRED", samples=rows))
                    print("GPU busy",row["percent"],flush=True)
                    break
            else:
                output(path, dict(method="ioreg AGXAccelerator Device Utilization %", samples=rows))
                print("GPU readiness", [r["percent"] for r in rows], flush=True)
                return path
            time.sleep(60)
        raise ValueError("Insufficient remaining time for a fresh GPU window")

    rel = (worker.EXP / "prune_resume.py").relative_to(worker.ROOT)
    try:
        for role, budget in (("continuous", 960), ("resumed", 300)):
            for attempt in ("attempt-01", "attempt-02"):
                calm = fresh(budget)
                args = ["Testing/run.py", str(rel), "arm", str(c), "--manifest-sha256", expected,
                        "--role", role, "--attempt", attempt, "--stability", str(calm)]
                code = launch(c, f"{role}-{attempt}", args, min(budget, int(remaining())-30))
                if code == 0:
                    print("SEALED", role, flush=True)
                    break
                failed = c / f"{role}-{attempt}"
                comp=failed / "completion.json"
                worker.require(attempt=="attempt-01" and comp.is_file()
                               and worker.read(comp)["status"]=="DEFERRED"
                               and not (failed/"steps.jsonl").exists(), "Arm failed after dispatch or exhausted retry")
        compare(c,expected)
    except (ValueError,OSError,RuntimeError,KeyError) as exc:
        output(c/"pair-incomplete.json",dict(status="INCOMPLETE",manifest_sha256=expected,
                                           continuous_sealed=(c/"continuous-sealed.json").exists(),
                                           resumed_sealed=(c/"resumed-sealed.json").exists(),reason=str(exc)))
        raise


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign",type=Path)
    parser.add_argument("--manifest-sha256",required=True)
    parser.add_argument("--deadline-utc",required=True)
    args=parser.parse_args()
    main(args.campaign.absolute(),args.manifest_sha256,datetime.fromisoformat(args.deadline_utc))
