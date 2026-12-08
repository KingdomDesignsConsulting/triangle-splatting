"""Compare the exact and tolerance-level divergence of matched diagnostic arms."""

import argparse
from itertools import combinations
import json
from pathlib import Path

import numpy as np
import torch

ATOL, RTOL = 2e-6, 2e-5
GRAD_ATOL, GRAD_RTOL = 1e-6, 1e-5
STAGES = ("forward", "backward", "optimizer")


def compare_tensor(a, b, atol, rtol):
    if a is None or b is None:
        if a is not b:
            raise ValueError("Gradient presence changed")
        return {"absent": True}
    if a.shape != b.shape or a.dtype != b.dtype:
        raise ValueError("Tensor metadata changed")
    x, y = a.numpy().reshape(-1), b.numpy().reshape(-1)
    finite = np.isfinite(x) & np.isfinite(y)
    if not finite.all():
        raise ValueError("Captured tensor is nonfinite")
    if not x.size:
        return dict(values=0, bitwise_different=0, outside_tolerance=0, max_abs=0., relative_l2=0.)
    # The byte comparison includes sign-bit differences on equal-valued zeros.
    bitwise = (x.view(np.uint8).reshape(-1, x.itemsize) != y.view(np.uint8).reshape(-1, y.itemsize)).any(axis=1)
    d = np.abs(x.astype(np.float64) - y)
    limit = atol + rtol * np.abs(x.astype(np.float64))
    outside = d > limit
    i = int(d.argmax())
    return dict(values=x.size, bitwise_different=int(bitwise.sum()), outside_tolerance=int(outside.sum()),
                max_abs=float(d[i]), relative_l2=float(np.linalg.norm(d) / max(np.linalg.norm(x.astype(np.float64)), 1e-30)),
                zero_mask_differences=int(np.count_nonzero((x == 0) != (y == 0))), max_flat_index=i,
                reference_at_max=float(x[i]), candidate_at_max=float(y[i]), atol=atol, rtol=rtol)


def analyze(args):
    arms = {path.name: path for path in args.arms}
    step = args.iteration
    pre = {k: json.loads((p / f"{step}-pre.json").read_text()) for k, p in arms.items()}
    restored = {k: json.loads((p / "restore_exact.json").read_text())["tensors_exact"] for k, p in arms.items()}
    for path in arms.values():
        if json.loads((path / "summary.json").read_text())["status"] != "PASS":
            raise ValueError(f"Arm incomplete: {path.name}")
    pairs = list(combinations(arms, 2))
    records = {f"{a}__{b}": {"pre_exact": pre[a] == pre[b], "stages": {}} for a, b in pairs}
    for stage in STAGES:
        captured = {k: torch.load(p / f"{step}-{stage}.pt", weights_only=True, map_location="cpu") for k, p in arms.items()}
        atol, rtol = (GRAD_ATOL, GRAD_RTOL) if stage == "backward" else (ATOL, RTOL)
        for a, b in pairs:
            if captured[a].keys() != captured[b].keys():
                raise ValueError(f"Capture keys changed in {stage}")
            records[f"{a}__{b}"]["stages"][stage] = {
                field: compare_tensor(left, captured[b][field], atol, rtol)
                for field, left in captured[a].items()}
    for row in records.values():
        for label, key in (("first_bitwise", "bitwise_different"), ("first_outside", "outside_tolerance")):
            row[label] = next((dict(stage=stage, fields=[field for field, value in fields.items() if value.get(key)])
                                for stage, fields in row["stages"].items() if any(v.get(key) for v in fields.values())), None)
    return dict(iteration=step, camera=next(iter(pre.values()))["camera"], restore_tensor_counts=restored,
                comparisons=records, scope="Synchronized correctness diagnostics; no timing comparison.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--iteration", default=2501, type=int)
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("arms", type=Path, nargs="+")
    args = cli.parse_args()
    if len(args.arms) < 2:
        cli.error("At least two matched arms are required")
    results = analyze(args)
    with args.output.open("x") as stream:
        json.dump(results, stream, indent=2, allow_nan=False)
        stream.write("\n")
    print("Camera:", results["camera"])
    for pair, row in results["comparisons"].items():
        print(pair, "identical pre-state", row["pre_exact"], "first bitwise", row["first_bitwise"],
              "first outside tolerance", row["first_outside"])


if __name__ == "__main__":
    main()
