"""TS-T307 controlled original-renderer replay of a live post-prune boundary."""
import argparse
from contextlib import nullcontext
from datetime import datetime, timedelta, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from unittest.mock import patch

EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]
TESTING = ROOT / "Testing"
PREVIOUS = TESTING / "TS-T306_live-prune-resume"
EVAL = TESTING / "TS-T305_longer-training-confirmation"
BASE_CAMPAIGN = PREVIOUS / "campaign-prune-resume-20261211/campaign.json"
BASE_SHA = "50777da9ec42e222dfb1c3021ecd64f9bdb36677378b8abbedd93ee5e2138e9b"
DEV_INPUT = EVAL / "campaign-longer-20261210/development_cameras.json"
DEV_SHA = "75433d51d52fce36ff871c7fb99d5f3fd463b4e67570f1910120879b8bc39d60"
ORDER = (
    ("continuous", "legacy-a", "legacy-b", "atomic-resumed"),
    ("continuous", "atomic-resumed", "legacy-b", "legacy-a"),
    ("continuous", "legacy-b", "atomic-resumed", "legacy-a"),
)
RENDER_RUNTIME = (
    "Testing/dec07-expanded-simd/expanded_parity.py",
    "Production/scene/cameras.py",
    "Production/scene/colmap_loader.py",
    "Production/utils/general_utils.py",
    "Production/utils/graphics_utils.py",
)
WATCH_PATTERN = re.compile(r"(splat[-_ ]apple|splatapple)", re.I)
WORK_PATTERN = re.compile(r"(^|\s)(\S*/)?(python[\d.]*|swift|(?:splat|ts)[-_]?\w*)(\s|$)|\b(train|benchmark|recon|render|qualif)\w*\b", re.I)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def physical(path):
    path = path.resolve(strict=True)
    require(path.is_relative_to(ROOT), "Input outside verified project")
    return path


def sha(path):
    with physical(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(physical(path).read_bytes())


def emit(path, data):
    with path.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, allow_nan=False)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())


def dependencies():
    for folder in (PREVIOUS, ROOT / "diagnostics/dec04_heldout",
                   ROOT / "diagnostics/metal_native_child_sort_v1",
                   ROOT / "diagnostics/metal_contributor_trace_v1"):
        sys.path.insert(0, str(physical(folder)))


def freeze(campaign):
    require(read(EXP / "experiment.json")["id"] == "TS-T307", "Experiment registration missing")
    require(sha(BASE_CAMPAIGN) == BASE_SHA and sha(DEV_INPUT) == DEV_SHA, "Prior fixture digest changed")
    previous = read(BASE_CAMPAIGN)
    pinned = {ROOT / k: v for k, v in previous["runtime"].items()}
    pinned.update({PREVIOUS / k: v for k, v in previous["experiment_scripts"].items()})
    require(all(sha(p) == value for p, value in pinned.items()), "TS-T306 runtime no longer matches")
    for name in RENDER_RUNTIME:
        path = ROOT / name
        pinned[path] = sha(path)
    for path in (Path(__file__).resolve(), EXP / "atomic_generation.py", EXP / "score_campaign.py",
                 EVAL / "evaluate_campaign.py", EXP / "PROTOCOL.md", EXP / "experiment.json"):
        pinned[path] = sha(path)
    dependencies()
    import prune_resume as worker
    require(sha(worker.RESUME) == worker.START_SHA and sha(worker.SPLIT) == worker.SPLIT_SHA,
            "Protected training fixture changed")
    dev = read(DEV_INPUT)
    split = read(worker.SPLIT)["images"]
    train = {Path(row["name"]).stem: row for row in split if row["split"] == "train"}
    require(len(train) == 255 and sum(row["split"] == "final" for row in split) == 37,
            "Camera split changed")
    require(len(dev) == 3 and len({row["id"] for row in dev}) == 3, "Unexpected development camera count")
    for row in dev:
        image = train[row["id"]]
        require(row["image_sha256"] == image["sha256"]
                and sha(worker.DATASET / "images_2" / image["name"]) == image["sha256"],
                "Development image mismatch")
    campaign.mkdir()
    for name in ("logs", "calm", "cache"):
        (campaign / name).mkdir()
    (campaign / "development_cameras.json").write_bytes(DEV_INPUT.read_bytes())
    blocks = []
    for i, roles in enumerate(ORDER, 1):
        dirname = f"block-{i:02d}"
        block = campaign / dirname
        block.mkdir()
        emit(block / "campaign.json", previous | {"campaign": dirname})
        blocks.append({"name": dirname, "sha256": sha(block / "campaign.json"), "roles": roles})
    emit(campaign / "campaign.json", {
        "schema": 1, "id": "TS-T307", "frozen_utc": datetime.now(timezone.utc).isoformat(),
        "nominal_iterations": 3000, "boundary": 2000, "endpoint": 2061, "blocks": blocks,
        "previous_campaign_sha256": BASE_SHA, "development_cameras_sha256": DEV_SHA,
        "train_source_sha256": worker.START_SHA, "engine_sha256": worker.ENGINE_SHA,
        "split_sha256": worker.SPLIT_SHA,
        "inputs": {str(path.relative_to(ROOT)): value for path, value in pinned.items()},
        "screen": {"strict_mean_psnr_floor_db": -0.01, "inclusive_camera_psnr_floor_db": -0.05},
    })
    print(sha(campaign / "campaign.json"), flush=True)


