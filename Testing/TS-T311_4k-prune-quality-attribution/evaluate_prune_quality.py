"""Attribute the TS-T309 4,000-step miss using five frozen development renders."""

import argparse
from datetime import datetime, timezone
import hashlib
from io import BytesIO
import json
import math
import os
from pathlib import Path
import sys
from types import SimpleNamespace


ROOT = Path.cwd().resolve(strict=True)
BRIDGE = ROOT / "Testing/TS-T309_4k-structural-resume-bridge"
CAMPAIGN = BRIDGE / "campaign-4000-20261211"
EXPERIMENT = ROOT / "Testing/TS-T311_4k-prune-quality-attribution"
ELIGIBLE = "DSCF5566.JPG"
ROLES = ("continuous", "resumed")
BASELINE = "post_3000"
PHASES = {role: (f"{role}_pre_4000", f"{role}_post_4000") for role in ROLES}
EVALUATOR_SHA = "df1921fbba85ff5847fd3e2fbda8517aee60d410401ff67d85535152b4d5c668"
PLAN_SHA = {
    "continuous": "b814a5fe66b3a0d25f24c8e62569366845d6925d0a230a0e02116560fed91b2a",
    "resumed": "6547527fe63e60e1f51f574d8cdb88b599a7f39e644bc006a013fa98c3746211",
}
RECEIPT_SHA = {
    "continuous": "fe812a1646e9727d27c3a93480fad92faee069c4227d8613647af54217710611",
    "resumed": "5cf4d92a84c96b04c2b9fc515ac36c8d6fdca75537912d6b69b0d4ebde0caab1",
}
PRE_PAYLOAD_SHA = {
    "continuous": "02567e51c31ffb1a3086a6a13d30d9f8843f353dc36ed5dcbf0d0b0224260c71",
    "resumed": "6c7091bc5d61de5b35578aea3d469758ea4ed7aed7186eba99e6d4a15465c96f",
}
PRE_SIDECAR_SHA = {
    "continuous": "9e75ae247efdccb8622a0ae080c6902bae7eb81c10ac5a0a46afdf718e798c2c",
    "resumed": "2f7358bda5efadb9718bc4f6c8731a211362e5c9303a1324795d67129e024c53",
}
ATOMIC_MANIFEST_SHA = "b525ea73f6581e6da33796dcce44de3f424b3bc6a9a46870af1d48828d15a1b2"
TOLERANCE = {"psnr": 0.001, "other_metrics": 0.0001}
ROWS, COLS = 5, 6


def require(valid, reason):
    if not valid:
        raise ValueError(reason)


def evaluator():
    script = BRIDGE / "evaluate_training_quality.py"
    require(Path(__file__).resolve().is_relative_to(ROOT / "Testing")
            and script.resolve(strict=True) == script
            and hashlib.sha256(script.read_bytes()).hexdigest() == EVALUATOR_SHA,
            "Use the pinned physical TS-T309 runtime via Testing/run.py")
    sys.path.insert(0, str(BRIDGE))
    import evaluate_training_quality as audit

    require(Path(audit.__file__).resolve() == script, "Unexpected evaluator import")
    return audit


def verify_receipt(audit, role, inputs):
    receipt = audit.document(CAMPAIGN / f"evaluate-{role}-attempt-01/evaluation.json", RECEIPT_SHA[role])
    require(receipt["status"] == "PASS" and receipt["scope"] == audit.SCOPE
            and receipt["checkpoint_phase"] == audit.PHASE and receipt["experiment_id"] == "TS-T309"
            and receipt["plan_sha256"] == PLAN_SHA[role] and receipt["lineage"] == inputs.lineage
            and receipt["lineage_sha256"] == inputs.plan["lineage"]["sha256"]
            and receipt["evaluator_sha256"] == EVALUATOR_SHA
            and receipt["runtime_sha256"] == inputs.plan["runtime_sha256"]
            and receipt["split_sha256"] == audit.SPLIT_SHA and receipt["map_hashes"] == inputs.map_pins
            and receipt["original_engine_sha256"] == audit.ENGINE_SHA,
            f"Previous {role} evaluation has a different runtime or plan")
    require(set(receipt["development_cameras"]) == set(audit.VIEWS)
            and all(row == {"width": 780, "height": 520, "image_sha256": inputs.train[name]}
                    for name, row in receipt["development_cameras"].items()),
            f"Previous {role} evaluation has a different camera inventory")
    for step in audit.STEPS:
        _, side = inputs.checkpoints[step]
        checkpoint = receipt["checkpoints"][step]
        require(checkpoint["checkpoint_sha256"] == side["sha256"]
                and checkpoint["population"] == side["population"],
                f"Previous {role} evaluation has a different checkpoint at {step}")
    before, after = (receipt["checkpoints"][step]["per_camera"] for step in audit.STEPS)
    require(audit.compare_quality(before, after) == receipt["comparison"],
            f"Previous {role} metrics disagree with their comparison")
    return receipt


