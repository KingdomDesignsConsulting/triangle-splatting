"""Independent, bounded scalar RGB/alpha reference for TS-T300.

Matrices are row-major and multiply column vectors. Camera +Z points forward.
The adapter for Production camera tensors must transpose those stored transposed
tensors before supplying matrices to this oracle.
Inputs and depth keys use binary32. Coverage geometry uses Python double
precision. Compositing rounds individual operations to binary32 without FMA.
This is a behavior oracle, so it does not emulate legacy rectangle culling,
approximate device power, or historical intermediate rounding.
"""

import math
import struct
from collections.abc import Sequence
from dataclasses import dataclass
from numbers import Real


_MAX_PIXELS = 262_144
_MAX_TRIANGLES = 4_096
_MAX_PIXEL_TRIANGLE_PAIRS = 8_388_608
_FLOAT32 = struct.Struct("=f")


def _f32(value):
    try:
        return _FLOAT32.unpack(_FLOAT32.pack(value))[0]
    except OverflowError:
        return math.copysign(math.inf, value)


def _finite(value, label):
    if not math.isfinite(value):
        raise ValueError(f"{label} exceeds the finite numerical range")
    return value


_ALPHA_CAP = _f32(0.99)
_ALPHA_MIN = _f32(1.0 / 255.0)
_TRANSMITTANCE_MIN = _f32(1e-4)


def _input_float(value, label):
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{label} must contain numeric values")
    try:
        converted = _f32(float(value))
    except OverflowError as exc:
        raise ValueError(f"{label} must contain finite binary32 values") from exc
    if not math.isfinite(converted):
        raise ValueError(f"{label} must contain finite binary32 values")
    return converted


def _items(values, length, label):
    if not isinstance(values, Sequence) or isinstance(values, (str, bytes)):
        raise ValueError(f"{label} must be an ordered sequence")
    if length is not None and len(values) != length:
        raise ValueError(f"{label} must have length {length}")
    return values


def _vector(values, length, label):
    return tuple(_input_float(item, label) for item in _items(values, length, label))


def _matrix(values, label):
    return tuple(_vector(row, 4, label) for row in _items(values, 4, label))


def _transform_row(row, vertex):
    return math.fsum((row[0] * vertex[0], row[1] * vertex[1],
                      row[2] * vertex[2], row[3]))


def _cross(ax, ay, bx, by):
    return ax * by - ay * bx


@dataclass(frozen=True)
class _ProjectedTriangle:
    points: tuple
    edge_lengths: tuple
    orientation: float
    inradius: float
    depth: float
    index: int
    color: tuple
    opacity: float
    sigma: float

    def coverage(self, column, row):
        distances = []
        for start, end, length in zip(
            self.points, self.points[1:] + self.points[:1], self.edge_lengths
        ):
            cross = _cross(end[0] - start[0], end[1] - start[1],
                           column - start[0], row - start[1])
            distance = self.orientation * cross / length
            distances.append(_finite(distance, "projected edge distance"))
        nearest = min(distances)
        if nearest <= 0.0:
            return 0.0
        normalized = _finite(nearest / self.inradius, "projected normalized coverage")
        return min(1.0, normalized) ** self.sigma


def _project(vertices, width, height, view, world_to_clip, near):
    camera_depths = [_transform_row(view[2], vertex) for vertex in vertices]
    if max(camera_depths) <= near:
        return None
    if min(camera_depths) <= near:
        raise ValueError("triangles crossing the near plane are unsupported")

    points = []
    for vertex in vertices:
        clip_x, clip_y, _, clip_w = (
            _transform_row(row, vertex) for row in world_to_clip
        )
        if clip_w <= 0.0:
            raise ValueError("homogeneous projection requires positive w")
        x = ((clip_x / clip_w + 1.0) * width - 1.0) / 2.0
        y = ((clip_y / clip_w + 1.0) * height - 1.0) / 2.0
        points.append((_finite(x, "projected x"), _finite(y, "projected y")))

    a, b, c = points
    doubled_area = _cross(b[0] - a[0], b[1] - a[1], c[0] - a[0], c[1] - a[1])
    _finite(doubled_area, "projected triangle area")
    if doubled_area == 0.0:
        return None
    edge_lengths = tuple(
        _finite(math.hypot(end[0] - start[0], end[1] - start[1]), "projected edge length")
        for start, end in zip(points, points[1:] + points[:1])
    )
    if any(length == 0.0 for length in edge_lengths):
        return None
    inradius = _finite(abs(doubled_area) / sum(edge_lengths), "projected triangle inradius")
    if inradius == 0.0:
        raise ValueError("projected triangle inradius underflows to zero")
    depth = _finite(_f32(math.fsum(camera_depths) / 3.0), "camera centroid depth")
    orientation = math.copysign(1.0, doubled_area)
    return tuple(points), edge_lengths, orientation, inradius, depth


