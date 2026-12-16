import hashlib,json,math,sys
from pathlib import Path
q=Path(__file__).resolve().parent
root=Path.cwd()/'Production/diff_triangle_rasterization'
digest=lambda b:hashlib.sha256(b).hexdigest()
mm=(root/'metal_raster_tilelist_tmp.mm').read_bytes()
so=(root/'_metal_raster.cpython-311-darwin.so').read_bytes()
assert digest(so)=='3e97595e39034e0cb69bbfa9c19ec0fbc89868f54a55d769695f3d7618720fc7'
assert digest(mm)=='8fb7a924377d2760dc19efa3b453b3742b8c4f72cee49b2ff102f63d11f4fd6b'
body=mm.split(b'R"METAL(')[1].split(b')METAL"')[0]
assert body in so
print('Embedded MSL',len(body),digest(body))
report=dict(source=digest(mm),engine=digest(so),embedded_msl=digest(body),msl_bytes=len(body),all_zero={})
for x in sorted((q.parent/'train/attempt-01').glob('A*-*/training/observation.json')):
    o=json.loads(x.read_bytes())
    assert o['route']['engine_sha256']==digest(so)
    zeros={}
    for k in ('grad_others','depths','normal_view'):
        record=o['native_inputs' if k=='grad_others' else 'native_outputs'][k]
        assert record['dtype']=='torch.float32'
        zeros[k]=digest(bytes(4*math.prod(record['shape'])))==record['sha256']
    print(x.parents[1].name,zeros)
    report['all_zero'][x.parents[1].name]=zeros
if len(report['all_zero'])==2:
    dest=q/'embedded.json'
    with dest.open('x') as f:json.dump(report,f,indent=2)
    print(digest(dest.read_bytes()))

