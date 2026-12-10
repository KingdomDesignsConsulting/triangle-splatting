"""Validate TS-T302 successor campaign receipts before any GPU evaluation.

This read-only draft deliberately accepts only named, fresh campaign roots. It
does not train, render, unpack checkpoints, or interpret quality differences.
"""
import argparse
from datetime import datetime, timedelta
import hashlib
import json
import math
from pathlib import Path
import re


EXPERIMENT = "TS-T302"
FILE_NAMES = ("protocol.json", "restore_exact.json", "steps_complete.json",
              "gpu_slow_gate.json", "gpu_gate.json", "summary.json")
GROUPS = {"triangles_points", "f_dc", "f_rest", "opacity", "sigma", "mask"}
IOREG = "ioreg AGXAccelerator Device Utilization %"


def require(condition, description):
    if not condition:
        raise ValueError(description)


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def checked_path(path, *, directory=False):
    require(path.resolve(strict=True) == path, f"Aliased path: {path.name}")
    if directory:
        require(path.is_dir(), f"Expected directory: {path.name}")
    else:
        require(path.is_file() and path.stat().st_nlink == 1,
                f"Expected unaliased file: {path.name}")
    return path


def read(path):
    return json.loads(checked_path(path).read_bytes())


def stamp(value):
    result = datetime.fromisoformat(value)
    require(result.utcoffset() == timedelta(0), "Gate timestamp must use UTC")
    return result


def gate_times(data, count, spacing, max_samples):
    rows = data["samples"]
    require(data["method"] == IOREG and count <= len(rows) <= max_samples,
            "Unexpected GPU gate")
    require(all(type(row["percent"]) is int and 0 <= row["percent"] <= 100 for row in rows),
            "Invalid GPU utilization")
    require(all(row["percent"] < 30 for row in rows[-count:]),
            "GPU gate exceeded threshold")
    times = [stamp(row["utc"]) for row in rows]
    require(all((b-a).total_seconds() >= spacing for a, b in zip(times, times[1:])),
            "GPU samples are too close or out of order")
    return times


def validate_rows(rows, expected, loss_components):
    actual = [(row["iteration"], row["camera"], row["population"],
               row["structural_events"]) for row in rows]
    signature = [(row["iteration"], row["camera"], row["population"],
                  row["structural_events"]) for row in expected]
    require(actual == signature, "Iteration, camera, population, or structural event mismatch")
    for row in rows:
        require(finite(row["loss"]) and set(row["loss_components"]) == loss_components
                and all(finite(v) for v in row["loss_components"].values()),
                "Missing or nonfinite loss evidence")
        gradients = row["gradient"]
        require(GROUPS == gradients.keys() and all(
            finite(g["rms"]) and g["rms"] >= 0 and finite(g["max_abs"]) and g["max_abs"] >= 0
            for g in gradients.values()), "Missing or nonfinite gradient evidence")


