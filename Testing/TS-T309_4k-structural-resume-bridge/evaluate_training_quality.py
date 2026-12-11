"""Compare two nominal-4000 Bonsai states on the frozen twelve training views."""

import argparse
from datetime import datetime, timezone
import hashlib
from io import BytesIO
import json
import math
import os
from pathlib import Path
import re
import sys
from types import SimpleNamespace
from unittest.mock import patch


EXPERIMENT = Path(__file__).resolve().parent
ROOT = EXPERIMENT.parents[1]
SPLIT = ROOT / "Testing/ResearchRuns/dec04_split_v1/split.json"
DATASET = ROOT / "Testing/ResearchRuns/dec04_dataset_v2"
SPLIT_SHA = "df8204647593dd5e6a6ea8ea31bb4c6f3fb6792121b03ba51464a5ad13a7bcd4"
ENGINE_SHA = "3e97595e39034e0cb69bbfa9c19ec0fbc89868f54a55d769695f3d7618720fc7"
PHASE = "post-prune-completed"
SCOPE = "train_fixed_12"
STEPS = ("3000", "4000")
VIEWS = (
    "DSCF5566.JPG", "DSCF5592.JPG", "DSCF5618.JPG", "DSCF5644.JPG",
    "DSCF5671.JPG", "DSCF5697.JPG", "DSCF5723.JPG", "DSCF5750.JPG",
    "DSCF5776.JPG", "DSCF5802.JPG", "DSCF5828.JPG", "DSCF5856.JPG",
)
WEIGHTS = {
    "https://download.pytorch.org/models/vgg16-397923af.pth":
        "397923af8e79cdbb6a7127f12361acd7a2f83e06b05044ddf496e83de57a5bf0",
    "https://raw.githubusercontent.com/richzhang/PerceptualSimilarity/master/lpips/weights/v0.1/vgg.pth":
        "a78928a0af1e5f0fcb1f3b9e8f8c3a2a5a3de244d830ad5c1feddc79b8432868",
}
RUNTIME = (
    "diagnostics/dec04_heldout/evaluate.py",
    "diagnostics/dec04_heldout/split.py",
    "diagnostics/metal_native_child_sort_v1/monitor.py",
    "diagnostics/metal_native_child_sort_v1/native.py",
    "diagnostics/metal_contributor_trace_v1/run_common.py",
    "Testing/Tools/appearance/triangle_dec02_qualification.py",
    "Testing/Tools/attribution/triangle_context29_gaussian_band_audit.py",
    "Production/diff_triangle_rasterization/__init__.py",
    "Production/scene/__init__.py",
    "Production/scene/cameras.py",
    "Production/scene/colmap_loader.py",
    "Production/scene/triangle_model.py",
    "Production/triangle_renderer/__init__.py",
    "Production/utils/general_utils.py",
    "Production/utils/graphics_utils.py",
    "Production/lpipsPyTorch/modules/lpips.py",
    "Production/lpipsPyTorch/modules/networks.py",
    "Production/lpipsPyTorch/modules/utils.py",
)


def require(valid, message):
    if not valid:
        raise ValueError(message)


