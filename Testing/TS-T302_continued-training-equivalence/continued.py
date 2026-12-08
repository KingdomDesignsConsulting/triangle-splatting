"""Run an exact ten-step Bonsai continuation with a selected tile-list builder."""
import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "Testing/dec07-expanded-simd"), str(ROOT / "Testing/Tools/metal")]
from matched_simd_training import CANDIDATE, CANDIDATE_SHA, RESUME, RESUME_SHA, load_candidate
from native import verify_engine
from run_common import atomic_json, sha
import train_run

ENGINE_SHA = "3e97595e39034e0cb69bbfa9c19ec0fbc89868f54a55d769695f3d7618720fc7"


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--arm", choices=("original", "simd"), required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--stability", type=Path, required=True)
    args = p.parse_args()
    if not args.output.resolve().is_relative_to(Path(__file__).resolve().parent):
        p.error("Output must remain in TS-T302")
    if (not CANDIDATE.resolve(strict=True).is_relative_to(ROOT)
            or not RESUME.resolve(strict=True).is_relative_to(ROOT)
            or sha(CANDIDATE) != CANDIDATE_SHA or sha(RESUME) != RESUME_SHA):
        raise ValueError("Protected inputs changed")
    import diff_triangle_rasterization as raster
    if verify_engine() != ENGINE_SHA:
        raise ValueError("Protected renderer changed")
    original = raster._metal_raster
    previous = train_run.qualified_gpu
    candidate = load_candidate(CANDIDATE) if args.arm == "simd" else None

    class Builder:
        def __getattr__(self, key):
            return getattr(original, key)

        def build_tilelist(self, *inputs):
            return candidate.build_tilelist(*inputs)

    def qualified(output, stability):
        result = previous(output, stability)
        atomic_json(output / "arm.json", dict(arm=args.arm, from_step=2500,
                    to_step=2510, source_sha256=sha(__file__)))
        if candidate is not None:
            raster._metal_raster = Builder()
        return result

    train_run.qualified_gpu = qualified
    sys.argv[1:] = ["--dataset", "Testing/ResearchRuns/dec04_dataset_v2",
                    "--split", "Testing/ResearchRuns/dec04_split_v1/split.json",
                    "--resume", str(RESUME), "--until", "2510", "--output", str(args.output),
                    "--stability", str(args.stability), "--profile", "basic",
                    "--wall-limit-seconds", "150"]
    try:
        train_run.main()
    finally:
        raster._metal_raster = original
        train_run.qualified_gpu = previous


if __name__ == "__main__":
    main()
