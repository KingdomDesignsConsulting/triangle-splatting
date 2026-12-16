"""Recompute only the two archived stock quality screens. No launch or runner imports."""
from pathlib import Path
import json,hashlib,statistics
root=Path('Testing/TS-T309_4k-structural-resume-bridge/campaign-4000-20261211')
for mode,pin in zip(('continuous','resumed'),('fe812a1646e9727d27c3a93480fad92faee069c4227d8613647af54217710611','5cf4d92a84c96b04c2b9fc515ac36c8d6fdca75537912d6b69b0d4ebde0caab1')):
    f=root/('evaluate-'+mode+'-attempt-01/evaluation.json')
    assert hashlib.sha256(f.read_bytes()).hexdigest()==pin
    ev=json.loads(f.read_bytes())
    b,c=[ev['checkpoints'][k]['per_camera'] for k in ('3000','4000')]
    assert len(c)==12 and c.keys()==b.keys()
    diff=lambda m:[c[v][m]-b[v][m] for v in b]
    rel=lambda m:[c[v][m]/b[v][m]-1 for v in b]
    worst=min(b,key=lambda v:c[v]['psnr']-b[v]['psnr'])
    avg=statistics.fmean
    checks={'detail':(-avg(rel('detail_mae')),.05),'fine':(-avg(rel('fine_relative_error')),.03),'improved':(sum(x<0 for x in diff('detail_mae')),8),'mean_psnr':(avg(diff('psnr')),-.05),'worst_psnr':(min(diff('psnr')),-.25),'ssim':(avg(diff('ssim')),-.001),'negative_lpips':(-avg(diff('lpips')),-.002),'negative_worst_detail':(-max(rel('detail_mae')),-.10)}
    print(mode,worst,checks,[name for name,(v,limit) in checks.items() if v<limit])
