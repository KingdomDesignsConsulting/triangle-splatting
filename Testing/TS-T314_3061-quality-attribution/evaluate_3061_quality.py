"""Localize the TS-T311 quality miss relative to the sealed step-3,061 refill."""

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import sys


ROOT = Path.cwd().resolve(strict=True)
HERE = Path(__file__).resolve().parent
EXPERIMENT = ROOT / "Testing/TS-T314_3061-quality-attribution"
PREVIOUS = ROOT / "Testing/TS-T311_4k-prune-quality-attribution/diagnostic-attempt-03/evaluation"
TRAIN_SCOPE = "train_fixed_12"
T311_SOURCE_SHA = "84bb1051f6e40a97742350f3cff9c9988140a9fb7cd38f04033f94042a16c4fc"
T311_RECEIPT_SHA = "28045e2154004da06eacbcbe026e48db603e989d3c55544c36167c281ae3a9a5"
T311_COMPLETION_SHA = "bf4333faedfe693c616fce0874f867f86fee78d6dd885b707f06b42a1661d5b3"
T311_RGB_SHA = "be9f4f4b9063fb166ec3d924d9ba0e8867a4871a60b02defef4db7d0d8693141"
BRIDGE_PINS_SHA = "fb6d57b51ba211aeb31ec2e1d077cb8790deb631264b328c2cd1d830027b9a79"
BRIDGE_QUALITY_SHA = "7355cd06efef8af4315c31cbb3629b8a4cea070ac15b7c1e88c96ead0aea8edb"
SIDECAR_SHA = {
    "continuous": "53b4ee0b3e99cdb56ecfdaec2006bb78cb781524401845b9c3875203d7c4be1f",
    "resumed": "75234796805e310232a551bca1d1a5d981f2116d87c2642927f4da6e4d9a837e",
}
CONTROL_CAMERAS = ("DSCF5592.JPG", "DSCF5750.JPG")
BRIDGE_PSNR_TOLERANCE = 0.001
WORST_CAMERA_FLOOR_DB = -0.25


def evaluator():
    source = HERE.parent / "TS-T311_4k-prune-quality-attribution/evaluate_prune_quality.py"
    if (not source.is_relative_to(ROOT / "Testing/worktrees") or source.resolve(strict=True) != source
            or hashlib.sha256(source.read_bytes()).hexdigest() != T311_SOURCE_SHA):
        raise ValueError("Expected the pinned worktree evaluator via physical Testing/run.py")
    spec = importlib.util.spec_from_file_location("ts_t311_quality", source)
    previous = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(previous)
    return previous


