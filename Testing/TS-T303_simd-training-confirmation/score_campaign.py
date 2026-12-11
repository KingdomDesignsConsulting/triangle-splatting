"""Score the proposed TS-T303 first-window PSNR screen from bound receipts."""
import argparse
from collections import Counter
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

from validate_campaign import checked_path, read, require, validate_campaign


BLOCKS = 16
NEEDED = 12
MEAN_MARGIN = Decimal("-0.01")
CAMERA_FLOOR = Decimal("-0.05")
ROLES = ("primary", "variability", "candidate")


def expected_order(blocks):
    require(len(blocks) == BLOCKS, "Expected 16 complete blocks")
    positions = [Counter() for _ in ROLES]
    order = []
    for block in blocks:
        run_order = block["run_order"]
        role_by_id = {block[role]: role for role in ROLES}
        require(len(role_by_id) == len(run_order) == 3
                and set(run_order) == role_by_id.keys(), "Invalid block assignment")
        for counter, run_id in zip(positions, run_order, strict=True):
            counter[role_by_id[run_id]] += 1
        order.extend(run_order)
    require(len(order) == len(set(order)), "Run reused across blocks")
    require(all(5 <= counts[role] <= 6 for counts in positions for role in ROLES),
            "Block order is not balanced by position")
    return order


def psnr_by_camera(data, cameras):
    require(data.keys() == set(cameras), "Evaluation camera set differs from the manifest")
    require(all(type(v) in (int, Decimal) for v in data.values()), "PSNR must be numeric")
    result = {key: Decimal(value) for key, value in data.items()}
    require(all(value.is_finite() for value in result.values()), "PSNR must be finite")
    return result


def score_campaign(contract, validation, evaluation, engine_digest):
    cameras = contract["development_cameras"]
    require(len(cameras) == len(set(cameras)) == 3, "Expected three frozen development cameras")
    blocks = contract["blocks"]
    order = expected_order(blocks)
    runs = validation["runs"]
    require([run["id"] for run in runs] == order, "Receipt order differs from block order")
    results = evaluation["runs"]
    require(evaluation["campaign_sha256"] == validation["campaign_sha256"]
            and evaluation["original_engine_sha256"] == engine_digest
            and evaluation["evaluator_sha256"] == contract["evaluator_sha256"]
            and evaluation["camera_manifest_sha256"] == contract["camera_manifest_sha256"]
            and [row["id"] for row in results] == order, "Evaluation receipt identity mismatch")

    metrics = {}
    arms = {}
    for run, result in zip(runs, results, strict=True):
        require(result["checkpoint_sha256"] == run["sha256"], "Evaluated checkpoint differs")
        metrics[run["id"]] = psnr_by_camera(result["psnr_db"], cameras)
        arms[run["id"]] = run["arm"]

    wins = 0
    lowest = Decimal("Infinity")
    details = []
    for block_number, block in enumerate(blocks, 1):
        primary, variability, candidate = (block[role] for role in ROLES)
        require([arms[k] for k in (primary, variability, candidate)] ==
                ["original", "original", "simd"], "Builder does not match block role")
        paired = {k: metrics[candidate][k] - metrics[primary][k] for k in cameras}
        control = {k: metrics[variability][k] - metrics[primary][k] for k in cameras}
        total = sum(paired.values())
        wins += total > len(cameras) * MEAN_MARGIN
        lowest = min(lowest, min(paired.values()))
        details.append({"block": block_number, "mean_paired_delta_db": str(total / len(cameras)),
                        "paired_delta_db": {k: str(v) for k, v in paired.items()},
                        "original_repeat_delta_db": {k: str(v) for k, v in control.items()}})
    return {"campaign_sha256": validation["campaign_sha256"],
            "scope": "First-window development PSNR screen",
            "paired_mean_margin_db": str(MEAN_MARGIN), "observed_camera_floor_db": str(CAMERA_FLOOR),
            "wins": wins, "needed": NEEDED, "lowest_observed_camera_delta_db": str(lowest),
            "passes_screen": wins >= NEEDED and lowest >= CAMERA_FLOOR, "blocks": details}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--evaluation-id", required=True)
    args = parser.parse_args()
    try:
        validation = validate_campaign(args.campaign, args.manifest_sha256,
                                       Path(__file__).resolve().parent)
        payload = checked_path(args.campaign.absolute() / "campaign.json").read_bytes()
        require(hashlib.sha256(payload).hexdigest() == args.manifest_sha256,
                "Campaign changed after preflight")
        manifest = json.loads(payload)
        require(re.fullmatch(r"eval-[a-z0-9-]{1,48}", args.evaluation_id), "Invalid evaluation ID")
        folder = checked_path(args.campaign.absolute() / args.evaluation_id, directory=True)
        require(read(folder / "completion.json")["status"] == "PASSED", "Evaluation is incomplete")
        evaluation_path = checked_path(folder / "evaluation.json")
        evaluation = json.loads(evaluation_path.read_bytes(), parse_float=Decimal)
        result = score_campaign(manifest["evaluation"], validation, evaluation,
                                manifest["inputs"]["original_engine"])
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ArithmeticError) as error:
        parser.exit(1, f"Cannot score this campaign: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
