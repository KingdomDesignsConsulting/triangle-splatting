"""Analytic fixtures for the independent TS-T300 RGB/alpha oracle."""

import math
import struct
import unittest

from oracle import render


IDENTITY = ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))
RED = (1, 0, 0)
GREEN = (0, 1, 0)
BLUE = (0, 0, 1)
BLACK = (0, 0, 0)
CENTERED = ((-1, -1), (3, -1), (-1, 2))


def projected_triangle(points=CENTERED, width=1, height=1, depth=1):
    """Invert the specified pixel-center mapping for known screen vertices."""
    return tuple(((2 * x + 1) / width - 1, (2 * y + 1) / height - 1, depth)
                 for x, y in points)


def next_f32(value, direction):
    bits, = struct.unpack("=I", struct.pack("=f", value))
    rounded, = struct.unpack("=f", struct.pack("=I", bits + direction))
    return rounded


def sample(vertices, colors, opacity, *, background=BLUE, sigma=None,
           width=1, height=1, pixel=(0, 0), view=IDENTITY, projection=IDENTITY):
    if sigma is None:
        sigma = [1] * len(vertices)
    rgb, alpha = render(width, height, vertices, colors, opacity, sigma,
                        background, view, projection)
    x, y = pixel
    return tuple(p[y][x] for p in rgb), alpha[0][y][x]


