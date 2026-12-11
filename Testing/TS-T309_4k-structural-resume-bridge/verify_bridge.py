"""Independent CPU readback of the TS-T309 nominal-4000 resume bridge."""
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import random

import torch


START, PRUNE, END = 2500, 3000, 3061
HIST = Path("Testing/ResearchRuns/TS-T251_dec04_train_main_v3/resume_2500.pt")
HIST_SHA = "2245b70246af13b83c56ad9d9da4aae2f191e083bee4d71dc24ac3f128333e00"
SPLIT = Path("Testing/ResearchRuns/TS-T248_dec04_split_v1/split.json")
SPLIT_SHA = "df8204647593dd5e6a6ea8ea31bb4c6f3fb6792121b03ba51464a5ad13a7bcd4"
REFILL_SHA = "f5a0861d94b9d0531a6cee15ce58de470681c41a19d438763b40cc496be71bd1"
ENGINE_SHA = "3e97595e39034e0cb69bbfa9c19ec0fbc89868f54a55d769695f3d7618720fc7"
FLAGS = ("new_round", "removed_them", "has_densified")
PARAMS = {"triangles_points": "_triangles_points", "f_dc": "_features_dc", "f_rest": "_features_rest",
          "opacity": "_opacity", "sigma": "_sigma", "mask": "_mask"}
RESET = ("triangle_area", "image_size", "importance_score")


def require(test, message):
    if not test:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return sha(json.dumps(obj, separators=(",", ":")).encode())


def physical(path, root):
    resolved = path.resolve(strict=True)
    require(resolved == path and resolved.is_relative_to(root), "Unconfined or aliased evidence")
    return resolved


def read(path, root, expected=None):
    raw = physical(path, root).read_bytes()
    require(expected is None or sha(raw) == expected, f"JSON seal mismatch: {path.name}")
    return json.loads(raw)


def checkpoint(path, root, expected, step, resumable=True):
    path = physical(path, root)
    side = read(path.with_suffix(".json"), root)
    with path.open("rb") as handle:
        observed = hashlib.file_digest(handle, "sha256").hexdigest()
        require(observed == expected == side["sha256"] and side["bytes"] == path.stat().st_size
                and side["iteration"] == step and side["resumable"] is resumable, "Checkpoint seal mismatch")
        handle.seek(0)
        data = torch.load(handle, weights_only=True, map_location="cpu")
    require(data["schema"] == 1 and data["iteration"] == step
            and (data["optimizer"] is not None) == resumable
            and len(data["arrays"]["_triangles_points"]) == side["population"],
            "Checkpoint metadata and state differ")
    return data


def tensor_sha(tensor):
    return sha(memoryview(tensor.detach().contiguous().numpy()).cast("B"))


def exact(old, new):
    if type(old) is not type(new):
        return False
    if isinstance(old, torch.Tensor):
        return old.shape == new.shape and old.dtype == new.dtype and tensor_sha(old) == tensor_sha(new)
    if isinstance(old, dict):
        return old.keys() == new.keys() and all(exact(v, new[k]) for k, v in old.items())
    if isinstance(old, (list, tuple)):
        return len(old) == len(new) and all(exact(a, b) for a, b in zip(old, new, strict=True))
    return old == new


def check_rebound(project, path, pinned):
    history = checkpoint(project / HIST, project, HIST_SHA, START)
    rebound = checkpoint(path, project, pinned, START)
    updated = copy.deepcopy(history["binding"])
    recipe = updated["recipe"]
    idx = recipe.index("--iterations") + 1
    require(recipe[idx] == "3000" and updated["resolved_options"]["iterations"] == 3000,
            "Protected historical horizon differs")
    recipe[idx] = "4000"
    updated["resolved_options"]["iterations"] = 4000
    require(rebound["binding"] == updated
            and exact({k: v for k, v in history.items() if k != "binding"},
                      {k: v for k, v in rebound.items() if k != "binding"}),
            "Rebound checkpoint changed more than two nominal horizon fields")
    require(updated["renderer_sha256"] == ENGINE_SHA and updated["split_sha256"] == SPLIT_SHA
            and updated["resolved_options"]["position_lr_max_steps"] == 30000,
            "Original engine, cameras, or position schedule changed")
    return rebound


def plan(start, split):
    refill = sorted(Path(row["name"]).stem for row in split["images"] if row["split"] == "train")
    require(len(set(refill)) == len(refill) == 255, "Wrong training camera census")
    random.Random(0).shuffle(refill)
    require(canonical(refill) == REFILL_SHA, "Wrong refill order")
    queue = list(start["cameras"])
    rng = random.Random()
    rng.setstate(start["rng"]["python"])
    flags = {key: int(start["loop"][key]) for key in FLAGS}
    rows, snapshots = {}, {}
    for step in range(START + 1, END + 1):
        refilled = not queue
        if refilled:
            queue = refill.copy()
            if not flags["new_round"] and flags["removed_them"]:
                flags.update(new_round=1, removed_them=0)
            else:
                flags["new_round"] = 0
        camera = queue.pop(rng.randrange(len(queue)))
        if step == PRUNE:
            flags.update(new_round=0, removed_them=1)
        rows[step] = dict(iteration=step, camera=camera, refill=refilled, pending=len(queue),
                          queue_sha256=canonical(queue), flags=flags.copy())
        if step in (PRUNE, END):
            snapshots[step] = (list(queue), rng.getstate(), flags.copy())
    require([i for i, row in rows.items() if row["refill"]] == [2551, 2806, 3061]
            and rows[PRUNE]["pending"] == 60 and rows[END]["pending"] == 254,
            "Unexpected frozen refill schedule")
    return rows, snapshots


