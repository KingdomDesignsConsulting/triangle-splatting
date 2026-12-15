"""Compare frozen development scores and diagnose a single saved Bonsai view."""
import hashlib
import json
from pathlib import Path
from statistics import mean

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

OUTPUT = Path(__file__).resolve().parent
SOURCE = Path('Testing/TS-T315_stock-round-attribution')
PINS = {
    'continuous': '76f1d4655d83358c5bb3c0275958800094c9865fb6448e9511f09bff2d98b961',
    'resumed': '8d2f5c47bad16adff385f19544bec7d791a857b08f7bcaea7f9bb597ac66b4d8',
}
METRICS = ('psnr', 'ssim', 'lpips', 'detail_mae', 'fine_relative_error')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def audit_lineage(role):
    src = SOURCE / f'{role}-score-01/evaluation'
    doc = src / 'evaluation.json'
    assert sha(doc) == PINS[role]
    evidence = json.loads(doc.read_bytes())
    assert evidence['scope'] == 'train_fixed_12' and evidence['status'] == 'PASS'
    pixels = src / 'DSCF5566.npz'
    assert sha(pixels) == evidence['rgb_sha256']
    measurements = evidence['checkpoints']
    base = measurements['3000']['per_camera']
    assert len(base) == 12 and set(base) == set(evidence['development_cameras'])
    steps = {}
    for label, item in measurements.items():
        rows = item['per_camera']
        assert set(rows) == set(base)
        changes = {key: {metric: val[metric] - base[key][metric] for metric in METRICS}
                   for key, val in rows.items()}
        steps[label] = dict(mean_delta={k:mean(v[k] for v in changes.values()) for k in METRICS},
                            worst_camera=min(changes,key=lambda k:changes[k]['psnr']),
                            worst_db=min(v['psnr'] for v in changes.values()), per_camera=changes,
                            mean_relative={metric: (mean(rows[v][metric] for v in base)
                                / mean(base[v][metric] for v in base) - 1)
                                for metric in ('fine_relative_error','detail_mae')})
    return steps, pixels


def band(rgb):
    luma = rgb @ np.array([.2126, .7152, .0722])
    return luma - gaussian_filter(luma, 1.15, mode='reflect')


def diagnose(pixels):
    # Fit a scalar contrast gain to one set of 52 px blocks and assess it on the other.
    rgb = {name: pixels[name].astype('float64') for name in ('target','3000','3825','post_4000')}
    target = band(rgb['target'])
    h,w = target.shape
    y,x = np.indices((h,w))
    valid = (x >= 4) & (x < w-4) & (y >= 4) & (y < h-4)
    pattern = (x//52+y//52)%2==0
    rows = {}
    for label in ('3000','3825','post_4000'):
        pred = band(rgb[label])
        folds = []
        for fit in (pattern,~pattern):
            tr,te = fit & valid,~fit & valid
            gain = (target[tr] @ pred[tr]) / (pred[tr] @ pred[tr])
            rel = lambda v: float(np.linalg.norm(v[te]-target[te]) / np.linalg.norm(target[te]))
            cosine = float((target[te] @ pred[te])/(np.linalg.norm(target[te])*np.linalg.norm(pred[te])))
            folds.append(dict(fit_gain=gain, test_relative_error=rel(pred),
                              test_corrected_relative_error=rel(gain*pred), test_cosine=cosine))
        rows[label] = folds
    return rgb, rows


def fig(rgb):
    # Whole image at half resolution and identical crop at 2x with no interpolation.
    crop = (260,312,390,416)
    names = [('target','Source photograph'),('3000','Step 3,000'),('3825','Step 3,825'),
             ('post_4000','Step 4,000')]
    im = Image.new('RGB',(1648,660),'#111920')
    draw = ImageDraw.Draw(im)
    font = lambda n:ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',n)
    draw.text((24,17),'Bonsai fidelity across training',font=font(32),fill='#f5f9f9')
    draw.text((24,61),'DSCF5566 · continuous training · matching camera and exposure',font=font(19),fill='#bfcbcc')
    for i,(key,title) in enumerate(names):
        x = 24+i*408
        image = Image.fromarray(np.rint(rgb[key]*255).astype('uint8'))
        im.paste(image.resize((390,260),Image.Resampling.LANCZOS),(x,131))
        cx = tuple(round(v/2) for v in crop)
        draw.rectangle((x+cx[0],131+cx[1],x+cx[2],131+cx[3]),outline='#80f7da',width=2)
        draw.text((x,101),title,font=font(22),fill='#edf9f8')
        im.paste(image.crop(crop).resize((260,208),Image.Resampling.NEAREST),(x,411))
    draw.text((24,632),'Outlined region enlarged 2× from the original 780 × 520 renders.',font=font(17),fill='#bfcbcc')
    with (OUTPUT/'Bonsai comparison.png').open('xb') as stream:
        im.save(stream,format='PNG')


if __name__ == '__main__':
    data = {}
    for role in PINS:
        steps,pixels = audit_lineage(role)
        with np.load(pixels,allow_pickle=False) as archive:
            rgb,folds = diagnose(archive)
        data[role] = dict(scores=steps,contrast_only=folds,rgb_sha256=sha(pixels))
        if role == 'continuous':
            fig(rgb)
    with (OUTPUT/'metrics.json').open('x') as out:
        json.dump(dict(scope='12 development views; single-camera contrast probe',runs=data),out,indent=2)
