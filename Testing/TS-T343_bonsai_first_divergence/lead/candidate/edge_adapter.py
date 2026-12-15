"""Staged signed-edge objective adapter. Isolated CPU verification, no trainer launch."""
import ast
from contextlib import contextmanager
from hashlib import sha256
import os
from pathlib import Path
import sys
from unittest.mock import patch

import torch


ROOT = Path.cwd().resolve(strict=True)
TRAIN = ROOT / "train.py"
LOSS = ROOT / "Production/utils/loss_utils.py"
EDGE = ROOT / "Testing/Tools/appearance/triangle_geometry_appearance_ablation.py"
LEGACY = ROOT / "diagnostics/dec04_heldout/train_run.py"
HOOK_SOURCE = str(TRAIN) + " [isolated experimental hooks]"
PINS = {
    TRAIN: "9756c14451478f2be37013f47b31a3dc6e5397b3d9685592d68972d10b6b8570",
    LOSS: "22fe01b659e7f7515ac08014b776a11018c4e9392c920521b7ebb6bfe96f7848",
    EDGE: "2aca866086fe73578757ff0ca487a34db47991ec9eabf65b523f16b6bde9e5aa",
    LEGACY: "167bc0280d7b6b0718abebe332a12817a1d6faf0344610b7aae40226ce77070c",
}
WEIGHT = 0.1
DSSIM = 0.2
BOOST = 1


def require(value, message):
    if not value:
        raise ValueError(message)


def verified(path):
    data = path.read_bytes()
    require(path.resolve(strict=True) == path and sha256(data).hexdigest() == PINS[path],
            "Unverified source " + path.name)
    return data


def edge_function():
    # Import the single TS342 function only. Never run the appearance ablation script.
    syntax = ast.parse(verified(EDGE))
    fn, = [n for n in syntax.body if isinstance(n,ast.FunctionDef) and n.name == "differentiable_edge_loss"]
    require(not fn.decorator_list and [x.arg for x in fn.args.args] == ["pred","gt","detail_boost"],
            "Unexpected edge signature")
    namespace = {"torch":torch}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),str(EDGE),"exec"),namespace)
    return namespace[fn.name]


def adjusted_ssim(original, signed, image, target, mode):
    """Return an objective proxy. Use original SSIM for reporting, evaluation and display."""
    require(mode in ("stock","edge"),"Unexpected objective")
    require(image.ndim == 3 and image.shape[0] == 3 and min(image.shape[1:]) >= 2
            and image.shape == target.shape and image.dtype == target.dtype == torch.float32
            and image.device == target.device and image.requires_grad and not target.requires_grad
            and torch.is_grad_enabled(),"Expected differentiable FP32 RGB CHW and a constant target")
    require(all(os.environ.get(key,"0") == "0" for key in
                ("TRIANGLE_SSIM_CUSTOM_AUTOGRAD","TRIANGLE_SSIM_FUSED")),"Nonstock SSIM selected")
    scalar = original(image,target)
    require(scalar.ndim == 0 and scalar.dtype == image.dtype and scalar.device == image.device
            and scalar.requires_grad,"SSIM shape, type or graph changed")
    if mode == "stock":
        return scalar
    detail = signed(image,target,BOOST)
    require(detail.ndim == 0 and detail.dtype == scalar.dtype and detail.device == scalar.device
            and detail.requires_grad,"Edge shape, type or graph changed")
    # The stock caller forms .2 * (1 - proxy). Do not clamp or detach.
    return scalar - (WEIGHT/DSSIM) * detail


@contextmanager
def staged(stock, loss, mode, expected, records):
    """Scope to one isolated trainer process. Enter before the runner copies vars(stock)."""
    for source in PINS:
        verified(source)
    require(mode in ("stock","edge") and expected and not records,"Invalid trial context")
    require(Path(stock.__file__).resolve(strict=True) == TRAIN
            and Path(loss.__file__).resolve(strict=True) == LOSS
            and stock.ssim is loss.ssim and stock.l1_loss is loss.l1_loss,"Unexpected imports")
    signed = edge_function()
    original = loss.ssim

    def observed(*args,**kwargs):
        caller = sys._getframe(1)
        if caller.f_code.co_name != "training":
            return original(*args,**kwargs)
        require(caller.f_code.co_filename == HOOK_SOURCE and not kwargs and len(args) == 2,
                "Unexpected training call site")
        local = caller.f_locals
        image,target = args
        require(local["image"] is image and local["gt_image"] is target
                and local["loss_fn"] is loss.l1_loss and local["opt"].lambda_dssim == DSSIM
                and tuple(image.shape) == (3,520,780),"Objective or image contract changed")
        require(len(records) < len(expected),"Extra SSIM invocation")
        row = expected[len(records)]
        iteration,camera = local["iteration"],local["viewpoint_cam"].image_name
        require((iteration,camera) == (row["iteration"],row["camera"]),"Unexpected camera schedule")
        result = adjusted_ssim(original,signed,image,target,mode)
        records.append(dict(iteration=iteration,camera=camera,mode=mode,
                            edge_coefficient=WEIGHT if mode == "edge" else 0.0,
                            detail_boost=BOOST,gradient_node=type(result.grad_fn).__name__))
        return result

    with patch.object(stock,"ssim",observed):
        yield
    require(stock.ssim is original and len(records) == len(expected),"Unmatched objective calls")