def check_saved_boundary(pre, boundary, start, expected):
    require(pre["binding"] == boundary["binding"] == start["binding"]
            and start["scalars"]["active_sh_degree"] == 2
            and pre["scalars"]["active_sh_degree"] == boundary["scalars"]["active_sh_degree"] == 3,
            "Binding or active SH crossed the wrong boundary")
    cfg = boundary["binding"]["resolved_options"]
    p, q = pre["arrays"], boundary["arrays"]
    keep = ~((p["importance_score"] < cfg["importance_threshold"])
             | (p["_opacity"].sigmoid().squeeze(-1) <= cfg["opacity_dead"])
             | (p["triangle_area"] < 2.0))
    before, after = len(keep), int(keep.sum())
    require(before == 142192 and 0 < after < before and after == len(q["_triangles_points"])
            and all(exact(p[key][keep], q[key]) for key in PARAMS.values()),
            "Fresh mask does not reproduce all retained parameter rows")
    require(all(q[k].shape == torch.Size([after]) and not bool(q[k].any()) for k in RESET),
            "Fresh prune buffers did not reset")
    require(exact(pre["rng"], boundary["rng"]) and pre["cameras"] == boundary["cameras"],
            "Fresh prune unexpectedly changed RNG or camera queue")
    check_sampler_state(boundary, expected)
    require(counters(boundary) == dict.fromkeys(PARAMS, 2997), "Fresh prune advanced Adam counters")
    return before, after, tensor_sha(keep)


def counters(state):
    groups = state["optimizer"]["param_groups"]
    moments = state["optimizer"]["state"]
    names = {g["name"] for g in groups}
    ids = {g["params"][0] for g in groups if len(g["params"]) == 1}
    require(len(names) == len(ids) == len(groups) == len(PARAMS)
            and names == PARAMS.keys() and ids == moments.keys(), "Invalid named Adam state")
    result = {}
    for group in groups:
        name = group["name"]
        saved = moments[group["params"][0]]
        value = state["arrays"][PARAMS[name]]
        require(set(saved) == {"step", "exp_avg", "exp_avg_sq"}
                and saved["step"].ndim == 0
                and all(saved[k].shape == value.shape and saved[k].dtype == value.dtype
                        for k in ("exp_avg", "exp_avg_sq")), f"Invalid Adam state for {name}")
        step = saved["step"].item()
        require(math.isfinite(step) and step == int(step), f"Invalid Adam counter for {name}")
        result[name] = int(step)
    return result


def check_sampler_state(state, snapshot):
    queue, rng, flags = snapshot
    require(state["cameras"] == queue and state["rng"]["python"] == rng
            and {key: int(state["loop"][key]) for key in FLAGS} == flags,
            "Saved sampler, flags, or Python RNG do not match independent replay")


def check_arm(root, pins, suffix, expected, cfg, source, population):
    work = physical(root / pins["output"], root)
    first = PRUNE if suffix else START
    protocol = read(work / "protocol.json", root, pins.get("protocol_sha256"))
    require(protocol["binding"] == cfg and protocol["until"] == END
            and protocol["resume_sha256"] == source and protocol["profile"] == "none"
            and protocol["checkpoint_steps"] == ([END] if suffix else [PRUNE, END]),
            "Arm did not use the same nominal horizon and pinned source")
    restored = read(work / "restore_exact.json", root, pins.get("restore_sha256"))
    require(restored["status"] == "PASS" and restored["iteration"] == first
            and restored["tensors_exact"] == 35, "Live legacy exact-restore receipt differs")
    trace = read(work / "boundary-evidence.json", root, pins["trace_sha256"])
    raw = read(work / "steps_complete.json", root, pins.get("steps_sha256"))
    live = trace["rows"]
    require(trace["source_sha256"] == source and len(live) == len(raw) == END - first
            and trace["restore"]["iteration"] == first,
            "Live trace does not match the source or window")
    for i, row, historical in zip(range(first + 1, END + 1), live, raw, strict=True):
        selected = expected[i]
        require(all(row[k] == v for k, v in selected.items()) and math.isfinite(row["loss"])
                and all(historical[k] == row[k] for k in ("iteration", "camera", "population", "loss"))
                and row["population"] == (142192 if i < PRUNE else population)
                and row["counter"] == i - (2 if i < PRUNE else 3)
                and row["adam_calls"] == 1 and row["active_sh_degree"] == (2 if i < PRUNE else 3),
                f"Live trace differs from independent replay at iteration {i}")
    return trace, checkpoint(work / f"resume_{END}.pt", root, pins["final_sha256"], END)


