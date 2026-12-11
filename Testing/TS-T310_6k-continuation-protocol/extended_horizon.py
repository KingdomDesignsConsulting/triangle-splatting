"""Draft TS-T310 nominal-6001 recipe and live 4K boundary smoke."""
import argparse
import copy
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import random
import re
import sys
from contextlib import ExitStack
from unittest.mock import patch


EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]
PEER = ROOT / "Testing/TS-T309_4k-structural-resume-bridge"
ATOMIC = ROOT / "Testing/TS-T307_resume-repeat-atomic/atomic_generation.py"
SPLIT = ROOT / "Testing/ResearchRuns/TS-T248_dec04_split_v1/split.json"
DATASET = ROOT / "Testing/ResearchRuns/TS-T228_dec04_dataset_v2"
SPLIT_SHA = "df8204647593dd5e6a6ea8ea31bb4c6f3fb6792121b03ba51464a5ad13a7bcd4"
REFILL_SHA = "f5a0861d94b9d0531a6cee15ce58de470681c41a19d438763b40cc496be71bd1"
ENGINE_SHA = "3e97595e39034e0cb69bbfa9c19ec0fbc89868f54a55d769695f3d7618720fc7"
PIN = {
    PEER / "horizon.py": "6bab7ff199ec1e8eb16bed7200b860b387b0c9a346b0cf188e122b5132846f3a",
    PEER / "verify_bridge.py": "39731c1d1fb03c8ac3e18c331cd9d7069340a403631b37e7c25a5a15322cd629",
    ATOMIC: "fa5aed8cb1ea9b622cda6a6969712e283a9691d9cee423a58aef0180d535911f",
}
START, PRUNE, SMOKE_END, FULL_END, NOMINAL = 3061, 4000, 4081, 6000, 6001
GROUPS = {"triangles_points", "f_dc", "f_rest", "opacity", "sigma", "mask"}
LOOP_FLAGS = ("new_round", "removed_them", "has_densified")
SHA = re.compile("[0-9a-f]{64}")
ENV = dict(TRIANGLE_FINAL_PRUNE_MIN_AREA="2", TRIANGLE_SAVE_POST_DENSIFY="0",
           TRIANGLE_SAVE_POST_FINAL_PRUNE="0", TRIANGLE_METAL_COMPARE="0",
           TRIANGLE_NORMAL_CUSTOM_AUTOGRAD="0", TRIANGLE_NORMAL_METAL_BACKWARD="0",
           TRIANGLE_SSIM_CUSTOM_AUTOGRAD="0", TRIANGLE_SSIM_FUSED="0")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def physical(path, parent=ROOT):
    path = Path(path).absolute()
    require(path.resolve(strict=True) == path and path.is_relative_to(parent),
            "Input must be a physical path in the registered workspace")
    return path


def digest(path):
    with physical(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path, expected=None):
    raw = physical(path).read_bytes()
    require(expected is None or hashlib.sha256(raw).hexdigest() == expected, "Metadata seal differs")
    return json.loads(raw)