def validate(campaign, expected):
    require(sha(campaign / "campaign.json") == expected, "Frozen campaign digest mismatch")
    cfg = read(campaign / "campaign.json")
    require(cfg["id"] == "TS-T307" and cfg["development_cameras_sha256"] == DEV_SHA
            and sha(campaign / "development_cameras.json") == DEV_SHA, "Wrong campaign identity")
    require(all(sha(ROOT / path) == value for path, value in cfg["inputs"].items()),
            "Frozen source changed")
    return cfg


def splat_apple_active():
    rows = subprocess.check_output(["/bin/ps", "-axo", "pid=,command="], text=True)
    for row in rows.splitlines():
        _, _, command = row.strip().partition(" ")
        if WATCH_PATTERN.search(command) and WORK_PATTERN.search(command):
            return True
    return False


def observe(campaign, deadline, stem, seconds_available):
    from monitor import sample
    window = 0
    while time.time() + 100 + seconds_available < deadline:
        window += 1
        rows = []
        for i in range(4):
            if i:
                time.sleep(30)
            row = sample()
            row["splat_apple_activity"] = splat_apple_active()
            rows.append(row)
            if row["percent"] >= 30 or row["splat_apple_activity"]:
                break
        calm = len(rows) == 4 and not rows[-1]["splat_apple_activity"] and rows[-1]["percent"] < 30
        evidence = campaign / "calm" / f"{stem}-window-{window:03d}.json"
        emit(evidence, {"samples": rows, "status": "CALM" if calm else "DEFERRED"})
        print(stem, "CALM" if calm else "DEFERRED", [r["percent"] for r in rows], flush=True)
        if calm:
            return evidence
        time.sleep(45)
    raise TimeoutError("No usable calm window remains before the campaign deadline")


def launch(campaign, expected, deadline, stem, args, budget):
    prior = list((campaign / "logs").glob(f"{stem}-attempt-*.log"))
    start = max((int(path.stem.rsplit("-", 1)[1]) for path in prior), default=0) + 1
    for attempt in range(start, start + 3):
        calm = observe(campaign, deadline, f"{stem}-attempt-{attempt}", budget)
        wait_until = min(deadline, time.time() + budget)
        with (campaign / "logs" / f"{stem}-attempt-{attempt}.log").open("x") as log:
            cmd = [sys.executable, "-B", str(ROOT / "Testing/run.py"), str(Path(__file__).resolve()),
                   args[0], str(campaign), "--manifest-sha256", expected,
                   "--calm", str(calm), "--attempt", str(attempt), *args[1:]]
            with subprocess.Popen(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                  start_new_session=True) as child:
                while True:
                    try:
                        code = child.wait(timeout=5)
                        break
                    except subprocess.TimeoutExpired:
                        if time.time() < wait_until and not splat_apple_active():
                            continue
                        os.killpg(child.pid, signal.SIGTERM)
                        try:
                            child.wait(timeout=20)
                        except subprocess.TimeoutExpired:
                            os.killpg(child.pid, signal.SIGKILL)
                            child.wait()
                        code = 75
                        break
        if code == 0:
            print(stem, "SEALED", flush=True)
            return
        if code != 75:
            raise RuntimeError(f"{stem} worker exited {code}; inspect its preserved log")
        print(stem, "DEFERRED; partial attempt preserved", flush=True)
    raise TimeoutError(f"{stem} exhausted its contention retries")