def prepare(previous, audit):
    import numpy as np

    inputs, prior_receipts, prior_checkpoints = previous.prepare(audit)
    receipt = audit.document(audit.physical(PREVIOUS / "evaluation.json"), T311_RECEIPT_SHA)
    completion = audit.document(audit.physical(PREVIOUS / "completion.json"), T311_COMPLETION_SHA)
    previous.require(completion["status"] == "PASSED" and receipt["status"] == "PASS"
                     and receipt["scope"] == audit.SCOPE == TRAIN_SCOPE and receipt["experiment_id"] == "TS-T311"
                     and receipt["evaluator_sha256"] == T311_SOURCE_SHA and receipt["replay"]["violations"] == []
                     and receipt["original_engine_sha256"] == audit.ENGINE_SHA
                     and receipt["split_sha256"] == audit.SPLIT_SHA
                     and receipt["runtime_sha256"] == inputs.plan["runtime_sha256"]
                     and receipt["prior_receipt_sha256"] == previous.RECEIPT_SHA
                     and receipt["development_cameras"] == prior_receipts["continuous"]["development_cameras"],
                     "The sealed TS-T311 result has different evaluator, inputs, or controls")
    for label, (_, side) in prior_checkpoints.items():
        sealed = receipt["checkpoints"][label]
        previous.require(dict(checkpoint_sha256=side["sha256"], population=side["population"],
                              iteration=side["iteration"]) == {key: sealed[key] for key in
                                                               ("checkpoint_sha256", "population", "iteration")},
                         f"TS-T311 checkpoint mismatch: {label}")
    path = audit.physical(PREVIOUS / "DSCF5566-float32.npz")
    spatial = receipt["spatial_attribution"]
    previous.require(spatial["camera"] == previous.ELIGIBLE
                     and spatial["rgb_sha256"] == T311_RGB_SHA == audit.digest(path),
                     "Changed TS-T311 spatial evidence")
    labels = ("target", previous.BASELINE, *(before for before, _ in previous.PHASES.values()))
    with np.load(path, allow_pickle=False) as archive:
        images = {label: archive[label] for label in labels}
    for label, image in images.items():
        previous.require(image.dtype == np.float32 and image.shape == (520, 780, 3)
                         and np.isfinite(image).all(), f"Invalid sealed RGB: {label}")

    pins = audit.document(previous.CAMPAIGN / "readback-pins.json", BRIDGE_PINS_SHA)
    bridge = audit.document(previous.CAMPAIGN / "bridge-development-attempt-01/bridge-quality.json",
                            BRIDGE_QUALITY_SHA)
    previous.require(bridge["status"] == "PASS", "Expected qualified prior TS-T309 bridge")
    checkpoints = {}
    for role in previous.ROLES:
        arm = previous.CAMPAIGN / f"{role}-attempt-01"
        pin = pins[role]
        previous.require(pin["output"] == arm.name, f"Changed {role} arm identity")
        checkpoint = audit.inspect_checkpoint({"path": str((arm / "resume_3061.pt").relative_to(ROOT)),
                                               "sha256": pin["final_sha256"]}, 3061)
        path, side = checkpoint
        previous.require(path == arm / "resume_3061.pt" and side["population"] == 127919
                         and audit.digest(path.with_suffix(".json")) == SIDECAR_SHA[role]
                         and side["sha256"] == bridge["scores"][role]["checkpoint_sha256"],
                         f"Changed {role} step-3,061 seal")
        checkpoints[role] = checkpoint
    return inputs, receipt, images, bridge["scores"], prior_checkpoints[previous.BASELINE], checkpoints


def load_states(previous, audit, torch, inputs, baseline_checkpoint, checkpoints):
    baseline = audit.load_checkpoint(torch, baseline_checkpoint, inputs.map_pins)
    binding = baseline["binding"]
    del baseline
    states = {}
    for role, checkpoint in checkpoints.items():
        state = audit.load_checkpoint(torch, checkpoint, inputs.map_pins)
        previous.require(state["binding"] == binding and state["scalars"]["active_sh_degree"] == 3
                         and len(state["cameras"]) == len(set(state["cameras"])) == 254
                         and int(state["loop"]["new_round"]) == 1 and int(state["loop"]["removed_them"]) == 0,
                         f"Wrong post-refill checkpoint contents: {role}")
        states[role] = state
    previous.require(states["continuous"]["cameras"] == states["resumed"]["cameras"],
                     "The post-refill camera queues differ")
    return states


def bridge_replay(previous, scores, results):
    row = {}
    for role in previous.ROLES:
        deltas = {camera: results[role]["per_camera"][camera]["psnr"]
                  - scores[role]["psnr_db"][Path(camera).stem] for camera in CONTROL_CAMERAS}
        row[role] = {"delta_psnr_db": deltas,
                     "passes": all(abs(value) <= BRIDGE_PSNR_TOLERANCE for value in deltas.values())}
    return row


def compare(audit, first, last):
    comparison = audit.compare_quality(first["per_camera"], last["per_camera"])
    comparison.pop("delta_direction")
    return {"from_step": first["iteration"], "to_step": last["iteration"]} | comparison


def observed_crossing(step_3061_delta_db, step_4000_pre_delta_db):
    if step_4000_pre_delta_db >= WORST_CAMERA_FLOOR_DB:
        return "4k_pre_prune_miss_not_represented"
    if step_3061_delta_db < WORST_CAMERA_FLOOR_DB:
        return "already_below_floor_at_3061"
    return "first_observed_below_floor_at_4000_pre_prune"


