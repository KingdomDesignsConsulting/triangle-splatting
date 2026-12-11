"""Verify the sealed nominal-4000 pruning transition on CPU."""

import hashlib
from io import BytesIO
import json
from pathlib import Path

import torch


CAMPAIGN = Path("Testing/TS-T309_4k-structural-resume-bridge/campaign-4000-20261211")
PINS = {
    "continuous": {
        "protocol.json": "1062d619c1dfbf65502f32a2a7b58c430fe90850e5ace749c228b58d8f416bb6",
        "preprune_4000.pt": "02567e51c31ffb1a3086a6a13d30d9f8843f353dc36ed5dcbf0d0b0224260c71",
        "resume_4000.pt": "a108461f626cbaab48ed4d9cc91a74ddda50d424a4ae78c9fe7e066a04f50c8f",
    },
    "resumed": {
        "protocol.json": "a44004c09529766736a87a8060383c690ea35724b9ddf50873a2313401bfb363",
        "preprune_4000.pt": "6c7091bc5d61de5b35578aea3d469758ea4ed7aed7186eba99e6d4a15465c96f",
        "resume_4000.pt": "27cb69e96cb9b2a34952a7a5224964eb472eabcd18ba2f4d5506b76c4fe5ba39",
    },
}
PARAMETERS = ("_triangles_points", "_features_dc", "_features_rest", "_opacity", "_sigma", "_mask")
INDEX_ARRAYS = ("_num_points_per_triangle", "_cumsum_of_points_per_triangle")
RESET_STATS = ("importance_score", "image_size", "triangle_area")
REASONS = ("importance", "opacity", "importance+opacity", "area",
           "importance+area", "opacity+area", "importance+opacity+area")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def physical(path):
    require(path.resolve(strict=True) == path, f"Expected physical file: {path}")
    return path


def digest(data):
    return hashlib.sha256(data).hexdigest()


def tensor_digest(value):
    return digest(memoryview(value.detach().contiguous().numpy()).cast("B"))


def exact(left, right):
    return left.shape == right.shape and left.dtype == right.dtype and tensor_digest(left) == tensor_digest(right)


def load_checkpoint(path, pin, resumable):
    side = json.loads(physical(path.with_suffix(".json")).read_bytes())
    size = side["bytes"]
    require(type(size) is int and 0 < size <= 256 * 1024**2
            and side["iteration"] == 4000 and side["resumable"] is resumable,
            f"Unexpected checkpoint sidecar: {path.name}")
    with physical(path).open("rb") as stream:
        payload = stream.read(size + 1)
    require(len(payload) == size and digest(payload) == side["sha256"] == pin,
            f"Checkpoint bytes differ from the pinned sidecar: {path.name}")
    state = torch.load(BytesIO(payload), weights_only=True, map_location="cpu")
    require(state["schema"] == 1 and state["iteration"] == 4000
            and (state["optimizer"] is not None) is resumable
            and state["arrays"]["_triangles_points"].shape[0] == side["population"],
            f"Checkpoint metadata differs: {path.name}")
    return state


def check_index_arrays(state, population):
    arrays = state["arrays"]
    vertices = arrays["_triangles_points"]
    counts, offsets = (arrays[name] for name in INDEX_ARRAYS)
    require(state["scalars"]["_number_of_points"] == population
            and vertices.shape == (population, 3, 3)
            and counts.shape == offsets.shape == (population,)
            and counts.dtype == offsets.dtype == torch.int32
            and bool((counts == 3).all()),
            "Unexpected triangle vertex counts or index representation")
    rebuilt = torch.arange(population, dtype=offsets.dtype) * 3
    require(exact(rebuilt, offsets), "Offsets differ from canonical packed triangle offsets")


