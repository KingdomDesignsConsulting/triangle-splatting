"""Run the private historical trainer with TS-T309's explicit nominal horizon."""
import argparse
import ast
import copy
import hashlib
import inspect
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch


EXP = Path(__file__).resolve().parent
ROOT = EXP.parents[1]
LEGACY = ROOT / "diagnostics/dec04_heldout/train_run.py"
SOURCE = ROOT / "Testing/ResearchRuns/TS-T251_dec04_train_main_v3/resume_2500.pt"
SOURCE_SHA = "2245b70246af13b83c56ad9d9da4aae2f191e083bee4d71dc24ac3f128333e00"
LEGACY_SHA = "167bc0280d7b6b0718abebe332a12817a1d6faf0344610b7aae40226ce77070c"
INSTRUMENTED_SHA = "bd81bb41d9c6fadadb656e6f5bf046caa794d62203bffe4f05e3fef848eeabeb"
BASE_RECIPE = ["--images", "images_2", "--resolution", "2", "--iterations", "3000",
               "--densification_interval", "1000", "--densify_from_iter", "999",
               "--densify_until_iter", "1001"]
HORIZONS = (3000, 4000)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def confined(path):
    physical = Path(path).resolve(strict=True)
    require(physical.is_relative_to(ROOT), "Input resolves outside the physical checkout")
    return physical


def fresh(path):
    path = Path(path).absolute()
    require(path.parent.resolve(strict=True) == path.parent and path.is_relative_to(EXP)
            and path != EXP and not path.exists() and not path.is_symlink(),
            "Output must be fresh and unaliased under TS-T309")
    return path


def recipe(nominal):
    require(type(nominal) is int and nominal in HORIZONS, "Unsupported nominal horizon")
    result = BASE_RECIPE.copy()
    result[result.index("--iterations") + 1] = str(nominal)
    return result


def validate_window(nominal, until, milestones, start=0):
    recipe(nominal)
    require(type(until) is type(start) is int and 0 <= start < until <= nominal,
            "Training stop must follow the restore boundary and fit the nominal horizon")
    require(len(milestones) == len(set(milestones))
            and all(type(step) is int and start < step <= until for step in milestones),
            "Checkpoint milestones must be distinct and inside the training window")


def replace_once(source, old, new):
    require(source.count(old) == 1, "Legacy launcher source anchor changed: " + old)
    return source.replace(old, new, 1)


def successor_main(legacy, nominal):
    """Use the legacy namespace, including event hooks installed by the caller."""
    require(confined(legacy.__file__) == LEGACY and digest(LEGACY) == LEGACY_SHA
            and legacy.DEFAULT_RECIPE == BASE_RECIPE, "Legacy trainer identity changed")
    applied_recipe = recipe(nominal)
    source = inspect.getsource(legacy.main)
    source = replace_once(source, "not 1<=a.until<=3000", "not 1 <= a.until <= NOMINAL")
    source = replace_once(source, "if i==3000 and a.until==3000:",
                          "if i >= 2000 and i % 1000 == 0 and i in milestones:")
    source = replace_once(source, "run.path/'preprune_3000.pt'",
                          'run.path / f"preprune_{i:04d}.pt"')
    namespace = dict(vars(legacy), DEFAULT_RECIPE=applied_recipe, NOMINAL=nominal)
    exec(compile(source, f"{LEGACY} [TS-T309 horizon launcher]", "exec"), namespace)
    return namespace["main"]


def legacy_module():
    sys.path.insert(0, str(confined(LEGACY.parent)))
    import train_run
    return train_run


def checked_stock(legacy):
    stock = confined(ROOT / "train.py")
    raw = stock.read_bytes()
    require(hashlib.sha256(raw).hexdigest() ==
            "9756c14451478f2be37013f47b31a3dc6e5397b3d9685592d68972d10b6b8570",
            "The stock entry point differs from the archived source")
    syntax = ast.parse(raw)
    matches = [node for node in syntax.body if isinstance(node, ast.FunctionDef) and node.name == "training"]
    require(len(matches) == 1 and not matches[0].decorator_list, "Unexpected stock training function")
    namespace = {}
    module = ast.Module(body=matches, type_ignores=[])
    exec(compile(module, str(stock), "exec"), namespace)
    generated = legacy.source_for(SimpleNamespace(training=namespace["training"]))
    require(hashlib.sha256(generated.encode()).hexdigest() == INSTRUMENTED_SHA,
            "Generated training source differs from the archived checkpoint")
    compile(generated, f"{ROOT / 'train.py'} [isolated experimental hooks]", "exec")
    return generated


def checkpoint(torch, path, expected=None):
    path = confined(path)
    sidecar = json.loads(confined(path.with_suffix(".json")).read_bytes())
    actual = digest(path)
    require(actual == sidecar["sha256"] and (expected is None or actual == expected)
            and sidecar["resumable"] is True and path.stat().st_size == sidecar["bytes"],
            "Checkpoint seal mismatch")
    state = torch.load(path, map_location="cpu", weights_only=True)
    require(state["schema"] == 1 and state["iteration"] == sidecar["iteration"]
            and state["optimizer"] is not None
            and state["arrays"]["_triangles_points"].shape[0] == sidecar["population"],
            "Checkpoint state and seal differ")
    return sidecar, state


def rebound_binding(binding):
    """Project only the reviewed 3000-to-4000 horizon change."""
    require(binding["recipe"] == BASE_RECIPE and binding["resolved_options"]["iterations"] == 3000
            and binding["instrumented_function_sha256"] == INSTRUMENTED_SHA,
            "Checkpoint is not bound to the verified legacy schedule")
    projected = copy.deepcopy(binding)
    projected["recipe"] = recipe(4000)
    projected["resolved_options"]["iterations"] = 4000
    return projected


