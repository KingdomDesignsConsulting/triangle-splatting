"""Replay captured first-step Adam updates independently on CPU."""

import argparse
from hashlib import file_digest
import json
from pathlib import Path
import sys

import torch

ROOT = Path(__file__).resolve().parents[2]
PROBE = ROOT / "Testing/TS-T296_training-first-divergence"
sys.path.insert(0, str(PROBE))
from compare import ATOL, RTOL, compare_tensor

RESUME = ROOT / "Testing/ResearchRuns/dec04_train_main_v3/resume_2500.pt"
RESUME_SHA = "2245b70246af13b83c56ad9d9da4aae2f191e083bee4d71dc24ac3f128333e00"
PARAMETERS = dict(triangles_points="_triangles_points", f_dc="_features_dc", f_rest="_features_rest",
                  opacity="_opacity", sigma="_sigma", mask="_mask")


def replay(checkpoint, pre, grad, actual):
    groups = checkpoint["optimizer"]["param_groups"]
    parameters = {}
    config = {}
    for group in groups:
        name = group["name"]
        parameter, = group["params"]
        field = PARAMETERS[name]
        options = pre["options"][name]
        if options.get("capturable") or options.get("differentiable") or options.get("fused"):
            raise ValueError(f"Unsupported optimizer mode in {name}")
        config[name] = dict(lr=options["lr"], betas=options["betas"], eps=options["eps"],
                            weight_decay=options["weight_decay"], amsgrad=options["amsgrad"],
                            maximize=options["maximize"])
        original = checkpoint["arrays"][field]
        p = torch.nn.Parameter(original.clone())
        optimizer = torch.optim.Adam([p], foreach=False, **config[name])
        state = checkpoint["optimizer"]["state"][parameter]
        optimizer.state[p] = {key: value.clone() for key, value in state.items()}
        p.grad = grad[field]
        optimizer.step()
        outputs = {"parameter": compare_tensor(p.detach(), actual[f"param/{field}"], ATOL, RTOL)}
        for key, value in optimizer.state[p].items():
            outputs[key] = compare_tensor(value, actual[f"adam/{name}/{key}"], ATOL, RTOL)
        parameters[name] = outputs
    return config, parameters


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    torch.set_num_threads(1)
    with RESUME.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != RESUME_SHA:
            raise ValueError("Input checkpoint changed")
    checkpoint = torch.load(RESUME, map_location="cpu", weights_only=True)
    result = {}
    for arm in ("original-a", "original-b", "simd-a", "simd-b"):
        folder = PROBE / f"step1-{arm}"
        pre = json.loads((folder / "2501-pre.json").read_text())
        grad = torch.load(folder / "2501-backward.pt", map_location="cpu", weights_only=True)
        actual = torch.load(folder / "2501-optimizer.pt", map_location="cpu", weights_only=True)
        config, comparisons = replay(checkpoint, pre, grad, actual)
        result[arm] = comparisons
    outside = sum(m.get("outside_tolerance", 0) for arm in result.values() for group in arm.values() for m in group.values())
    status = "PASS" if outside == 0 else "REVIEW"
    report = dict(status=status, iteration=2501, checkpoint_sha256=RESUME_SHA,
                  reference="CPU torch.optim.Adam, single-tensor path, same gradient and starting moment tensors",
                  optimizer_options=config, comparisons=result, total_outside_tolerance=outside)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print(status, outside, "values outside tolerance")


if __name__ == "__main__":
    main()
