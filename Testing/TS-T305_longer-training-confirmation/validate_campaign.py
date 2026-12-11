"""Validate TS-T305 successor campaign receipts before any GPU evaluation.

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

from window import ADAM_AT_START, END, POPULATION, START, WINDOW_FIELDS


EXPERIMENT = "TS-T305"
FILE_NAMES = ("protocol.json", "restore_exact.json", "steps_complete.json",
              "gpu_slow_gate.json", "gpu_gate.json", "summary.json", "step_diagnostics.json")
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
    if max_samples > count:
        calm_start = len(rows) - count
        require(not any(all(row["percent"] < 30 for row in rows[i:i + count])
                        for i in range(calm_start)), "GPU gate did not stop at the first calm streak")
    return times


def validate_rows(rows, expected, loss_components):
    actual = [tuple(row[key] for key in WINDOW_FIELDS) for row in rows]
    signature = [tuple(row[key] for key in WINDOW_FIELDS) for row in expected]
    require(actual == signature, "Iteration, camera, population, or structural event mismatch")
    for row in rows:
        require(finite(row["loss"]) and set(row["loss_components"]) == loss_components
                and all(finite(v) for v in row["loss_components"].values()),
                "Missing or nonfinite loss evidence")
        require(row["population"] == POPULATION
                and row["adam_steps"].keys() == GROUPS
                and set(row["adam_steps"].values()) == {ADAM_AT_START + row["iteration"] - START},
                "Unexpected Adam counter trajectory")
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
    require([r["iteration"] for r in expected] == list(range(1501, 1551)),
            "Unexpected training window")
    loss_components = manifest["loss_components"]
    require(loss_components and len(set(loss_components)) == len(loss_components),
            "Invalid loss component manifest")
    entries = manifest["runs"]
    require(len({e["id"] for e in entries}) == len(entries)
            and {e["arm"] for e in entries} == {"original", "simd"},
            "Run list requires unique IDs and both builder arms")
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
                and receipt["arm"] == arm and receipt["inputs"] == inputs
                and receipt["builder_sha256"] == inputs[
                    "original_engine" if arm == "original" else "simd_candidate"],
                "Run receipt does not bind the campaign, run, arm and inputs")
        started = stamp(receipt["started_utc"])
        finished = stamp(receipt["finished_utc"])
        require(previous_finish <= started < finished, "Run order or duration mismatch")
        json_names = (*FILE_NAMES, "resume_1550.json")
        checkpoint = checked_path(folder / "resume_1550.pt")
        hashes = receipt["sha256"]
        require(set(hashes) == {*json_names, checkpoint.name}, "Missing or unexpected run artifacts")
        documents = {}
        for name in json_names:
            data = checked_path(folder / name).read_bytes()
            require(hashlib.sha256(data).hexdigest() == hashes[name],
                    f"Run artifact hash mismatch: {run_id}/{name}")
            documents[name] = json.loads(data)
        require(digest(checkpoint) == hashes[checkpoint.name],
                f"Run artifact hash mismatch: {run_id}/{checkpoint.name}")
        slow = gate_times(documents["gpu_slow_gate.json"], 4, 30, 4)
        immediate = documents["gpu_gate.json"]
        fast = gate_times(immediate, 8, 1, 40)
        checked_at = stamp(receipt["slow_gate_checked_utc"])
        require(immediate["passed"] is True and frozen <= slow[0]
                and timedelta(0) <= checked_at - slow[-1] <= timedelta(seconds=300)
                and started <= checked_at <= fast[0] <= fast[-1] <= finished,
                "GPU receipts do not match the run interval")
        protocol = documents["protocol.json"]
        binding = protocol["binding"]
        require(protocol["resume_sha256"] == inputs["checkpoint"] and protocol["until"] == 1550
                and binding["split_sha256"] == inputs["split"]
                and binding["renderer_sha256"] == inputs["original_engine"]
                and hashes["protocol.json"] == inputs["training_protocol"],
                "Training protocol does not match the pinned inputs")
        restore = documents["restore_exact.json"]
        require(restore["status"] == "PASS" and restore["iteration"] == 1500
                and restore["tensors_exact"] == 35, "Exact restore evidence is missing")
        diagnostic = documents["step_diagnostics.json"]
        validate_rows(diagnostic, expected, set(loss_components))
        baseline = documents["steps_complete.json"]
        require(len(baseline) == len(diagnostic) and all(
            all(old[key] == new[key] for key in ("iteration", "camera", "population", "loss"))
            for old, new in zip(baseline, diagnostic, strict=True)), "Run step receipts disagree")
        final = documents["resume_1550.json"]
        summary = documents["summary.json"]
        require(final["resumable"] is True and final["iteration"] == 1550
                and final["sha256"] == receipt["sha256"]["resume_1550.pt"]
                and final["bytes"] == (folder / "resume_1550.pt").stat().st_size
                and summary["status"] == "PASS" and summary["final_iteration"] == 1550
                and summary["steps"] == len(expected)
                and summary["population"] == final["population"] == expected[-1]["population"],
                "Final checkpoint receipt or completion does not match")
        previous_finish = finished
        results.append({"id": run_id, "arm": arm, "checkpoint": f"{run_id}/resume_1550.pt",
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
