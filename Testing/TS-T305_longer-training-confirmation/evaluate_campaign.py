"""Draft TS-T305 evaluator for a preflighted campaign on the private runtime."""
import argparse
import hashlib
from io import BytesIO
import json
import math
import os
from pathlib import Path
import re
import sys

from score_campaign import expected_order
from validate_campaign import checked_path, digest, read, require, validate_campaign


EXPERIMENT = Path(__file__).resolve().parent
ROOT = EXPERIMENT.parents[1]
SPLIT = ROOT / "Testing/ResearchRuns/dec04_split_v1/split.json"
PARITY = ROOT / "Testing/dec07-expanded-simd"
MAX_STATE_BYTES = 160 * 1024 * 1024
RUNTIME_FILES = (
    "Testing/dec07-expanded-simd/expanded_parity.py",
    "diagnostics/metal_native_child_sort_v1/monitor.py",
    "diagnostics/metal_native_child_sort_v1/native.py",
    "diagnostics/metal_contributor_trace_v1/run_common.py",
    "Production/diff_triangle_rasterization/__init__.py",
    "Production/scene/cameras.py",
    "Production/scene/colmap_loader.py",
    "Production/triangle_renderer/__init__.py",
    "Production/utils/general_utils.py",
    "Production/utils/graphics_utils.py",
)


def private_input(path, *, directory=False):
    physical = path.resolve(strict=True)
    require(physical.is_relative_to(ROOT), "Private fixture resolves outside the checkout")
    return checked_path(physical, directory=directory)


def verified_json(path, expected_sha):
    content = checked_path(path).read_bytes()
    require(hashlib.sha256(content).hexdigest() == expected_sha, f"Changed input: {path.name}")
    return json.loads(content)


def training_cameras(campaign, manifest):
    contract = manifest["evaluation"]
    split = verified_json(private_input(SPLIT), manifest["inputs"]["split"])
    entries = split["images"]
    train = {Path(row["name"]).stem: row["sha256"] for row in entries if row["split"] == "train"}
    final = {Path(row["name"]).stem for row in entries if row["split"] == "final"}
    require(len(entries) == 292 and len(train) == 255 and len(final) == 37 and not (train.keys() & final),
            "Unexpected frozen camera split")
    clear = verified_json(campaign / "development_cameras.json", contract["camera_manifest_sha256"])
    names = [row["id"] for row in clear]
    require(len(names) == len(set(names)) == 3 and names == contract["development_cameras"],
            "Unexpected development camera manifest")
    require(all(row["id"] in train and train[row["id"]] == row["image_sha256"] for row in clear)
            and all(row["camera"] in train for row in manifest["steps"]),
            "Campaign uses a camera outside the training split")
    return clear


def checkpoint_state(torch, campaign, receipt, population):
    path = checked_path(campaign / receipt["checkpoint"])
    sidecar = read(path.with_suffix(".json"))
    require(0 < sidecar["bytes"] <= MAX_STATE_BYTES and sidecar["sha256"] == receipt["sha256"],
            "Checkpoint size or digest exceeds the sealed contract")
    with path.open("rb") as stream:
        content = stream.read(sidecar["bytes"] + 1)
    require(len(content) == sidecar["bytes"], "Checkpoint size differs from the sealed contract")
    require(hashlib.sha256(content).hexdigest() == receipt["sha256"],
            f"Final checkpoint changed: {receipt['id']}")
    state = torch.load(BytesIO(content), map_location="cpu", weights_only=True)
    require(state["schema"] == 1 and state["iteration"] == 1550
            and state["arrays"]["_triangles_points"].shape[0] == population,
            "Unexpected final checkpoint contents")
    return state


