"""Independently bind the Kitchen first-refill results to a continuation decision."""
import argparse
import copy
from pathlib import Path
import re
import shutil
import sys

TOP = Path(__file__).resolve().parents[1]
ROOT = TOP.parents[1]
TRAIN = TOP / "train"
sys.path.insert(0, str(TRAIN))
import plan


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sealed(mode, name, campaign_sha, controller):
    require(re.fullmatch(mode + r"-train-[0-9]{2}", name), "Invalid worker attempt")
    run = TRAIN / name
    receipt_file = run / "training-receipt.json"
    receipt, seal = plan.read(receipt_file), plan.sha(receipt_file)
    complete = plan.read(run / "controller-result.json")
    require(complete["status"] == "COMPLETED" and complete["receipt_sha256"] == seal
            and receipt["status"] == "PASS" and receipt["scene"] == "kitchen"
            and receipt["mode"] == mode and receipt["step"] == 4149
            and receipt["campaign_sha256"] == campaign_sha
            and receipt["controller_sha256"] == controller, "Unsealed smoke result")
    output = run / "training"
    atomic_names = {
        f"generations/step-000004148/{name}"
        for name in ("manifest.json", "resume_4148.pt", "resume_4148.json")
    } if mode == "producer" else set()
    require(atomic_names <= receipt["files_sha256"].keys() and
            all((Path(k).name == k or k in atomic_names) and plan.sha(output / k) == v
                for k, v in receipt["files_sha256"].items()), "Changed smoke artifact")
    require(receipt["resources"]["rss_peak_bytes"] <= 12 * 2**30
            and 0 < receipt["resources"]["wall_seconds"] <= 420, "Smoke resource breach")
    return output, receipt, seal


def confirm_trace(output, expected):
    trace = plan.read(output / "trace.json")
    require(len(trace) == len(expected) and all({k: line[k] for k in row} == row
            and line["population"] == 79719 and line["adam_calls"] == 1
            for row, line in zip(expected, trace, strict=True)), "Wrong live queue, flags or schedule")
    return trace


def main():
    import torch
    torch.set_num_threads(1)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--campaign", default="rebind-01")
    parser.add_argument("--producer", default="producer-train-01")
    parser.add_argument("--cold", default="cold-train-01")
    parser.add_argument("--controller-sha256", required=True)
    args = parser.parse_args()
    require(re.fullmatch(r"rebind-[0-9]{2}", args.campaign)
            and plan.sha(TRAIN / "controller.py") == args.controller_sha256, "Changed campaign or controller")
    campaign_path = TRAIN / args.campaign / "campaign.json"
    campaign, campaign_sha = plan.read(campaign_path), plan.sha(campaign_path)
    require(campaign["status"] == "PASS" and campaign["source_sha256"] == plan.SOURCE
            and campaign["controller_sha256"] == args.controller_sha256, "Changed rebound")
    require(plan.sha(campaign_path.parent / "plan.json") == campaign["plan_sha256"], "Changed plan")
    atomic = plan.load(ROOT / "Testing/TS-T307_resume-repeat-atomic/atomic_generation.py",
                       "fa5aed8cb1ea9b622cda6a6969712e283a9691d9cee423a58aef0180d535911f", "review_atomic")
    _, _, initial, _, expected_rows = plan.original()
    horizon = plan.c.module(plan.t.HORIZON)
    rebound = atomic.verify_exact(campaign_path.parent / "generations", 4000,
                                 binding=dict(source_sha256=plan.SOURCE, campaign_sha256=campaign["plan_sha256"]),
                                 manifest_sha256=campaign["manifest_sha256"])
    require(rebound.payload_sha256 == campaign["payload_sha256"], "Changed rebound payload")
    _, restored = horizon.checkpoint(torch, rebound.payload, rebound.payload_sha256)
    expected_binding = copy.deepcopy(initial["binding"])
    expected_binding["recipe"][expected_binding["recipe"].index("--iterations") + 1] = "6001"
    expected_binding["resolved_options"]["iterations"] = 6001
    require(horizon.exact(torch, dict(initial, binding=expected_binding), restored), "Rebound payload differs")
    producer, p, p_sha = sealed("producer", args.producer, campaign_sha, args.controller_sha256)
    cold, q, q_sha = sealed("cold", args.cold, campaign_sha, args.controller_sha256)
    left = confirm_trace(producer, expected_rows[:149])
    right = confirm_trace(cold, expected_rows[148:149])
    require(left[-1] == right[0] and left[-1]["refill"] and left[-1]["pending"] == 243, "Wrong first refill")
    witness = plan.read(producer / "worker.json")["atomic"]
    generation = atomic.verify_exact(producer / "generations", 4148,
                                     binding=dict(source_sha256=rebound.payload_sha256, campaign_sha256=campaign_sha),
                                     manifest_sha256=witness["manifest_sha256"])
    require(p["source_sha256"] == rebound.payload_sha256
            and q["source_sha256"] == generation.payload_sha256 == witness["payload_sha256"],
            "Cold worker restored a different generation")
    _, boundary = horizon.checkpoint(torch, generation.payload, generation.payload_sha256)
    require(boundary["iteration"] == 4148 and not boundary["cameras"]
            and plan.ext.canonical(boundary["rng"]["python"]) == expected_rows[147]["rng_sha256"],
            "Atomic boundary disagrees with the saved queue or RNG")
    endpoints = []
    for output in (producer, cold):
        restored = plan.read(output / "restore_exact.json")
        require(restored["status"] == "PASS" and restored["tensors_exact"] == 35
                and restored["iteration"] == (4000 if output == producer else 4148), "Unverified live restore")
        _, state = horizon.checkpoint(torch, output / "resume_4149.pt")
        endpoints.append(state)
    x, y = endpoints
    require(all(horizon.exact(torch, x[k], y[k]) for k in ("binding", "cameras", "rng", "scalars", "parameters")),
            "Different discrete refill state")
    numeric = {}
    for k, first in x["arrays"].items():
        second = y["arrays"][k]
        if first.is_floating_point():
            require(bool(torch.isfinite(first).all() and torch.isfinite(second).all()), "Nonfinite refill state")
            numeric[k] = float((first - second).abs().max()) if first.numel() else 0.0
        else:
            require(horizon.exact(torch, first, second), "Different integer state")
    elapsed = p["resources"]["wall_seconds"]
    forecast = max(elapsed / 149, 158.37041066703387 / 1000) * (6000 - 4149)
    free = shutil.disk_usage(TOP).free
    require(free >= 12 * 2**30 and forecast < 900, "Continuation resource forecast")
    out = TOP / "verify/smoke-go.json"
    plan.write(out, dict(experiment_id="TS-T349", scene="kitchen", status="GO", producer_run=args.producer,
                         cold_run=args.cold, producer_receipt_sha256=p_sha, cold_receipt_sha256=q_sha,
                         campaign_sha256=campaign_sha, controller_sha256=args.controller_sha256,
                         estimated_remaining_seconds=forecast, free_disk_bytes=free,
                         atomic_4148_sha256=generation.payload_sha256, first_refill=left[-1],
                         model_max_absolute_delta=numeric))
    print(out.name, plan.sha(out))


if __name__ == "__main__":
    main()
