"""Continue the sealed TS-T303 campaign after its pre-launch GPU interruption."""
import argparse
from datetime import datetime, timedelta, timezone
import fcntl
import os
from pathlib import Path
import re
import shutil
import sys
import time

import confirmation as original
from score_campaign import expected_order
from validate_campaign import FILE_NAMES, checked_path, digest, gate_times, read, require, stamp


CAMPAIGN = original.EXP / "campaign-confirmation-20261210"
FROZEN_SHA = "d0ddd2f419221a7bfe4aff2465d30c3e082b7d8342dd5c56ebc359e047a4559c"


def frozen_state():
    checked_path(CAMPAIGN, directory=True)
    manifest = read(CAMPAIGN / "campaign.json")
    require(digest(CAMPAIGN / "campaign.json") == FROZEN_SHA, "Frozen manifest changed")
    require(manifest["campaign_id"] == CAMPAIGN.name and manifest["experiment_id"] == "TS-T303",
            "Campaign identity changed")
    hashes = manifest["confirmation"]["source_hashes"]
    require(set(hashes) == set(original.MODULES)
            and all(digest(checked_path(original.EXP / name)) == pin for name, pin in hashes.items()),
            "Frozen tools changed")
    order = [row["id"] for row in manifest["runs"]]
    require(order == expected_order(manifest["evaluation"]["blocks"]), "Frozen order changed")
    prior = read(CAMPAIGN / "controller-result.json")
    require(prior == dict(status="INCOMPLETE", completed=9, manifest_sha256=FROZEN_SHA,
                          reason="Spaced GPU check encountered contention"), "Unexpected stop state")
    paused = read(CAMPAIGN / "calm/window-02.json")
    require(paused["status"] == "DEFERRED" and paused["samples"][-1]["percent"] >= 30,
            "No documented spaced readiness deferral")
    require({p.name for p in CAMPAIGN.glob("run-*")} == set(order[:9])
            and {p.name for p in (CAMPAIGN / "logs").iterdir()} ==
            {f"{name}-attempt-01.log" for name in order[:9]}
            and not any((CAMPAIGN / "attempts").iterdir()), "Completed prefix or attempt census differs")
    require(not (CAMPAIGN / "eval-confirmation").exists(), "Evaluation already started")
    last = stamp(manifest["frozen_utc"])
    for spec in manifest["runs"][:9]:
        d = checked_path(CAMPAIGN / spec["id"], directory=True)
        r = read(d / "receipt.json")
        b = "simd_candidate" if spec["arm"] == "simd" else "original_engine"
        require(r["campaign_sha256"] == FROZEN_SHA and r["run_id"] == spec["id"] and r["arm"] == spec["arm"]
                and r["builder_sha256"] == manifest["inputs"][b] and r["inputs"] == manifest["inputs"],
                "Original-prefix receipt differs")
        require(last <= stamp(r["started_utc"]) < stamp(r["finished_utc"]), "Original prefix order changed")
        last = stamp(r["finished_utc"])
        require(set(r["sha256"]) == {*FILE_NAMES, "resume_2510.json", "resume_2510.pt"}
                and all(digest(checked_path(d / name)) == pin for name, pin in r["sha256"].items()),
                "Original-prefix checkpoint or evidence differs")
        require(read(d / "completion.json")["status"] == "PASSED" and read(d / "summary.json")["status"] == "PASS",
                "Original-prefix arm failed")
    require(last < stamp(paused["samples"][-1]["utc"]), "Deferral did not follow the completed prefix")
    return order


