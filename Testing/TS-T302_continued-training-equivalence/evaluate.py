"""Evaluate the prespecified ten-step screen on frozen training cameras."""
import argparse
import json
import math
import os
from pathlib import Path
import sys

import numpy as np

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[1]
sys.path.insert(0, str(ROOT / "Testing/dec07-expanded-simd"))
from expanded_parity import FIELDS, heldout
from monitor import NativeRun, qualified_gpu
from native import verify_engine
from run_common import atomic_json, sha

RESUME = ROOT / "Testing/ResearchRuns/dec04_train_main_v3/resume_2500.pt"
ENGINE_SHA = "3e97595e39034e0cb69bbfa9c19ec0fbc89868f54a55d769695f3d7618720fc7"


def read(path):
    return json.loads(path.read_text())


def summarize(torch, run):
    from triangle_renderer import render
    protocol = read(RUN / "experiment.json")
    if sha(RESUME) != protocol["checkpoint_sha256"]:
        raise ValueError("Resume changed")
    initial = torch.load(RESUME, map_location="cpu", weights_only=True)
    model, pipe, bg, cams = heldout(torch)
    pipe.depth_ratio = 1.0
    runs = {}
    sequence = None

    def rms(tensor):
        return float(tensor.double().square().mean().sqrt())

    for arm in protocol["order"]:
        folder = RUN / arm
        if read(folder / "restore_exact.json")["status"] != "PASS":
            raise ValueError("Restore did not pass")
        rows = read(folder / "steps_complete.json")
        signature = [(row["camera"], row["population"]) for row in rows]
        sequence = signature if sequence is None else sequence
        if len(rows) != 10 or sequence != signature or not all(math.isfinite(row["loss"]) for row in rows):
            raise ValueError("Continuation control changed")
        artifact = folder / "resume_2510.pt"
        if sha(artifact) != read(artifact.with_suffix(".json"))["sha256"]:
            raise ValueError("Final state checksum changed")
        state = torch.load(artifact, map_location="cpu", weights_only=True)
        losses = [row["loss"] for row in rows]
        params = {name: rms(state["arrays"][name] - initial["arrays"][name]) for name in FIELDS}
        moments = {}
        for group, start_group in zip(state["optimizer"]["param_groups"], initial["optimizer"]["param_groups"], strict=True):
            final, = group["params"]
            before, = start_group["params"]
            a, b = state["optimizer"]["state"][final], initial["optimizer"]["state"][before]
            if int(a["step"] - b["step"]) != 10 or group["name"] != start_group["name"]:
                raise ValueError("Unexpected Adam counters")
            for name in ("exp_avg", "exp_avg_sq"):
                moments[f"{group['name']}/{name}"] = rms(a[name] - b[name])
        for key, val in state["arrays"].items():
            setattr(model, key, val.to("mps").detach())
        for key, val in state["scalars"].items():
            setattr(model, key, val)
        quality = {}
        with torch.no_grad():
            for cam in cams:
                image = render(cam, model, pipe, bg)["render"].clamp(0, 1)
                mse = float((image - cam.original_image[:3].to("mps")).square().mean())
                quality[cam.image_name] = -10 * math.log10(max(mse, 1e-30))
        times = [row["timings"]["total_ms"] for row in rows[3:]]
        metrics = ({f"loss/{i + 2501}": value for i, value in enumerate(losses)}
                   | {f"parameter/{k}": v for k, v in params.items()}
                   | {f"adam/{k}": v for k, v in moments.items()}
                   | {f"psnr/{k}": v for k, v in quality.items()})
        if not all(math.isfinite(v) for v in metrics.values()):
            raise ValueError("Nonfinite continuation metric")
        runs[arm] = dict(metrics=metrics, median_profile_ms=float(np.median(times)),
                         rss_peak_bytes=read(folder / "summary.json")["rss_peak_bytes"])
        print(arm, quality, flush=True)

    control = [r["metrics"] for arm, r in runs.items() if arm.startswith("original")]
    candidate = [r["metrics"] for arm, r in runs.items() if arm.startswith("simd")]
    screen = {}
    for key in control[0]:
        low = min(a[key] for a in control)
        high = max(a[key] for a in control)
        median = float(np.median([a[key] for a in candidate]))
        screen[key] = dict(original_min=low, original_max=high, simd_median=median,
                           outside_original_span=not low <= median <= high)
    atomic_json(run.path / "summary.json", dict(camera_sequence=sequence, runs=runs, screen=screen,
                excursions=[key for key, val in screen.items() if val["outside_original_span"]]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--stability", type=Path, required=True)
    args = p.parse_args()
    if not args.output.resolve().is_relative_to(RUN):
        p.error("Output must remain inside TS-T302")
    os.environ.update(TRIANGLE_METAL_TRAIN="1", TRIANGLE_METAL_TILELIST="1",
                      TRIANGLE_METAL_TILELIST_SIMD_BACKWARD="1", TRIANGLE_METAL_TILELIST_BACKWARD="0",
                      TRIANGLE_METAL_SAVEDSTATE_BACKWARD="0", TRIANGLE_PROFILE="0", TRIANGLE_PROFILE_DEEP="0")
    import torch
    with NativeRun(args.output) as run:
        if verify_engine() != ENGINE_SHA:
            raise ValueError("Renderer changed")
        qualified_gpu(run.path, args.stability)
        summarize(torch, run)


if __name__ == "__main__":
    main()