def run_arm(campaign, cfg, block_name, role, attempt, calm):
    from atomic_generation import publish, verify_exact
    from monitor import Deferred
    import prune_resume as worker
    import train_run

    spec = next(item for item in cfg["blocks"] if item["name"] == block_name)
    require(role in spec["roles"], "Unknown arm")
    block = campaign / block_name
    require(sha(block / "campaign.json") == spec["sha256"], "Block manifest digest changed")
    require(not (block / f"{role}-sealed.json").exists(), "Arm already sealed")
    if splat_apple_active():
        return 75
    metadata = {"source_sha256": cfg["train_source_sha256"], "campaign_sha256": spec["sha256"]}
    legacy_save = train_run.save_checkpoint

    def checkpoint_save(path, model, step, cameras, state, binding, *, resumable=True):
        if step != cfg["boundary"] or not resumable:
            return legacy_save(path, model, step, cameras, state, binding, resumable=resumable)
        generations = path.parent / "generations"
        generations.mkdir()
        seal = publish(generations, step, binding=metadata, payload_name=path.name,
                       writer=lambda staged: legacy_save(staged, model, step, cameras, state, binding))
        path.symlink_to(seal.payload.relative_to(path.parent))
        path.with_suffix(".json").symlink_to(seal.sidecar.relative_to(path.parent))
        emit(path.parent / "generation-seal.json",
             {"manifest_sha256": seal.manifest_sha256, "payload_sha256": seal.payload_sha256})

    if role == "atomic-resumed":
        continuous = read(block / "continuous-sealed.json")
        source_dir = block / continuous["output"]
        receipt = read(source_dir / "generation-seal.json")
        seal = verify_exact(source_dir / "generations", cfg["boundary"], binding=metadata,
                            manifest_sha256=receipt["manifest_sha256"])
        require(seal.payload_sha256 == receipt["payload_sha256"] == continuous["boundary_sha256"]
                and physical(source_dir / "resume_2000.pt") == seal.payload,
                "Verified atomic generation differs from the legacy restore source")
    wrapper = patch.object(train_run, "save_checkpoint", checkpoint_save) if role == "continuous" else nullcontext()
    try:
        with wrapper:
            worker.arm(block, spec["sha256"], role, f"attempt-{attempt:02d}", calm)
    except Deferred:
        return 75
    return 0


def checkpoint_path(block, seal):
    return block / seal["output"] / "resume_2061.pt"