def validate_campaign(campaign, expected_sha, experiment_dir):
    experiment_dir = experiment_dir.resolve(strict=True)
    campaign = campaign.absolute()
    require(campaign.parent == experiment_dir, "Campaign must be a direct child of this experiment")
    checked_path(campaign, directory=True)
    manifest_path = checked_path(campaign / "campaign.json")
    payload = manifest_path.read_bytes()
    require(hashlib.sha256(payload).hexdigest() == expected_sha, "Campaign manifest hash mismatch")
    manifest = json.loads(payload)
    require(manifest["schema"] == 1 and manifest["experiment_id"] == EXPERIMENT
            and manifest["campaign_id"] == campaign.name
            and re.fullmatch(r"campaign-[a-z0-9-]{8,64}", campaign.name),
            "Campaign manifest identity mismatch")
    frozen = stamp(manifest["frozen_utc"])
    inputs = manifest["inputs"]
    require(set(inputs) == {"checkpoint", "split", "training_protocol", "original_engine",
                            "simd_candidate", "runner"} and all(
        isinstance(v, str) and re.fullmatch(r"[0-9a-f]{64}", v) for v in inputs.values()),
        "Missing or invalid input identity")
    expected = manifest["steps"]
    require([r["iteration"] for r in expected] == list(range(2501, 2511)),
            "Unexpected training window")
    loss_components = manifest["loss_components"]
    require(loss_components and len(set(loss_components)) == len(loss_components),
            "Invalid loss component manifest")
    entries = manifest["runs"]
    require(entries and len({e["id"] for e in entries}) == len(entries), "Duplicate or empty run list")
    results = []
    previous_finish = frozen
    for entry in entries:
        run_id = entry["id"]
        arm = entry["arm"]
        require(arm in ("original", "simd") and re.fullmatch(r"run-[a-z0-9-]{1,64}", run_id),
                "Invalid run ID or arm")
        folder = checked_path(campaign / run_id, directory=True)
        receipt = read(folder / "receipt.json")
        require(receipt["campaign_sha256"] == expected_sha and receipt["run_id"] == run_id
                and receipt["arm"] == arm and receipt["inputs"] == inputs,
                "Run receipt does not bind the campaign, run, arm and inputs")
        started = stamp(receipt["started_utc"])
        finished = stamp(receipt["finished_utc"])
        require(previous_finish <= started < finished, "Run order or duration mismatch")
        artifacts = (*FILE_NAMES, "resume_2510.json", "resume_2510.pt")
        require(set(receipt["sha256"]) == set(artifacts), "Missing or unexpected run artifacts")
        for name in artifacts:
            require(digest(checked_path(folder / name)) == receipt["sha256"][name],
                    f"Run artifact hash mismatch: {run_id}/{name}")
        slow = gate_times(read(folder / "gpu_slow_gate.json"), 4, 30, 4)
        immediate = read(folder / "gpu_gate.json")
        fast = gate_times(immediate, 8, 1, 40)
        require(immediate["passed"] is True and frozen <= slow[0]
                and timedelta(0) <= fast[0] - slow[-1] <= timedelta(seconds=300)
                and started <= fast[0] <= fast[-1] <= finished
                and slow[-1] <= fast[0], "GPU receipts do not match the run interval")
        protocol = read(folder / "protocol.json")
        binding = protocol["binding"]
        require(protocol["resume_sha256"] == inputs["checkpoint"] and protocol["until"] == 2510
                and binding["split_sha256"] == inputs["split"]
                and binding["renderer_sha256"] == inputs["original_engine"]
                and digest(folder / "protocol.json") == inputs["training_protocol"],
                "Training protocol does not match the pinned inputs")
        restore = read(folder / "restore_exact.json")
        require(restore["status"] == "PASS" and restore["iteration"] == 2500
                and restore["tensors_exact"] == 35, "Exact restore evidence is missing")
        validate_rows(read(folder / "steps_complete.json"), expected, set(loss_components))
        final = read(folder / "resume_2510.json")
        summary = read(folder / "summary.json")
        require(final["resumable"] is True and final["iteration"] == 2510
                and final["sha256"] == receipt["sha256"]["resume_2510.pt"]
                and final["bytes"] == (folder / "resume_2510.pt").stat().st_size
                and summary["status"] == "PASS" and summary["final_iteration"] == 2510
                and summary["steps"] == len(expected)
                and summary["population"] == final["population"] == expected[-1]["population"],
                "Final checkpoint receipt or completion does not match")
        previous_finish = finished
        results.append({"id": run_id, "arm": arm, "checkpoint": f"{run_id}/resume_2510.pt",
                        "sha256": final["sha256"]})
    return {"campaign": campaign.name, "campaign_sha256": expected_sha, "runs": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    args = parser.parse_args()
    try:
        result = validate_campaign(args.campaign, args.manifest_sha256, Path(__file__).resolve().parent)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError) as error:
        parser.exit(1, f"Invalid campaign: {error}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