def prepare(audit):
    inputs = {role: audit.prepare(CAMPAIGN / f"{role}-evaluation-plan.json", PLAN_SHA[role]) for role in ROLES}
    reference = inputs["continuous"]
    baseline, baseline_side = reference.checkpoints["3000"]
    require(baseline.is_relative_to(CAMPAIGN / "continuous-attempt-01/generations/step-000003000")
            and baseline == inputs["resumed"].checkpoints["3000"][0], "Expected one shared sealed 3,000 state")
    manifest = audit.document(baseline.parent / "manifest.json", ATOMIC_MANIFEST_SHA)
    sidecar = baseline.with_suffix(".json")
    require(manifest["completed_step"] == 3000 and manifest["next_step"] == 3001
            and manifest["files"][baseline.name] == {key: baseline_side[key] for key in ("bytes", "sha256")}
            and manifest["files"][sidecar.name] == {"bytes": sidecar.stat().st_size, "sha256": audit.digest(sidecar)},
            "The atomic generation differs from its published manifest")

    receipts = {role: verify_receipt(audit, role, inputs[role]) for role in ROLES}
    require(receipts["continuous"]["checkpoints"]["3000"] == receipts["resumed"]["checkpoints"]["3000"],
            "Previous reports disagree on the shared 3,000 state")
    checkpoints = {BASELINE: reference.checkpoints["3000"]}
    for role, (pre_label, post_label) in PHASES.items():
        extension = CAMPAIGN / f"extend-{role}-attempt-01"
        lineage = inputs[role].lineage
        require(audit.digest(extension / "protocol.json") == lineage["protocol_sha256"]
                and audit.digest(extension / "steps_complete.json") == lineage["trace_sha256"],
                f"Changed {role} extension traces")
        pre = audit.physical(extension / "preprune_4000.pt", inside=extension)
        sidecar = audit.physical(pre.with_suffix(".json"), inside=extension)
        side = audit.document(sidecar, PRE_SIDECAR_SHA[role])
        require(pre == extension / "preprune_4000.pt" and side["iteration"] == 4000
                and side["resumable"] is False and side["sha256"] == PRE_PAYLOAD_SHA[role]
                and side["population"] == 127919 and side["bytes"] == pre.stat().st_size,
                f"Changed {role} pre-prune checkpoint metadata")
        checkpoints[pre_label] = pre, side
        checkpoints[post_label] = inputs[role].checkpoints["4000"]
        require(checkpoints[post_label][0] == extension / "resume_4000.pt",
                f"Unexpected {role} post-prune checkpoint path")
    return reference, receipts, checkpoints


def load_states(audit, torch, inputs, checkpoints):
    states = {}
    for label, (path, side) in checkpoints.items():
        if side["resumable"]:
            state = audit.load_checkpoint(torch, (path, side), inputs.map_pins)
        else:
            with path.open("rb") as stream:
                data = stream.read(side["bytes"] + 1)
            require(len(data) == side["bytes"] and hashlib.sha256(data).hexdigest() == side["sha256"],
                    f"Pre-prune payload SHA differs from sidecar: {label}")
            state = torch.load(BytesIO(data), map_location="cpu", weights_only=True)
            require(state["schema"] == 1 and state["iteration"] == 4000 and state["optimizer"] is None
                    and state["arrays"]["_triangles_points"].shape[0] == side["population"],
                    f"Pre-prune checkpoint contents disagree with sidecar: {label}")
        require(state["binding"] == states.get(BASELINE, state)["binding"],
                f"Checkpoint training binding differs: {label}")
        states[label] = state
    return states


