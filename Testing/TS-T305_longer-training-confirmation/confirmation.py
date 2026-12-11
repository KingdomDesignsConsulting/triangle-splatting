"""Freeze and run the registered TS-T305 confirmation campaign."""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import itertools
import json
import os
from pathlib import Path
import random
import re
import shutil
import signal
import subprocess
import sys
import time

from score_campaign import expected_order
from launch_campaign import RESUME, SPLIT, private_input
from window import CHECKPOINT_SHA, END, replay, training_refill
from validate_campaign import checked_path, digest, read, require, stamp

EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]
PILOT = ROOT / "Testing/TS-T302_continued-training-equivalence/campaign-launcher-pilot-20261210"
PILOT_SHA = "9d1826e81f055b987874c307162e56740ea5d8ca600e65a24a698346d3bc4ee7"
MODULES = ("launch_campaign.py", "validate_campaign.py", "evaluate_campaign.py", "score_campaign.py",
           "confirmation.py", "window.py")
ROLES = ("primary", "variability", "candidate")
FREE_FLOOR = 16 * 1024**3


def output_json(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, allow_nan=False, indent=2)
        stream.write("\n")


def schedule(seed):
    primary, variability, candidate = ROLES
    rng = random.Random(seed)
    first = ROLES if rng.randrange(2) == 0 else (variability, primary, candidate)
    orders = list(itertools.permutations(ROLES)) * 2
    orders.extend(first[i:] + first[:i] for i in range(3))
    orders.append((first[0], first[2], first[1]))
    rng.shuffle(orders)
    blocks, runs = [], []
    for index, order in enumerate(orders, 1):
        block = {role: f"run-b{index:02d}-{role}" for role in ROLES}
        block["run_order"] = [block[role] for role in order]
        blocks.append(block)
        runs.extend({"id": block[role], "arm": "simd" if role == candidate else "original"} for role in order)
    require(expected_order(blocks) == [run["id"] for run in runs], "Invalid balanced schedule")
    require(all(sum(order.index(candidate) < order.index(role) for order in orders) == 8
                for role in (primary, variability)), "Candidate precedence is not 8/8")
    return blocks, runs


def freeze(campaign, seed):
    require(campaign.parent == EXP and campaign.resolve() == campaign
            and re.fullmatch(r"campaign-[a-z0-9-]{8,64}", campaign.name), "Invalid campaign location")
    require(EXP.name.startswith("TS-T305_") and read(EXP / "experiment.json")["id"] == "TS-T305",
            "Register the physical TS-T305 directory first")
    manifest = read(PILOT / "campaign.json")
    require(digest(PILOT / "campaign.json") == PILOT_SHA, "Frozen pilot changed")
    import torch
    cp = private_input(RESUME)
    require(digest(cp) == CHECKPOINT_SHA == read(cp.with_suffix(".json"))["sha256"], "Starting checkpoint differs")
    require(digest(private_input(SPLIT)) == manifest["inputs"]["split"], "Frozen split changed")
    state = torch.load(cp, map_location="cpu", weights_only=True)
    manifest["steps"] = replay(state, training_refill(read(private_input(SPLIT))))
    prior = PILOT / "run-original" / "protocol.json"
    require(digest(prior) == manifest["inputs"]["training_protocol"], "Historical protocol differs")
    protocol = read(prior)
    require((json.dumps(protocol, ensure_ascii=True, allow_nan=False, indent=2) + "\n").encode()
            == prior.read_bytes(), "Historical protocol serialization contract changed")
    require(state["binding"] == protocol["binding"], "Private training bindings are incompatible")
    protocol.update(resume_sha256=CHECKPOINT_SHA, until=END, checkpoint_steps=[END])
    protocol_bytes = (json.dumps(protocol, ensure_ascii=True, allow_nan=False, indent=2) + "\n").encode()
    manifest["inputs"].update(checkpoint=CHECKPOINT_SHA, training_protocol=hashlib.sha256(protocol_bytes).hexdigest())
    cameras = checked_path(PILOT / "development_cameras.json").read_bytes()
    require(hashlib.sha256(cameras).hexdigest() == manifest["evaluation"]["camera_manifest_sha256"],
            "Pilot camera manifest changed")
    blocks, runs = schedule(seed)
    hashes = {name: digest(checked_path(EXP / name)) for name in MODULES}
    manifest.update(experiment_id="TS-T305", campaign_id=campaign.name,
                    frozen_utc=datetime.now(timezone.utc).isoformat(), runs=runs,
                    confirmation=dict(seed=seed, denominators=[16, 48], source_hashes=hashes,
                                      mean_margin_db=-0.01, camera_floor_db=-0.05, required_wins=12,
                                      retry="once after documented pre-GPU deferral in the same slot"))
    manifest["inputs"]["runner"] = hashes["launch_campaign.py"]
    manifest["evaluation"].update(blocks=blocks, evaluator_sha256=hashes["evaluate_campaign.py"])
    campaign.mkdir()
    for name in ("cache", "attempts", "logs", "calm"):
        (campaign / name).mkdir()
    with (campaign / "development_cameras.json").open("xb") as f:
        f.write(cameras)
    path = campaign / "campaign.json"
    output_json(path, manifest)
    return digest(path)


