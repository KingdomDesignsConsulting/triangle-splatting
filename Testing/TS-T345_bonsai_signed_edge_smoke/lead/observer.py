"""Single-update stock diagnostic. All calls return original outputs."""
from contextlib import contextmanager, ExitStack
from unittest.mock import patch
from pathlib import Path
import hashlib, json, os

INDEX = (55486, 1, 2)
GEOMETRY = ('edge_normals', 'edge_offsets', 'phi_center')
OUTPUTS = (*GEOMETRY, 'sigma', 'opacity', 'colors', 'depths', 'normal_view', 'background')
INPUTS = ('ranges', 'point_list', *OUTPUTS, 'grad_color', 'grad_others', 'saved_others',
          'final_m1', 'final_m2', 'final_trans', 'median_ids')
GROUPS = {'triangles_points', 'sigma', 'opacity', 'mask', 'f_dc', 'f_rest'}
BACKWARD = 'raster_backward_full_tilelist_simd'
EXPECTED = ['build_tilelist', 'raster_forward_tilelist', BACKWARD]

def require(condition, reason):
    if not condition:
        raise ValueError(reason)

def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()

def snapshot(value):
    """Blocking logical CPU copy with original shape, dtype and stride."""
    import torch
    host = value.detach().to(device='cpu', copy=True).contiguous()
    require(bool(torch.isfinite(host).all()), 'Nonfinite tensor')
    data = host.reshape(-1).view(torch.uint8).numpy()
    return dict(dtype=str(value.dtype), shape=list(value.shape), stride=list(value.stride()),
                sha256=hashlib.sha256(memoryview(data)).hexdigest()), host

@contextmanager
def observe(out, schedule):
    import torch
    import train as stock
    import diff_triangle_rasterization as raster
    require(len(schedule)==1 and schedule[0]['iteration']==3065
            and schedule[0]['camera']=='DSCF5835', 'Wrong observation boundary')
    out = Path(out)
    engine = raster._metal_raster
    render, adam = stock.render, torch.optim.Adam.step
    raw, indexed, calls = {}, dict(index=list(INDEX), native={}), []
    record = dict(iteration=3065, camera='DSCF5835', forward={}, indexed=indexed,
                  route=dict(calls=calls, engine_sha256=digest(Path(engine.__file__))))
    handles = []

    def retain(key, tensor):
        require(key not in raw, 'Duplicate capture ' + key)
        result, raw[key] = snapshot(tensor)
        return result

    def image_gradient(gradient):
        record['forward']['image_gradient'] = retain('image_gradient', gradient)
        return None

    def observed_render(camera, *args, **kwargs):
        require(camera.image_name == record['camera'], 'Unexpected camera')
        result = render(camera, *args, **kwargs)
        rgb = result['render']
        record['forward']['rgb'] = retain('rgb', rgb)
        handles.append(rgb.register_hook(image_gradient))
        return result

    class Native:
        def __getattr__(self, name):
            return getattr(engine, name)

        def build_tilelist(self, *args):
            calls.append('build_tilelist')
            return engine.build_tilelist(*args)

        def raster_forward_tilelist(self, *args):
            calls.append('raster_forward_tilelist')
            return engine.raster_forward_tilelist(*args)

        def raster_backward_full_tilelist_simd(self, *args):
            calls.append(BACKWARD)
            require(calls == EXPECTED and len(args) == 21, 'Unexpected native route')
            require(all(type(v) is int for v in args[-3:]), 'Unexpected scalar')
            record['native_scalars'] = dict(zip(('width','height','total_points'), args[-3:], strict=True))
            record['native_inputs'] = {k:snapshot(v)[0] for k,v in zip(INPUTS,args[:-3],strict=True)}
            result = engine.raster_backward_full_tilelist_simd(*args)
            record['native_outputs'] = {k:retain(k,v) if k in GEOMETRY else snapshot(v)[0]
                                        for k,v in zip(OUTPUTS,result,strict=True)}
            for k in GEOMETRY:
                indexed['native'][k] = raw[k][INDEX[0]].tolist()
            return result

    def inspect(optimizer, stage):
        parameters, moments = {}, {}
        indexed[stage] = {}
        for group in optimizer.param_groups:
            name = group['name']
            param, = group['params']
            require(name not in parameters and param.grad is not None, 'Missing or duplicate leaf')
            if stage == 'before':
                record['gradients'][name] = (retain(name,param.grad) if name == 'triangles_points'
                                              else snapshot(param.grad)[0])
            parameters[name], host = snapshot(param)
            if name == 'triangles_points':
                indexed[stage]['parameter'] = host[INDEX].item()
            moments[name] = {}
            for field in ('step', 'exp_avg', 'exp_avg_sq'):
                moments[name][field], host = snapshot(optimizer.state[param][field])
                if name == 'triangles_points':
                    indexed[stage][field] = host.item() if field == 'step' else host[INDEX].item()
        require(set(parameters) == GROUPS, 'Wrong optimizer groups')
        record['before_parameters' if stage == 'before' else 'parameters'] = parameters
        record[stage + '_moments'] = moments

    def observed_adam(optimizer, *args, **kwargs):
        require(calls == EXPECTED and 'gradients' not in record, 'Unexpected Adam call')
        record['gradients'] = {}
        inspect(optimizer, 'before')
        indexed['gradient'] = raw['triangles_points'][INDEX].item()
        result = adam(optimizer, *args, **kwargs)
        inspect(optimizer, 'after')
        return result

    with ExitStack() as stack:
        stack.enter_context(patch.object(stock,'render',observed_render))
        stack.enter_context(patch.object(raster,'_metal_raster',Native()))
        stack.enter_context(patch.object(torch.optim.Adam,'step',observed_adam))
        try:
            yield
        finally:
            for handle in handles:
                handle.remove()

    require(set(raw)=={'rgb','image_gradient',*GEOMETRY,'triangles_points'}
            and calls==EXPECTED and 'parameters' in record, 'Incomplete observation')
    require(out.resolve(strict=True)==out and out.is_relative_to(Path(__file__).resolve().parents[1]/'train'),
            'Nonphysical output')
    path = out/'observation.pt'
    with path.open('xb') as stream:
        torch.save(raw,stream)
        stream.flush()
        os.fsync(stream.fileno())
    record['raw_sha256'] = digest(path)
    with (out/'observation.json').open('x') as stream:
        json.dump(record,stream,allow_nan=False,indent=2)
        stream.flush()
        os.fsync(stream.fileno())