def tile_changes(target, baseline, pre, post):
    """Use signed contributions to full-frame RGB MSE, with pixel-weighted totals."""
    import numpy as np

    height, width, channels = target.shape
    require(channels == 3 and height % ROWS == width % COLS == 0,
            "Expected RGB with a regular 6-column, 5-row grid")
    require(all(image.shape == target.shape and np.isfinite(image).all()
                for image in (target, baseline, pre, post)), "Invalid RGB input for spatial attribution")
    truth = target.astype(np.float64, copy=False)
    base_error, pre_error, post_error = (np.square(image - truth).mean(axis=2) for image in (baseline, pre, post))
    maps = {"before_prune": pre_error - base_error, "during_prune": post_error - pre_error,
            "total": post_error - base_error}
    full = {key: float(values.mean()) for key, values in maps.items()}
    rows = []
    for row in range(ROWS):
        y0, y1 = row * height // ROWS, (row + 1) * height // ROWS
        for column in range(COLS):
            x0, x1 = column * width // COLS, (column + 1) * width // COLS
            contribution = {key: float(values[y0:y1, x0:x1].sum() / (height * width))
                            for key, values in maps.items()}
            require(math.isclose(contribution["before_prune"] + contribution["during_prune"],
                                 contribution["total"], abs_tol=1e-12), "Tile phase MSE is not additive")
            rows.append(dict(row=row, column=column, xyxy=[x0, y0, x1, y1],
                             full_frame_mse_contribution=contribution))
    require(all(math.isclose(full[key], math.fsum(row["full_frame_mse_contribution"][key] for row in rows),
                             abs_tol=1e-12) for key in maps), "Tiles do not reconstruct the whole-frame MSE")
    require(math.isclose(full["before_prune"] + full["during_prune"], full["total"], abs_tol=1e-12),
            "Whole-frame phase MSE is not additive")
    return dict(full_frame_mse_delta=full, tiles=rows)


def check_synthetic_tiles():
    import numpy as np

    target = np.zeros((10, 12, 3), dtype=np.float32)
    pre, post = target.copy(), target.copy()
    pre[:2, :2] = 0.5
    post[-2:, -2:] = 1.0
    result = tile_changes(target, target, pre, post)
    first, last = (result["tiles"][i]["full_frame_mse_contribution"] for i in (0, -1))
    require(first == {"before_prune": 1 / 120, "during_prune": -1 / 120, "total": 0.0}
            and last == {"before_prune": 0.0, "during_prune": 4 / 120, "total": 4 / 120}
            and result["full_frame_mse_delta"] == {"before_prune": 1 / 120, "during_prune": 3 / 120,
                                                   "total": 4 / 120}, "Failed synthetic signed tile test")


def replay_receipt_checks(audit, results, receipts):
    failures, max_abs = [], {}
    for role, (_, post_label) in PHASES.items():
        max_abs[role] = {}
        for label, step in ((BASELINE, "3000"), (post_label, "4000")):
            old = receipts[role]["checkpoints"][step]["per_camera"]
            new = results[label]["per_camera"]
            # Reuse the original validation of coverage, finite values and metric keys.
            delta = audit.compare_quality(old, new)["per_camera_delta"]
            max_abs[role][label] = {metric: max(abs(row[metric]) for row in delta.values())
                                    for metric in next(iter(delta.values()))}
            for camera, row in delta.items():
                for metric, change in row.items():
                    limit = TOLERANCE.get(metric, TOLERANCE["other_metrics"])
                    if abs(change) > limit:
                        failures.append(dict(lineage=role, checkpoint=label, camera=camera, metric=metric,
                                             delta=change, abs_tolerance=limit))
    return dict(absolute_tolerances=TOLERANCE, max_absolute_delta=max_abs, violations=failures)