def metrics(a, b):
    require(a.shape == b.shape and a.dtype == b.dtype, "Terminal tensor schema differs")
    if not a.is_floating_point():
        require(exact(a, b), "Nonfloating terminal arrays differ")
        return dict(exact=True)
    require(bool(a.isfinite().all()) and bool(b.isfinite().all()), "Terminal tensor nonfinite")
    delta = a.to(torch.float64) - b
    return dict(exact=exact(a, b), max_abs=float(delta.abs().max()), rms=float(delta.square().mean().sqrt()))


def verify(campaign, pins, project):
    rebound_row = pins["rebound"]
    rebind = check_rebound(project, physical(campaign / rebound_row["path"], campaign), rebound_row["sha256"])
    expected, sample = plan(rebind, read(project / SPLIT, project, SPLIT_SHA))
    c, r = [pins[key] for key in ("continuous", "resumed")]
    base = physical(campaign / c["output"], campaign)
    remote = physical(campaign / r["output"], campaign)
    require(base != remote and not base.is_relative_to(remote) and not remote.is_relative_to(base)
            and r["source_sha256"] == c["boundary_sha256"], "Arms are aliased or not bound to the same fresh state")
    pre = checkpoint(base / "preprune_3000.pt", campaign, c["preprune_sha256"], PRUNE, resumable=False)
    boundary = checkpoint(base / "resume_3000.pt", campaign, c["boundary_sha256"], PRUNE)
    before, after, keep_sha = check_saved_boundary(pre, boundary, rebind, sample[PRUNE])
    a, end_a = check_arm(campaign, c, False, expected, rebind["binding"], rebound_row["sha256"], after)
    b, end_b = check_arm(campaign, r, True, expected, rebind["binding"], c["boundary_sha256"], after)
    require(a["structural"]["iteration"] == PRUNE and not b["structural"]
            and a["structural"]["adam_calls"] == 1 and a["structural"]["gradient_groups_at_adam_call"] == 0
            and a["structural"]["before_counters"] == a["structural"]["counters_at_adam_call"]
                   == dict.fromkeys(PARAMS, 2997)
            and a["structural"]["counter_after"] == 2997
            and a["structural"]["active_sh_degree_after"] == 3
            and a["structural"]["before"] == before and a["structural"]["after"] == after
            and a["structural"]["moment_groups_exact"] == 6 and set(a["structural"]["reset_buffers"]) == set(RESET)
            and a["structural"]["keep_sha256"] == keep_sha,
            "Live optimizer/prune semantics differ from independent fixture checks")
    require(b["restore"]["queue_sha256"] == expected[PRUNE]["queue_sha256"]
            and b["restore"]["counters"] == dict.fromkeys(PARAMS, 2997)
            and b["restore"]["population"] == after and b["restore"]["active_sh_degree"] == 3,
            "Exact-boundary live restoration fields differ")
    for final in (end_a, end_b):
        check_sampler_state(final, sample[END])
        require(final["binding"] == rebind["binding"] and counters(final) == dict.fromkeys(PARAMS, 3058),
                "Terminal backend, schedule, or effective Adam counters changed")
    first, second = end_a["arrays"], end_b["arrays"]
    require(exact(end_a["rng"], end_b["rng"]) and end_a["scalars"] == end_b["scalars"]
            and first.keys() == second.keys()
            and end_a["optimizer"]["param_groups"] == end_b["optimizer"]["param_groups"],
            "Terminal RNG, schema, or binding differs")
    terminal = {key: metrics(value, second[key]) for key, value in first.items()}
    moments_a, moments_b = (state["optimizer"]["state"] for state in (end_a, end_b))
    adam = {}
    for group in end_a["optimizer"]["param_groups"]:
        idx = group["params"][0]
        adam[group["name"]] = {k: metrics(moments_a[idx][k], moments_b[idx][k])
                               for k in ("exp_avg", "exp_avg_sq")}
    step_a = {row["iteration"]: row for row in a["rows"]}
    losses = {row["iteration"]: abs(step_a[row["iteration"]]["loss"] - row["loss"]) for row in b["rows"]}
    return dict(status="PASS", scope="deterministic physical 4K structural resume bridge readback",
                boundary_sha256=c["boundary_sha256"], population_before=before, population_after=after,
                keep_sha256=keep_sha, zero_effect_adam_calls_at_prune=1, suffix_steps=len(losses),
                end_adam_counter=3058, refill_iteration=3061, terminal_pending_cameras=254,
                max_loss_delta=max(losses.values()), terminal_arrays=terminal, terminal_adam_moments=adam)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("campaign", type=Path)
    cli.add_argument("--pins-sha256", required=True)
    args = cli.parse_args()
    experiment = Path(__file__).resolve().parent
    project = experiment.parents[1]
    campaign = physical(args.campaign.absolute(), experiment)
    require(campaign.parent == experiment, "Use a versioned campaign in this experiment")
    pins = read(campaign / "readback-pins.json", campaign, args.pins_sha256)
    torch.set_num_threads(1)
    print(json.dumps(verify(campaign, pins, project), indent=2, allow_nan=False))
