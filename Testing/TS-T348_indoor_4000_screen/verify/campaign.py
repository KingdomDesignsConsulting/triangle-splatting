"""Independently summarize sealed TS-T348 endpoint and evaluation receipts."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re

TOP = Path(__file__).resolve().parents[1]
SCENES = ("counter", "kitchen", "room")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read(path):
    require(path.resolve(strict=True) == path, f"Unexpected alias {path.name}")
    data = path.read_bytes()
    return json.loads(data), hashlib.sha256(data).hexdigest()


def checked_receipt(run, name, scene):
    controller, _ = read(run / "controller-result.json")
    receipt, digest = read(run / name)
    require(controller["status"] == "COMPLETED" and controller["receipt_sha256"] == digest
            and receipt["status"] == "PASS" and receipt["experiment_id"] == "TS-T348"
            and receipt["scene"] == scene and receipt["run"] == run.name, f"Wrong {scene} receipt")
    return receipt, digest


def directory(kind, scene, run):
    require(re.fullmatch(scene + "-" + kind + "-[0-9]{2}", run), f"Wrong {scene} {kind} attempt")
    return TOP / kind / run


def metrics(baseline, endpoint):
    require(len(baseline) == 12 and baseline.keys() == endpoint.keys(), "Wrong development views")
    for key in ("psnr", "ssim", "lpips", "detail_mae", "fine_relative_error"):
        require(all(math.isfinite(row[key]) for arm in (baseline, endpoint) for row in arm.values()),
                f"Nonfinite metric {key}")
    delta = {key: {camera: endpoint[camera][key] - baseline[camera][key] for camera in baseline}
             for key in ("psnr", "ssim", "lpips", "detail_mae")}
    ratio = {key: {camera: endpoint[camera][key] / baseline[camera][key] - 1 for camera in baseline}
             for key in ("detail_mae", "fine_relative_error")}
    worst = min(delta["psnr"], key=delta["psnr"].__getitem__)
    values = dict(
        detail_reduction=-math.fsum(ratio["detail_mae"].values()) / 12,
        fine_reduction=-math.fsum(ratio["fine_relative_error"].values()) / 12,
        detail_improved_views=sum(value < 0 for value in delta["detail_mae"].values()),
        mean_psnr=math.fsum(delta["psnr"].values()) / 12,
        worst_camera=worst,
        worst_psnr=delta["psnr"][worst],
        mean_ssim=math.fsum(delta["ssim"].values()) / 12,
        mean_lpips=math.fsum(delta["lpips"].values()) / 12,
        worst_detail_increase=max(ratio["detail_mae"].values()),
    )
    checks = dict(
        detail=values["detail_reduction"] >= 0.05,
        fine=values["fine_reduction"] >= 0.03,
        views=values["detail_improved_views"] >= 8,
        mean_psnr=values["mean_psnr"] >= -0.05,
        worst_psnr=values["worst_psnr"] >= -0.25,
        ssim=values["mean_ssim"] >= -0.001,
        lpips=values["mean_lpips"] <= 0.002,
        worst_detail=values["worst_detail_increase"] <= 0.10,
    )
    return dict(measurements=values, checks=checks, passed=all(checks.values()))


def scene_result(scene, train_name, score_name):
    train = directory("train", scene, train_name)
    receipt, train_hash = checked_receipt(train, "training-receipt.json", scene)
    require(receipt["step"] == 4000 and receipt["optimizer_calls"] == 3999
            and receipt["resources"]["segment_seconds"] <= 570
            and receipt["resources"]["wall_seconds"] <= 1200, f"{scene} endpoint outside training parameters")
    result = dict(training_receipt_sha256=train_hash, resources=receipt["resources"],
                  prune=receipt["prune"], endpoints={
                      key: receipt["files_sha256"][key] for key in
                      ("resume_3000.pt", "preprune_4000.pt", "resume_4000.pt")})
    if score_name is None:
        return result
    score = directory("score", scene, score_name)
    scored, score_hash = checked_receipt(score, "score-receipt.json", scene)
    verified, evaluation_hash = read(score / "evaluation/evaluation.json")
    require(scored["training_receipt_sha256"] == train_hash and scored["evaluation_sha256"] == evaluation_hash,
            f"{scene} evaluation is unbound")
    baseline, endpoint = [verified["checkpoints"][step] for step in ("3000", "4000")]
    require(baseline["checkpoint_sha256"] == result["endpoints"]["resume_3000.pt"]
            and endpoint["checkpoint_sha256"] == result["endpoints"]["resume_4000.pt"],
            f"{scene} evaluation checkpoint changed")
    verdict = metrics(baseline["per_camera"], endpoint["per_camera"])
    require(verdict["checks"] == scored["quality"]["checks"]
            and verdict["passed"] == scored["quality"]["passed"], f"{scene} quality verdict differs")
    return dict(result, score_receipt_sha256=score_hash, evaluation_sha256=evaluation_hash, quality=verdict)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("label")
    parser.add_argument("--training", nargs=3, required=True, metavar=("COUNTER", "KITCHEN", "ROOM"))
    parser.add_argument("--scores", nargs=3, metavar=("COUNTER", "KITCHEN", "ROOM"))
    args = parser.parse_args()
    require(re.fullmatch(r"(structural|paired)-[0-9]{2}", args.label), "Invalid report name")
    scores = args.scores or (None,) * len(SCENES)
    results = {scene: scene_result(scene, train, score)
               for scene, train, score in zip(SCENES, args.training, scores, strict=True)}
    output = TOP / "verify" / f"{args.label}.json"
    with output.open("x") as stream:
        json.dump(dict(experiment_id="TS-T348", scenes=results), stream, allow_nan=False, indent=2)
        stream.write("\n")
    _, digest = read(output)
    print(output.name, digest)


if __name__ == "__main__":
    main()