def spatial_comparison(previous, old_images, new_images, pre_label, role):
    import numpy as np

    target = old_images["target"]
    previous.require(np.array_equal(target, new_images["target"]), "TS-T311 target pixels did not replay exactly")
    old_baseline = old_images[previous.BASELINE]
    result = previous.tile_changes(target, old_baseline, new_images[role], old_images[pre_label])
    keys = {"before_prune": "step_3000_to_3061", "during_prune": "step_3061_to_4000_pre_prune", "total": "total"}
    result["full_frame_mse_delta"] = {keys[key]: value for key, value in result["full_frame_mse_delta"].items()}
    for row in result["tiles"]:
        row["full_frame_mse_contribution"] = {keys[key]: value
                                             for key, value in row["full_frame_mse_contribution"].items()}
    return result


def checks(previous):
    import numpy as np

    previous.check_synthetic_tiles()
    previous.require(observed_crossing(-0.26, -0.50) == "already_below_floor_at_3061"
                     and observed_crossing(-0.25, -0.51) == "first_observed_below_floor_at_4000_pre_prune"
                     and observed_crossing(-0.1, -0.25) == "4k_pre_prune_miss_not_represented",
                     "Inclusive PSNR-floor test failed")
    synthetic_scores = {role: {"psnr_db": {Path(camera).stem: 0.0 for camera in CONTROL_CAMERAS}}
                        for role in previous.ROLES}
    synthetic_results = {role: {"per_camera": {camera: {"psnr": 0.001} for camera in CONTROL_CAMERAS}}
                         for role in previous.ROLES}
    synthetic_results["resumed"]["per_camera"][CONTROL_CAMERAS[0]]["psnr"] = -0.0011
    control = bridge_replay(previous, synthetic_scores, synthetic_results)
    previous.require(control["continuous"]["passes"] and not control["resumed"]["passes"],
                     "PSNR replay tolerance test failed")
    target = np.zeros((10, 12, 3), dtype=np.float32)
    old = {"target": target, previous.BASELINE: target, "final": np.ones_like(target)}
    new = {"target": target.copy(), "continuous": np.full_like(target, 0.5)}
    result = spatial_comparison(previous, old, new, "final", "continuous")
    previous.require(result["full_frame_mse_delta"] == {"step_3000_to_3061": 0.25,
                                                       "step_3061_to_4000_pre_prune": 0.75, "total": 1.0},
                     "Step-3,061 spatial phase test failed")


