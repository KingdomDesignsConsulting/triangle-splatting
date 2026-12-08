"""One-step diagnostic of the stock training loop from an exact checkpoint restore."""

import argparse
import builtins
import hashlib
import json
import os
from pathlib import Path
import random
import sys

import numpy as np

RUN = Path(__file__).resolve().parent
ROOT = RUN.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "Testing/dec07-expanded-simd"), str(ROOT / "Testing/Tools/metal")]
from matched_simd_training import CANDIDATE, CANDIDATE_SHA, RESUME, RESUME_SHA, load_candidate
from run_common import atomic_json, sha
import train_run

FIELDS = ("_triangles_points", "_features_dc", "_features_rest", "_opacity", "_sigma", "_mask")
LOSSES = ("loss_pixel_component", "loss_ssim_component", "loss_opacity", "normal_loss", "dist_loss", "loss_size", "loss")


def instrument(code):
    hooks = {
        '        render_pkg = render(viewpoint_cam, triangles, pipe, bg)': ("pre", False, 8),
        '        train_profile_stage("loss_compose_ms")': ("forward", True, 8),
        '        loss.backward()': ("backward", True, 8),
        '                triangles.optimizer.step()': ("optimizer", True, 16),
    }
    for anchor, (stage, after, indent) in hooks.items():
        line = anchor + "\n"
        hook = " " * indent + f"divergence_probe({stage!r}, locals())\n"
        if code.count(line) != 1:
            raise ValueError(f"Expected one instrumentation anchor for {stage}")
        code = code.replace(line, line + hook if after else hook + line)
    return code


def pre_state(torch, scope):
    model = scope["triangles"]
    camera = scope["viewpoint_cam"]

    def fingerprint(tensor):
        array = tensor.detach().cpu().contiguous().numpy()
        return dict(shape=list(array.shape), dtype=str(array.dtype),
                    sha256=hashlib.sha256(array.tobytes()).hexdigest())

    model_hashes = {k: fingerprint(v) for k, v in vars(model).items() if isinstance(v, torch.Tensor)}
    states = {}
    options = {}
    for group in model.optimizer.param_groups:
        name = group["name"]
        param, = group["params"]
        states[name] = {k: fingerprint(v) for k, v in model.optimizer.state[param].items()}
        options[name] = {k: v for k, v in group.items() if k not in {"params", "name"}}
    nr = np.random.get_state()
    return {
        "iteration": scope["iteration"], "camera": camera.image_name,
        "camera_tensors": {k: fingerprint(v) for k, v in vars(camera).items() if isinstance(v, torch.Tensor)},
        "camera_scalars": {k: getattr(camera, k) for k in ("FoVx", "FoVy", "image_width", "image_height")},
        "background": fingerprint(scope["bg"]), "model": model_hashes, "optimizer": states, "options": options,
        "rng": {"cpu": fingerprint(torch.get_rng_state()), "mps": fingerprint(torch.mps.get_rng_state()),
                "python": hashlib.sha256(repr(random.getstate()).encode()).hexdigest(),
                "numpy": hashlib.sha256(repr((nr[0], nr[1].tolist(), *nr[2:])).encode()).hexdigest()},
        "structural_state": {k: scope[k] for k in train_run.RUNTIME_KEYS},
    }


