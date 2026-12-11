"""Read-only historical 3K resume fixture and no-gradient Adam proof on CPU."""
import argparse
import hashlib
import json
from pathlib import Path
import random

import torch


STEP = 3000
ROOT_RUN = Path("Testing/ResearchRuns/TS-T251_dec04_train_main_v3")
SPLIT = Path("Testing/ResearchRuns/TS-T248_dec04_split_v1/split.json")
FIXTURES = {
    "resume_3000": ("4aaddefebd1e23ef708835eb9b23e263e43f25418922ad18dee8ee577f3c0af3", 127907),
    "preprune_3000": ("f5c405bfdfe192a8c14bf1c8eef83ba1ab4b41703e87aedefc6e61c90f1cd2f8", 142192),
}
SPLIT_SHA = "df8204647593dd5e6a6ea8ea31bb4c6f3fb6792121b03ba51464a5ad13a7bcd4"
REFILL_SHA = "f5a0861d94b9d0531a6cee15ce58de470681c41a19d438763b40cc496be71bd1"
KEEP_SHA = "9afe3d708a6341a11261eed22534780478afc76a7ea49c264a9a03779283e0e8"
MODEL = {"f_dc": "_features_dc", "f_rest": "_features_rest", "opacity": "_opacity",
         "triangles_points": "_triangles_points", "sigma": "_sigma", "mask": "_mask"}
RESET = ("triangle_area", "image_size", "importance_score")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inside(root, rel):
    path = (root / rel).resolve(strict=True)
    require(path.is_relative_to(root), f"Input escapes Triangle Splatting: {rel}")
    return path


def check_bytes(root, rel, sha):
    path = inside(root, rel)
    raw = path.read_bytes()
    require(hashlib.sha256(raw).hexdigest() == sha, f"Digest differs: {rel.name}")
    return raw


def read_fixture(root, name, resumed):
    expected, population = FIXTURES[name]
    ckpt = inside(root, ROOT_RUN / f"{name}.pt")
    sidecar = json.loads(inside(root, ROOT_RUN / f"{name}.json").read_bytes())
    require(sidecar == dict(iteration=STEP, sha256=expected, bytes=ckpt.stat().st_size,
                            resumable=resumed, population=population), f"Invalid fixture seal: {name}")
    with ckpt.open("rb") as data:
        require(hashlib.file_digest(data, "sha256").hexdigest() == expected, f"Changed payload: {name}")
        data.seek(0)
        state = torch.load(data, map_location="cpu", weights_only=True)
    require(state["schema"] == 1 and state["iteration"] == STEP
            and (state["optimizer"] is not None) == resumed
            and state["arrays"]["_triangles_points"].shape == (population, 3, 3),
            f"Wrong fixture state: {name}")
    return state


def tensor_fingerprint(tensor):
    raw = memoryview(tensor.detach().cpu().contiguous().numpy()).cast("B")
    return (str(tensor.dtype), tuple(tensor.shape), hashlib.sha256(raw).hexdigest())


def optimizer_fingerprint(optimizer):
    return {group["name"]: dict(param=tensor_fingerprint(group["params"][0]),
            moments={key: tensor_fingerprint(value) for key, value in
                     optimizer.state[group["params"][0]].items()})
            for group in optimizer.param_groups}


def restore_adam(state, *, sampled=False):
    saved = state["optimizer"]
    groups = saved["param_groups"]
    require(len(groups) == len(MODEL) and {x["name"] for x in groups} == MODEL.keys()
            and all(len(x["params"]) == 1 for x in groups), "Wrong optimizer binding")
    indices = [x["params"][0] for x in groups]
    require(len(set(indices)) == len(indices) and set(indices) == saved["state"].keys(),
            "Wrong number of optimizer state owners")
    runtime, saved_state = [], {}
    for group, index in zip(groups, indices, strict=True):
        name = group["name"]
        base = state["arrays"][MODEL[name]]
        moments = saved["state"][index]
        require(set(moments) == {"step", "exp_avg", "exp_avg_sq"}
                and all(moments[k].shape == base.shape and moments[k].dtype == base.dtype
                        for k in ("exp_avg", "exp_avg_sq"))
                and moments["step"].ndim == 0 and int(moments["step"]) == 2997,
                f"Wrong Adam state: {name}")
        selected = base[:2] if sampled else base
        param = torch.nn.Parameter(selected.clone())
        runtime.append(dict(group, params=[param]))
        saved_state[index] = {k: (v[:2] if sampled and k != "step" else v).clone()
                              for k, v in moments.items()}
    optimizer = torch.optim.Adam(runtime, lr=0.0, eps=1e-15)
    optimizer.load_state_dict(dict(param_groups=groups, state=saved_state))
    require(all(p.grad is None for g in optimizer.param_groups for p in g["params"]),
            "Freshly rebound leaf already has a gradient")
    return optimizer