def verify(arm, pins, campaign):
    folder = campaign / f"extend-{arm}-attempt-01"
    protocol_raw = physical(folder / "protocol.json").read_bytes()
    require(digest(protocol_raw) == pins["protocol.json"], "Extension protocol changed")
    protocol = json.loads(protocol_raw)
    pre = load_checkpoint(folder / "preprune_4000.pt", pins["preprune_4000.pt"], False)
    post = load_checkpoint(folder / "resume_4000.pt", pins["resume_4000.pt"], True)
    require(pre["binding"] == post["binding"] == protocol["binding"], "Checkpoint training bindings differ")
    options = pre["binding"]["resolved_options"]
    require((options["iterations"], options["importance_threshold"], options["opacity_dead"])
            == (4000, 0.022, 0.014), "Unexpected nominal horizon or prune thresholds")
    require(pre["loop"]["new_round"] == post["loop"]["new_round"] == 0
            and pre["loop"]["has_densified"] == post["loop"]["has_densified"] == 1
            and (pre["loop"]["removed_them"], post["loop"]["removed_them"]) == (0, 1)
            and pre["cameras"] == post["cameras"], "Unexpected sampler transition")

    before, after = pre["arrays"], post["arrays"]
    require(before.keys() == after.keys(), "Captured tensor inventory changed")
    importance = before["importance_score"].reshape(-1)
    opacity = before["_opacity"].sigmoid().reshape(-1)
    area = before["triangle_area"].reshape(-1)
    require(all(bool(torch.isfinite(value).all()) for value in (importance, opacity, area)),
            "Nonfinite prune statistics")
    codes = ((importance < options["importance_threshold"]).to(torch.uint8)
             + 2 * (opacity <= options["opacity_dead"]).to(torch.uint8)
             + 4 * (area < 2).to(torch.uint8))
    keep = codes == 0
    before_count, after_count = len(keep), int(keep.sum())
    require(0 < after_count < before_count, "The frozen threshold did not produce a strict prune")
    for name in PARAMETERS:
        require(exact(before[name][keep], after[name]) and bool(torch.isfinite(after[name]).all()),
                f"Surviving parameter rows differ or are nonfinite: {name}")
    check_index_arrays(pre, before_count)
    check_index_arrays(post, after_count)
    require(exact(before[INDEX_ARRAYS[0]][keep], after[INDEX_ARRAYS[0]]),
            "Retained vertex counts differ")

    for name in RESET_STATS:
        require(after[name].shape == (after_count,) and not bool(after[name].any()),
                f"Post-prune statistic did not reset: {name}")
    other_arrays = sorted(before.keys() - set((*PARAMETERS, *INDEX_ARRAYS, *RESET_STATS)))
    require(all(exact(before[name], after[name]) for name in other_arrays), "Other model buffers changed")
    require(after.keys() == before.keys()
            and (pre["scalars"] | {"_number_of_points": after_count}) == post["scalars"]
            and post["scalars"]["active_sh_degree"] == post["scalars"]["max_sh_degree"] == 3,
            "Render scalars changed beyond the triangle count")
    optimizer = post["optimizer"]
    counters = {group["name"]: int(optimizer["state"][group["params"][0]]["step"])
                for group in optimizer["param_groups"]}
    require(counters == dict.fromkeys(("f_dc", "f_rest", "opacity", "triangles_points", "sigma", "mask"), 3996),
            "Unexpected terminal Adam counters")

    report = {
        "inputs_sha256": pins,
        "population_before": before_count,
        "population_after": after_count,
        "keep_sha256": tensor_digest(keep),
        "removed_by_exclusive_reason": {name: int((codes == code).sum())
                                        for code, name in enumerate(REASONS, start=1)},
        "exact_survivor_tensors": PARAMETERS,
        "exact_gathered_vertex_counts": True,
        "exact_repacked_vertex_offsets": True,
        "surviving_rows_with_shifted_offsets": int((before[INDEX_ARRAYS[1]][keep] != after[INDEX_ARRAYS[1]]).sum()),
        "changed_scalar": "_number_of_points",
        "active_sh_degree": post["scalars"]["active_sh_degree"],
        "reset_statistics": RESET_STATS,
        "unchanged_other_arrays": other_arrays,
        "optimizer_steps": counters,
    }
    return report, keep


def main():
    root = Path.cwd().resolve(strict=True)
    require((root / "Testing/run.py").is_file() and Path(__file__).resolve().is_relative_to(root / "Testing"),
            "Invoke the script through the physical project's Testing/run.py")
    torch.set_num_threads(1)
    campaign = root / CAMPAIGN
    reports, masks = {}, {}
    for arm, pins in PINS.items():
        reports[arm], masks[arm] = verify(arm, pins, campaign)
    continuous = masks["continuous"]
    resumed = masks["resumed"]
    overlap = {
        "both_removed": int((~continuous & ~resumed).sum()),
        "continuous_only_removed": int((~continuous & resumed).sum()),
        "resumed_only_removed": int((continuous & ~resumed).sum()),
    }
    print(json.dumps({"status": "PASS", "scope": "TS-T311 sealed 4000-step prune witness",
                      "arms": reports, "mask_overlap_by_preprune_row": overlap},
                     separators=(",", ":"), allow_nan=False))


if __name__ == "__main__":
    main()