def phase_comparisons(audit, results):
    def compare(start, end):
        result = audit.compare_quality(results[start]["per_camera"], results[end]["per_camera"])
        result.pop("delta_direction")
        return {"from": start, "to": end} | result

    return {role: dict(before_prune=compare(BASELINE, pre), during_prune=compare(pre, post),
                       total=compare(BASELINE, post)) for role, (pre, post) in PHASES.items()}


def load_render_modules():
    os.environ.update(TRIANGLE_METAL_TRAIN="1", TRIANGLE_METAL_TILELIST="1",
                      TRIANGLE_METAL_TILELIST_SIMD_BACKWARD="1", TRIANGLE_METAL_TILELIST_BACKWARD="0",
                      TRIANGLE_METAL_SAVEDSTATE_BACKWARD="0", TRIANGLE_METAL_COMPARE="0",
                      TRIANGLE_PROFILE="0", TRIANGLE_PROFILE_DEEP="0")
    for path in ("Testing/Tools/appearance", "Testing/Tools/attribution", "diagnostics/dec04_heldout",
                 "diagnostics/metal_contributor_trace_v1", "diagnostics/metal_native_child_sort_v1"):
        physical = ROOT / path
        require(physical.resolve(strict=True) == physical, "Render runtime path is not physical")
        sys.path.insert(0, str(physical))


def render_states(audit, torch, inputs, checkpoints, states):
    import numpy as np
    from PIL import Image
    from evaluate import edge_metrics
    from scene import TriangleModel
    from scene.cameras import Camera
    from scene.colmap_loader import qvec2rotmat, read_extrinsics_binary, read_intrinsics_binary
    from triangle_dec02_qualification import image_metrics
    from triangle_renderer import render
    from utils.general_utils import PILtoTorch
    from utils.graphics_utils import focal2fov

    poses = {row.name: row for row in read_extrinsics_binary(inputs.sparse / "images.bin").values()}
    optics = read_intrinsics_binary(inputs.sparse / "cameras.bin")
    require(set(poses) == inputs.train.keys(), "Camera map is not the frozen training-only map")
    criterion = audit.local_criterion(torch, inputs)
    cameras, rgb = {}, {}
    for index, name in enumerate(audit.VIEWS):
        pose = poses[name]
        lens = optics[pose.camera_id]
        require(lens.model == "PINHOLE", "Unexpected training camera projection")
        with Image.open(BytesIO(inputs.images[name])) as image:
            size = tuple(round(value / 2) for value in image.size)
            require(size == (780, 520), "Unexpected development image size")
            target = PILtoTorch(image, size)[:3]
        camera = Camera(index, qvec2rotmat(pose.qvec).T, np.asarray(pose.tvec),
                        focal2fov(lens.params[0], lens.width), focal2fov(lens.params[1], lens.height),
                        target, None, Path(name).stem, index, data_device="mps")
        rgb_target = target.numpy().transpose(1, 2, 0)
        cameras[name] = camera, rgb_target.astype(float)
        if name == ELIGIBLE:
            rgb["target"] = np.ascontiguousarray(rgb_target, dtype=np.float32)

    pipe = SimpleNamespace(debug=False, depth_ratio=0., convert_SHs_python=False)
    background = torch.zeros(3, device="mps")
    results = {}
    for label, state in states.items():
        model = TriangleModel(state["scalars"]["max_sh_degree"])
        for key, value in state["arrays"].items():
            setattr(model, key, value.to("mps"))
        for key, value in state["scalars"].items():
            setattr(model, key, value)
        per_camera = {}
        for name, (camera, target) in cameras.items():
            pred = render(camera, model, pipe, background)["render"]
            require(tuple(pred.shape) == (3, 520, 780) and bool(torch.isfinite(pred).all()),
                    f"Invalid render for {label}, {name}")
            pred = pred.clamp(0, 1)
            image = pred.cpu().numpy().transpose(1, 2, 0)
            floating = image.astype(float)
            row = image_metrics(floating, target) | edge_metrics(floating, target)
            row["lpips"] = float(criterion(pred[None], camera.original_image[:3][None]))
            require(all(math.isfinite(value) for value in row.values()), f"Nonfinite metric for {label}, {name}")
            per_camera[name] = row
            if name == ELIGIBLE:
                rgb[label] = np.ascontiguousarray(image, dtype=np.float32)
        side = checkpoints[label][1]
        results[label] = dict(checkpoint_sha256=side["sha256"], iteration=side["iteration"],
                              phase="post-prune" if side["resumable"] else "pre-prune",
                              population=side["population"], per_camera=per_camera)
        torch.mps.synchronize()
        del model
        torch.mps.empty_cache()
    return results, rgb