def continue_campaign(deadline):
    result = CAMPAIGN / "continuation-result-01.json"
    require(not result.exists(), "A continuation result is already sealed")
    order = frozen_state()
    allow = lambda: (deadline - datetime.now(timezone.utc)).total_seconds()
    require(allow() >= 900 and shutil.disk_usage(CAMPAIGN).free >= original.FREE_FLOOR,
            "Insufficient time or storage for continuation")
    for k in ("TMPDIR", "TMP", "TEMP", "MPLCONFIGDIR", "XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX"):
        os.environ[k] = str(CAMPAIGN / "cache")
    sys.path.insert(0, str(original.ROOT / "diagnostics/metal_native_child_sort_v1"))
    from monitor import sample

    windows = 0

    def fresh():
        nonlocal windows
        while allow() >= 180:
            windows += 1
            out = CAMPAIGN / "calm" / f"resume-01-window-{windows:02d}.json"
            rows = []
            for i in range(4):
                if i:
                    time.sleep(30)
                row = sample()
                rows.append(row)
                if row["percent"] >= 30:
                    original.output_json(out, dict(status="DEFERRED", samples=rows))
                    print(f"GPU busy at {row['percent']}%, retaining all sealed arms", flush=True)
                    break
            else:
                original.output_json(out, dict(method="ioreg AGXAccelerator Device Utilization %", samples=rows))
                print("GPU readiness:", [row["percent"] for row in rows], flush=True)
                return out, stamp(rows[-1]["utc"])
            time.sleep(60)
        raise ValueError("Insufficient time for a fresh GPU readiness window")

    sealed = 9
    calm, last = None, None
    rel = original.EXP.relative_to(original.ROOT)

    def invoke(name, args, cap):
        timeout = min(cap, int(allow()) - 25)
        require(timeout >= 30, "Insufficient time for the next owned process")
        return original.invoke(CAMPAIGN, name, args, timeout)

    try:
        for name in order[9:]:
            require(allow() >= 260 and shutil.disk_usage(CAMPAIGN).free >= 5 * 1024**3,
                    "Time or space budget exhausted")
            if last is None or datetime.now(timezone.utc) - last > timedelta(seconds=180):
                calm, last = fresh()
            for attempt_id in ("attempt-01", "attempt-02"):
                args = ["Testing/run.py", str(rel / "launch_campaign.py"), str(CAMPAIGN),
                        "--manifest-sha256", FROZEN_SHA, "--run-id", name, "--attempt-id", attempt_id,
                        "--stability", str(calm)]
                status = invoke(f"{name}-{attempt_id}.log", args, 215)
                if status == 0:
                    receipt = read(CAMPAIGN / name / "receipt.json")
                    require(receipt["run_id"] == name and receipt["campaign_sha256"] == FROZEN_SHA,
                            "Continuation completion receipt mismatch")
                    break
                failed = CAMPAIGN / "attempts" / f"{name}--{attempt_id}"
                require(attempt_id == "attempt-01" and (failed / "completion.json").is_file()
                        and read(failed / "completion.json")["status"] == "DEFERRED"
                        and not (failed / "steps.jsonl").exists(), f"Arm failed or exhausted retry: {name}")
                calm, last = fresh()
            sealed += 1
            print(f"SEALED {sealed:02d}/48 {name}", flush=True)
        args = [str(original.EXP / "validate_campaign.py"), str(CAMPAIGN), "--manifest-sha256", FROZEN_SHA]
        require(invoke("validation.log", args, 120) == 0, "Full original receipt validation failed")
        calm, _ = fresh()
        args = ["Testing/run.py", str(rel / "evaluate_campaign.py"), str(CAMPAIGN), "--manifest-sha256",
                FROZEN_SHA, "--evaluation-id", "eval-confirmation", "--stability", str(calm)]
        require(invoke("evaluation.log", args, 300) == 0, "Original evaluator failed")
        args = [str(original.EXP / "score_campaign.py"), str(CAMPAIGN), "--manifest-sha256", FROZEN_SHA,
                "--evaluation-id", "eval-confirmation"]
        require(invoke("score.json", args, 150) == 0, "Original scorer failed")
        original.output_json(result, dict(status="SCORED", completed=sealed, manifest_sha256=FROZEN_SHA))
        score = read(CAMPAIGN / "logs/score.json")
        print({k: score[k] for k in ("wins", "needed", "lowest_observed_camera_delta_db", "passes_screen")})
    except (OSError, RuntimeError, ValueError, KeyError) as exc:
        original.output_json(result, dict(status="INCOMPLETE", completed=sealed,
                                         manifest_sha256=FROZEN_SHA, reason=str(exc)))
        raise


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--deadline-utc")
    cli.add_argument("--preflight", action="store_true")
    args = cli.parse_args()
    if args.preflight:
        order = frozen_state()
        print(f"Verified three completed blocks; next frozen slot {order[9]}")
    else:
        lock = CAMPAIGN / "continuation.lock"
        require(lock.resolve() == lock and not lock.is_symlink(), "Aliased continuation lock")
        with lock.open("a") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
            continue_campaign(stamp(args.deadline_utc))
