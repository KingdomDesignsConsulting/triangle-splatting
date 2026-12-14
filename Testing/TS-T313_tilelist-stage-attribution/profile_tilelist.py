"""Measure the private original and SIMD tile-list stages without changing either builder."""
import argparse
from contextlib import redirect_stdout, suppress
import fcntl
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
from types import SimpleNamespace


ROOT = Path.cwd().resolve()
HERE = Path(__file__).resolve().parent
EXPERIMENT = ROOT / "Testing/TS-T313_tilelist-stage-attribution"
REPLAY = ROOT / "Testing/TS-T307_resume-repeat-atomic"
CANDIDATE = "Testing/metal-tilelist-simd/dec06_metal_efficiency_v1/native/_tilelist_simd_candidate.cpython-311-darwin.so"
ORIGINAL = "Production/diff_triangle_rasterization/_metal_raster.cpython-311-darwin.so"
FIXTURES = "Testing/TS-T261_dec07-expanded-simd/expanded_parity.py"
RUNNER = "Testing/Tools/metal/sustained_simd.py"
CHECKPOINT = ("pruning_diagnostics/refinement_late_lr_sweep/late_lr_0.10/annealed_residual/"
              "best_psnr/point_cloud/iteration_3000/point_cloud_state_dict.pt")
CAMERA_JSON = "output/9a168a98-9-approx-importance-v2/cameras.json"
SPLIT = "Testing/ResearchRuns/dec04_split_v1/split.json"
PINS = {
    str(REPLAY.relative_to(ROOT) / "controller.py"): "13c9dd679658c910d5d34628174b9ea24c18584d67bff87753a10d217de7f4d3",
    ORIGINAL: "3e97595e39034e0cb69bbfa9c19ec0fbc89868f54a55d769695f3d7618720fc7",
    CANDIDATE: "ccc73c92e721536b0362e1848adf05a0f3e36cf899f91a482f108590d1a0b88c",
    FIXTURES: "c5176b533bb8775b85cc63225f323b299d72ba423bdc7407dc11025e9fc70d25",
    RUNNER: "cebfcf3468e9d2c24a62fcd4b05282114a3e35fddb30ddb367c73d0a6e4c44a8",
    CHECKPOINT: "66af1c72ce026aac93e6a20d4c98af4e5a875bf2a1561aa2b146a721745a08bd",
    CAMERA_JSON: "5951898563d34f63e0ee16a1116c93d4a544db59f9af23aec6cdfb60d3ded515",
    SPLIT: "df8204647593dd5e6a6ea8ea31bb4c6f3fb6792121b03ba51464a5ad13a7bcd4",
}
CAMERAS = ("DSCF5811", "DSCF5634")
ASSOCIATIONS = dict(zip(CAMERAS, (615743, 761172), strict=True))
GPU_FIELDS = ("build_bbox_count_gpu_ms", "fill_gpu_ms", "forward_gpu_ms")
DRAW_COUNT = 20
PROFILE_COUNT = 3
READINESS_BUDGET = 500
WORKER_BUDGET = 150


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def preflight():
    if not (ROOT / "Testing/run.py").is_file() or not HERE.is_relative_to(ROOT / "Testing"):
        raise ValueError("Run through Testing/run.py from the physical checkout")
    if EXPERIMENT.resolve(strict=True) != EXPERIMENT:
        raise ValueError("Expected a physical TS-T313 experiment directory")
    for name, expected in PINS.items():
        path = (ROOT / name).resolve(strict=True)
        if not path.is_relative_to(ROOT) or digest(path) != expected:
            raise ValueError(f"Immutable input mismatch: {name}")
    camera_rows()
    return {"experiment": "TS-T313", "input_sha256": PINS, "runner_sha256": digest(Path(__file__)),
            "cameras": CAMERAS, "timed_draws_per_arm_block": DRAW_COUNT,
            "profile_draws_per_arm": PROFILE_COUNT}