def proof(root):
    root = root.resolve(strict=True)
    pre = read_fixture(root, "preprune_3000", resumed=False)
    post = read_fixture(root, "resume_3000", resumed=True)
    require(pre["binding"] == post["binding"] and pre["scalars"]["active_sh_degree"] == 3
            and post["scalars"]["active_sh_degree"] == 3, "Boundary binding or SH changed")
    options = post["binding"]["resolved_options"]
    require(options["iterations"] == 3000 and options["position_lr_max_steps"] == 30000
            and options["densify_until_iter"] == 1001 and options["densification_interval"] == 1000,
            "Historical nominal horizon, structure, or position schedule differs")
    for path, digest in post["binding"]["training_source_sha256"].items():
        check_bytes(root, Path(path), digest)

    p, q = pre["arrays"], post["arrays"]
    dead = ((p["importance_score"] < options["importance_threshold"])
            | (p["_opacity"].sigmoid().squeeze(-1) <= options["opacity_dead"])
            | (p["triangle_area"] < 2.0))
    keep = ~dead
    require(int(keep.sum()) == 127907 and tensor_fingerprint(keep)[2] == KEEP_SHA,
            "Historical prune mask differs")
    require(all(torch.equal(p[name][keep], q[name]) for name in MODEL.values()),
            "Effective retained parameters differ")
    require(all(q[name].shape == torch.Size([127907]) and not bool(q[name].any()) for name in RESET),
            "Post-prune render-stat reset differs")
    require(pre["cameras"] == post["cameras"] and len(set(post["cameras"])) == 60
            and pre["rng"]["python"] == post["rng"]["python"]
            and pre["rng"]["numpy"] == post["rng"]["numpy"]
            and all(torch.equal(pre["rng"][k], post["rng"][k]) for k in ("cpu", "mps")),
            "Prune changed sampler or RNG identity")
    split = json.loads(check_bytes(root, SPLIT, SPLIT_SHA))
    refill = sorted(Path(row["name"]).stem for row in split["images"] if row["split"] == "train")
    require(len(set(refill)) == len(refill) == 255 and set(post["cameras"]) <= set(refill),
            "Invalid frozen training camera census")
    random.Random(0).shuffle(refill)
    require(hashlib.sha256(json.dumps(refill, separators=(",", ":")).encode()).hexdigest() == REFILL_SHA,
            "Refill order differs")

    no_grad = restore_adam(post)
    exact_before = optimizer_fingerprint(no_grad)
    for group in post["optimizer"]["param_groups"]:
        name = group["name"]
        current = exact_before[name]
        saved_moments = post["optimizer"]["state"][group["params"][0]]
        require(current["param"] == tensor_fingerprint(post["arrays"][MODEL[name]])
                and current["moments"] == {key: tensor_fingerprint(value) for key, value in saved_moments.items()},
                f"CPU rebind changed saved state: {name}")
    no_grad.step()
    no_grad.zero_grad(set_to_none=True)
    require(optimizer_fingerprint(no_grad) == exact_before, "No-gradient Adam call changed historical state")

    control = restore_adam(post, sampled=True)
    before_control = optimizer_fingerprint(control)
    for group in control.param_groups:
        param = group["params"][0]
        param.grad = torch.full_like(param, .125)
    control.step()
    after_control = optimizer_fingerprint(control)
    require(all(int(control.state[g["params"][0]]["step"]) == 2998 for g in control.param_groups)
            and after_control["f_dc"]["param"] != before_control["f_dc"]["param"],
            "Positive control did not advance Adam and change a trainable parameter")

    return dict(status="PASS", scope="historical legacy step-3000 fixture and CPU Adam",
                postprune_sha256=FIXTURES["resume_3000"][0], preprune_sha256=FIXTURES["preprune_3000"][0],
                population_before=142192, population_after=127907, keep_sha256=KEEP_SHA,
                retained_parameter_groups_exact=6, reset_buffers=list(RESET), pending_cameras=60,
                no_gradient_call=dict(calls=1, groups_with_gradient=0, before=2997, after=2997,
                                      parameter_and_moment_fingerprints_unchanged=True),
                positive_control_counter=2998, device="cpu", torch=str(torch.__version__))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[2])
    args = cli.parse_args()
    torch.set_num_threads(1)
    print(json.dumps(proof(args.project_root), indent=2))
