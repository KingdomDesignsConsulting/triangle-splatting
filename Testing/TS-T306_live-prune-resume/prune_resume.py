"""Live original-renderer pruning and checkpoint continuation receipts."""
import argparse
import builtins
from contextlib import ExitStack
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import random
import sys
from unittest.mock import patch

EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]
RESUME = ROOT / "Testing/ResearchRuns/TS-T250_dec04_train_main_v2/resume_1500.pt"
DATASET = ROOT / "Testing/ResearchRuns/dec04_dataset_v2"
SPLIT = ROOT / "Testing/ResearchRuns/dec04_split_v1/split.json"
START, PRUNE, END = 1500, 2000, 2061
START_SHA = "5ff6f69574559de278ae36b9de83b3f41220440175c0861e280835f757fcafd2"
ENGINE_SHA = "3e97595e39034e0cb69bbfa9c19ec0fbc89868f54a55d769695f3d7618720fc7"
SPLIT_SHA = "df8204647593dd5e6a6ea8ea31bb4c6f3fb6792121b03ba51464a5ad13a7bcd4"
REFILL_SHA = "f5a0861d94b9d0531a6cee15ce58de470681c41a19d438763b40cc496be71bd1"
GROUPS = {"triangles_points": "_triangles_points", "f_dc": "_features_dc",
          "f_rest": "_features_rest", "opacity": "_opacity", "sigma": "_sigma", "mask": "_mask"}
FLAGS = ("new_round", "removed_them", "has_densified")
RUNTIME = (
    "train.py", "Production/arguments/__init__.py", "Production/scene/__init__.py",
    "Production/scene/triangle_model.py", "Production/triangle_renderer/__init__.py",
    "Production/diff_triangle_rasterization/__init__.py",
    "diagnostics/dec04_heldout/split.py", "diagnostics/dec04_heldout/train_run.py",
    "diagnostics/metal_native_child_sort_v1/native.py", "diagnostics/metal_native_child_sort_v1/monitor.py",
    "diagnostics/metal_contributor_trace_v1/run_common.py",
)


def require(cond, message):
    if not cond:
        raise ValueError(message)


def physical(p):
    q = Path(p).resolve(strict=True)
    require(q.is_relative_to(ROOT), "Input outside the project")
    return q


def digest(p):
    with physical(p).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def read(p):
    return json.loads(physical(p).read_bytes())


