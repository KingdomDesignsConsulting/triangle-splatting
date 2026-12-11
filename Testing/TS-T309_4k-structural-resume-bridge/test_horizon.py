"""CPU-only checks for the TS-T309 private horizon launcher."""
from io import BytesIO
from pathlib import Path
import unittest

import torch
import horizon


class HorizonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.legacy = horizon.legacy_module()
        cls.sidecar, cls.state = horizon.checkpoint(torch, horizon.SOURCE, horizon.SOURCE_SHA)

    def test_nominal_and_effective_stop_are_distinct(self):
        for end in (3000, 3061, 4000):
            horizon.validate_window(4000, end, [3000], 2500)
        for end, milestones in ((4001, []), (2500, []), (3061, [2500]), (3061, [3062]),
                                (3061, [3000, 3000])):
            with self.subTest(end=end, milestones=milestones), self.assertRaises(ValueError):
                horizon.validate_window(4000, end, milestones, 2500)

    def test_other_horizons_rejected(self):
        for horizon_value in (3001, 4001, 6001, True):
            with self.subTest(horizon_value=horizon_value), self.assertRaises(ValueError):
                horizon.recipe(horizon_value)

    def test_source_anchors_and_stock_source_compile(self):
        for nominal in (3000, 4000):
            launch = horizon.successor_main(self.legacy, nominal)
            self.assertEqual(launch.__globals__["DEFAULT_RECIPE"], horizon.recipe(nominal))
            self.assertEqual(launch.__globals__["NOMINAL"], nominal)
            self.assertEqual(self.legacy.DEFAULT_RECIPE, horizon.BASE_RECIPE)
            source = horizon.checked_stock(self.legacy)
            self.assertIn("if iteration < opt.iterations:", source)
            self.assertIn("dec04_step(iteration", source)

    def test_anchor_rejects_ambiguous_text(self):
        with self.assertRaises(ValueError):
            horizon.replace_once("repeated repeated", "repeated", "replacement")
        with self.assertRaises(ValueError):
            horizon.replace_once("different", "missing", "replacement")

    def test_recipe_projection_leaves_other_values_identical(self):
        original = self.state["binding"]
        projected = horizon.rebound_binding(original)
        self.assertEqual(projected["resolved_options"]["iterations"], 4000)
        self.assertEqual(projected["recipe"], horizon.recipe(4000))
        projected["recipe"] = horizon.recipe(3000)
        projected["resolved_options"]["iterations"] = 3000
        self.assertEqual(projected, original)

    def test_cpu_projection_serializes_exact_payload(self):
        original = self.state
        self.assertEqual(original["iteration"], 2500)
        projected = dict(original, binding=horizon.rebound_binding(original["binding"]))
        stream = BytesIO()
        torch.save(projected, stream)
        stream.seek(0)
        loaded = torch.load(stream, map_location="cpu", weights_only=True)
        self.assertTrue(horizon.exact(torch, projected, loaded))
        self.assertTrue(horizon.exact(torch, original, dict(loaded, binding=original["binding"])))
        self.assertEqual(loaded["arrays"]["_triangles_points"].shape[0], 142192)
        self.assertEqual({int(row["step"]) for row in loaded["optimizer"]["state"].values()}, {2498})

    def test_checkpoint_identity_fails_closed(self):
        with self.assertRaises(ValueError):
            horizon.checkpoint(torch, horizon.SOURCE, "0" * 64)

    def test_exact_notices_signed_zero(self):
        self.assertFalse(horizon.exact(torch, torch.tensor([-0.0]), torch.tensor([0.0])))

    def test_external_or_existing_output_rejected(self):
        for path in (horizon.EXP, horizon.ROOT / "Testing", horizon.ROOT / "docs"):
            with self.assertRaises(ValueError):
                horizon.fresh(path)


if __name__ == "__main__":
    torch.set_num_threads(1)
    unittest.main()