class StandaloneOracleTests(unittest.TestCase):
    def test_empty_behind_and_degenerate_return_background(self):
        self.assertEqual(sample([], [], []), (BLUE, 0.0))
        behind = projected_triangle(depth=0.1)
        self.assertEqual(sample([behind], [RED], [1]), (BLUE, 0.0))
        collinear = projected_triangle(((-1, -1), (0, 0), (1, 1)))
        self.assertEqual(sample([collinear], [RED], [1]), (BLUE, 0.0))
        repeated = projected_triangle(((-1, -1), (-1, -1), (1, 1)))
        self.assertEqual(sample([repeated], [RED], [1]), (BLUE, 0.0))
        offscreen = projected_triangle(((1, 1), (5, 1), (1, 4)))
        self.assertEqual(sample([offscreen], [RED], [1]), (BLUE, 0.0))

    def test_composites_two_centered_layers_in_depth_order(self):
        near, far = projected_triangle(depth=1), projected_triangle(depth=2)
        self.assertEqual(sample([far, near], [GREEN, RED], [0.5, 0.5]),
                         ((0.5, 0.25, 0.25), 0.75))

    def test_same_depth_order_is_input_order(self):
        vertices = [projected_triangle()] * 2
        self.assertEqual(sample(vertices, [RED, GREEN], [0.5, 0.5]),
                         ((0.5, 0.25, 0.25), 0.75))
        self.assertEqual(sample(vertices, [GREEN, RED], [0.5, 0.5]),
                         ((0.25, 0.5, 0.25), 0.75))

    def test_one_binary32_depth_ulp_beats_input_order(self):
        near = projected_triangle(depth=1.0)
        far = projected_triangle(depth=next_f32(1.0, 1))
        self.assertEqual(sample([far, near], [GREEN, RED], [0.5, 0.5]),
                         ((0.5, 0.25, 0.25), 0.75))

    def test_tie_is_from_centroid_even_with_different_vertex_depths(self):
        equal_centroid = tuple((x, y, z) for (x, y, _), z in
                               zip(projected_triangle(), (0.5, 1, 1.5)))
        self.assertEqual(sample([equal_centroid, projected_triangle()],
                                [GREEN, RED], [0.5, 0.5]),
                         ((0.25, 0.5, 0.25), 0.75))

    def test_view_rotates_depth_order_independently_of_projection(self):
        view = ((1, 0, 0, 0), (0, -1, 0, 0), (0, 0, -1, 4), (0, 0, 0, 1))
        self.assertEqual(sample([projected_triangle(depth=1), projected_triangle(depth=2)],
                                [RED, GREEN], [0.5, 0.5], view=view),
                         ((0.25, 0.5, 0.25), 0.75))

    def test_projection_uses_its_matrix_and_divides_by_w(self):
        translated_and_scaled = ((2, 0, 0, -2), (0, 2, 0, 0),
                                 (0, 0, 2, 0), (0, 0, 0, 2))
        shifted = tuple((x + 1, y, z) for x, y, z in projected_triangle())
        self.assertEqual(sample([shifted], [RED], [0.5], projection=translated_and_scaled),
                         ((0.5, 0.0, 0.5), 0.5))

    def test_negative_w_and_near_crossing_are_explicitly_unsupported(self):
        negative_w = IDENTITY[:3] + ((0, 0, 0, -1),)
        with self.assertRaisesRegex(ValueError, "positive w"):
            sample([projected_triangle()], [RED], [1], projection=negative_w)
        crossing = list(projected_triangle())
        crossing[0] = (*crossing[0][:2], 0.1)
        with self.assertRaisesRegex(ValueError, "near plane"):
            sample([crossing], [RED], [1])

    def test_edge_outside_and_winding(self):
        width, height = 8, 4
        vertices = projected_triangle(((1, 0), (5, 0), (1, 3)), width, height)
        for points in (vertices, tuple(reversed(vertices))):
            args = {"width": width, "height": height, "background": BLACK}
            self.assertEqual(sample([points], [RED], [0.5], pixel=(1, 1), **args),
                             (BLACK, 0.0))
            self.assertEqual(sample([points], [RED], [0.5], pixel=(0, 1), **args),
                             (BLACK, 0.0))
            self.assertEqual(sample([points], [RED], [0.5], pixel=(2, 1), **args),
                             ((0.5, 0.0, 0.0), 0.5))

    def test_four_samples_across_tile_seams_and_non_square_viewport(self):
        width, height = 32, 24
        vertices = projected_triangle(((14, 14), (26, 14), (14, 23)), width, height)
        for point, expected in (((15, 15), 1 / 6), ((15, 16), 1 / 6),
                                ((16, 15), 1 / 6), ((16, 16), 1 / 3)):
            with self.subTest(pixel=point):
                rgb, alpha = sample([vertices], [RED], [0.5], background=BLACK,
                                    width=width, height=height, pixel=point)
                self.assertAlmostEqual(rgb[0], expected, places=6)
                self.assertAlmostEqual(alpha, expected, places=6)

    def test_sigma_and_partial_offscreen_coverage(self):
        # Inradius is 3; at (0, 0) the two axis-aligned edge distances are 1.
        vertices = projected_triangle(((-1, -1), (11, -1), (-1, 8)))
        pixel, alpha = sample([vertices], [RED], [0.5], background=BLACK, sigma=[2])
        self.assertAlmostEqual(pixel[0], 1 / 18, places=6)
        self.assertAlmostEqual(alpha, 1 / 18, places=6)

    def test_alpha_cutoff_is_strict_and_binary32(self):
        point = projected_triangle()
        below, at, above = [next_f32(1.0 / 255, direction) for direction in (-1, 0, 1)]
        self.assertEqual(sample([point], [RED], [below], background=BLACK), (BLACK, 0.0))
        for opacity in (at, above):
            self.assertEqual(sample([point], [RED], [opacity], background=BLACK)[0][0],
                             opacity)

    def test_transmittance_cutoff_is_strict_and_excludes_the_stopping_layer(self):
        point = projected_triangle()
        # Binary32 recurrence reaches exactly binary32(1e-4) at the third layer.
        prefix = [0.5, 0.9899896383285522]
        stop_edge = 0.9800207018852234
        for direction in (-1, 0, 1):
            opacity = prefix + [next_f32(stop_edge, direction)]
            rgb, alpha = sample([point] * 3, [RED, GREEN, BLUE], opacity,
                                background=BLACK)
            if direction == 1:
                self.assertEqual(rgb[2], 0.0)
                self.assertAlmostEqual(alpha, 1.0 - 0.005005180835723877, places=7)
            else:
                self.assertGreater(rgb[2], 0.0)
                self.assertAlmostEqual(alpha, 1.0 - 1e-4, places=7)

    def test_opacity_cap(self):
        rgb, alpha = sample([projected_triangle()], [RED], [1.0], background=BLACK)
        expected = next_f32(0.99, 0)
        self.assertEqual((rgb[0], alpha), (expected, expected))

    def test_rejects_bad_layout_and_nonfinite_values(self):
        with self.assertRaisesRegex(ValueError, "dimensions"):
            sample([], [], [], width=0)
        with self.assertRaisesRegex(ValueError, "oracle limits"):
            sample([], [], [], width=10_000, height=10_000)
        with self.assertRaisesRegex(ValueError, "ordered sequence"):
            sample("invalid", [], [])
        with self.assertRaisesRegex(ValueError, "length"):
            sample([projected_triangle()], [RED], [])
        with self.assertRaisesRegex(ValueError, "finite"):
            sample([projected_triangle()], [RED], [math.nan])
        with self.assertRaisesRegex(ValueError, "finite"):
            sample([projected_triangle()], [(10**400, 0, 0)], [0.5])
        with self.assertRaisesRegex(ValueError, "opacity"):
            sample([projected_triangle()], [RED], [1.1])
        with self.assertRaisesRegex(ValueError, "positive"):
            sample([projected_triangle()], [RED], [0.5], sigma=[0])

    def test_finite_input_cannot_overflow_projected_triangle_area(self):
        limit = float.fromhex("0x1.fffffep127")
        subnormal = float.fromhex("0x1p-149")
        view = ((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 1), (0, 0, 0, 1))
        projection = ((limit, 0, 0, 0), (0, 0, limit, 0),
                      (0, 0, 1, 0), (0, subnormal, 0, 0))
        vertices = ((-limit / 8, subnormal, -limit / 8),
                    (7 * limit / 8, subnormal, -limit / 8),
                    (-limit / 8, subnormal, 5 * limit / 8))
        with self.assertRaisesRegex(ValueError, "projected triangle area"):
            sample([vertices], [RED], [0.5], view=view, projection=projection)

    def test_finite_area_does_not_hide_overflow_in_edge_distance(self):
        limit = float.fromhex("0x1.fffffep127")
        subnormal = float.fromhex("0x1p-149")
        small = float.fromhex("0x1p-120")
        coordinate = limit / 2
        adjacent = next_f32(coordinate, 16)
        view = IDENTITY[:2] + ((0, 0, 1, 1), IDENTITY[3])
        projection = ((limit, 0, 0, 0), (0, limit, 0, 0),
                      (0, 0, 1, 0), (0, 0, small, 0))
        vertices = ((coordinate, coordinate, subnormal),
                    (adjacent, coordinate, subnormal),
                    (coordinate, adjacent, subnormal))
        with self.assertRaisesRegex(ValueError, "projected edge distance"):
            sample([vertices], [RED], [0.5], view=view, projection=projection)

    def test_finite_colors_cannot_overflow_the_returned_pixel(self):
        limit = float.fromhex("0x1.fffffep127")
        maximum_red = (limit, 0, 0)
        vertices = [projected_triangle()] * 2
        with self.assertRaisesRegex(ValueError, "RGB output"):
            sample(vertices, [maximum_red] * 2,
                   [0.396058242610681, 0.15497227080241027], background=maximum_red)

    def test_transposed_camera_storage_is_converted_to_column_convention(self):
        stored_view = ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (1, -2, 1, 1))
        stored_world_to_clip = ((2, 0, 0, 0), (0, 4, 0, 0),
                                (0, 0, 2, 1), (2, -8, 1, 1))
        vertices = ((-3, 1, 1), (5, 1, 1), (-3, 4, 1))
        self.assertEqual(
            sample([vertices], [(1, 1, 1)], [0.5], background=BLACK,
                   view=tuple(zip(*stored_view)), projection=tuple(zip(*stored_world_to_clip))),
            ((0.5, 0.5, 0.5), 0.5),
        )

    def test_output_plane_shape(self):
        rendered = render(3, 2, [], [], [], [], BLUE, IDENTITY, IDENTITY)
        rgb, alpha = rendered
        self.assertEqual(rgb, [[[0.0] * 3] * 2] * 2 + [[[1.0] * 3] * 2])
        self.assertEqual(alpha, [[[0.0] * 3] * 2])


if __name__ == "__main__":
    unittest.main()
