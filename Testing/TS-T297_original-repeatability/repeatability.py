"""Repeat frozen Bonsai forward/backward passes without optimizer updates."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "Testing/dec07-expanded-simd"))
from expanded_parity import CANDIDATE, CANDIDATE_SHA, FIELDS, HELDOUT_SHA, heldout, load_candidate
from monitor import NativeRun, qualified_gpu
from native import verify_engine
from run_common import atomic_json, sha

RESUME = ROOT / "Testing/ResearchRuns/dec04_train_main_v3/resume_2500.pt"
RESUME_SHA = "2245b70246af13b83c56ad9d9da4aae2f191e083bee4d71dc24ac3f128333e00"
ENGINE_SHA = "3e97595e39034e0cb69bbfa9c19ec0fbc89868f54a55d769695f3d7618720fc7"


def bits(tensor):
    array = tensor.detach().cpu().contiguous().numpy()
    return hashlib.sha256(array.tobytes()).hexdigest()


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--arm", choices=("original", "simd"), required=True)
    cli.add_argument("--stability", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--native-output", type=Path)
    args = cli.parse_args()
    output = args.output.resolve()
    campaign = {"original": "TS-T297_original-repeatability", "simd": "TS-T298_simd-repeatability"}
    if not output.is_relative_to(ROOT / "Testing" / campaign[args.arm]):
        cli.error("Output must reside in its versioned experiment")
    if args.native_output and not args.native_output.resolve().is_relative_to(
            ROOT / "Testing/TS-T301_backward-accumulation-isolation"):
        cli.error("Native evidence must reside in TS-T301")
    if args.native_output and (args.arm != "original" or args.native_output.exists()):
        cli.error("Native evidence requires a fresh output and the original arm")
    os.environ.update(TRIANGLE_METAL_TRAIN="1", TRIANGLE_METAL_TILELIST="1",
                      TRIANGLE_METAL_TILELIST_SIMD_BACKWARD="1", TRIANGLE_METAL_TILELIST_BACKWARD="0",
                      TRIANGLE_METAL_SAVEDSTATE_BACKWARD="0", TRIANGLE_PROFILE="0", TRIANGLE_PROFILE_DEEP="0")
    import torch
    import diff_triangle_rasterization as raster
    from triangle_renderer import render
    from utils.loss_utils import l1_loss, ssim

    original = raster._metal_raster
    cases = (("late", 0), ("late", 1), ("late", 2), ("resume", 0))
    with NativeRun(output) as run:
        if verify_engine() != ENGINE_SHA or sha(CANDIDATE) != CANDIDATE_SHA or sha(RESUME) != RESUME_SHA:
            raise ValueError("Protected experiment input changed")
        qualified_gpu(run.path, args.stability)
        candidate = load_candidate(CANDIDATE) if args.arm == "simd" else None
        if args.native_output:
            from native_boundary import NativeCapture
            trace = NativeCapture(original, args.native_output.resolve())
        else:
            trace = None

        class Builder:
            def __getattr__(self, key):
                return getattr(original, key)

            def build_tilelist(self, *inputs):
                return (candidate or original).build_tilelist(*inputs)

        atomic_json(run.path / "protocol.json", dict(arm=args.arm, cases=cases, repeats=8,
            source_sha256=sha(__file__), candidate=CANDIDATE_SHA, engine=ENGINE_SHA,
            late_checkpoint=HELDOUT_SHA, resume_checkpoint=RESUME_SHA,
            gradient_tolerance=[1e-6, 1e-5], forward_tolerance=[2e-6, 2e-5]))
        model, pipe, bg, cameras = heldout(torch)
        pipe.depth_ratio = 1.0
        builder = Builder()
        rows = []
        try:
            for state, index in cases:
                if state == "resume":
                    checkpoint = torch.load(RESUME, map_location="cpu", weights_only=True)
                    for name, tensor in checkpoint["arrays"].items():
                        value = tensor.to("mps").detach()
                        if name in checkpoint["parameters"]:
                            value.requires_grad_(True)
                        setattr(model, name, value)
                    for name, value in checkpoint["scalars"].items():
                        setattr(model, name, value)
                camera = cameras[index]
                fields = [getattr(model, field) for field in FIELDS]
                initial_hashes = [bits(param) for param in fields]
                target = camera.original_image[:3].to("mps")
                records = []
                for repeat in range(8):
                    # Inspect one native call with unaltered arguments. The other seven
                    # samples use the same original native method without extra launches.
                    raster._metal_raster = trace if trace and not rows and repeat == 0 else builder
                    outputs = render(camera, model, pipe, bg)
                    image = outputs["render"]
                    image_loss = .8 * l1_loss(image, target) + .2 * (1 - ssim(image, target))
                    loss = (image_loss + .0055 * model.get_opacity.abs().mean()
                            + 0.0 * (1 - (outputs["rend_normal"] * outputs["surf_normal"]).sum(dim=0)).mean()
                            + 0.0 * outputs["rend_dist"].mean())
                    grads = torch.autograd.grad(loss, fields, allow_unused=True)
                    torch.mps.synchronize()
                    captures = {k: g.detach().cpu().contiguous().numpy()
                                for k, g in zip(FIELDS, grads) if g is not None}
                    np.savez(run.path / f"{state}-{index}-{repeat}.npz", **captures)
                    records.append({"forward": {k: bits(v) for k, v in outputs.items()
                                               if isinstance(v, torch.Tensor)}, "loss": bits(loss),
                                    "fields": sorted(captures)})
                if initial_hashes != [bits(param) for param in fields]:
                    raise ValueError("Frozen parameters changed")
                rows.append(dict(state=state, index=index, camera=camera.image_name,
                                 resolution=[camera.image_width, camera.image_height], records=records))
                atomic_json(run.path / "partial.json", rows)
                print(state, camera.image_name, "8 repetitions completed", flush=True)
        finally:
            raster._metal_raster = original
        atomic_json(run.path / "summary.json", rows)


if __name__ == "__main__":
    main()
