"""No renderer invocation. Verify camera selection, offline weights, baseline and guard boundaries."""
from copy import deepcopy
import math, sys
from io import BytesIO
from PIL import Image
import numpy as np
import eval348 as s
from types import SimpleNamespace
assert __debug__
for path in ('Testing/Tools/appearance','Testing/Tools/attribution','diagnostics/dec04_heldout',
             'diagnostics/metal_contributor_trace_v1','diagnostics/metal_native_child_sort_v1'):
    sys.path.insert(0,str(s.ROOT/path))
def rejects(fn,*args):
    try:fn(*args)
    except (ValueError,AssertionError,FileNotFoundError,KeyError):return
    raise AssertionError(fn.__name__)
for scene,dims in zip(s.COUNTS,[(779,519),(779,520),(778,519)]):
    fixture=s.fixture(scene)
    split=s.read(s.TOP/'input'/scene/'split.json')
    train=sorted(r['name'] for i,r in enumerate(split['images']) if i%8)
    assert sorted(fixture.train)==train and list(fixture.cameras)==[train[(len(train)-1)*i//11] for i in range(12)]
    assert {(c['width'],c['height']) for c in fixture.cameras.values()}=={dims}
    from evaluate import edge_metrics
    from triangle_dec02_qualification import image_metrics
    with Image.open(BytesIO(fixture.images[s.e.VIEWS[0]])) as image:
        gt=np.asarray(image.resize(dims),float)/255.
    pred=.9*gt
    metrics=image_metrics(pred,gt)|edge_metrics(pred,gt)
    assert len(metrics)==16 and all(math.isfinite(v) for v in metrics.values())
    for attr,v in [('split','train'),('name','../spoof.jpg')]:
        bad=deepcopy(split)
        bad['images'][0][attr]=v
        rejects(s.inventory,scene,bad)
    bad=deepcopy(split)
    bad['development'][0]=split['images'][0]['name'].split('.')[0]
    rejects(s.inventory,scene,bad)
    print('PASS',scene,dims,len(train),len(fixture.cameras))
    rejects(s.receipt,SimpleNamespace(scene=scene,training_run='wrong-train-01',receipt_sha256='f'*64))
a={k:dict(detail_mae=1.,fine_relative_error=1.,psnr=20.,lpips=.2,ssim=.8) for k in s.e.VIEWS}
b={k:dict(a[k],detail_mae=.90,fine_relative_error=.90) for k in s.e.VIEWS}
assert s.quality(a,b)['passed']
for metric,value,check in [('detail_mae',.951,'detail'),('fine_relative_error',.971,'fine'),
                           ('psnr',19.949,'mean_psnr'),('lpips',.2021,'lpips'),('ssim',.7989,'ssim')]:
    y={k:dict(b[k],**{metric:value}) for k in b}
    assert not s.quality(a,y)['checks'][check]
for metric,value,check in [('detail_mae',1.101,'worst_detail'),('psnr',19.749,'worst_psnr')]:
    y=deepcopy(b)
    y[s.e.VIEWS[0]][metric]=value
    assert not s.quality(a,y)['checks'][check]
y={k:dict(a[k],detail_mae=.7 if i<7 else 1.) for i,k in enumerate(a)}
assert not s.quality(a,y)['checks']['views']
z=deepcopy(b)
z[s.e.VIEWS[0]]['ssim']=math.nan
rejects(s.quality,a,z)
del z[s.e.VIEWS[0]]
rejects(s.quality,a,z)
print('PASS all gates, archive, negative cases',s.sha(s.SELF))