def evaluate(previous, audit, torch, inputs, receipt, images, scores, checkpoints, states, output, stability):
    import numpy as np

    output = output.absolute()
    previous.require(output.parent.resolve(strict=True) == output.parent and output.parent.is_relative_to(EXPERIMENT)
                     and not output.exists() and not output.is_symlink(), "Use a fresh physical TS-T314 output")
    stability = audit.physical(stability, inside=EXPERIMENT)
    previous.load_render_modules()
    from monitor import Deferred, NativeRun, qualified_gpu
    from native import verify_engine
    from run_common import atomic_json

    previous.require(verify_engine() == audit.ENGINE_SHA, "Original Metal renderer engine changed")
    start = datetime.now(timezone.utc)
    try:
        with NativeRun(output) as run, torch.no_grad():
            qualified_gpu(run.path, stability)
            results, rgb = previous.render_states(audit, torch, inputs, checkpoints, states)
            control = bridge_replay(previous, scores, results)
            if not all(row["passes"] for row in control.values()):
                atomic_json(run.path / "diagnostic-invalid.json", dict(status="INVALID", bridge_control=control))
                raise ValueError("Compatible TS-T309 bridge PSNR did not replay within 0.001 dB")
            baseline = receipt["checkpoints"][previous.BASELINE]
            lineages = {}
            for role, middle in results.items():
                middle["phase"] = "completed-refill-step"
                pre_label = previous.PHASES[role][0]
                endpoint = receipt["checkpoints"][pre_label]
                early = compare(audit, baseline, middle)
                late = compare(audit, middle, endpoint)
                total = compare(audit, baseline, endpoint)
                target = previous.ELIGIBLE
                early_psnr = early["per_camera_delta"][target]["psnr"]
                total_psnr = total["per_camera_delta"][target]["psnr"]
                attribution = spatial_comparison(previous, images, rgb, pre_label, role)
                for key, stage in (("step_3000_to_3061", middle), ("total", endpoint)):
                    mse_delta = math.fsum(10 ** (-float(row["per_camera"][target]["psnr"]) / 10) * sign
                                          for row, sign in ((stage, 1), (baseline, -1)))
                    previous.require(math.isclose(mse_delta, attribution["full_frame_mse_delta"][key], abs_tol=1e-12),
                                     f"Spatial evidence does not reconstruct PSNR-derived delta: {role}, {key}")
                lineages[role] = dict(step_3000_to_3061=early, step_3061_to_4000_pre_prune=late, total=total,
                                      dscf5566_observation=observed_crossing(early_psnr, total_psnr),
                                      spatial_attribution=attribution)
            rgb_file = run.path / "DSCF5566-step3061-float32.npz"
            with rgb_file.open("xb") as stream:
                np.savez_compressed(stream, **rgb)
            atomic_json(run.path / "evaluation.json", dict(
                status="PASS", experiment_id="TS-T314", scope=audit.SCOPE,
                evaluator_sha256=audit.digest(Path(__file__).resolve()), reused_evaluator_sha256=T311_SOURCE_SHA,
                ts_t311_receipt_sha256=T311_RECEIPT_SHA, ts_t311_rgb_sha256=T311_RGB_SHA,
                original_engine_sha256=audit.ENGINE_SHA, split_sha256=audit.SPLIT_SHA,
                development_cameras=receipt["development_cameras"], checkpoints=results, lineages=lineages,
                bridge_control=dict(tolerance_db=BRIDGE_PSNR_TOLERANCE, cameras=CONTROL_CAMERAS, lineages=control),
                worst_camera_floor_db=WORST_CAMERA_FLOOR_DB, spatial_rgb_sha256=audit.digest(rgb_file),
                started_utc=start.isoformat(), finished_utc=datetime.now(timezone.utc).isoformat(),
                gate_hashes={key: audit.digest(run.path / key) for key in ("gpu_slow_gate.json", "gpu_gate.json")}))
    except Deferred as error:
        print(f"GPU evaluation deferred: {error}", file=sys.stderr)
        return 75
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--stability", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.preflight and (args.output or args.stability):
        parser.error("--preflight does not take GPU arguments")
    if not args.preflight and (args.output is None or args.stability is None):
        parser.error("GPU evaluation requires --stability and --output")
    try:
        previous = evaluator()
        audit = previous.evaluator()
        inputs, receipt, images, scores, baseline_checkpoint, checkpoints = prepare(previous, audit)
        import torch

        torch.set_num_threads(1)
        states = load_states(previous, audit, torch, inputs, baseline_checkpoint, checkpoints)
        checks(previous)
        if args.preflight:
            print(json.dumps(dict(status="INPUTS_VERIFIED", experiment_id="TS-T314",
                                  evaluator_sha256=audit.digest(Path(__file__).resolve()),
                                  ts_t311_receipt_sha256=T311_RECEIPT_SHA,
                                  checkpoints={key: side["sha256"] for key, (_, side) in checkpoints.items()},
                                  test_checks=["spatial_tile_additivity", "spatial_phase_names", "inclusive_psnr_floor",
                                               "bridge_replay_tolerance"],
                                  development_cameras=list(audit.VIEWS))))
            return 0
        return evaluate(previous, audit, torch, inputs, receipt, images, scores, checkpoints, states,
                        args.output, args.stability)
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, ArithmeticError) as error:
        parser.exit(1, f"Cannot complete TS-T314 evaluation: {error}\n")


if __name__ == "__main__":
    sys.exit(main())