def is_sha(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def physical(path, *, inside=ROOT, directory=False):
    q = Path(path).resolve(strict=True)
    require(q.is_relative_to(inside) and (q.is_dir() if directory else q.is_file()),
            "Missing input or input outside the authorized project directory")
    return q


def relative_input(name, *, directory=False):
    path = Path(name)
    require(not path.is_absolute() and ".." not in path.parts, "Expected a project-relative input")
    return physical(ROOT / path, inside=EXPERIMENT, directory=directory)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def document(path, pin=None):
    data = path.read_bytes()
    if pin is not None:
        require(is_sha(pin) and hashlib.sha256(data).hexdigest() == pin, f"Changed JSON: {path.name}")
    return json.loads(data)


def runtime_pins():
    return {name: digest(physical(ROOT / name)) for name in RUNTIME}


def check_scope(plan, lineage):
    require(plan["schema"] == 1 and plan["experiment_id"] == "TS-T309"
            and plan["scope"] == SCOPE and plan["checkpoint_phase"] == PHASE,
            "Expected the TS-T309 post-prune training evaluation")
    require(lineage["schema"] == 1 and lineage["experiment_id"] == "TS-T309"
            and lineage["id"] == plan["lineage"]["id"] and isinstance(lineage["id"], str)
            and 0 < len(lineage["id"]) <= 80 and lineage["nominal_iterations"] == 4000
            and lineage["phase"] == PHASE and is_sha(lineage["protocol_sha256"])
            and is_sha(lineage["trace_sha256"]), "Lineage identity or checkpoint phase differs")
    require(set(plan["checkpoints"]) == set(lineage["checkpoints"]) == set(STEPS)
            and all(is_sha(lineage["checkpoints"][step])
                    and lineage["checkpoints"][step] == plan["checkpoints"][step]["sha256"] for step in STEPS)
            and lineage["checkpoints"]["3000"] != lineage["checkpoints"]["4000"],
            "Checkpoint identities disagree with the sealed lineage")


def train_inventory(split):
    rows = split["images"]
    train = {row["name"]: row["sha256"] for row in rows if row["split"] == "train"}
    final = {row["name"] for row in rows if row["split"] == "final"}
    require(len(rows) == 292 and len(train) == 255 and len(final) == 37 and not train.keys() & final,
            "Frozen training split differs")
    names = sorted(train)
    require(tuple(names[i * 254 // 11] for i in range(12)) == VIEWS
            and all(is_sha(train[name]) for name in VIEWS), "Fixed training cameras differ")
    return train


def inspect_checkpoint(spec, step):
    path = relative_input(spec["path"])
    side = document(physical(path.with_suffix(".json"), inside=EXPERIMENT))
    require(side["iteration"] == step and side["sha256"] == spec["sha256"]
            and side["resumable"] is True and type(side["bytes"]) is int
            and 0 < side["bytes"] <= 256 * 1024**2 and side["bytes"] == path.stat().st_size
            and type(side["population"]) is int and side["population"] > 0,
            "Unexpected completed checkpoint sidecar")
    return path, side


def prepare(plan_file, plan_sha):
    plan = document(physical(plan_file, inside=EXPERIMENT), plan_sha)
    require(plan["runtime_sha256"] == runtime_pins(), "Evaluation runtime changed")
    lineage = document(relative_input(plan["lineage"]["path"]), plan["lineage"]["sha256"])
    check_scope(plan, lineage)
    checkpoints = {step: inspect_checkpoint(plan["checkpoints"][step], int(step)) for step in STEPS}
    cache = relative_input(plan["torch_cache"], directory=True)
    weight_folder = physical(cache / "hub/checkpoints", inside=cache, directory=True)
    weights = {}
    for url, pin in WEIGHTS.items():
        expected_path = weight_folder / url.rsplit("/", 1)[1]
        path = physical(expected_path, inside=weight_folder)
        require(path == expected_path and digest(path) == pin, f"Changed offline weight: {path.name}")
        weights[url] = path
    train = train_inventory(document(physical(SPLIT), SPLIT_SHA))
    image_root = physical(DATASET / "images_2", directory=True)
    images = {}
    for name in VIEWS:
        data = physical(image_root / name, inside=image_root).read_bytes()
        require(hashlib.sha256(data).hexdigest() == train[name], f"Training image changed: {name}")
        images[name] = data
    dataset = physical(DATASET, directory=True)
    frozen = document(physical(dataset / "summary.json", inside=dataset))
    pins = frozen["model_hashes"]
    require(frozen["status"] == "PASS" and frozen["registered"] == 255
            and {"images.bin", "cameras.bin"} <= pins.keys(), "Frozen training map differs")
    sparse = physical(dataset / "sparse/0", inside=dataset, directory=True)
    for name, pin in pins.items():
        require(Path(name).name == name and is_sha(pin) and digest(physical(sparse / name, inside=sparse)) == pin,
                f"Changed training map file: {name}")
    return SimpleNamespace(plan=plan, lineage=lineage, cache=cache, weights=weights, train=train,
                           images=images, sparse=sparse, map_pins=pins, checkpoints=checkpoints)


def load_checkpoint(torch, item, map_pins):
    path, side = item
    with path.open("rb") as stream:
        data = stream.read(side["bytes"] + 1)
    require(len(data) == side["bytes"] and hashlib.sha256(data).hexdigest() == side["sha256"],
            "Checkpoint bytes differ from the sealed sidecar")
    state = torch.load(BytesIO(data), map_location="cpu", weights_only=True)
    binding = state["binding"]
    require(state["schema"] == 1 and state["iteration"] == side["iteration"]
            and state["optimizer"] is not None
            and state["arrays"]["_triangles_points"].shape[0] == side["population"]
            and binding["split_sha256"] == SPLIT_SHA and binding["model"] == map_pins
            and binding["renderer_sha256"] == ENGINE_SHA and binding["resolved_options"]["iterations"] == 4000,
            "Checkpoint payload or nominal 4000 binding differs")
    return state


def verify_states(torch, inputs):
    states = {step: load_checkpoint(torch, inputs.checkpoints[step], inputs.map_pins) for step in STEPS}
    require(states["3000"]["binding"] == states["4000"]["binding"], "Checkpoint training bindings differ")
    return states


def local_criterion(torch, inputs):
    from lpipsPyTorch.modules.lpips import LPIPS
    from torchvision.models import _api

    def load_local(url, *args, **kwargs):
        require(url in inputs.weights, "Unexpected weight URL")
        with inputs.weights[url].open("rb") as stream:
            require(hashlib.file_digest(stream, "sha256").hexdigest() == WEIGHTS[url],
                    "Offline weight changed before load")
            stream.seek(0)
            return torch.load(stream, map_location="cpu", weights_only=True)

    torch.hub.set_dir(str(inputs.cache / "hub"))
    with patch.object(torch.hub, "load_state_dict_from_url", load_local), \
         patch.object(_api, "load_state_dict_from_url", load_local):
        return LPIPS("vgg", "0.1").to("mps").eval()


def compare_quality(baseline, candidate):
    require(set(baseline) == set(candidate) == set(VIEWS), "Expected the same 12 training views")
    keys = set(baseline[VIEWS[0]])
    require({"psnr", "ssim", "lpips", "detail_mae", "fine_relative_error"} <= keys, "Missing key quality metric")
    paired = {}
    for name in VIEWS:
        before, after = baseline[name], candidate[name]
        require(set(before) == set(after) == keys and all(
            type(v) in (int, float) and math.isfinite(v) for arm in (before, after) for v in arm.values()),
            f"Missing or nonfinite quality metric: {name}")
        paired[name] = {key: after[key] - before[key] for key in sorted(keys)}
    relative = {key: (math.fsum(candidate[n][key] / baseline[n][key] - 1 for n in VIEWS) / len(VIEWS)
                      if all(baseline[n][key] > 0 for n in VIEWS) else None)
                for key in ("detail_mae", "fine_relative_error")}
    worst = min(VIEWS, key=lambda name: paired[name]["psnr"])
    return dict(scope="Descriptive comparison on the fixed training views", delta_direction="4000 minus 3000",
                per_camera_delta=paired,
                mean_delta={key: math.fsum(row[key] for row in paired.values()) / len(VIEWS) for key in sorted(keys)},
                mean_relative_delta=relative, worst_psnr_camera=worst, worst_psnr_delta=paired[worst]["psnr"],
                cameras_with_detail_improvement=sum(row["detail_mae"] < 0 for row in paired.values()))


def evaluate(args, inputs):
    output = args.output.absolute()
    require(output.parent.resolve(strict=True) == output.parent and output.parent.is_relative_to(EXPERIMENT)
            and not output.exists() and not output.is_symlink(), "Use a fresh evaluation output inside this experiment")
    stability = physical(args.stability, inside=EXPERIMENT)
    os.environ.update(TRIANGLE_METAL_TRAIN="1", TRIANGLE_METAL_TILELIST="1",
                      TRIANGLE_METAL_TILELIST_SIMD_BACKWARD="1", TRIANGLE_METAL_TILELIST_BACKWARD="0",
                      TRIANGLE_METAL_SAVEDSTATE_BACKWARD="0", TRIANGLE_METAL_COMPARE="0",
                      TRIANGLE_PROFILE="0", TRIANGLE_PROFILE_DEEP="0")
    for name in ("Testing/Tools/appearance", "Testing/Tools/attribution", "diagnostics/dec04_heldout",
                 "diagnostics/metal_contributor_trace_v1", "diagnostics/metal_native_child_sort_v1"):
        sys.path.insert(0, str(physical(ROOT / name, directory=True)))
    import numpy as np
    import torch
    from PIL import Image
    from evaluate import edge_metrics
    import monitor
    from native import verify_engine
    from run_common import atomic_json
    from scene import TriangleModel
    from scene.cameras import Camera
    from scene.colmap_loader import qvec2rotmat, read_extrinsics_binary, read_intrinsics_binary
    from triangle_dec02_qualification import image_metrics
    from triangle_renderer import render
    from utils.general_utils import PILtoTorch
    from utils.graphics_utils import focal2fov

    states = verify_states(torch, inputs)
    poses = {row.name: row for row in read_extrinsics_binary(inputs.sparse / "images.bin").values()}
    optics = read_intrinsics_binary(inputs.sparse / "cameras.bin")
    require(set(poses) == inputs.train.keys(), "Camera map is not the frozen training-only map")
    require(verify_engine() == ENGINE_SHA, "Original renderer engine changed")
    started = datetime.now(timezone.utc)
    with monitor.NativeRun(output) as run, torch.no_grad():
        times = []
        original_now = monitor.now

        def mark():
            stamp = original_now()
            times.append(stamp)
            return stamp

        with patch.object(monitor, "now", mark):
            monitor.qualified_gpu(run.path, stability)
        require(len(times) == 1 and started <= times[0], "GPU freshness timestamp missing")
        criterion = local_criterion(torch, inputs)
        camera_images, camera_receipts = {}, {}
        for i, name in enumerate(VIEWS):
            pose = poses[name]
            lens = optics[pose.camera_id]
            require(lens.model == "PINHOLE", "Unexpected training camera projection")
            with Image.open(BytesIO(inputs.images[name])) as image:
                size = tuple(round(v / 2) for v in image.size)
                gt = PILtoTorch(image, size)[:3]
            cam = Camera(i, qvec2rotmat(pose.qvec).T, np.asarray(pose.tvec),
                         focal2fov(lens.params[0], lens.width), focal2fov(lens.params[1], lens.height),
                         gt, None, Path(name).stem, i, data_device="mps")
            camera_images[name] = cam, gt
            camera_receipts[name] = dict(width=size[0], height=size[1], image_sha256=inputs.train[name])
        pipe = SimpleNamespace(debug=False, depth_ratio=0., convert_SHs_python=False)
        bg = torch.zeros(3, device="mps")
        result = {}
        for step, state in states.items():
            model = TriangleModel(state["scalars"]["max_sh_degree"])
            for key, value in state["arrays"].items():
                setattr(model, key, value.to("mps"))
            for key, value in state["scalars"].items():
                setattr(model, key, value)
            per_camera = {}
            for name, (cam, gt) in camera_images.items():
                pred = render(cam, model, pipe, bg)["render"]
                require(pred.shape == gt.shape and bool(torch.isfinite(pred).all()), f"Invalid render: {name}")
                pred = pred.clamp(0, 1)
                im = pred.cpu().numpy().transpose(1, 2, 0).astype(float)
                target = gt.numpy().transpose(1, 2, 0).astype(float)
                row = image_metrics(im, target) | edge_metrics(im, target)
                row["lpips"] = float(criterion(pred[None], cam.original_image[:3][None]))
                require(all(math.isfinite(v) for v in row.values()), f"Nonfinite metric: {name}")
                per_camera[name] = row
            result[step] = dict(checkpoint_sha256=inputs.checkpoints[step][1]["sha256"],
                                population=inputs.checkpoints[step][1]["population"], per_camera=per_camera,
                                mean={key: math.fsum(r[key] for r in per_camera.values()) / len(VIEWS)
                                      for key in next(iter(per_camera.values()))})
            torch.mps.synchronize()
            del model
            torch.mps.empty_cache()
        atomic_json(run.path / "evaluation.json", dict(
            status="PASS", scope=SCOPE, experiment_id="TS-T309", checkpoint_phase=PHASE,
            plan_sha256=args.plan_sha256, lineage_sha256=inputs.plan["lineage"]["sha256"],
            lineage=inputs.lineage, evaluator_sha256=digest(Path(__file__).resolve()),
            runtime_sha256=inputs.plan["runtime_sha256"], split_sha256=SPLIT_SHA,
            original_engine_sha256=ENGINE_SHA, map_hashes=inputs.map_pins,
            weight_sha256={path.name: WEIGHTS[url] for url, path in inputs.weights.items()},
            started_utc=started.isoformat(), slow_gate_checked_utc=times[0].isoformat(),
            finished_utc=datetime.now(timezone.utc).isoformat(),
            gate_hashes={name: digest(run.path / name) for name in ("gpu_slow_gate.json", "gpu_gate.json")},
            development_cameras=camera_receipts, checkpoints=result,
            comparison=compare_quality(result["3000"]["per_camera"], result["4000"]["per_camera"])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runtime-pins", action="store_true")
    parser.add_argument("--preflight", action="store_true")
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--plan-sha256")
    parser.add_argument("--stability", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.runtime_pins:
        print(json.dumps(runtime_pins(), indent=2))
        return
    if args.plan is None or not is_sha(args.plan_sha256):
        parser.error("Require --plan and --plan-sha256")
    try:
        inputs = prepare(args.plan, args.plan_sha256)
        if args.preflight:
            import torch
            verify_states(torch, inputs)
            print(json.dumps(dict(status="INPUTS_VERIFIED", plan_sha256=args.plan_sha256,
                                  development_cameras=list(VIEWS))))
            return
        if args.stability is None or args.output is None:
            parser.error("Require --stability and --output for GPU evaluation")
        evaluate(args, inputs)
    except (OSError, ValueError, KeyError, TypeError, ArithmeticError) as error:
        parser.exit(1, f"Cannot complete training-view evaluation: {error}\n")


if __name__ == "__main__":
    main()
