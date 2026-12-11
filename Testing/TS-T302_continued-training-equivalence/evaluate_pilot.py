"""Smoke-test the pinned TS-T302 PSNR evaluator against the sealed two-arm pilot."""
import argparse
from datetime import datetime, timezone
import os
from pathlib import Path
import re
import sys
from unittest.mock import patch

import evaluate_campaign as evaluator
import validate_campaign as preflight


EXPERIMENT = evaluator.EXPERIMENT
CAMPAIGN = EXPERIMENT / "campaign-launcher-pilot-20261210"
CONTRACT = EXPERIMENT / "evaluator-smoke-contract.json"


def run(contract_sha, stability, attempt_id):
    require = preflight.require
    contract = evaluator.verified_json(CONTRACT, contract_sha)
    require(preflight.digest(Path(evaluator.__file__).resolve()) == contract["evaluator_sha256"]
            and preflight.digest(Path(preflight.__file__).resolve()) == contract["validator_sha256"],
            "Pinned evaluation helpers changed")
    campaign_sha = contract["campaign_sha256"]
    manifest = evaluator.verified_json(CAMPAIGN / "campaign.json", campaign_sha)
    validation = preflight.validate_campaign(CAMPAIGN, campaign_sha, EXPERIMENT)
    require(validation["runs"] == contract["runs"]
            and manifest["evaluation"]["evaluator_sha256"] == contract["evaluator_sha256"]
            and manifest["evaluation"]["camera_manifest_sha256"] == contract["camera_manifest_sha256"],
            "Sealed pilot or camera manifest changed")
    runtime = manifest["evaluation"]["runtime_sha256"]
    require(set(runtime) == set(evaluator.RUNTIME_FILES)
            and all(preflight.digest(evaluator.private_input(evaluator.ROOT / name)) == runtime[name]
                    for name in evaluator.RUNTIME_FILES), "Private evaluator source changed")
    development = evaluator.training_cameras(CAMPAIGN, manifest)
    cache = preflight.checked_path(CAMPAIGN / "cache", directory=True)
    stability = evaluator.private_input(stability)
    require(re.fullmatch(r"eval-smoke-[a-z0-9-]{1,48}", attempt_id), "Invalid evaluation attempt")
    out = CAMPAIGN / attempt_id
    require(out.resolve() == out and not out.exists(), "Use a fresh evaluation output")
    os.environ.update(TMPDIR=str(cache), TMP=str(cache), TEMP=str(cache),
                      XDG_CACHE_HOME=str(cache), MPLCONFIGDIR=str(cache),
                      TRIANGLE_METAL_TRAIN="1", TRIANGLE_METAL_TILELIST="1",
                      TRIANGLE_METAL_TILELIST_SIMD_BACKWARD="1", TRIANGLE_METAL_TILELIST_BACKWARD="0",
                      TRIANGLE_METAL_SAVEDSTATE_BACKWARD="0", TRIANGLE_PROFILE="0", TRIANGLE_PROFILE_DEEP="0")
    sys.path.insert(0, str(evaluator.private_input(evaluator.PARITY, directory=True)))
    import torch
    from expanded_parity import heldout
    import monitor
    from native import verify_engine
    from run_common import atomic_json
    from triangle_renderer import render

    engine = verify_engine()
    require(engine == manifest["inputs"]["original_engine"] == contract["original_engine_sha256"],
            "Original renderer identity changed")
    started = datetime.now(timezone.utc)
    gate_checks = []
    original_now = monitor.now

    def record_freshness_check():
        now = original_now()
        gate_checks.append(now)
        return now

    with monitor.NativeRun(out) as output:
        with patch.object(monitor, "now", record_freshness_check):
            monitor.qualified_gpu(output.path, stability)
        require(len(gate_checks) == 1 and gate_checks[0] >= started, "Unexpected gate freshness check")
        model, pipe, background, cameras = heldout(torch)
        pipe.depth_ratio = 1.0
        require([(cam.image_name, cam.image_width, cam.image_height) for cam in cameras] ==
                [(cam["id"], cam["width"], cam["height"]) for cam in development],
                "Actual camera dimensions differ")
        results = []
        for receipt in validation["runs"]:
            state = evaluator.checkpoint_state(torch, CAMPAIGN, receipt, manifest["steps"][-1]["population"])
            require(state["binding"]["split_sha256"] == manifest["inputs"]["split"]
                    and state["binding"]["renderer_sha256"] == engine, "Checkpoint binding changed")
            psnr = evaluator.evaluate(torch, render, model, pipe, background, cameras, state)
            results.append({"id": receipt["id"], "checkpoint_sha256": receipt["sha256"], "psnr_db": psnr})
        torch.mps.synchronize()
        atomic_json(output.path / "evaluation.json", {
            "scope": "two-checkpoint smoke", "contract_sha256": contract_sha,
            "started_utc": started.isoformat(), "finished_utc": datetime.now(timezone.utc).isoformat(),
            "slow_gate_checked_utc": gate_checks[0].isoformat(),
            "gate_hashes": {name: preflight.digest(output.path / name)
                            for name in ("gpu_gate.json", "gpu_slow_gate.json")},
            "smoke_runner_sha256": preflight.digest(Path(__file__).resolve()),
            "campaign_sha256": campaign_sha, "original_engine_sha256": engine,
            "evaluator_sha256": contract["evaluator_sha256"],
            "camera_manifest_sha256": contract["camera_manifest_sha256"], "runs": results})
    print(out.relative_to(evaluator.ROOT))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--contract-sha256", required=True)
    cli.add_argument("--attempt-id", required=True)
    cli.add_argument("--stability", required=True, type=Path)
    args = cli.parse_args()
    run(args.contract_sha256, args.stability, args.attempt_id)