def canonical(obj):
    return hashlib.sha256(json.dumps(obj, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def load_pinned(name, path):
    require(digest(path) == PIN[path], f"Pinned predecessor changed: {path.name}")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def recipe(horizon, nominal=NOMINAL):
    with patch.object(horizon, "HORIZONS", (*horizon.HORIZONS, NOMINAL)):
        return horizon.recipe(nominal)


def projected_binding(horizon, old):
    opts = old["resolved_options"]
    expected = dict(iterations=4000, position_lr_max_steps=30000, densification_interval=1000,
                    densify_from_iter=999, densify_until_iter=1001, sh_degree=3,
                    iteration_mesh=5000, lambda_normals=0.0001, lambda_dist=0.0,
                    random_background=False)
    require(all(opts[k] == v for k, v in expected.items()) and old["recipe"] == recipe(horizon, 4000)
            and old["split_sha256"] == SPLIT_SHA and old["renderer_sha256"] == ENGINE_SHA
            and old["instrumented_function_sha256"] == horizon.INSTRUMENTED_SHA
            and old["seed"] == 0, "Input is not bound to the audited nominal-4000 stock recipe")
    updated = copy.deepcopy(old)
    updated["recipe"] = recipe(horizon)
    updated["resolved_options"]["iterations"] = NOMINAL
    return updated


def sampler_plan(state, split):
    require(state["iteration"] == START and len(state["cameras"]) == 254, "Wrong 3061 sampler state")
    refill = sorted(Path(row["name"]).stem for row in split["images"] if row["split"] == "train")
    require(len(refill) == len(set(refill)) == 255, "Wrong training-only camera census")
    random.Random(0).shuffle(refill)
    require(canonical(refill) == REFILL_SHA, "Refill order differs")
    queue = state["cameras"].copy()
    rng = random.Random()
    rng.setstate(state["rng"]["python"])
    flags = {k: int(state["loop"][k]) for k in LOOP_FLAGS}
    rows = {}
    for step in range(START + 1, FULL_END + 1):
        refilled = not queue
        if refilled:
            queue = refill.copy()
            if not flags["new_round"] and flags["removed_them"]:
                flags.update(new_round=1, removed_them=0)
            else:
                flags["new_round"] = 0
        camera = queue.pop(rng.randrange(len(queue)))
        pruned = step % 1000 == 0
        if pruned:
            flags.update(new_round=0, removed_them=1)
        rows[step] = dict(iteration=step, camera=camera, queue_sha256=canonical(queue), pending=len(queue),
                          refill=refilled, prune=pruned, flags=flags.copy(),
                          adam_counter=step - step // 1000,
                          normal_weight=0.0001 if step > 5000 else 0.0)
    expected = {4000: ("DSCF5834", 80, 3996), 5000: ("DSCF5846", 100, 4995),
                6000: ("DSCF5736", 120, 5994)}
    require(all((rows[i]["camera"], rows[i]["pending"], rows[i]["adam_counter"]) == triplet
                for i, triplet in expected.items())
            and rows[SMOKE_END]["refill"] and rows[SMOKE_END]["pending"] == 254
            and not any(row["refill"] for i, row in rows.items() if PRUNE < i < SMOKE_END),
            "Predicted milestone or first post-4K refill differs")
    return rows


def peer_checkpoint(horizon, reviewer, campaign, pins_sha, role):
    import torch
    campaign = physical(campaign, PEER)
    require(campaign.parent == PEER and SHA.fullmatch(pins_sha), "Invalid TS-T309 campaign or seal")
    pins = read(campaign / "readback-pins.json", pins_sha)
    published = read(campaign / "verified-bridge.json")
    observed = reviewer.verify(campaign, pins, ROOT)
    require(observed == published and observed["status"] == "PASS"
            and observed["end_adam_counter"] == 3058, "Independent TS-T309 readback did not reproduce")
    receipt = pins[role]
    path = physical(campaign / receipt["output"] / "resume_3061.pt", campaign)
    sidecar, state = horizon.checkpoint(torch, path, receipt["final_sha256"])
    require(state["iteration"] == START and state["scalars"]["active_sh_degree"] == 3
            and set(reviewer.counters(state).values()) == {3058}
            and len(state["cameras"]) == 254, "Peer terminal state differs")
    return sidecar, state


def successor(horizon, legacy):
    with patch.object(horizon, "HORIZONS", (*horizon.HORIZONS, NOMINAL)):
        return horizon.successor_main(legacy, NOMINAL)


def build_plan(horizon, state):
    target = projected_binding(horizon, state["binding"])
    rows = sampler_plan(state, read(SPLIT, SPLIT_SHA))
    return target, rows


def quality_go(path, sha, peer_pins):
    require(SHA.fullmatch(sha), "Require a pinned independent 4K decision")
    decision = read(physical(path, EXP), sha)
    require(decision["status"] == "GO" and decision["experiment_id"] == "TS-T310"
            and decision["peer_pins_sha256"] == peer_pins
            and decision["scope"] == "TS-T309 4K quality and resource gate",
            "4K quality and resource decision did not authorize this peer")
    return decision


def freeze(args, horizon, reviewer):
    import torch
    require(read(EXP / "experiment.json")["id"] == "TS-T310", "TS-T310 is not registered")
    existing, initial = peer_checkpoint(horizon, reviewer, args.peer_campaign, args.peer_pins_sha256, args.role)
    target, rows = build_plan(horizon, initial)
    recap = dict(nominal=NOMINAL, effective_stop=FULL_END, smoke_stop=SMOKE_END,
                 source_sha256=existing["sha256"], source_iteration=START,
                 recipe=target["recipe"], sampler_plan_sha256=canonical(rows),
                 milestones={str(i): rows[i] for i in (PRUNE, SMOKE_END, 5000, 5001, 6000)})
    if args.mode == "plan":
        print(json.dumps(recap, indent=2))
        return
    quality_go(args.quality_go, args.quality_go_sha256, args.peer_pins_sha256)
    campaign = args.campaign.absolute()
    require(campaign.parent == EXP and campaign.resolve() == campaign and campaign.name.startswith("campaign-"),
            "Use a fresh physical TS-T310 campaign")
    campaign.mkdir()
    (campaign / "cache").mkdir()
    (campaign / "calm").mkdir()
    destination = campaign / "resume_3061.pt"
    projected = dict(initial, binding=target)
    with destination.open("xb") as stream:
        torch.save(projected, stream)
        stream.flush()
        os.fsync(stream.fileno())
    new_sha = digest(destination)
    horizon.write_json(destination.with_suffix(".json"),
                       dict(existing, sha256=new_sha, bytes=destination.stat().st_size))
    _, recovered = horizon.checkpoint(torch, destination, new_sha)
    require(horizon.exact(torch, projected, recovered), "Exact rebound payload readback differs")
    frozen = dict(recap, schema=1, experiment_id="TS-T310", campaign=campaign.name,
                  peer_campaign=str(physical(args.peer_campaign).relative_to(ROOT)),
                  peer_pins_sha256=args.peer_pins_sha256, peer_role=args.role,
                  quality_go=str(physical(args.quality_go).relative_to(ROOT)),
                  quality_go_sha256=args.quality_go_sha256, projected_sha256=new_sha,
                  runner_sha256=digest(Path(__file__)), binding=target, environment=ENV)
    horizon.write_json(campaign / "campaign.json", frozen)
    print(digest(campaign / "campaign.json"))


def smoke(args, horizon, reviewer):
    import torch
    campaign = physical(args.campaign, EXP)
    require(campaign.parent == EXP and SHA.fullmatch(args.manifest_sha256), "Invalid smoke campaign or seal")
    manifest = read(campaign / "campaign.json", args.manifest_sha256)
    require(manifest["schema"] == 1 and manifest["experiment_id"] == "TS-T310"
            and manifest["campaign"] == campaign.name and manifest["nominal"] == NOMINAL
            and manifest["effective_stop"] == FULL_END and manifest["smoke_stop"] == SMOKE_END
            and manifest["runner_sha256"] == digest(Path(__file__)) and manifest["environment"] == ENV,
            "Frozen smoke identity changed")
    quality_go(ROOT / manifest["quality_go"], manifest["quality_go_sha256"], manifest["peer_pins_sha256"])
    _, rebound = horizon.checkpoint(torch, campaign / "resume_3061.pt", manifest["projected_sha256"])
    original, old = peer_checkpoint(horizon, reviewer, ROOT / manifest["peer_campaign"],
                                    manifest["peer_pins_sha256"], manifest["peer_role"])
    binding, rows = build_plan(horizon, old)
    require(original["sha256"] == manifest["source_sha256"] and binding == manifest["binding"]
            and canonical(rows) == manifest["sampler_plan_sha256"]
            and horizon.exact(torch, dict(old, binding=binding), rebound),
            "Projection is not bound to the original and the exact frozen schedule")
    del old
    cache = physical(campaign / "cache", EXP)
    require(args.output.parent == campaign and args.output.resolve() == args.output
            and not args.output.exists(), "Use a fresh physical smoke output")
    stability = physical(args.stability, campaign)
    worker_role = args.role
    atomic = load_pinned("ts310_atomic", ATOMIC)
    generation_binding = dict(source_sha256=manifest["projected_sha256"], campaign_sha256=args.manifest_sha256)
    if worker_role == "producer":
        source, source_sha, start = campaign / "resume_3061.pt", manifest["projected_sha256"], START
        producer = None
    else:
        producer = read(campaign / "producer-sealed.json")
        require(producer["campaign_sha256"] == args.manifest_sha256, "Producer belongs to another campaign")
        producer_root = physical(campaign / producer["output"], campaign)
        generation = atomic.verify_exact(producer_root / "generations", PRUNE, binding=generation_binding,
                                         manifest_sha256=producer["generation_sha256"])
        source, source_sha, start = generation.payload, generation.payload_sha256, PRUNE
        require(source_sha == producer["boundary_sha256"], "Atomic producer destination differs")
    initial_sidecar, initial = horizon.checkpoint(torch, source, source_sha)
    require(initial["binding"] == binding and initial["iteration"] == start, "Smoke input binding differs")
    legacy = horizon.legacy_module()
    horizon.checked_stock(legacy)
    save_base, gate_base = legacy.save_checkpoint, legacy.qualified_gpu
    records, boundary = [], {}
    calls = before_counter = 0

    def save(path, model, step, cameras, state, active_binding, *, resumable=True):
        if not resumable or step != PRUNE:
            return save_base(path, model, step, cameras, state, active_binding, resumable=resumable)
        target = path.parent / "generations"
        target.mkdir()
        seal = atomic.publish(target, step, binding=generation_binding,
                              writer=lambda p: save_base(p, model, step, cameras, state, active_binding))
        boundary.update(generation_sha256=seal.manifest_sha256, boundary_sha256=seal.payload_sha256)

    def gate(path, calm):
        p = read(path / "protocol.json")
        require(p["binding"] == binding and p["until"] == SMOKE_END and p["resume_sha256"] == source_sha
                and p["checkpoint_steps"] == ([PRUNE, SMOKE_END] if start == START else [SMOKE_END]),
                "Live smoke parameters differ from its frozen inputs")
        return gate_base(path, calm)

    def counts(model):
        groups = model.optimizer.param_groups
        require(len(groups) == len(GROUPS) and {g["name"] for g in groups} == GROUPS
                and all(len(g["params"]) == 1 for g in groups), "Unexpected Adam groups")
        return {int(model.optimizer.state[g["params"][0]]["step"]) for g in groups}

    with ExitStack() as hooks:
        lock_path = physical(ATOMIC.parent / "gpu-controller.lock")
        lease = hooks.enter_context(lock_path.open("r+b"))
        fcntl.flock(lease, fcntl.LOCK_EX | fcntl.LOCK_NB)

        def installed(code, ns):
            begin, grad, step = (ns[key] for key in ("dec04_begin", "dec04_grad", "dec04_step"))

            def after_restore(model, scene, opt):
                begin_at, queue, loop = begin(model, scene, opt)
                require(begin_at == start + 1 and opt.iterations == NOMINAL
                        and canonical([c.image_name for c in scene.getTrainCameras()]) == REFILL_SHA,
                        "Live restore horizon or camera list differs")

                def count_call(opt, _args, _kwargs):
                    nonlocal calls
                    calls += 1
                    if start + len(records) + 1 == PRUNE:
                        require(all(p.grad is None for g in opt.param_groups for p in g["params"]),
                                "Prune-bound Adam call received gradients")

                hooks.callback(model.optimizer.register_step_pre_hook(count_call).remove)
                return begin_at, queue, loop

            def before_update(i, model, loss):
                nonlocal calls, before_counter
                calls = 0
                old_counter = counts(model)
                require(len(old_counter) == 1, "Adam counters diverged")
                before_counter = next(iter(old_counter))
                live = sys._getframe(1).f_locals
                require(live["lambda_normal"] == rows[i]["normal_weight"] and live["lambda_dist"] == 0,
                        "Live stock objective differs")
                grad(i, model, loss)

            def after_update(i, camera, queue, model, loss, scope):
                row = rows[i]
                actual = [c.image_name for c in queue]
                expected_counter = row["adam_counter"]
                require(camera.image_name == row["camera"] and len(actual) == row["pending"]
                        and canonical(actual) == row["queue_sha256"]
                        and all(int(scope[k]) == v for k, v in row["flags"].items())
                        and calls == 1 and counts(model) == {expected_counter}
                        and expected_counter - before_counter == int(not row["prune"])
                        and int(model.active_sh_degree) == 3, f"Live smoke drift at step {i}")
                population = len(model.get_opacity)
                if i == PRUNE:
                    require(0 < population < initial_sidecar["population"] and
                            all(not bool(getattr(model, name).any()) for name in
                                ("triangle_area", "image_size", "importance_score")),
                            "Live 4K prune did not produce a smaller state with reset statistics")
                elif i < PRUNE:
                    require(population == initial_sidecar["population"], "Unexpected topology change")
                else:
                    previous_population = records[-1]["population"] if records else initial_sidecar["population"]
                    require(population == previous_population, "Unexpected post-prune topology change")
                records.append(dict(row, adam_counter=expected_counter, population=population, adam_calls=calls))
                return step(i, camera, queue, model, loss, scope)

            ns.update(dec04_begin=after_restore, dec04_grad=before_update, dec04_step=after_update)
            exec(code, ns)

        paths = dict.fromkeys(("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME", "MPLCONFIGDIR"), str(cache))
        argv = [sys.argv[0], "--dataset", str(physical(DATASET)), "--split", str(physical(SPLIT)),
                "--resume", str(source), "--until", str(SMOKE_END), "--output", str(args.output),
                "--stability", str(stability), "--profile", "none", "--wall-limit-seconds", "420"]
        if start == START:
            argv += ["--checkpoint-step", str(PRUNE)]
        with patch.object(legacy, "exec", installed, create=True), patch.object(legacy, "save_checkpoint", save), \
                patch.object(legacy, "qualified_gpu", gate), patch.object(sys, "argv", argv), \
                patch.dict(os.environ, paths | ENV):
            successor(horizon, legacy)()
    summary = read(args.output / "summary.json")
    restore = read(args.output / "restore_exact.json")
    require(summary["status"] == "PASS" and summary["final_iteration"] == SMOKE_END
            and len(records) == SMOKE_END - start and restore["status"] == "PASS"
            and restore["tensors_exact"] == 35 and restore["iteration"] == start, "Incomplete smoke")
    final_sha = digest(args.output / f"resume_{SMOKE_END}.pt")
    horizon.checkpoint(torch, args.output / f"resume_{SMOKE_END}.pt", final_sha)
    if producer is not None:
        initial_records = read(producer_root / "smoke-trace.json", producer["trace_sha256"])
        require([row for row in initial_records if row["iteration"] > PRUNE] == records,
                "Uninterrupted and restored discrete traces differ")
    else:
        require(set(boundary) == {"generation_sha256", "boundary_sha256"}, "4K generation was not sealed")
    trace = args.output / "smoke-trace.json"
    horizon.write_json(trace, records)
    if producer is None:
        sealed = atomic.verify_exact(args.output / "generations", PRUNE, binding=generation_binding,
                                     manifest_sha256=boundary["generation_sha256"])
        require(sealed.payload_sha256 == boundary["boundary_sha256"], "4K atomic seal differs on readback")
        _, gold = horizon.checkpoint(torch, sealed.payload, sealed.payload_sha256)
        require(gold["binding"] == binding and set(reviewer.counters(gold).values()) == {3996}
                and canonical(gold["cameras"]) == rows[PRUNE]["queue_sha256"],
                "Regenerated 4K checkpoint differs from the verified smoke trace")
    horizon.write_json(campaign / f"{worker_role}-sealed.json",
                       dict(boundary, status="PASS", output=args.output.name, source_sha256=source_sha,
                            campaign_sha256=args.manifest_sha256, trace_sha256=digest(trace),
                            final_sha256=final_sha, terminal_pending=records[-1]["pending"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    p = parser.add_subparsers(dest="mode", required=True)
    for mode in ("plan", "freeze"):
        command = p.add_parser(mode)
        command.add_argument("--peer-campaign", type=Path, required=True)
        command.add_argument("--peer-pins-sha256", required=True)
        command.add_argument("--role", choices=("continuous", "resumed"), required=True)
    command = p.choices["freeze"]
    command.add_argument("--quality-go", type=Path, required=True)
    command.add_argument("--quality-go-sha256", required=True)
    command.add_argument("campaign", type=Path)
    command = p.add_parser("smoke")
    command.add_argument("campaign", type=Path)
    command.add_argument("--manifest-sha256", required=True)
    command.add_argument("--role", choices=("producer", "restored"), required=True)
    command.add_argument("--output", type=lambda p: Path(p).absolute(), required=True)
    command.add_argument("--stability", type=Path, required=True)
    args = parser.parse_args()
    horizon = load_pinned("ts310_horizon", PEER / "horizon.py")
    reviewer = load_pinned("ts310_peer_review", PEER / "verify_bridge.py")
    sys.path.insert(0, str(PEER))
    from verify_atomic_bridge import verify as verify_atomic_peer
    reviewer.verify = verify_atomic_peer
    if args.mode == "smoke":
        smoke(args, horizon, reviewer)
    else:
        freeze(args, horizon, reviewer)


if __name__ == "__main__":
    main()