def evaluate(audit, torch, inputs, receipts, checkpoints, states, stability, output):
    import numpy as np

    stability = audit.physical(stability, inside=EXPERIMENT)
    output = output.absolute()
    require(output.parent.resolve(strict=True) == output.parent and output.parent.is_relative_to(EXPERIMENT)
            and not output.exists() and not output.is_symlink(), "Use a fresh physical TS-T311 output directory")
    load_render_modules()
    from monitor import Deferred, NativeRun, qualified_gpu
    from native import verify_engine
    from run_common import atomic_json

    require(verify_engine() == audit.ENGINE_SHA, "Original Metal renderer engine changed")
    start = datetime.now(timezone.utc)
    try:
        with NativeRun(output) as run, torch.no_grad():
            qualified_gpu(run.path, stability)
            results, rgb = render_states(audit, torch, inputs, checkpoints, states)
            replay = replay_receipt_checks(audit, results, receipts)
            if replay["violations"]:
                atomic_json(run.path / "diagnostic-invalid.json", dict(status="INVALID", replay=replay))
                raise ValueError("Pinned TS-T309 development renders did not replay within the frozen tolerances")
            attribution = {role: tile_changes(rgb["target"], rgb[BASELINE], rgb[pre], rgb[post])
                           for role, (pre, post) in PHASES.items()}
            rgb_path = run.path / "DSCF5566-float32.npz"
            with rgb_path.open("xb") as stream:
                np.savez_compressed(stream, **rgb)
            atomic_json(run.path / "evaluation.json", dict(
                status="PASS", experiment_id="TS-T311", scope=audit.SCOPE,
                purpose="Render-only attribution on 12 frozen development cameras",
                evaluator_sha256=audit.digest(Path(__file__).resolve()),
                pinned_evaluator_sha256=EVALUATOR_SHA, prior_plan_sha256=PLAN_SHA,
                prior_receipt_sha256=RECEIPT_SHA, original_engine_sha256=audit.ENGINE_SHA,
                split_sha256=audit.SPLIT_SHA, runtime_sha256=inputs.plan["runtime_sha256"],
                started_utc=start.isoformat(), finished_utc=datetime.now(timezone.utc).isoformat(),
                gate_hashes={name: audit.digest(run.path / name) for name in ("gpu_slow_gate.json", "gpu_gate.json")},
                development_cameras=receipts["continuous"]["development_cameras"],
                checkpoints=results, replay=replay, phase_comparisons=phase_comparisons(audit, results),
                spatial_attribution=dict(camera=ELIGIBLE, tile_rows=ROWS, tile_columns=COLS,
                                         rgb_sha256=audit.digest(rgb_path), lineages=attribution)))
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
    if args.preflight and (args.stability or args.output):
        parser.error("--preflight does not take GPU arguments")
    if not args.preflight and (args.stability is None or args.output is None):
        parser.error("GPU evaluation requires --stability and --output")
    try:
        audit = evaluator()
        inputs, receipts, checkpoints = prepare(audit)
        import torch

        torch.set_num_threads(1)
        states = load_states(audit, torch, inputs, checkpoints)
        check_synthetic_tiles()
        if args.preflight:
            print(json.dumps(dict(status="INPUTS_VERIFIED", experiment_id="TS-T311",
                                  evaluator_sha256=audit.digest(Path(__file__).resolve()),
                                  checkpoint_sha256={label: side["sha256"] for label, (_, side) in checkpoints.items()},
                                  development_cameras=list(audit.VIEWS), spatial_tile_test="PASS")))
            return 0
        return evaluate(audit, torch, inputs, receipts, checkpoints, states, args.stability, args.output)
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, ArithmeticError) as error:
        parser.exit(1, f"Cannot complete TS-T311 evaluation: {error}\n")


if __name__ == "__main__":
    sys.exit(main())
