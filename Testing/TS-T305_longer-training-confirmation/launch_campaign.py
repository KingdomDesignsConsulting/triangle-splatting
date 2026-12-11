"""Run one receipt-producing arm of the TS-T305 campaign draft."""
import argparse
import builtins
from datetime import datetime, timezone
import fcntl
import json
import math
import os
from pathlib import Path
import re
import sys
from unittest.mock import patch

from window import ADAM_AT_START, CHECKPOINT_SHA, END, POPULATION, REFILL_SHA, START, WINDOW_FIELDS, camera_digest, replay, training_refill
from evaluate_campaign import private_input, training_cameras, verified_json
from validate_campaign import FILE_NAMES, GROUPS, checked_path, digest, gate_times, read, require, stamp, validate_rows


EXPERIMENT = Path(__file__).resolve().parent
ROOT = EXPERIMENT.parents[1]
DATASET = ROOT / "Testing/ResearchRuns/dec04_dataset_v2"
SPLIT = ROOT / "Testing/ResearchRuns/dec04_split_v1/split.json"
RESUME = ROOT / "Testing/ResearchRuns/TS-T250_dec04_train_main_v2/resume_1500.pt"
PARITY = ROOT / "Testing/dec07-expanded-simd"
CANDIDATE = ROOT / ("Testing/metal-tilelist-simd/dec06_metal_efficiency_v1/native/"
                    "_tilelist_simd_candidate.cpython-311-darwin.so")
RUNTIME = (
    "Testing/dec07-expanded-simd/expanded_parity.py",
    "diagnostics/dec04_heldout/train_run.py",
    "diagnostics/metal_contributor_trace_v1/run_common.py",
    "diagnostics/metal_native_child_sort_v1/monitor.py",
    "diagnostics/metal_native_child_sort_v1/native.py",
)
GROUP_ATTRIBUTES = {"triangles_points": "_triangles_points", "f_dc": "_features_dc",
                    "f_rest": "_features_rest", "opacity": "_opacity", "sigma": "_sigma", "mask": "_mask"}
COMPONENTS = {
    "pixel": "loss_pixel_component", "ssim": "loss_ssim_component",
    "opacity": "loss_opacity", "normal": "normal_loss", "distortion": "dist_loss",
}


def parameters(model):
    groups = {g["name"]: g["params"] for g in model.optimizer.param_groups}
    require(set(groups) == GROUPS and all(len(values) == 1 for values in groups.values()),
            "Unexpected optimizer groups")
    result = {name: values[0] for name, values in groups.items()}
    require(all(result[name] is getattr(model, attribute) for name, attribute in GROUP_ATTRIBUTES.items()),
            "Optimizer and model parameters differ")
    return result


def counters(model, refs):
    return {name: int(model.optimizer.state[param]["step"].item()) for name, param in refs.items()}


def capture_hooks(namespace, torch, rows, steps, initial_degree):
    previous_pending = 30
    previous_step = namespace["dec04_step"]
    evidence = {}

    def capture_grad(iteration, model, loss):
        state = sys._getframe(1).f_locals
        require(state.get("triangles") is model and state.get("iteration") == iteration,
                "Loss hook is outside the verified training loop")
        if iteration == START + 1:
            live = [c.image_name for c in state["scene"].getTrainCameras()]
            require(camera_digest(live) == REFILL_SHA, "Live refill camera identities or order changed")
        refs = parameters(model)
        degree = model.active_sh_degree
        require(degree == initial_degree and state["opt"].densify_until_iter == 1001
                and state["opt"].densification_interval == 1000 and START < iteration <= END,
                "Training crossed a scheduled structural boundary")
        components = {name: float(state[key].detach()) for name, key in COMPONENTS.items()}
        require(all(math.isfinite(v) for v in components.values())
                and math.isclose(sum(components.values()), float(loss.detach()), rel_tol=1e-6, abs_tol=1e-8),
                "Recorded training terms differ from the composed loss")
        metrics = {}
        for name, param in refs.items():
            gradient = param.grad
            require(gradient is not None, f"Missing gradient for {name}")
            values = gradient.detach().float().reshape(-1)
            require(values.numel() > 0 and bool(torch.isfinite(values).all()),
                    f"Nonfinite or empty gradient for {name}")
            rms = float(torch.linalg.vector_norm(values)) / math.sqrt(values.numel())
            metrics[name] = {"rms": rms, "max_abs": float(values.abs().max())}
        require(iteration not in evidence, "Duplicate gradient evidence")
        evidence[iteration] = (refs, counters(model, refs), metrics, components)

    def capture_step(iteration, camera, remaining, model, loss, state):
        nonlocal previous_pending
        refs, before, metrics, components = evidence.pop(iteration)
        after = parameters(model)
        require(all(refs[name] is after[name] for name in GROUPS)
                and model.active_sh_degree == initial_degree, "Unexpected parameter replacement or SH change")
        updated = counters(model, after)
        require(all(updated[k] == before[k] + 1 for k in GROUPS), "Unexpected effective Adam update")
        pending = [c.image_name for c in remaining]
        row = {"iteration": iteration, "camera": camera.image_name, "population": len(model.get_opacity),
               "structural_events": [], "loss": float(loss.detach()), "loss_components": components,
               "gradient": metrics, "adam_steps": updated,
               "pending_count": len(pending), "pending_sha256": camera_digest(pending),
               "refilled": previous_pending == 0,
               "loop_flags": {k: int(state[k]) for k in ("new_round", "removed_them", "has_densified")}}
        previous_pending = len(pending)
        require(set(updated.values()) == {ADAM_AT_START + iteration - START}, "Unexpected Adam counter trajectory")
        expected = steps[len(rows)]
        require(all(row[key] == expected[key] for key in WINDOW_FIELDS),
                "Step differs from the frozen campaign")
        rows.append(row)
        return previous_step(iteration, camera, remaining, model, loss, state)

    namespace.update(dec04_grad=capture_grad, dec04_step=capture_step)


