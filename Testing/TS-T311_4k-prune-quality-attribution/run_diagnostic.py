"""Coordinate one render-only TS-T311 diagnostic using the shared GPU lease."""

import argparse
from contextlib import suppress
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time


EXPERIMENT = "TS-T311_4k-prune-quality-attribution"
CONTROLLER_DIR = "TS-T307_resume-repeat-atomic"
CONTROLLER_SHA256 = "13c9dd679658c910d5d34628174b9ea24c18584d67bff87753a10d217de7f4d3"
READY_BUDGET = 500
RENDER_BUDGET = 150


def interrupt(_signal, _frame):
    raise KeyboardInterrupt


def read_controller(root):
    path = root / "Testing" / CONTROLLER_DIR / "controller.py"
    if path.resolve(strict=True) != path:
        raise ValueError("Unexpected shared GPU controller path")
    if hashlib.sha256(path.read_bytes()).hexdigest() != CONTROLLER_SHA256:
        raise ValueError("The shared GPU controller changed")
    spec = importlib.util.spec_from_file_location("replay_controller", path)
    controller = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(controller)
    controller.dependencies()
    return controller


def render(root, run, calm, watch, deadline):
    worker = Path(__file__).resolve().with_name("evaluate_prune_quality.py")
    cache = run / "cache"
    cache.mkdir()
    env = os.environ | {
        key: str(cache)
        for key in ("TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME", "MPLCONFIGDIR", "TORCH_EXTENSIONS_DIR")
    }
    output = run / "evaluation"
    command = [sys.executable, "-B", str(root / "Testing/run.py"), str(worker),
               "--stability", str(calm), "--output", str(output)]
    if watch():
        raise TimeoutError("Splat-Apple became active before launch")
    with (run / "evaluation.log").open("x") as log:
        with subprocess.Popen(command, cwd=root, env=env, stdout=log, stderr=subprocess.STDOUT,
                              start_new_session=True) as child:
            try:
                while True:
                    try:
                        code = child.wait(timeout=2)
                        break
                    except subprocess.TimeoutExpired:
                        if time.time() >= deadline or watch():
                            raise TimeoutError("Render budget expired or Splat-Apple became active")
            finally:
                if child.poll() is None:
                    with suppress(ProcessLookupError):
                        os.killpg(child.pid, signal.SIGTERM)
                    try:
                        child.wait(timeout=20)
                    except subprocess.TimeoutExpired:
                        with suppress(ProcessLookupError):
                            os.killpg(child.pid, signal.SIGKILL)
                        child.wait()
    if code != 0:
        receipt = output / "completion.json"
        if receipt.is_file() and json.loads(receipt.read_bytes())["status"] == "DEFERRED":
            raise TimeoutError("Immediate GPU readiness gate deferred the run")
        raise RuntimeError(f"Evaluator exited with code {code}. See evaluation.log.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", required=True, help="Fresh run name under physical Testing/TS-T311")
    args = parser.parse_args()
    if re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", args.run) is None:
        parser.error("Choose a run name with lowercase letters, digits or hyphens")
    root = Path.cwd().resolve()
    script = Path(__file__).resolve()
    if not (root / "Testing/run.py").is_file() or not script.is_relative_to(root / "Testing"):
        parser.error("Invoke through physical Testing/run.py")
    physical = root / "Testing" / EXPERIMENT
    lock_path = root / "Testing" / CONTROLLER_DIR / "gpu-controller.lock"
    if any(path.resolve(strict=True) != path for path in (physical, lock_path)):
        parser.error("Expected physical experiment and shared lease paths")
    controller = read_controller(root)
    run = physical / args.run
    run.mkdir()
    (run / "calm").mkdir()
    status = {"status": "INCOMPLETE"}
    signal.signal(signal.SIGTERM, interrupt)
    try:
        with lock_path.open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            deadline = time.time() + READY_BUDGET
            calm = controller.observe(run, deadline, "quality", RENDER_BUDGET)
            render(root, run, calm, controller.splat_apple_active,
                   min(deadline, time.time() + RENDER_BUDGET))
        status = {"status": "COMPLETED"}
        return 0
    except KeyboardInterrupt:
        status = {"status": "DEFERRED", "reason": "Diagnostic controller interrupted"}
        return 130
    except (BlockingIOError, TimeoutError) as error:
        status = {"status": "DEFERRED", "reason": str(error)}
        return 75
    except (OSError, subprocess.SubprocessError, RuntimeError, ValueError) as error:
        status = {"status": "INCOMPLETE", "reason": str(error)}
        return 1
    finally:
        print(json.dumps(status), flush=True)
        controller.emit(run / "controller-result.json", status)


if __name__ == "__main__":
    sys.exit(main())
