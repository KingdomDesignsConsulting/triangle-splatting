"""Score the bounded TS-T307 development PSNR screen from three complete blocks."""

import argparse
from decimal import Decimal
import json
from pathlib import Path
import re


CAMERAS = ("DSCF5592", "DSCF5750", "DSCF5828")
ROLES = ("continuous", "legacy-a", "legacy-b", "atomic-resumed")
BLOCK_IDS = ("block-01", "block-02", "block-03")
MEAN_MARGIN = Decimal("-0.01")
CAMERA_FLOOR = Decimal("-0.05")
CONTRASTS = (
    ("atomic-resumed", "continuous"),
    ("atomic-resumed", "legacy-a"),
    ("atomic-resumed", "legacy-b"),
    ("legacy-a", "continuous"),
    ("legacy-b", "continuous"),
    ("legacy-b", "legacy-a"),
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def distinct_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def read_evaluation(path):
    data = json.loads(path.read_bytes(), parse_float=Decimal, object_pairs_hook=distinct_keys)
    require(type(data) is dict and set(data) == {"blocks"}, "Expected an evaluation with blocks")
    return data["blocks"]


def psnr_values(run, label):
    require(type(run) is dict and set(run) == {"checkpoint_sha256", "psnr_db"},
            f"Unexpected run fields: {label}")
    pin = run["checkpoint_sha256"]
    require(type(pin) is str and re.fullmatch(r"[0-9a-f]{64}", pin) is not None,
            f"Invalid checkpoint SHA-256: {label}")
    scores = run["psnr_db"]
    require(type(scores) is dict and set(scores) == set(CAMERAS),
            f"Wrong development cameras: {label}")
    require(all(type(v) in (int, float, Decimal) and Decimal(str(v)).is_finite()
                for v in scores.values()), f"Nonfinite or nonnumeric PSNR: {label}")
    return {camera: Decimal(str(scores[camera])) for camera in CAMERAS}


def span(values):
    return {"min_db": str(min(values)), "max_db": str(max(values))}


def score_campaign(blocks):
    require(type(blocks) is list and len(blocks) == len(BLOCK_IDS), "Expected three complete blocks")
    rows = []
    repeat_deltas = []
    for expected_id, block in zip(BLOCK_IDS, blocks, strict=True):
        require(type(block) is dict and set(block) == {"block", "runs"}
                and block["block"] == expected_id, f"Expected block {expected_id}")
        runs = block["runs"]
        require(type(runs) is dict and set(runs) == set(ROLES), f"Wrong run roles: {expected_id}")
        scores = {role: psnr_values(runs[role], f"{expected_id}/{role}") for role in ROLES}
        comparisons = {}
        for treatment, reference in CONTRASTS:
            delta = {cam: scores[treatment][cam] - scores[reference][cam] for cam in CAMERAS}
            total = sum(delta.values())
            comparisons[f"{treatment}_vs_{reference}"] = {
                "mean_delta_db": str(total / len(CAMERAS)),
                "camera_delta_db": {cam: str(v) for cam, v in delta.items()},
            }
            if (treatment, reference) == ("atomic-resumed", "continuous"):
                mean_pass = total > MEAN_MARGIN * len(CAMERAS)
                camera_pass = min(delta.values()) >= CAMERA_FLOOR
            if (treatment, reference) == ("legacy-b", "legacy-a"):
                legacy_abs = [abs(v) for v in delta.values()]
        repeat_deltas.extend(legacy_abs)
        rows.append({
            "block": expected_id,
            "checkpoint_sha256": {role: runs[role]["checkpoint_sha256"] for role in ROLES},
            "comparisons": comparisons,
            "legacy_repeat_abs_camera_delta_range": span(legacy_abs),
            "mean_pass": mean_pass,
            "camera_floor_pass": camera_pass,
            "passes_screen": mean_pass and camera_pass,
        })
    return {
        "scope": "Three-block practical development PSNR diagnostic",
        "primary_comparison": "atomic-resumed_vs_continuous",
        "mean_margin_db": str(MEAN_MARGIN),
        "camera_floor_db": str(CAMERA_FLOOR),
        "passing_blocks": sum(row["passes_screen"] for row in rows),
        "passes_screen": all(row["passes_screen"] for row in rows),
        "legacy_repeat_abs_camera_delta_range": span(repeat_deltas),
        "blocks": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("evaluation", type=Path)
    args = parser.parse_args()
    try:
        result = score_campaign(read_evaluation(args.evaluation))
    except (OSError, ValueError, ArithmeticError) as error:
        parser.exit(1, f"Cannot score this evaluation: {error}\n")
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