def evaluate(campaign, cfg, expected, attempt, calm):
    import torch
    from monitor import Deferred, NativeRun, qualified_gpu
    from native import verify_engine
    import prune_resume as worker

    sys.path.insert(0, str(EVAL))
    from evaluate_campaign import evaluate as evaluate_psnr
    sys.path.insert(0, str(physical(TESTING / "dec07-expanded-simd")))
    from expanded_parity import heldout
    os.environ.update(TRIANGLE_METAL_TRAIN="1", TRIANGLE_METAL_TILELIST="1",
                      TRIANGLE_METAL_TILELIST_SIMD_BACKWARD="1", TRIANGLE_METAL_TILELIST_BACKWARD="0",
                      TRIANGLE_METAL_SAVEDSTATE_BACKWARD="0", TRIANGLE_PROFILE="0", TRIANGLE_PROFILE_DEEP="0")
    from triangle_renderer import render

    require(verify_engine() == cfg["engine_sha256"], "Unexpected evaluation engine")
    dev = read(campaign / "development_cameras.json")
    split = {Path(x["name"]).stem: x["name"] for x in read(worker.SPLIT)["images"] if x["split"] == "train"}
    require(all(sha(worker.DATASET / "images_2" / split[row["id"]]) == row["image_sha256"] for row in dev),
            "Development images changed")
    if splat_apple_active():
        return 75
    destination = campaign / f"evaluation-attempt-{attempt:02d}"
    try:
        with NativeRun(destination) as output:
            qualified_gpu(output.path, calm)
            model, pipe, background, cameras = heldout(torch)
            pipe.depth_ratio = 1.0
            require([(c.image_name, c.image_width, c.image_height) for c in cameras] ==
                    [(r["id"], r["width"], r["height"]) for r in dev], "Unexpected live cameras")
            blocks = []
            repeat = None
            for spec in cfg["blocks"]:
                block = campaign / spec["name"]
                runs = {}
                for role in spec["roles"]:
                    seal = read(block / f"{role}-sealed.json")
                    require(seal["manifest_sha256"] == spec["sha256"] and seal["role"] == role,
                            "Run seal belongs to a different identity")
                    _, state = worker.checkpoint(torch, checkpoint_path(block, seal), seal["final_sha256"])
                    require(state["iteration"] == cfg["endpoint"]
                            and state["binding"]["split_sha256"] == cfg["split_sha256"]
                            and state["binding"]["renderer_sha256"] == cfg["engine_sha256"],
                            "Unexpected endpoint checkpoint")
                    scores = evaluate_psnr(torch, render, model, pipe, background, cameras, state)
                    if repeat is None:
                        second = evaluate_psnr(torch, render, model, pipe, background, cameras, state)
                        repeat = {"checkpoint_sha256": seal["final_sha256"],
                                  "maximum_psnr_difference_db": max(abs(scores[k] - second[k]) for k in scores)}
                    runs[role] = {"checkpoint_sha256": seal["final_sha256"], "psnr_db": scores}
                blocks.append({"block": block.name, "runs": runs})
            torch.mps.synchronize()
            emit(output.path / "evaluation.json", {"campaign_sha256": expected,
                 "engine_sha256": cfg["engine_sha256"], "development_cameras_sha256": DEV_SHA,
                 "identical_checkpoint_recheck": repeat, "blocks": blocks})
    except Deferred:
        return 75
    emit(campaign / "evaluation-sealed.json", {"output": destination.name,
         "sha256": sha(destination / "evaluation.json")})
    return 0


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("freeze", "run", "arm", "eval"))
    cli.add_argument("campaign", type=Path)
    cli.add_argument("--manifest-sha256")
    cli.add_argument("--deadline-utc")
    cli.add_argument("--block")
    cli.add_argument("--role")
    cli.add_argument("--attempt", type=int)
    cli.add_argument("--calm", type=Path)
    args = cli.parse_args()
    campaign = args.campaign.absolute()
    require(campaign.parent == EXP and campaign.resolve() == campaign and campaign.name.startswith("campaign-"),
            "Run in a named directory in the registered experiment")
    if args.mode == "freeze":
        freeze(campaign)
        return 0
    cfg = validate(campaign, args.manifest_sha256)
    dependencies()
    for key in ("TMPDIR", "TMP", "TEMP", "MPLCONFIGDIR", "XDG_CACHE_HOME", "PYTHONPYCACHEPREFIX"):
        os.environ[key] = str(campaign / "cache")
    if args.mode == "arm":
        return run_arm(campaign, cfg, args.block, args.role, args.attempt, physical(args.calm))
    if args.mode == "eval":
        return evaluate(campaign, cfg, args.manifest_sha256, args.attempt, physical(args.calm))
    deadline = datetime.fromisoformat(args.deadline_utc)
    require(deadline.tzinfo is not None and deadline > datetime.now(timezone.utc) + timedelta(minutes=30),
            "At least 30 minutes are required for the prospective twelve-arm block")
    require(shutil.disk_usage(campaign).free >= 12 * 1024**3, "Insufficient checkpoint storage")
    with (EXP / "gpu-controller.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for spec in cfg["blocks"]:
            for role in spec["roles"]:
                if (campaign / spec["name"] / f"{role}-sealed.json").exists():
                    continue
                launch(campaign, args.manifest_sha256, deadline.timestamp(), f"{spec['name']}-{role}",
                       ["arm", "--block", spec["name"], "--role", role],
                       240 if role == "continuous" else 100)
        if not (campaign / "evaluation-sealed.json").exists():
            launch(campaign, args.manifest_sha256, deadline.timestamp(), "evaluation", ["eval"], 180)
    return 0


if __name__ == "__main__":
    sys.exit(main())