def canonical(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def plan(state):
    require(state["iteration"] == START and len(state["cameras"]) == 30, "Unexpected initial sampler state")
    manifest = read(SPLIT)
    require(digest(SPLIT) == SPLIT_SHA, "Training split changed")
    entries = [r for r in manifest["images"] if r["split"] == "train"]
    order = sorted(Path(r["name"]).stem for r in entries)
    require(len(order) == len(set(order)) == 255 and len(manifest["images"]) == 292, "Wrong camera census")
    random.Random(0).shuffle(order)
    require(canonical(order) == REFILL_SHA, "Wrong refill order")
    rng = random.Random()
    rng.setstate(state["rng"]["python"])
    queue = list(state["cameras"])
    flags = {k: int(state["loop"][k]) for k in FLAGS}
    result = []
    for i in range(START + 1, END + 1):
        refill = not queue
        if refill:
            queue = order.copy()
            if not flags["new_round"] and flags["removed_them"]:
                flags.update(new_round=1, removed_them=0)
            else:
                flags["new_round"] = 0
        name = queue.pop(rng.randrange(len(queue)))
        if i == PRUNE:
            flags.update(new_round=0, removed_them=1)
        result.append(dict(iteration=i, camera=name, refill=refill,
                           pending=len(queue), queue_sha256=canonical(queue), flags=flags.copy()))
    require([r["iteration"] for r in result if r["refill"]] == [1531, 1786, 2041],
            "Unexpected refill boundaries")
    return result


def checkpoint(torch, p, expected=None):
    p = physical(p)
    sidecar = read(p.with_suffix(".json"))
    require(sidecar["resumable"] is True and digest(p) == sidecar["sha256"]
            and (expected is None or sidecar["sha256"] == expected)
            and sidecar["bytes"] == p.stat().st_size, "Checkpoint seal mismatch")
    state = torch.load(p, map_location="cpu", weights_only=True)
    require(state["schema"] == 1 and state["iteration"] == sidecar["iteration"]
            and state["optimizer"] is not None, "Checkpoint cannot resume")
    return sidecar, state


def freeze(campaign):
    import torch
    require(campaign.parent == EXP and campaign.resolve() == campaign
            and read(EXP / "experiment.json")["id"] == "TS-T306", "Register TS-T306 first")
    init, state = checkpoint(torch, RESUME, START_SHA)
    require(state["binding"]["split_sha256"] == SPLIT_SHA and state["binding"]["renderer_sha256"] == ENGINE_SHA
            and state["binding"]["resolved_options"]["iterations"] == 3000, "Initial binding changed")
    rows = plan(state)
    archive = RESUME.parent / "steps_complete.json"
    replay = {r["iteration"]: r["camera"] for r in read(archive)}
    tail = ROOT / "Testing/ResearchRuns/TS-T251_dec04_train_main_v3/steps_complete.json"
    replay.update({r["iteration"]: r["camera"] for r in read(tail)})
    require(all(replay[r["iteration"]] == r["camera"] for r in rows), "Historical camera plan changed")
    cfg = dict(campaign=campaign.name, schema=1, frozen_utc=datetime.now(timezone.utc).isoformat(),
               checkpoint_sha256=init["sha256"], engine=ENGINE_SHA, split_sha256=SPLIT_SHA,
               runtime={name: digest(ROOT / name) for name in RUNTIME},
               experiment_scripts={name: digest(EXP / name) for name in ("prune_resume.py", "run_pair.py")},
               prune_env={"TRIANGLE_FINAL_PRUNE_MIN_AREA": "2", "TRIANGLE_SAVE_POST_DENSIFY": "0",
                          "TRIANGLE_SAVE_POST_FINAL_PRUNE": "0", "TRIANGLE_METAL_COMPARE": "0"},
               plan=rows, acceptance="Exact start/restoration, survivor and moment mapping, Adam call/effect separation, sampler/refill, and finite final states. Trajectory drift is descriptive.")
    campaign.mkdir()
    for name in ("calm", "cache", "logs"):
        (campaign / name).mkdir()
    with (campaign / "campaign.json").open("x") as f:
        json.dump(cfg, f, indent=2, allow_nan=False)
        f.write("\n")
    print(digest(campaign / "campaign.json"))


def arm(campaign, expected, role, attempt, stability):
    import torch
    cfg = read(campaign / "campaign.json")
    require(digest(campaign / "campaign.json") == expected and cfg["campaign"] == campaign.name
            and cfg["checkpoint_sha256"] == START_SHA and cfg["engine"] == ENGINE_SHA
            and cfg["split_sha256"] == SPLIT_SHA, "Frozen campaign identity changed")
    require(all(digest(ROOT / n) == sha for n, sha in cfg["runtime"].items())
            and all(digest(EXP / n) == sha for n, sha in cfg["experiment_scripts"].items()), "Pinned source changed")
    for path in ("diagnostics/dec04_heldout", "diagnostics/metal_native_child_sort_v1",
                 "diagnostics/metal_contributor_trace_v1"):
        sys.path.insert(0, str(physical(ROOT / path)))
    import monitor
    from native import verify_engine
    from run_common import atomic_json
    import train_run

    os.environ.update(cfg["prune_env"])
    original = role == "continuous"
    output = campaign / f"{role}-{attempt}"
    require(output.resolve() == output and not output.exists(), "Use fresh arm attempt path")
    if original:
        source = RESUME
        source_sha = START_SHA
    else:
        sealed = read(campaign / "continuous-sealed.json")
        source = campaign / sealed["output"] / "resume_2000.pt"
        source_sha = sealed["boundary_sha256"]
    initial_sidecar, initial = checkpoint(torch, source, source_sha)
    first = START + 1 if original else PRUNE + 1
    require(initial["iteration"] == first - 1, "Wrong resume boundary")
    if not original:
        planned = cfg["plan"][PRUNE - START - 1]
        require(canonical(initial["cameras"]) == planned["queue_sha256"]
                and {k: initial["loop"][k] for k in FLAGS} == planned["flags"], "Boundary sampler differs")
    rows, structural, restore, gate = [], {}, {}, {}
    hooks = ExitStack()
    active = {}
    last_pending = len(initial["cameras"])

    def params(model):
        groups = {g["name"]: g["params"] for g in model.optimizer.param_groups}
        require(groups.keys() == GROUPS.keys() and all(len(g) == 1 for g in groups.values()), "Unexpected Adam groups")
        out = {k: v[0] for k, v in groups.items()}
        require(all(out[k] is getattr(model, field) for k, field in GROUPS.items()), "Model/optimizer binding differs")
        return out

    def counters(model, refs):
        return {k: int(model.optimizer.state[v]["step"].item()) for k, v in refs.items()}

    def install(code, ns):
        begin, grad, step = (ns[k] for k in ("dec04_begin", "dec04_grad", "dec04_step"))
        require(code.co_filename.endswith("[isolated experimental hooks]"), "Unexpected training code")

        def wrapped_begin(model, scene, opt):
            require(bool(model.large) == bool(initial["scalars"]["large"]), "New scene and saved scale mode differ")
            start, queue, loop = begin(model, scene, opt)
            require(start == first and opt.iterations == 3000, "Wrong restored iteration or nominal horizon")
            require(canonical([c.image_name for c in scene.getTrainCameras()]) == REFILL_SHA, "Live refill list differs")
            require(all(getattr(model, k) == v for k,v in initial["scalars"].items())
                    and loop == initial["loop"] and [c.image_name for c in queue] == initial["cameras"],
                    "Scalars, sampler, or loop failed exact live restoration")
            refs = params(model)
            restore.update(iteration=start - 1, counters=counters(model, refs), population=len(model.get_opacity),
                           active_sh_degree=int(model.active_sh_degree), queue_sha256=canonical(initial["cameras"]))

            def pre(opt, args, kwargs):
                active["calls"] += 1
                if active["iteration"] == PRUNE:
                    current = params(model)
                    structural["gradient_groups_at_adam_call"] = sum(p.grad is not None for p in current.values())
                    structural["counters_at_adam_call"] = counters(model, current)

            def post(opt, args, kwargs):
                active["completions"] += 1

            hooks.callback(model.optimizer.register_step_pre_hook(pre).remove)
            hooks.callback(model.optimizer.register_step_post_hook(post).remove)
            remove = model.remove_final_points

            def wrapped_remove(mask):
                require(original and active["iteration"] == PRUNE and not structural, "Unexpected topology operation")
                dead = mask.detach().cpu().bool()
                keep = ~dead
                pre_refs = params(model)
                before = counters(model, pre_refs)
                keep_count = int(keep.sum())
                require(0 < keep_count < keep.numel(), "Prune did not replace a strict subset")
                old = {k: {field: model.optimizer.state[p][field] for field in ("exp_avg", "exp_avg_sq")}
                       for k, p in pre_refs.items()}
                remove(mask)
                after = params(model)
                require(all(after[k] is not pre_refs[k] and pre_refs[k] not in model.optimizer.state
                            for k in after), "Optimizer retained an old parameter binding")
                for k in after:
                    require(torch.equal(after[k].detach().cpu(), pre_refs[k].detach().cpu()[keep]),
                            f"Pruned parameter rows differ: {k}")
                    for field, v in old[k].items():
                        require(torch.equal(model.optimizer.state[after[k]][field].detach().cpu(), v.detach().cpu()[keep]),
                                f"Pruned moments differ: {k}/{field}")
                require(counters(model, after) == before, "Prune advanced Adam counters unexpectedly")
                reset = ("triangle_area", "image_size", "importance_score")
                require(all(getattr(model, k).numel() == keep_count
                            and not bool(getattr(model, k).any().item()) for k in reset),
                        "Live prune render-stat buffers did not reset")
                structural.update(before=int(keep.numel()), after=keep_count, moment_groups_exact=len(after), reset_buffers=list(reset),
                                  before_counters=before,
                                  keep_sha256=hashlib.sha256(keep.numpy().tobytes()).hexdigest())

            hooks.enter_context(patch.object(model, "remove_final_points", wrapped_remove))
            return start, queue, loop

        def wrapped_grad(i, model, loss):
            active.update(iteration=i, calls=0, completions=0)
            if i == PRUNE:
                require(all(p.grad is not None and p.grad.numel() > 0 and bool(torch.isfinite(p.grad).all())
                            for p in params(model).values()), "Missing or nonfinite old gradients before prune")
                active["boundary_degree"] = int(model.active_sh_degree)
            grad(i, model, loss)

        def wrapped_step(i, camera, queue, model, loss, state):
            nonlocal last_pending
            require(active["calls"] == active["completions"] == 1, "Expected exactly one completed Adam call")
            pending = [x.image_name for x in queue]
            observed = dict(iteration=i, camera=camera.image_name, pending=len(pending), refill=last_pending == 0,
                            queue_sha256=canonical(pending), flags={k: int(state[k]) for k in FLAGS})
            require(observed == cfg["plan"][i - START - 1], "Live sampler, flags or refill differs")
            last_pending = len(pending)
            counter = i - (1 if i < PRUNE else 2)
            require(set(counters(model, params(model)).values()) == {counter}, "Effective Adam counter differs")
            value = float(loss.detach())
            require(math.isfinite(value), "Nonfinite loss")
            if i == PRUNE:
                require(structural["before_counters"] == structural["counters_at_adam_call"]
                        and structural["gradient_groups_at_adam_call"] == 0
                        and int(model.active_sh_degree) == active["boundary_degree"] == 2,
                        "Prune boundary Adam or active SH evidence mismatch")
                structural.update(iteration=i, adam_calls=active["calls"], counter_after=counter,
                                  active_sh_degree_after=int(model.active_sh_degree))
            population = len(model.get_opacity)
            degree = int(model.active_sh_degree)
            require(degree == (1 if i < PRUNE else 2), "Unexpected SH schedule")
            require(population == (180268 if i < PRUNE else (structural["after"] if original else
                    initial_sidecar["population"])), "Unexpected live population")
            rows.append(dict(observed, loss=value, counter=counter, adam_calls=1, population=population,
                             active_sh_degree=degree))
            return step(i, camera, queue, model, loss, state)

        ns.update(dec04_begin=wrapped_begin, dec04_grad=wrapped_grad, dec04_step=wrapped_step)
        builtins.exec(code, ns)

    real_gate = train_run.qualified_gpu

    def ready(path, calm):
        protocol = read(path / "protocol.json")
        require(protocol["binding"] == initial["binding"] and protocol["until"] == END
                and protocol["resume_sha256"] == source_sha and protocol["profile"] == "none"
                and protocol["checkpoint_steps"] == ([PRUNE, END] if original else [END]),
                "Actual private protocol changed")
        require(verify_engine() == ENGINE_SHA, "Original renderer differs")
        clock = monitor.now

        def observed_now():
            now = clock()
            gate["checked_utc"] = now.isoformat()
            return now
        with patch.object(monitor, "now", observed_now):
            return real_gate(path, calm)

    argv = [sys.argv[0], "--dataset", str(DATASET), "--split", str(SPLIT), "--resume", str(source),
            "--until", str(END), "--output", str(output), "--stability", str(stability), "--profile", "none",
            "--wall-limit-seconds", "900"]
    if original:
        argv += ["--checkpoint-step", str(PRUNE)]
    with hooks, patch.object(train_run, "exec", install, create=True), \
            patch.object(train_run, "qualified_gpu", ready), patch.object(sys, "argv", argv):
        train_run.main()
    summary = read(output / "summary.json")
    exact = read(output / "restore_exact.json")
    require(summary["status"] == "PASS" and len(rows) == END - first + 1 and exact["status"] == "PASS"
            and exact["tensors_exact"] == 35 and exact["iteration"] == first - 1, "Arm receipt incomplete")
    final = output / "resume_2061.pt"
    require(digest(final) == read(final.with_suffix(".json"))["sha256"], "Final seal mismatch")
    atomic_json(output / "boundary-evidence.json", dict(rows=rows, structural=structural, restore=restore,
                                                       gate=gate, source_sha256=source_sha))
    sealed = dict(role=role, output=output.name, manifest_sha256=expected, source_sha256=source_sha,
                  final_sha256=digest(final), trace_sha256=digest(output / "boundary-evidence.json"))
    if original:
        boundary, state = checkpoint(torch, output / "resume_2000.pt")
        require(state["iteration"] == PRUNE and state["binding"] == initial["binding"]
                and boundary["population"] == structural["after"], "Live post-prune seal changed")
        sealed["boundary_sha256"] = boundary["sha256"]
        sealed["completed_iteration"], sealed["next_iteration"] = PRUNE, PRUNE + 1
    atomic_json(campaign / f"{role}-sealed.json", sealed)
    print("SEALED", role, len(rows), flush=True)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("mode", choices=("freeze", "arm"))
    cli.add_argument("campaign", type=Path)
    cli.add_argument("--manifest-sha256")
    cli.add_argument("--role", choices=("continuous", "resumed"))
    cli.add_argument("--attempt", choices=("attempt-01", "attempt-02"))
    cli.add_argument("--stability", type=Path)
    a = cli.parse_args()
    c = a.campaign.absolute()
    require(c.parent == EXP and c.resolve() == c and c.name.startswith("campaign-"), "Wrong experiment path")
    if a.mode == "freeze":
        freeze(c)
    else:
        arm(c, a.manifest_sha256, a.role, a.attempt, physical(a.stability))