def camera_rows():
    split = json.loads((ROOT / SPLIT).read_bytes())
    training = {Path(row["name"]).stem for row in split["images"] if row["split"] == "train"}
    if not set(CAMERAS) <= training:
        raise ValueError("Selected cameras must be in the pinned training split")
    rows = {row["img_name"]: row for row in json.loads((ROOT / CAMERA_JSON).read_bytes())
            if row["img_name"] in CAMERAS}
    if set(rows) != set(CAMERAS):
        raise ValueError("Historical camera metadata does not cover the selected training cameras")
    return [rows[name] for name in CAMERAS]


def reference_scene(torch):
    import numpy as np
    from scene import TriangleModel
    from scene.cameras import Camera
    from utils.graphics_utils import focal2fov

    model = TriangleModel(3)
    model.load(str((ROOT / CHECKPOINT).parent))
    if len(model.get_opacity) != 276454:
        raise ValueError("Unexpected refined triangle population")
    cameras = []
    for row in camera_rows():
        camera_to_world = np.eye(4)
        camera_to_world[:3, :3] = row["rotation"]
        camera_to_world[:3, 3] = row["position"]
        world_to_camera = np.linalg.inv(camera_to_world)
        cameras.append(Camera(
            colmap_id=row["id"], uid=row["id"], image_name=row["img_name"],
            R=world_to_camera[:3, :3].T, T=world_to_camera[:3, 3],
            FoVx=focal2fov(row["fx"], row["width"]), FoVy=focal2fov(row["fy"], row["height"]),
            image=torch.zeros((3, 520, 780)), gt_alpha_mask=None, data_device="mps",
        ))
    return model, SimpleNamespace(debug=False, depth_ratio=0., convert_SHs_python=False), torch.zeros(3, device="mps"), cameras


