"""Measure pre-specified fixed-state gradient comparison pairs."""
import argparse
import json
from pathlib import Path

import numpy as np


def compare(a, b):
    if a.shape != b.shape or a.dtype != b.dtype or a.dtype != np.float32:
        raise ValueError("Gradient shape or dtype changed")
    x, y = a.ravel(), b.ravel()
    finite = np.isfinite(x) & np.isfinite(y)
    different = x.view(np.uint32) != y.view(np.uint32)
    x64, y64 = x.astype("float64")[finite], y.astype("float64")[finite]
    delta = np.abs(x64 - y64)
    norm_x, norm_y, norm_delta = (float(np.linalg.norm(v)) for v in (x64, y64, delta))
    violations = np.flatnonzero(delta > 1e-6 + 1e-5 * np.abs(x64))
    return dict(
        elements=x.size, bitwise_different=int(different.sum()),
        max_abs=float(delta.max(initial=0)), relative_l2=norm_delta / max(norm_x, 1e-30),
        rms=norm_delta / max(len(delta), 1)**.5, gradient_norm_difference=abs(norm_x - norm_y),
        outside_tolerance=len(violations), nonfinite=int((~finite).sum()),
        zero_mask_differences=int(np.count_nonzero((x == 0) != (y == 0))),
        affected_index_bins=[int(part.sum()) for part in np.array_split(different, 16)],
        argmax_flat_index=int(np.flatnonzero(finite)[delta.argmax()]) if delta.size else None,
        first_tolerance_indices=np.flatnonzero(finite)[violations[:16]].tolist())


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("original", type=Path)
    cli.add_argument("simd", type=Path)
    cli.add_argument("--output", type=Path, required=True)
    args = cli.parse_args()
    original, simd = args.original, args.simd
    left, right = [json.loads((p / "summary.json").read_text()) for p in (original, simd)]
    records = []
    for a, b in zip(left, right, strict=True):
        key = (a["state"], a["index"], a["camera"], a["resolution"])
        if key != (b["state"], b["index"], b["camera"], b["resolution"]):
            raise ValueError("Workload identity differs")
        stem = f"{a['state']}-{a['index']}"
        output = {}
        for label, first, second in (("original", original, original), ("simd", simd, simd),
                                     ("cross", original, simd)):
            pairs = [(i, i) for i in range(8)] if label == "cross" else [(i, i+1) for i in (0, 2, 4, 6)]
            items = []
            for i, j in pairs:
                with np.load(first / f"{stem}-{i}.npz", allow_pickle=False) as x, np.load(
                        second / f"{stem}-{j}.npz", allow_pickle=False) as y:
                    if x.files != y.files:
                        raise ValueError("Gradient presence differs")
                    items.append(dict(left=i, right=j, fields={k: compare(x[k], y[k]) for k in x.files}))
            output[label] = items
        full = [*a["records"], *b["records"]]
        exact = all(r["forward"] == full[0]["forward"] and r["loss"] == full[0]["loss"] for r in full)
        records.append(dict(state=a["state"], camera=a["camera"], resolution=a["resolution"],
                            forward_and_loss_bitwise_exact=exact, comparisons=output))
    report = dict(policy="Disjoint within-arm pairs and matched cross-arm indices. Shared observations across contrasts are descriptive.",
                  gradient_atol=1e-6, gradient_rtol=1e-5, workloads=records)
    with args.output.open("x") as stream:
        json.dump(report, stream, indent=2, allow_nan=False)
        stream.write("\n")
    for w in records:
        for label, pairs in w["comparisons"].items():
            groups = [f for p in pairs for f in p["fields"].values()]
            print(w["state"], w["camera"], label, "max", max(f["max_abs"] for f in groups),
                  "violations", sum(f["outside_tolerance"] for f in groups), "exact forward", w["forward_and_loss_bitwise_exact"])


if __name__ == "__main__":
    main()
