"""Complete evaluation for 48 sealed TS-T303 slots after a pre-render GPU deferral."""
import argparse
from datetime import datetime, timezone
import fcntl
import os
from pathlib import Path
import sys
import time

import confirmation as original
from validate_campaign import checked_path, digest, gate_times, read, require, stamp

CAMPAIGN = original.EXP / "campaign-confirmation-20261210"
PIN = "d0ddd2f419221a7bfe4aff2465d30c3e082b7d8342dd5c56ebc359e047a4559c"


def preflight():
    checked_path(CAMPAIGN, directory=True)
    manifest = read(CAMPAIGN / "campaign.json")
    require(digest(CAMPAIGN / "campaign.json") == PIN, "Frozen manifest changed")
    hashes = manifest["confirmation"]["source_hashes"]
    require(set(hashes) == set(original.MODULES) and all(
        digest(checked_path(original.EXP / name)) == pin for name, pin in hashes.items()), "Frozen tools changed")
    status = read(CAMPAIGN / "continuation-result-01.json")
    prior = checked_path(CAMPAIGN / "eval-confirmation", directory=True)
    completion = read(prior / "completion.json")
    fast = read(prior / "gpu_gate.json")
    require(status == dict(status="INCOMPLETE", completed=48, manifest_sha256=PIN,
                           reason="Original evaluator failed")
            and completion["status"] == "DEFERRED" and not fast["passed"]
            and len(fast["samples"]) == 40 and not (prior / "evaluation.json").exists()
            and not (CAMPAIGN / "logs/score.json").exists(),
            "Recovery requires a recorded pre-render evaluator deferral")
    validation = read(CAMPAIGN / "logs/validation.log")
    require(validation["campaign_sha256"] == PIN and len(validation["runs"]) == 48
            and [r["id"] for r in validation["runs"]] == [r["id"] for r in manifest["runs"]],
            "Prior validation does not match all 48 frozen slots")


def finish(deadline):
    preflight()
    result = CAMPAIGN / "evaluation-recovery-result.json"
    require(not result.exists(), "The evaluator recovery already has a result")
    for key in ("TMPDIR", "TMP", "TEMP", "MPLCONFIGDIR", "XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX"):
        os.environ[key] = str(CAMPAIGN / "cache")
    sys.path.insert(0, str(original.ROOT / "diagnostics/metal_native_child_sort_v1"))
    from monitor import sample

    def seconds_left():
        return (deadline - datetime.now(timezone.utc)).total_seconds()

    def invoke(name, args, cap):
        timeout = min(cap, int(seconds_left()) - 25)
        require(timeout >= 45, "Time limit reached before evaluation work")
        return original.invoke(CAMPAIGN, name, args, timeout)

    readiness = 0

    def take_readiness():
        nonlocal readiness
        while seconds_left() >= 420:
            readiness += 1
            path = CAMPAIGN / "calm" / f"evaluator-recovery-window-{readiness:02d}.json"
            rows = []
            for i in range(4):
                if i:
                    time.sleep(30)
                row = sample()
                rows.append(row)
                if row["percent"] >= 30:
                    original.output_json(path, dict(status="DEFERRED", samples=rows))
                    print(f"Evaluation waits: GPU was {row['percent']}%", flush=True)
                    break
            else:
                original.output_json(path, dict(method="ioreg AGXAccelerator Device Utilization %", samples=rows))
                gate_times(read(path), 4, 30, 4)
                print("Evaluation readiness:", [r["percent"] for r in rows], flush=True)
                return path
            time.sleep(60)
        raise ValueError("Insufficient time for another readiness and evaluation window")

    try:
        for index in range(2, 5):
            attempt = f"eval-confirmation-{index:02d}"
            calm = take_readiness()
            path = original.EXP.relative_to(original.ROOT) / "evaluate_campaign.py"
            args = ["Testing/run.py", str(path), str(CAMPAIGN), "--manifest-sha256", PIN,
                    "--evaluation-id", attempt, "--stability", str(calm)]
            rc = invoke(f"evaluation-{index:02d}.log", args, 300)
            out = checked_path(CAMPAIGN / attempt, directory=True)
            completion = read(out / "completion.json")
            if rc == 0:
                require(completion["status"] == "PASSED" and (out / "evaluation.json").is_file(),
                        "Evaluator exited before sealing a result")
                break
            require(completion["status"] == "DEFERRED" and not (out / "evaluation.json").exists(),
                    "Evaluator failed after passing readiness")
            print("Immediate readiness deferred; sealed training runs preserved", flush=True)
        else:
            raise ValueError("Evaluation readiness attempts exhausted")
        args = [str(original.EXP / "score_campaign.py"), str(CAMPAIGN), "--manifest-sha256", PIN,
                "--evaluation-id", attempt]
        require(invoke("score.json", args, 150) == 0, "Original scorer failed")
        original.output_json(result, dict(status="SCORED", completed=48, manifest_sha256=PIN, evaluation_id=attempt))
        score = read(CAMPAIGN / "logs/score.json")
        print({k: score[k] for k in ("wins", "needed", "lowest_observed_camera_delta_db", "passes_screen")})
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        original.output_json(result, dict(status="INCOMPLETE", completed=48, manifest_sha256=PIN, reason=str(exc)))
        raise


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--deadline-utc")
    cli.add_argument("--preflight", action="store_true")
    args = cli.parse_args()
    if args.preflight:
        preflight()
        print("48 sealed slots; evaluator pre-render deferral verified")
    else:
        path = CAMPAIGN / "continuation.lock"
        require(path.resolve() == path and not path.is_symlink(), "Aliased campaign lock")
        with path.open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            finish(stamp(args.deadline_utc))