def run_arm(campaign, manifest, manifest_sha, run_id, stability, ready, attempt_id):
    from expanded_parity import load_candidate
    import monitor
    from native import verify_engine
    from run_common import atomic_json
    import train_run
    import torch
    import diff_triangle_rasterization as raster

    inputs = manifest["inputs"]
    original = raster._metal_raster
    original_sha = verify_engine()
    require(original_sha == inputs["original_engine"], "Original renderer changed")
    arm = ready["arm"]
    builder_sha = original_sha
    started = datetime.now(timezone.utc)
    final_output = campaign / run_id
    attempts = checked_path(campaign / "attempts", directory=True)
    output = attempts / f"{run_id}--{attempt_id}"
    require(all(not path.exists() and path.resolve() == path for path in (output, final_output)),
            "Run or attempt output already exists or is aliased")
    state = torch.load(RESUME, map_location="cpu", weights_only=True)
    initial_degree = state["scalars"]["active_sh_degree"]
    refill = training_refill(read(private_input(SPLIT)))
    require(state["arrays"]["_triangles_points"].shape[0] == POPULATION
            and manifest["steps"] == replay(state, refill),
            "Frozen camera order or population differs from the checkpoint")
    del state

    candidate = None
    candidate_path = private_input(CANDIDATE)
    require(digest(candidate_path) == inputs["simd_candidate"], "SIMD builder changed")

    builder_calls = 0

    class Builder:
        def __getattr__(self, key):
            return getattr(original, key)

        def build_tilelist(self, *args):
            nonlocal builder_calls
            builder_calls += 1
            return candidate.build_tilelist(*args)

    checked = []
    rows = []
    prior_gate = train_run.qualified_gpu
    now = monitor.now

    def record_time():
        value = now()
        checked.append(value)
        return value

    def gate(path, calm):
        nonlocal candidate, builder_sha
        require(digest(path / "protocol.json") == inputs["training_protocol"],
                "Generated training protocol differs from the frozen digest")
        frozen = stamp(manifest["frozen_utc"])
        slow_stamps = gate_times(read(calm), 4, 30, 4)
        require(slow_stamps[0] >= frozen, "GPU calm evidence predates this campaign")
        with patch.object(monitor, "now", record_time):
            result = prior_gate(path, calm)
        require(len(checked) == 1 and started <= checked[0], "Missing actual freshness timestamp")
        if arm == "simd":
            candidate = load_candidate(candidate_path)
            builder_sha = digest(private_input(Path(candidate.__file__)))
            require(builder_sha == inputs["simd_candidate"], "Loaded builder did not match the pinned binary")
            raster._metal_raster = Builder()
        return result

    def install_hooks(code, namespace):
        require(code.co_filename.endswith("[isolated experimental hooks]"),
                "Unexpected training compilation path")
        capture_hooks(namespace, torch, rows, manifest["steps"], initial_degree)
        builtins.exec(code, namespace)

    argv = [sys.argv[0], "--dataset", str(DATASET), "--split", str(SPLIT), "--resume", str(RESUME),
            "--until", str(END), "--output", str(output), "--stability", str(stability),
            "--profile", "none", "--wall-limit-seconds", "150"]
    try:
        with patch.object(train_run, "qualified_gpu", gate), \
             patch.object(train_run, "exec", install_hooks, create=True), patch.object(sys, "argv", argv):
            train_run.main()
    finally:
        raster._metal_raster = original

    require(read(output / "completion.json")["status"] == "PASSED"
            and read(output / "summary.json")["status"] == "PASS", "Incomplete training arm")
    require((arm == "simd" and builder_calls >= len(rows)) or (arm == "original" and builder_calls == 0),
            "Builder use differs from the assigned arm")
    validate_rows(rows, manifest["steps"], set(COMPONENTS))
    baseline = read(output / "steps_complete.json")
    require(len(baseline) == len(rows) and all(
        all(old[k] == new[k] for k in ("iteration", "camera", "population", "loss"))
        for old, new in zip(baseline, rows, strict=True)), "Historical and enriched step records disagree")
    atomic_json(output / "step_diagnostics.json", rows)
    artifacts = (*FILE_NAMES, "resume_1550.json", "resume_1550.pt")
    hashes = {name: digest(checked_path(output / name)) for name in artifacts}
    require(read(output / "resume_1550.json")["sha256"] == hashes["resume_1550.pt"],
            "Final checkpoint was not sealed by the runner")
    atomic_json(output / "receipt.json", dict(campaign_sha256=manifest_sha, run_id=run_id, arm=arm,
                inputs=inputs, builder_sha256=builder_sha, builder_calls=builder_calls,
                started_utc=started.isoformat(), finished_utc=datetime.now(timezone.utc).isoformat(),
                slow_gate_checked_utc=checked[0].isoformat(), sha256=hashes))
    output.rename(final_output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--attempt-id", required=True)
    parser.add_argument("--stability", required=True, type=Path)
    args = parser.parse_args()
    require(re.fullmatch(r"attempt-[a-z0-9-]{1,48}", args.attempt_id), "Invalid attempt ID")
    campaign = args.campaign.absolute()
    require(campaign.parent == EXPERIMENT and re.fullmatch(r"campaign-[a-z0-9-]{8,64}", campaign.name),
            "Use a registered TS-T305 campaign directory")
    checked_path(campaign, directory=True)
    manifest = verified_json(campaign / "campaign.json", args.manifest_sha256)
    require(manifest["schema"] == 1 and manifest["experiment_id"] == "TS-T305"
            and manifest["campaign_id"] == campaign.name and stamp(manifest["frozen_utc"]) <= datetime.now(timezone.utc),
            "Campaign identity differs from the launch contract")
    require([row["iteration"] for row in manifest["steps"]] == list(range(START + 1, END + 1))
            and all(not row["structural_events"] for row in manifest["steps"])
            and set(manifest["loss_components"]) == COMPONENTS.keys(), "Unexpected training window")
    inputs = manifest["inputs"]
    runtime = manifest["launcher_runtime_sha256"]
    require(digest(Path(__file__).resolve()) == inputs["runner"]
            and set(runtime) == set(RUNTIME)
            and all(digest(private_input(ROOT / path)) == runtime[path] for path in RUNTIME),
            "Private launcher source differs from the frozen manifest")
    require(digest(private_input(RESUME)) == inputs["checkpoint"] == CHECKPOINT_SHA
            and digest(private_input(SPLIT)) == inputs["split"], "Frozen checkpoint or split changed")
    training_cameras(campaign, manifest)
    records = manifest["runs"]
    order = [entry["id"] for entry in records]
    require(len(order) == len(set(order)) and args.run_id in order
            and all(re.fullmatch(r"run-[a-z0-9-]{1,64}", key) for key in order)
            and all(entry["arm"] in ("original", "simd") for entry in records), "Unexpected run identity")
    index = order.index(args.run_id)
    cache = checked_path(campaign / "cache", directory=True)
    os.environ.update(TMPDIR=str(cache), TMP=str(cache), TEMP=str(cache),
                      XDG_CACHE_HOME=str(cache), MPLCONFIGDIR=str(cache))
    private_input(DATASET, directory=True)
    sys.path.insert(0, str(private_input(PARITY, directory=True)))
    stability = private_input(args.stability)
    lease = campaign / "launch.lock"
    require(lease.resolve() == lease and not lease.is_symlink(), "Aliased launch lease")
    with lease.open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for key in order[:index]:
            prior = read(checked_path(campaign / key, directory=True) / "receipt.json")
            require(prior["campaign_sha256"] == args.manifest_sha256 and prior["run_id"] == key,
                    "Prior run receipt does not belong to this campaign")
        run_arm(campaign, manifest, args.manifest_sha256, args.run_id, stability, records[index], args.attempt_id)


if __name__ == "__main__":
    main()