def make_probe(torch, output, steps):
    def cpu(v):
        return v.detach().to("cpu", copy=True).contiguous()

    def probe(stage, scope):
        iteration = scope["iteration"]
        if iteration not in steps:
            return
        torch.mps.synchronize()
        path = output / f"{iteration}-{stage}"
        model = scope["triangles"]
        if stage == "pre":
            atomic_json(path.with_suffix(".json"), pre_state(torch, scope))
            return
        if stage == "forward":
            values = {f"render/{k}": cpu(v) for k, v in scope["render_pkg"].items()
                      if isinstance(v, torch.Tensor)}
            values.update({f"loss/{k}": cpu(scope[k]) for k in LOSSES})
        elif stage == "backward":
            values = {k: cpu(getattr(model, k).grad) if getattr(model, k).grad is not None else None for k in FIELDS}
        else:
            values = {f"param/{k}": cpu(getattr(model, k)) for k in FIELDS}
            values["activation/opacity"] = cpu(model.get_opacity)
            values["activation/sigma"] = cpu(model.get_sigma)
            for group in model.optimizer.param_groups:
                param, = group["params"]
                values.update({f"adam/{group['name']}/{k}": cpu(v) for k, v in model.optimizer.state[param].items()})
        temporary = path.with_suffix(".pt.pending")
        with temporary.open("xb") as stream:
            torch.save(values, stream)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.rename(path.with_suffix(".pt"))
    return probe


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--arm", choices=("original", "simd"), required=True)
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--stability", type=Path, required=True)
    cli.add_argument("--steps", choices=(1, 2, 5, 10), default=1, type=int)
    cli.add_argument("--frozen-step2501", action="store_true")
    args = cli.parse_args()
    output = args.output.resolve()
    if not output.is_relative_to(ROOT / "Testing") or output.exists():
        raise ValueError("Output must be a fresh local Testing path")
    resume, resume_sha, start = RESUME, RESUME_SHA, 2500
    if args.frozen_step2501:
        if args.steps != 1:
            raise ValueError("Shared-state replay uses exactly one step")
        resume = RUN / "step1-original-a/resume_2501.pt"
        receipt = json.loads(resume.with_suffix(".json").read_text())
        if receipt["iteration"] != 2501 or json.loads((resume.parent / "summary.json").read_text())["status"] != "PASS":
            raise ValueError("Frozen state is not a completed step-2501 checkpoint")
        resume_sha, start = receipt["sha256"], 2501
    for item in (resume, CANDIDATE, ROOT / "Testing/ResearchRuns/dec04_dataset_v2"):
        if not item.resolve(strict=True).is_relative_to(ROOT):
            raise ValueError(f"External input: {item.name}")
    if sha(resume) != resume_sha or sha(CANDIDATE) != CANDIDATE_SHA:
        raise ValueError("Unexpected resume or candidate input hash")
    import torch
    import train
    import diff_triangle_rasterization as raster

    original = raster._metal_raster
    prior_gate = train_run.qualified_gpu
    source = train_run.source_for(train)
    instrumented = instrument(source)
    source_hash = hashlib.sha256(instrumented.encode()).hexdigest()
    steps = {start + 1, start + args.steps}
    train.divergence_probe = make_probe(torch, output, steps)
    candidate = load_candidate(CANDIDATE) if args.arm == "simd" else None

    class Builder:
        def __getattr__(self, name):
            return getattr(original, name)

        def build_tilelist(self, *inputs):
            return candidate.build_tilelist(*inputs)

    def compile_training(code, filename, mode):
        if code != source:
            raise ValueError("Existing resume recipe changed")
        return builtins.compile(instrumented, filename, mode)

    def gate(path, stability):
        readings = prior_gate(path, stability)
        atomic_json(path / "diagnostic.json", {"arm": args.arm, "window": args.steps, "captured_steps": sorted(steps),
            "resume_sha256": resume_sha, "candidate_sha256": CANDIDATE_SHA,
            "runner_sha256": sha(__file__), "instrumented_source_sha256": source_hash})
        if candidate is not None:
            raster._metal_raster = Builder()
        return readings

    train_run.compile = compile_training
    train_run.qualified_gpu = gate
    sys.argv[1:] = ["--dataset", "Testing/ResearchRuns/dec04_dataset_v2",
                    "--split", "Testing/ResearchRuns/dec04_split_v1/split.json",
                    "--resume", str(resume), "--until", str(start + args.steps),
                    "--output", str(output), "--stability", str(args.stability),
                    "--wall-limit-seconds", "150"]
    try:
        train_run.main()
    finally:
        raster._metal_raster = original
        train_run.qualified_gpu = prior_gate
        del train_run.compile
        del train.divergence_probe


if __name__ == "__main__":
    main()
