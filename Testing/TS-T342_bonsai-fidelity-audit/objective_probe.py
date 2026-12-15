"""Verify a signed edge objective on known fixtures without updating a model."""
import ast
import hashlib
import json
from pathlib import Path

import numpy as np
import torch

OUT = Path(__file__).resolve().parent
SRC = Path('Testing/Tools/appearance/triangle_geometry_appearance_ablation.py')
PIXELS = Path('Testing/TS-T315_stock-round-attribution/continuous-score-01/evaluation/DSCF5566.npz')
EXPECTED = '452d23d29100e4b314c196497c84c580a96e0b1ae582ba5c721e39fcc027dab6'
torch.set_num_threads(2)
code = SRC.read_text()
fn, = [n for n in ast.parse(code).body
       if isinstance(n, ast.FunctionDef) and n.name == 'differentiable_edge_loss']
namespace = {'torch': torch}
exec(compile(ast.Module(body=[fn], type_ignores=[]), str(SRC), 'exec'), namespace)
signed = namespace[fn.name]
matched = torch.zeros((3,20,20), dtype=torch.float32)
matched[:,:,6:] = .6
shifted = torch.roll(matched, 1, dims=-1)
flipped = 1-matched
assert signed(matched,matched,1).item() == 0
assert signed(shifted,matched,1).item() > 0 and signed(flipped,matched,1).item() > 0
assert hashlib.sha256(PIXELS.read_bytes()).hexdigest() == EXPECTED
rows = {}
with np.load(PIXELS,allow_pickle=False) as saved:
    target = torch.from_numpy(saved['target']).permute(2,0,1).contiguous()
    for step in ('3000','3825','post_4000'):
        pred = torch.from_numpy(saved[step]).permute(2,0,1).contiguous().requires_grad_(True)
        raw = signed(pred,target,1)
        grad, = torch.autograd.grad(raw,pred)
        assert torch.isfinite(grad).all() and grad.abs().max() > 0 and raw.item() > 0
        grad_l1, = torch.autograd.grad((pred-target).abs().mean(),pred)
        rows[step] = dict(signed_edge_loss=raw.item(), finite_gradient=True,
                          weighted_grad_rms_to_l1_rms=float((.1*grad).square().mean().sqrt()
                              /grad_l1.square().mean().sqrt()))
with (OUT/'objective-probe.json').open('x') as out:
    json.dump(dict(source_sha256=hashlib.sha256(code.encode()).hexdigest(),
                   fixture_sha256=EXPECTED, checks='exact, displaced and reversed edges',
                   method='CPU float32 image gradients, original loss plus proposed 0.1 signed edge term',
                   measurements=rows),out,indent=2)
print(rows)
