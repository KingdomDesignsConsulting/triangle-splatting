"""Independent readback of TS-T307 replay, evaluation and checkpoint identities."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import re

import controller as c
from score_campaign import score_campaign, distinct_keys


ALIGNED = ("iteration", "camera", "pending", "queue_sha256", "flags",
           "population", "counter", "adam_calls", "active_sh_degree", "refill")


def tensor_delta(torch, a, b):
    c.require(a.shape == b.shape and a.dtype == b.dtype, "Tensor schema changed")
    if not a.is_floating_point():
        c.require(torch.equal(a, b), "Nonfloating tensor changed")
        return {"exact": True}
    c.require(bool(torch.isfinite(a).all()) and bool(torch.isfinite(b).all()), "Nonfinite training state")
    delta = a.double() - b.double()
    return {"exact": torch.equal(a, b), "max_abs": float(delta.abs().max()) if delta.numel() else 0.0,
            "rms": float(delta.square().mean().sqrt()) if delta.numel() else 0.0}


def compare(torch, base, other):
    c.require(base["iteration"] == other["iteration"] == 2061
              and base["cameras"] == other["cameras"] and base["scalars"] == other["scalars"]
              and base["binding"] == other["binding"] and base["parameters"] == other["parameters"],
              "Endpoint discrete checkpoint state differs")
    c.require(base["rng"]["python"] == other["rng"]["python"]
              and base["rng"]["numpy"] == other["rng"]["numpy"]
              and all(torch.equal(base["rng"][key], other["rng"][key]) for key in ("cpu","mps")),
              "Endpoint RNG differs")
    c.require(base["arrays"].keys() == other["arrays"].keys(), "Checkpoint arrays differ")
    arrays = {k: tensor_delta(torch, value, other["arrays"][k]) for k,value in base["arrays"].items()}
    x, y = base["optimizer"], other["optimizer"]
    c.require(len(x["param_groups"]) == len(y["param_groups"]) == 6, "Unexpected Adam groups")
    moments = {}
    for g, h in zip(x["param_groups"], y["param_groups"], strict=True):
        c.require(g == h, "Adam metadata differs")
        m, n = x["state"][g["params"][0]], y["state"][h["params"][0]]
        c.require(int(m["step"]) == int(n["step"]) == 2059, "Unexpected terminal Adam counter")
        moments[g["name"]] = {name: tensor_delta(torch, m[name], n[name])
                              for name in ("exp_avg", "exp_avg_sq")}
    return {"model": arrays, "adam": moments}


def verify(campaign, expected):
    cfg = c.validate(campaign, expected)
    c.dependencies()
    import torch
    import prune_resume as worker
    from atomic_generation import verify_exact

    evidence = c.read(campaign / "evaluation-sealed.json")
    c.require(re.fullmatch(r"evaluation-attempt-\d\d", evidence["output"]), "Unknown evaluation path")
    path = campaign / evidence["output"] / "evaluation.json"
    c.require(c.sha(path) == evidence["sha256"], "Evaluation seal mismatch")
    result = json.loads(path.read_bytes(), parse_float=Decimal, object_pairs_hook=distinct_keys)
    c.require(result["campaign_sha256"] == expected and result["engine_sha256"] == cfg["engine_sha256"]
              and result["development_cameras_sha256"] == c.DEV_SHA, "Wrong evaluator identity")
    contrasts = {}
    for spec, evaluated in zip(cfg["blocks"], result["blocks"], strict=True):
        block = campaign / spec["name"]
        c.require(block.name == evaluated["block"] and c.sha(block / "campaign.json") == spec["sha256"],
                  "Block identity mismatch")
        states, traces = {}, {}
        for role in spec["roles"]:
            sealed = c.read(block / f"{role}-sealed.json")
            output = block / sealed["output"]
            trace_path = output / "boundary-evidence.json"
            c.require(c.sha(trace_path) == sealed["trace_sha256"] and sealed["role"] == role
                      and sealed["manifest_sha256"] == spec["sha256"]
                      and sealed["final_sha256"] == evaluated["runs"][role]["checkpoint_sha256"],
                      "Training trace or checkpoint-to-evaluation identity differs")
            _, states[role] = worker.checkpoint(torch, c.checkpoint_path(block, sealed), sealed["final_sha256"])
            traces[role] = c.read(trace_path)
            restore = c.read(output / "restore_exact.json")
            c.require(restore["status"] == "PASS" and restore["tensors_exact"] == 35,
                      "Live exact restoration did not pass")
            if role == "continuous":
                seal = sealed
                source = c.read(output / "generation-seal.json")
                generation = verify_exact(output / "generations", 2000,
                    binding={"campaign_sha256": spec["sha256"], "source_sha256": cfg["train_source_sha256"]},
                    manifest_sha256=source["manifest_sha256"])
                c.require(generation.payload_sha256 == source["payload_sha256"] == seal["boundary_sha256"],
                          "Published generation payload mismatches the continuous seal")
            else:
                c.require(sealed["source_sha256"] == seal["boundary_sha256"] and restore["iteration"] == 2000,
                          "Restored arm used a different boundary")
        uninterrupted = [x for x in traces["continuous"]["rows"] if x["iteration"] > 2000]
        c.require(len(uninterrupted) == 61 and [(r["iteration"], r["camera"]) for r in uninterrupted if r["refill"]]
                  == [(2041, "DSCF5611")], "Unexpected suffix or sampler refill")
        comparison = {}
        for left, right in (("continuous", "atomic-resumed"), ("legacy-a", "legacy-b"),
                            ("legacy-a", "atomic-resumed"), ("legacy-b", "atomic-resumed")):
            a = [r for r in traces[left]["rows"] if r["iteration"] > 2000]
            b = traces[right]["rows"]
            c.require(len(a) == len(b) == 61 and all(all(x[k] == y[k] for k in ALIGNED)
                      for x, y in zip(a,b,strict=True)), "Deterministic continuation fields differ")
            comparison[f"{right}_vs_{left}"] = compare(torch, states[left], states[right]) | {
                "max_loss_delta": max(abs(x["loss"] - y["loss"]) for x,y in zip(a,b,strict=True))}
        contrasts[block.name] = comparison | {"boundary_sha256": seal["boundary_sha256"]}
    scored = score_campaign(result["blocks"])
    c.emit(campaign / "verified-replay-result.json", {
        "campaign_sha256": expected, "evaluation_sha256": evidence["sha256"],
        "sealed_blocks": contrasts, "psnr_screen": scored,
        "identical_checkpoint_recheck": float(result["identical_checkpoint_recheck"]["maximum_psnr_difference_db"]),
    })
    print(c.sha(campaign / "verified-replay-result.json"), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("campaign", type=Path)
    cli.add_argument("--manifest-sha256", required=True)
    args = cli.parse_args()
    verify(args.campaign.absolute(), args.manifest_sha256)