def evaluate(torch, render, model, pipe, background, cameras, state):
    arrays, scalars = state["arrays"], state["scalars"]
    for name, value in arrays.items():
        setattr(model, name, value.to("mps").detach())
    for name, value in scalars.items():
        setattr(model, name, value)
    scores = {}
    with torch.no_grad():
        for camera in cameras:
            image = render(camera, model, pipe, background)["render"]
            require(bool(torch.isfinite(image).all()), "Nonfinite rendering for a development camera")
            mse = float((image.clamp(0, 1) - camera.original_image[:3].to("mps")).square().mean())
            require(math.isfinite(mse) and mse >= 0, "Nonfinite or negative rendering error")
            scores[camera.image_name] = -10 * math.log10(max(mse, 1e-30))
    return scores


def run(campaign, expected_sha, stability, evaluation_id):
    validation = validate_campaign(campaign, expected_sha, EXPERIMENT)
    require(re.fullmatch(r"eval-[a-z0-9-]{1,48}", evaluation_id), "Invalid evaluation ID")
    destination = campaign / evaluation_id
    require(destination.resolve() == destination and not destination.exists(), "Use a fresh evaluation directory")
    manifest = verified_json(campaign / "campaign.json", expected_sha)
    contract = manifest["evaluation"]
    require([receipt["id"] for receipt in validation["runs"]] == expected_order(contract["blocks"]),
            "Evaluation requires all 16 balanced blocks in their frozen order")
    evaluator_sha = digest(Path(__file__).resolve())
    require(evaluator_sha == manifest["evaluation"]["evaluator_sha256"], "Evaluator changed")
    runtime = manifest["evaluation"]["runtime_sha256"]
    require(set(runtime) == set(RUNTIME_FILES)
            and all(digest(private_input(ROOT / name)) == runtime[name] for name in RUNTIME_FILES),
            "Private evaluation source differs from the frozen manifest")
    development = training_cameras(campaign, manifest)
    parity = private_input(PARITY, directory=True)
    stability = private_input(stability)

    os.environ.update(TRIANGLE_METAL_TRAIN="1", TRIANGLE_METAL_TILELIST="1",
                      TRIANGLE_METAL_TILELIST_SIMD_BACKWARD="1", TRIANGLE_METAL_TILELIST_BACKWARD="0",
                      TRIANGLE_METAL_SAVEDSTATE_BACKWARD="0", TRIANGLE_PROFILE="0", TRIANGLE_PROFILE_DEEP="0")
    sys.path.insert(0, str(parity))
    import torch
    from expanded_parity import heldout
    from monitor import NativeRun, qualified_gpu
    from native import verify_engine
    from run_common import atomic_json
    from triangle_renderer import render

    engine = verify_engine()
    require(engine == manifest["inputs"]["original_engine"], "Original evaluator renderer changed")
    with NativeRun(destination) as output:
        qualified_gpu(output.path, stability)
        model, pipe, background, cameras = heldout(torch)
        pipe.depth_ratio = 1.0
        require([(c.image_name, c.image_width, c.image_height) for c in cameras] ==
                [(c["id"], c["width"], c["height"]) for c in development],
                "Loaded development cameras differ from the manifest")
        scores = []
        for receipt in validation["runs"]:
            state = checkpoint_state(torch, campaign, receipt, manifest["steps"][-1]["population"])
            require(state["binding"]["split_sha256"] == manifest["inputs"]["split"]
                    and state["binding"]["renderer_sha256"] == engine, "Checkpoint binding changed")
            psnr = evaluate(torch, render, model, pipe, background, cameras, state)
            scores.append({"id": receipt["id"], "checkpoint_sha256": receipt["sha256"], "psnr_db": psnr})
        torch.mps.synchronize()
        atomic_json(output.path / "evaluation.json", {
            "campaign_sha256": expected_sha, "original_engine_sha256": engine,
            "evaluator_sha256": evaluator_sha,
            "camera_manifest_sha256": manifest["evaluation"]["camera_manifest_sha256"], "runs": scores})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--stability", required=True, type=Path)
    parser.add_argument("--evaluation-id", required=True)
    args = parser.parse_args()
    run(args.campaign.absolute(), args.manifest_sha256, args.stability, args.evaluation_id)


if __name__ == "__main__":
    main()