def controller_module():
    spec = importlib.util.spec_from_file_location("tilelist_lease", REPLAY / "controller.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.dependencies()
    return module


class Builder:
    """Keep the original raster dispatch and expose each extension's own counters."""
    def __init__(self, original, builder):
        self.original = original
        self.builder = builder
        self.capture = None

    def __getattr__(self, name):
        return getattr(self.original, name)

    def profile_reset(self):
        self.original.profile_reset()
        if self.builder is not self.original:
            self.builder.profile_reset()

    def build_tilelist(self, *args):
        result = self.builder.build_tilelist(*args)
        if self.capture is not None:
            self.capture.append(result)
        return result


def counters(snapshot):
    selected = ("build_counts_readback_ms", "build_prefix_stats_ms", "build_ranges_upload_ms",
                "build_point_alloc_ms", "build_total_ms", "build_bbox_count_submit_ms",
                "build_fill_submit_ms", "total_hits", "p90_candidates", "p99_candidates",
                "max_candidates", "point_list_bytes", "counts_readback_bytes",
                "ranges_upload_bytes", "cpu_wait_counts_readback")
    values = {name: snapshot.get(name) for name in (*selected, *GPU_FIELDS)}
    for name in GPU_FIELDS:
        if values[name] is not None and values[name] <= 0:
            values[name] = None
    return values


def profile_sample(torch, raster, adapter, draw, reference):
    adapter.capture = []
    torch.mps.synchronize()
    os.environ.update(TRIANGLE_PROFILE="1", TRIANGLE_PROFILE_DEEP="1")
    try:
        output = io.StringIO()
        with redirect_stdout(output):
            image = draw()
        torch.mps.synchronize()
        detail = next((line for line in output.getvalue().splitlines()
                       if line.startswith("[triangle-profile-preprocess-detail]")), "")
        depth_sort = re.search(r"\bdepth_sort_ms=(\d+\.\d+)ms", detail)
        wrapper = raster.get_last_metal_profile()["forward"]
        native = counters(dict(adapter.builder.profile_snapshot()))
        raster_gpu = counters(dict(adapter.original.profile_snapshot()))["forward_gpu_ms"]
        torch.testing.assert_close(image.cpu(), reference, atol=0, rtol=0)
        if len(adapter.capture) != 1:
            raise ValueError("A forward pass must invoke one builder")
        ranges, ids = (tensor.detach().cpu() for tensor in adapter.capture[0])
        return {
            "wrapper": {key: wrapper.get(key) for key in (
                "tilelist_build_ms", "tilelist_raster_ms")},
            "depth_sort_ms": float(depth_sort[1]) if depth_sort else None,
            "builder": native, "original_raster_gpu_ms": raster_gpu,
            "actual_associations": ids.numel(), "actual_tiles": ranges.shape[0],
        }, (ranges, ids)
    finally:
        adapter.capture = None
        os.environ.update(TRIANGLE_PROFILE="0", TRIANGLE_PROFILE_DEEP="0")


def run_worker(run, calm, protocol):
    sys.path.insert(0, str(ROOT / "Testing/Tools/metal"))
    import sustained_simd as fixtures
    from monitor import NativeRun, qualified_gpu
    from native import verify_engine
    from run_common import atomic_json

    os.environ.update(TRIANGLE_METAL_TRAIN="1", TRIANGLE_METAL_TILELIST="1",
                      TRIANGLE_PROFILE="0", TRIANGLE_PROFILE_DEEP="0",
                      TRIANGLE_PROFILE_DETAILED_RUNS="1")
    with NativeRun(run / "evaluation") as receipt:
        qualified_gpu(receipt.path, calm)
        import torch
        import diff_triangle_rasterization as raster
        from triangle_renderer import render

        if verify_engine() != PINS[ORIGINAL]:
            raise ValueError("Original Metal engine digest differs")
        original = raster._metal_raster
        if Path(original.__file__).resolve() != (ROOT / ORIGINAL).resolve(strict=True):
            raise ValueError("Original engine loaded from an unexpected location")
        candidate = fixtures.load_candidate(ROOT / CANDIDATE)
        for engine in (original, candidate):
            if not all(hasattr(engine, attr) for attr in ("profile_reset", "profile_snapshot")):
                raise ValueError("Expected separate native profiler methods")
        adapters = {"original": Builder(original, original), "simd": Builder(original, candidate)}
        result = {"protocol": protocol, "thermal_before": fixtures.thermal(), "cameras": {}}
        with torch.no_grad():
            model, pipe, background, cameras = reference_scene(torch)
            if tuple(camera.image_name for camera in cameras) != CAMERAS:
                raise ValueError("Pinned reference camera selection changed")
            try:
                for camera in cameras:
                    if (camera.image_width, camera.image_height) != (780, 520):
                        raise ValueError("Unexpected reference resolution")

                    def draw():
                        return render(camera, model, pipe, background)["render"]

                    raster._metal_raster = original
                    reference = draw().cpu()
                    timing = []
                    for order in (("original", "simd"), ("simd", "original")):
                        block = {}
                        for arm in order:
                            raster._metal_raster = adapters[arm]
                            block[arm] = fixtures.measure(torch, draw, DRAW_COUNT, reference)
                        timing.append(block)
                    profiled = {"original": [], "simd": []}
                    for _ in range(PROFILE_COUNT):
                        pairs = {}
                        for arm, adapter in adapters.items():
                            raster._metal_raster = adapter
                            row, pairs[arm] = profile_sample(torch, raster, adapter, draw, reference)
                            if row["actual_associations"] != ASSOCIATIONS[camera.image_name]:
                                raise ValueError("Historical camera association count differs from TS-T265")
                            profiled[arm].append(row)
                        for a, b in zip(pairs["original"], pairs["simd"], strict=True):
                            torch.testing.assert_close(a, b, atol=0, rtol=0)
                    result["cameras"][camera.image_name] = {
                        "timing": timing, "profile": profiled, "exact_rgb_and_lists": True,
                        "world_view_sha256": hashlib.sha256(
                            camera.world_view_transform.detach().cpu().contiguous().numpy().tobytes()).hexdigest(),
                        "full_projection_sha256": hashlib.sha256(
                            camera.full_proj_transform.detach().cpu().contiguous().numpy().tobytes()).hexdigest(),
                    }
            finally:
                raster._metal_raster = original
        result.update(status="PASS", thermal_after=fixtures.thermal())
        atomic_json(receipt.path / "summary.json", result)


def handle_signal(_signum, _frame):
    raise KeyboardInterrupt


def run_for_slot(run, controller):
    lock_path = REPLAY / "gpu-controller.lock"
    if lock_path.resolve(strict=True) != lock_path:
        raise ValueError("Expected physical shared GPU lock")
    run.mkdir()
    (run / "calm").mkdir()
    code = 1
    status = {"status": "INCOMPLETE"}
    signal.signal(signal.SIGTERM, handle_signal)
    try:
        with lock_path.open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            deadline = time.time() + READINESS_BUDGET
            calm = controller.observe(run, deadline, "tilelist-profile", WORKER_BUDGET)
            cache = run / "cache"
            cache.mkdir()
            env = os.environ | {key: str(cache) for key in (
                "TMPDIR", "TMP", "TEMP", "XDG_CACHE_HOME", "MPLCONFIGDIR", "TORCH_EXTENSIONS_DIR")}
            command = [sys.executable, "-B", str(HERE / "profile_tilelist.py"),
                       "--worker", run.name, "--stability", str(calm)]
            if controller.splat_apple_active():
                raise TimeoutError("Splat-Apple became active before launch")
            worker_deadline = min(deadline, time.time() + WORKER_BUDGET)
            with (run / "evaluation.log").open("x") as log, subprocess.Popen(
                command, env=env, stdout=log, stderr=subprocess.STDOUT, start_new_session=True
            ) as proc:
                try:
                    while True:
                        try:
                            code = proc.wait(timeout=2)
                            break
                        except subprocess.TimeoutExpired:
                            if time.time() >= worker_deadline or controller.splat_apple_active():
                                raise TimeoutError("Worker budget expired or Splat-Apple became active")
                finally:
                    if proc.poll() is None:
                        with suppress(ProcessLookupError):
                            os.killpg(proc.pid, signal.SIGTERM)
                        try:
                            proc.wait(timeout=20)
                        except subprocess.TimeoutExpired:
                            with suppress(ProcessLookupError):
                                os.killpg(proc.pid, signal.SIGKILL)
                            proc.wait()
            result = run / "evaluation/summary.json"
            if code == 0 and json.loads(result.read_bytes())["status"] == "PASS":
                status = {"status": "COMPLETED"}
            else:
                completion = run / "evaluation/completion.json"
                if completion.is_file() and json.loads(completion.read_bytes())["status"] == "DEFERRED":
                    raise TimeoutError("Immediate GPU readiness gate deferred profile")
                raise RuntimeError(f"Profile worker exited with {code}; inspect evaluation.log")
    except KeyboardInterrupt:
        status, code = {"status": "DEFERRED", "reason": "Controller interrupted"}, 130
    except (BlockingIOError, TimeoutError) as exc:
        status, code = {"status": "DEFERRED", "reason": str(exc)}, 75
    except (OSError, RuntimeError, ValueError) as exc:
        status, code = {"status": "INCOMPLETE", "reason": str(exc)}, 1
    finally:
        controller.emit(run / "controller-result.json", status)
        print(json.dumps(status), flush=True)
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--preflight", action="store_true")
    modes.add_argument("--run")
    modes.add_argument("--worker", help=argparse.SUPPRESS)
    parser.add_argument("--stability", type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    protocol = preflight()
    if args.preflight:
        print(json.dumps(protocol, sort_keys=True))
        return 0
    name = args.run or args.worker
    if re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", name) is None:
        parser.error("Choose a run name with lowercase letters, digits or hyphens")
    run = EXPERIMENT / name
    if args.worker:
        if (run.resolve(strict=True) != run or args.stability is None
                or not args.stability.resolve(strict=True).is_relative_to(run / "calm")):
            parser.error("Use the controller's own physical calm receipt")
        with (REPLAY / "gpu-controller.lock").open("rb") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                run_worker(run, args.stability, protocol)
                return 0
        parser.error("Worker requires the controller to hold the shared GPU lock")
    return run_for_slot(run, controller_module())


if __name__ == "__main__":
    sys.exit(main())