def exact(torch, left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, torch.Tensor):
        return (left.shape == right.shape and left.dtype == right.dtype
                and left.stride() == right.stride()
                and torch.equal(left.reshape(-1).contiguous().view(torch.uint8),
                                right.reshape(-1).contiguous().view(torch.uint8)))
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(exact(torch, v, right[k]) for k, v in left.items())
    if isinstance(left, (list, tuple)):
        return len(left) == len(right) and all(exact(torch, a, b) for a, b in zip(left, right))
    return left == right


def write_json(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())


def rebind_2500(output):
    import torch
    sidecar, initial = checkpoint(torch, SOURCE, SOURCE_SHA)
    require(initial["iteration"] == 2500, "Unexpected protected boundary")
    planned = dict(initial, binding=rebound_binding(initial["binding"]))
    output = fresh(output)
    output.mkdir()
    destination = output / "resume_2500.pt"
    with destination.open("xb") as stream:
        torch.save(planned, stream)
        stream.flush()
        os.fsync(stream.fileno())
    updated = dict(sidecar, sha256=digest(destination), bytes=destination.stat().st_size)
    write_json(destination.with_suffix(".json"), updated)
    _, readback = checkpoint(torch, destination, updated["sha256"])
    require(exact(torch, planned, readback), "Rebound checkpoint failed exact CPU readback")
    receipt = dict(scope="Prospective nominal-4000 input projection, CPU identity only",
                   source_sha256=SOURCE_SHA, output_sha256=updated["sha256"], iteration=2500,
                   before_nominal=3000, after_nominal=4000,
                   changed=["binding.recipe.--iterations", "binding.resolved_options.iterations"],
                   exact_payload_readback=True)
    write_json(output / "horizon-receipt.json", receipt)
    print(json.dumps(receipt, indent=2))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    parser = cli.add_subparsers(dest="action", required=True)
    rebind = parser.add_parser("rebind-2500")
    rebind.add_argument("--output", type=Path, required=True)
    for name in ("plan", "run"):
        action = parser.add_parser(name)
        action.add_argument("--nominal-iterations", type=int, choices=HORIZONS, required=True)
        action.add_argument("--until", type=int, required=True)
        action.add_argument("--checkpoint-step", type=int, nargs="*", default=[])
        action.add_argument("--resume", type=Path)
    run = parser.choices["run"]
    for name in ("dataset", "split", "output", "stability", "cache"):
        run.add_argument("--" + name, type=Path, required=True)
    run.add_argument("--wall-limit-seconds", type=int, default=900)
    args = cli.parse_args()
    if args.action == "rebind-2500":
        rebind_2500(args.output)
        return
    legacy = legacy_module()
    launch = successor_main(legacy, args.nominal_iterations)
    checked_stock(legacy)
    start = 0
    saved_binding = None
    if args.resume:
        import torch
        _, saved = checkpoint(torch, args.resume)
        require(saved["binding"]["recipe"] == recipe(args.nominal_iterations)
                and saved["binding"]["resolved_options"]["iterations"] == args.nominal_iterations,
                "Protected checkpoint binding does not match the selected horizon")
        start, saved_binding = saved["iteration"], saved["binding"]
        del saved
    validate_window(args.nominal_iterations, args.until, args.checkpoint_step, start)
    if args.action == "plan":
        print(json.dumps(dict(nominal=args.nominal_iterations, start=start, until=args.until,
                              recipe=recipe(args.nominal_iterations), milestones=args.checkpoint_step,
                              instrumented_function_sha256=INSTRUMENTED_SHA), indent=2))
        return
    output = fresh(args.output)
    cache = confined(args.cache)
    require(cache.is_relative_to(EXP) and cache.is_dir() and args.wall_limit_seconds > 0,
            "Use a project-local experiment cache and a positive wall limit")
    values = ["--dataset", str(confined(args.dataset)), "--split", str(confined(args.split)),
              "--output", str(output), "--stability", str(confined(args.stability)),
              "--until", str(args.until), "--profile", "none", "--wall-limit-seconds",
              str(args.wall_limit_seconds)]
    if args.resume:
        values += ["--resume", str(confined(args.resume))]
    if args.checkpoint_step:
        values += ["--checkpoint-step", *map(str, args.checkpoint_step)]
    previous_gate = launch.__globals__["qualified_gpu"]

    def binding_gate(path, stability):
        protocol = json.loads((path / "protocol.json").read_bytes())
        resolved = protocol["binding"]["resolved_options"]
        require(protocol["binding"]["recipe"] == recipe(args.nominal_iterations)
                and resolved["iterations"] == args.nominal_iterations
                and resolved["position_lr_max_steps"] == 30000
                and protocol["until"] == args.until
                and (saved_binding is None or protocol["binding"] == saved_binding),
                "Resolved runtime does not match the complete frozen checkpoint binding")
        return previous_gate(path, stability)

    launch.__globals__["qualified_gpu"] = binding_gate
    runtime = {key: str(cache) for key in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME", "MPLCONFIGDIR")}
    runtime.update(TRIANGLE_FINAL_PRUNE_MIN_AREA="2", TRIANGLE_SAVE_POST_DENSIFY="0",
                   TRIANGLE_SAVE_POST_FINAL_PRUNE="0", TRIANGLE_METAL_COMPARE="0")
    with patch.object(sys, "argv", [sys.argv[0], *values]), patch.dict(os.environ, runtime):
        launch()
    summary = json.loads((output / "summary.json").read_bytes())
    require(summary["status"] == "PASS" and summary["final_iteration"] == args.until,
            "Training stopped before the frozen completed-step boundary")


if __name__ == "__main__":
    main()