def invoke(campaign, log, args, timeout):
    with (campaign / "logs" / log).open("x") as out, subprocess.Popen(
            [sys.executable, "-B", *args], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT,
            start_new_session=True) as child:
        try:
            return child.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid, signal.SIGTERM)
            try:
                child.wait(timeout=20)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()
            raise RuntimeError(f"Owned subprocess exceeded time budget: {log}") from None


def execute(campaign, expected_sha, deadline):
    manifest_path = checked_path(campaign / "campaign.json")
    require(digest(manifest_path) == expected_sha, "Wrong frozen manifest")
    manifest = read(manifest_path)
    plan = manifest["confirmation"]
    order = [run["id"] for run in manifest["runs"]]
    require(manifest["experiment_id"] == "TS-T305" and manifest["campaign_id"] == campaign.name
            and plan["denominators"] == [16, 48] and plan["required_wins"] == 12
            and plan["mean_margin_db"] == -.01 and plan["camera_floor_db"] == -.05
            and expected_order(manifest["evaluation"]["blocks"]) == order
            and len(order) == len(set(order)) == 48, "Unexpected confirmation protocol")
    require(all(not (campaign / name).exists() for name in order), "Use a fresh confirmation")
    require(shutil.disk_usage(campaign).free >= FREE_FLOOR, "Insufficient free space for confirmation")
    def verify_sources():
        require(set(plan["source_hashes"]) == set(MODULES) and all(
            digest(checked_path(EXP / name)) == plan["source_hashes"][name] for name in MODULES),
            "Frozen confirmation tool has changed")
    verify_sources()
    for key in ("TMPDIR", "TMP", "TEMP", "MPLCONFIGDIR", "XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX"):
        os.environ[key] = str(campaign / "cache")
    mon = ROOT / "diagnostics/metal_native_child_sort_v1"
    require(mon.resolve() == mon, "Monitor escaped checkout")
    sys.path.insert(0, str(mon))
    from monitor import sample

    def time_left():
        return (deadline - datetime.now(timezone.utc)).total_seconds()

    calm, last_sample, records = None, None, 0

    def refresh():
        nonlocal calm, last_sample, records
        while time_left() >= 240:
            records += 1
            out = campaign / "calm" / f"window-{records:02d}.json"
            rows = []
            for i in range(4):
                if i:
                    time.sleep(30)
                row = sample()
                rows.append(row)
                if row["percent"] >= 30:
                    output_json(out, dict(status="DEFERRED", samples=rows))
                    print(f"GPU busy at {row['percent']}%; waiting on slot", flush=True)
                    break
            else:
                output_json(out, dict(method="ioreg AGXAccelerator Device Utilization %", samples=rows))
                calm, last_sample = out, stamp(rows[-1]["utc"])
                print("GPU readiness:", [row["percent"] for row in rows], flush=True)
                return
            time.sleep(60)
        raise ValueError("Insufficient time for another readiness window")

    relative = EXP.relative_to(ROOT)
    completed = 0
    try:
        for name in order:
            require(time_left() >= 240 and shutil.disk_usage(campaign).free >= 5 * 1024**3,
                    "Remaining wall-time or storage budget exhausted")
            verify_sources()
            if last_sample is None or datetime.now(timezone.utc) - last_sample > timedelta(seconds=180):
                refresh()
            for attempt in (1, 2):
                attempt_id = f"attempt-{attempt:02d}"
                args = ["Testing/run.py", str(relative / "launch_campaign.py"), str(campaign),
                        "--manifest-sha256", expected_sha, "--run-id", name, "--attempt-id", attempt_id,
                        "--stability", str(calm)]
                budget = min(215, int(time_left()) - 25)
                require(budget >= 155, "Insufficient time for this training arm")
                status = invoke(campaign, f"{name}-{attempt_id}.log", args, budget)
                if status == 0:
                    receipt = read(campaign / name / "receipt.json")
                    require(receipt["run_id"] == name and receipt["campaign_sha256"] == expected_sha,
                            "Published completion receipt mismatch")
                    break
                prior = campaign / "attempts" / f"{name}--{attempt_id}"
                require(attempt == 1 and (prior / "completion.json").is_file()
                        and read(prior / "completion.json")["status"] == "DEFERRED"
                        and not (prior / "steps.jsonl").exists(), f"Arm failed after launch or exhausted retry: {name}")
                refresh()
            completed += 1
            print(f"SEALED {completed:02d}/48 {name}", flush=True)
        verify_sources()
        verify = [str(EXP / "validate_campaign.py"), str(campaign), "--manifest-sha256", expected_sha]
        require(invoke(campaign, "validation.log", verify, 120) == 0, "Full receipt validation failed")
        refresh()
        args = ["Testing/run.py", str(relative / "evaluate_campaign.py"), str(campaign),
                "--manifest-sha256", expected_sha, "--evaluation-id", "eval-confirmation", "--stability", str(calm)]
        for number in range(1, 4):
            evaluation_id = f"eval-confirmation-{number:02d}"
            args[-3] = evaluation_id
            elapsed_budget = min(300, int(time_left()) - 25)
            require(elapsed_budget >= 90, "Insufficient time for evaluation")
            status = invoke(campaign, f"evaluation-{number:02d}.log", args, elapsed_budget)
            if status == 0:
                break
            output = campaign / evaluation_id
            require(number < 3 and (output / "completion.json").is_file()
                    and read(output / "completion.json")["status"] == "DEFERRED"
                    and not (output / "evaluation.json").exists(),
                    "Evaluation failed after launch or exhausted readiness retries")
            refresh()
            args[-1] = str(calm)
        args = [str(EXP / "score_campaign.py"), str(campaign), "--manifest-sha256", expected_sha,
                "--evaluation-id", evaluation_id]
        require(invoke(campaign, "score.json", args, 150) == 0, "Scoring failed")
        output_json(campaign / "controller-result.json",
                    dict(status="SCORED", completed=completed, manifest_sha256=expected_sha, evaluation_id=evaluation_id))
        score = read(campaign / "logs/score.json")
        print({key: score[key] for key in ("wins", "needed", "lowest_observed_camera_delta_db", "passes_screen")},
              flush=True)
    except (OSError, RuntimeError, ValueError, KeyError) as exc:
        output_json(campaign / "controller-result.json",
                    dict(status="INCOMPLETE", completed=completed, manifest_sha256=expected_sha, reason=str(exc)))
        raise


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("freeze", "run"))
    cli.add_argument("campaign", type=Path)
    cli.add_argument("--seed", type=int, default=30520261210)
    cli.add_argument("--manifest-sha256")
    cli.add_argument("--deadline-utc")
    a = cli.parse_args()
    campaign = a.campaign.absolute()
    require(campaign.parent == EXP and campaign.resolve() == campaign, "Campaign escaped registered directory")
    if a.mode == "freeze":
        print(freeze(campaign, a.seed))
    else:
        execute(campaign, a.manifest_sha256, stamp(a.deadline_utc))