def _sample(triangles, column, row, background):
    color = [0.0, 0.0, 0.0]
    transmittance = 1.0
    for triangle in triangles:
        covered = _f32(triangle.coverage(column, row))
        alpha = min(_ALPHA_CAP, _f32(triangle.opacity * covered))
        if alpha < _ALPHA_MIN:
            continue
        next_transmittance = _f32(transmittance * _f32(1.0 - alpha))
        if next_transmittance < _TRANSMITTANCE_MIN:
            break
        weight = _f32(alpha * transmittance)
        for channel, component in enumerate(triangle.color):
            color[channel] = _finite(
                _f32(color[channel] + _f32(weight * component)), "RGB accumulation"
            )
        transmittance = next_transmittance

    rgb = tuple(
        _finite(_f32(component + _f32(transmittance * backdrop)), "RGB output")
        for component, backdrop in zip(color, background)
    )
    return rgb, _f32(1.0 - transmittance)


def render(width, height, vertices, rgb, opacity, sigma, background,
           view_matrix, world_to_clip, *, near=0.2):
    """Return nested RGB [3,H,W] and alpha [1,H,W] planes for triangles.

    Vertices are [P,3,3]; RGB [P,3]; opacity and sigma [P]. Vertex, color and
    matrix inputs are rounded once to finite binary32. Near crossing or
    non-positive clip w in visible geometry raises ValueError. Entirely
    behind-near and projected degenerate triangles contribute zero. Projected
    geometry and RGB arithmetic outside finite numerical range raise ValueError.
    """
    if (type(width) is not int or type(height) is not int
            or min(width, height) <= 0 or width * height > _MAX_PIXELS):
        raise ValueError("image dimensions exceed the bounded oracle limits")
    vertices = _items(vertices, None, "vertices")
    count = len(vertices)
    if count > _MAX_TRIANGLES or width * height * count > _MAX_PIXEL_TRIANGLE_PAIRS:
        raise ValueError("triangle workload exceeds the bounded oracle limits")
    colors = _items(rgb, count, "rgb")
    opacities = _vector(opacity, count, "opacity")
    exponents = _vector(sigma, count, "sigma")
    backdrop = _vector(background, 3, "background")
    near = _input_float(near, "near")
    if near < 0.0:
        raise ValueError("near must be nonnegative")
    if any(value < 0.0 or value > 1.0 for value in opacities):
        raise ValueError("opacity must be in [0, 1]")
    if any(value <= 0.0 for value in exponents):
        raise ValueError("sigma must be positive")
    view = _matrix(view_matrix, "view_matrix")
    if view[3] != (0, 0, 0, 1):
        raise ValueError("view_matrix must be affine")
    projection = _matrix(world_to_clip, "world_to_clip")

    triangles = []
    for index, triangle in enumerate(vertices):
        points = tuple(
            _vector(vertex, 3, "vertices") for vertex in _items(triangle, 3, "vertices")
        )
        color = _vector(colors[index], 3, "rgb")
        projected = _project(points, width, height, view, projection, near)
        if projected is not None:
            triangles.append(
                _ProjectedTriangle(*projected, index, color, opacities[index], exponents[index])
            )
    triangles.sort(key=lambda triangle: (triangle.depth, triangle.index))

    rgb_planes = [[[] for _ in range(height)] for _ in range(3)]
    alpha_plane = [[] for _ in range(height)]
    for row, alpha_row in enumerate(alpha_plane):
        for column in range(width):
            pixel, pixel_alpha = _sample(triangles, column, row, backdrop)
            for plane, component in zip(rgb_planes, pixel):
                plane[row].append(component)
            alpha_row.append(pixel_alpha)
    return rgb_planes, [alpha_plane]
