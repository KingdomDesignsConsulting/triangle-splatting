"""Isolate a bounded set of pixel contributions to one native edge-normal value."""
import argparse
import json
import math
import os
from pathlib import Path
import sys

import numpy as np

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[1]
sys.path.insert(0, str(ROOT / "Testing/TS-T297_original-repeatability"))
from repeatability import ENGINE_SHA, heldout, NativeRun, qualified_gpu, verify_engine


def examine(torch, fn, args):
    width, height, _ = args[-3:]
    native = fn(*args)
    torch.mps.synchronize()
    start = native[0].detach().cpu().numpy()
    another = fn(*args)[0].detach().cpu().numpy()
    diff = np.abs(start - another)
    if not np.isfinite(diff).all() or not np.any(diff != 0):
        raise ValueError("No finite native edge variation for target selection")
    triangle, edge, axis = (int(i) for i in np.unravel_index(diff.argmax(), diff.shape))
    # Conservative tile membership and the actual three projected halfplanes.
    ranges = args[0].detach().cpu().numpy().reshape(-1, 2)
    ids = args[1].detach().cpu().numpy().reshape(-1)
    normals = args[2][triangle].detach().cpu().numpy().reshape(3, 2)
    offsets = args[3][triangle].detach().cpu().numpy().reshape(3)
    tiles_x = (width + 15) // 16
    pixels = []
    for tile, (first, end) in enumerate(ranges):
        if not np.any(ids[first:end] == triangle):
            continue
        x0, y0 = (tile % tiles_x) * 16, (tile // tiles_x) * 16
        for y in range(y0, min(y0 + 16, height)):
            for x in range(x0, min(x0 + 16, width)):
                if np.all(normals @ [x, y] + offsets <= 0):
                    pixels.append((x, y))
    if not pixels:
        raise ValueError("Selected triangle has no covered test pixels")
    if len(pixels) > 48:
        points = np.linspace(0, len(pixels) - 1, 48, dtype=int)
        pixels = [pixels[i] for i in points]
    seeds = [args[i].detach().cpu().contiguous() for i in (11, 12)]
    work = [torch.zeros_like(s) for s in seeds]

    def replay(selected):
        for s, w in zip(seeds, work):
            w.zero_()
            for x, y in selected:
                w[:, y, x] = s[:, y, x]
        inputs = list(args)
        inputs[11], inputs[12] = (w.to("mps") for w in work)
        values = fn(*inputs)
        torch.mps.synchronize()
        return float(values[0][triangle, edge, axis].item())

    contributions = [replay([pixel]) for pixel in pixels]
    repeated = [replay([pixel]) for pixel in pixels]
    observed = [replay(pixels) for _ in range(12)]
    if not np.isfinite(contributions + repeated + observed).all():
        raise ValueError("Nonfinite contribution capture")
    rng = np.random.default_rng(301)
    sums = []
    for indices in [list(range(len(pixels))), list(reversed(range(len(pixels)))),
                    *(rng.permutation(len(pixels)) for _ in range(256))]:
        value = np.float32(0)
        for i in indices:
            value = np.float32(value + np.float32(contributions[i]))
        sums.append(float(value))
    accurate = math.fsum(contributions)
    return native, dict(
        triangle=triangle, edge=edge, axis=axis, full_seed_orig_repeat_max=float(diff.max()),
        trace_scope="Individual VJPs use the stock native kernel with all seeds zero except one pixel. The bounded aggregate keeps exactly these pixel seeds.",
        pixels=[dict(x=x, y=y, value=value, repeated=repeat)
                for (x, y), value, repeat in zip(pixels, contributions, repeated)],
        pixel_bitwise_exact=np.array_equal(np.array(contributions, "float32").view("uint32"),
                                            np.array(repeated, "float32").view("uint32")),
        nonzero_contributions=sum(x != 0 for x in contributions), float64_reference=accurate,
        float32_forward=sums[0], float32_reverse=sums[1],
        float32_order_min=min(sums), float32_order_max=max(sums), native_aggregates=observed,
        native_in_sampled_float32_range=all(min(sums) <= v <= max(sums) for v in observed))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--stability", type=Path, required=True)
    args = cli.parse_args()
    if not args.output.resolve().is_relative_to(RUN):
        cli.error("Output must remain inside TS-T301")
    os.environ.update(TRIANGLE_METAL_TRAIN="1", TRIANGLE_METAL_TILELIST="1",
                      TRIANGLE_METAL_TILELIST_SIMD_BACKWARD="1", TRIANGLE_METAL_TILELIST_BACKWARD="0",
                      TRIANGLE_METAL_SAVEDSTATE_BACKWARD="0", TRIANGLE_PROFILE="0", TRIANGLE_PROFILE_DEEP="0")
    import torch
    import diff_triangle_rasterization as raster
    from triangle_renderer import render
    from utils.loss_utils import l1_loss, ssim

    original = raster._metal_raster
    with NativeRun(args.output) as run:
        if verify_engine() != ENGINE_SHA:
            raise ValueError("Protected renderer changed")
        qualified_gpu(run.path, args.stability)
        model, pipe, bg, cameras = heldout(torch)
        pipe.depth_ratio = 1.0
        camera = cameras[0]

        class Capture:
            def __getattr__(self, key):
                return getattr(original, key)

            def raster_backward_full_tilelist_simd(self, *native_args):
                values, record = examine(torch, original.raster_backward_full_tilelist_simd, native_args)
                record["camera"] = camera.image_name
                with (run.path / "contributions.json").open("x") as stream:
                    json.dump(record, stream, indent=2, allow_nan=False)
                    stream.write("\n")
                return values

        try:
            raster._metal_raster = Capture()
            out = render(camera, model, pipe, bg)
            image = out["render"]
            target = camera.original_image[:3].to("mps")
            loss = (.8 * l1_loss(image, target) + .2 * (1 - ssim(image, target))
                    + .0055 * model.get_opacity.abs().mean()
                    + 0.0 * (1 - (out["rend_normal"] * out["surf_normal"]).sum(dim=0)).mean()
                    + 0.0 * out["rend_dist"].mean())
            loss.backward()
            torch.mps.synchronize()
        finally:
            raster._metal_raster = original


if __name__ == "__main__":
    main()
