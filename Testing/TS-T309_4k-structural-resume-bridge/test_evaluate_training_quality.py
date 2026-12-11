"""CPU-only contract tests for the TS-T309 fixed training evaluator."""

from copy import deepcopy
import hashlib
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import evaluate_training_quality as quality


def ledger():
    checkpoints = {"3000": "a" * 64, "4000": "b" * 64}
    plan = dict(schema=1, experiment_id="TS-T309", scope=quality.SCOPE, checkpoint_phase=quality.PHASE,
                lineage={"id": "continuous"}, checkpoints={key: {"sha256": value} for key, value in checkpoints.items()})
    lineage = dict(schema=1, experiment_id="TS-T309", id="continuous", nominal_iterations=4000,
                   phase=quality.PHASE, protocol_sha256="c" * 64, trace_sha256="d" * 64, checkpoints=checkpoints)
    return plan, lineage


class ContractTest(unittest.TestCase):
    def test_correct_provenance_passes(self):
        quality.check_scope(*ledger())

    def test_wrong_nominal_class_or_checkpoint_fails(self):
        plan, lineage = ledger()
        for key, value in (("nominal_iterations", 3000), ("phase", "pre-prune"), ("id", "other")):
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "Lineage identity"):
                quality.check_scope(plan, lineage | {key:value})
        with self.assertRaisesRegex(ValueError, "Checkpoint identities"):
            quality.check_scope(plan, lineage | {"checkpoints": {"3000": "f" * 64, "4000": "b" * 64}})
        with self.assertRaisesRegex(ValueError, "post-prune training evaluation"):
            quality.check_scope(plan | {"scope": "final"}, lineage)

    def test_paired_comparison_finite_and_same_views(self):
        rows = {name: dict(psnr=25.0, ssim=.75, lpips=.3, detail_mae=.6, fine_relative_error=.8)
                for name in quality.VIEWS}
        candidate = deepcopy(rows)
        for row in candidate.values():
            row["psnr"] += .5
            row["detail_mae"] *= .5
        result = quality.compare_quality(rows, candidate)
        self.assertEqual(result["mean_delta"]["psnr"], .5)
        self.assertEqual(result["mean_relative_delta"]["detail_mae"], -.5)
        self.assertEqual(result["cameras_with_detail_improvement"], 12)
        candidate[quality.VIEWS[0]]["psnr"] = float("nan")
        with self.assertRaisesRegex(ValueError, "nonfinite quality"):
            quality.compare_quality(rows, candidate)
        del candidate[quality.VIEWS[1]]
        with self.assertRaisesRegex(ValueError, "same 12"):
            quality.compare_quality(rows, candidate)

    def test_hash_checked_before_checkpoint_deserialization(self):
        content = b"synthetic checkpoint"
        path = SimpleNamespace(open=lambda mode: BytesIO(content))
        side = dict(bytes=len(content), sha256=hashlib.sha256(content).hexdigest(), iteration=3000, population=9)
        binding = dict(split_sha256=quality.SPLIT_SHA, model={"images.bin": "test"},
                       renderer_sha256=quality.ENGINE_SHA, resolved_options={"iterations": 4000})

        def load(data, *, map_location, weights_only):
            self.assertEqual(data.read(), content)
            self.assertEqual(map_location, "cpu")
            self.assertTrue(weights_only)
            return dict(schema=1, iteration=3000, optimizer={}, binding=binding,
                        arrays={"_triangles_points": SimpleNamespace(shape=(9, 3, 3))})

        fake = SimpleNamespace(load=load)
        state = quality.load_checkpoint(fake, (path, side), binding["model"])
        self.assertEqual(state["iteration"], 3000)
        with patch.object(fake, "load", side_effect=AssertionError):
            with self.assertRaisesRegex(ValueError, "Checkpoint bytes"):
                quality.load_checkpoint(fake, (path, side | {"sha256": "a" * 64}), binding["model"])
        binding["resolved_options"]["iterations"] = 3000
        with self.assertRaisesRegex(ValueError, "nominal 4000"):
            quality.load_checkpoint(fake, (path, side), binding["model"])

    def test_frozen_training_inventory_ignores_external_source_path(self):
        split = quality.document(quality.physical(quality.SPLIT), quality.SPLIT_SHA)
        split["source"] = "/do-not-open"
        training = quality.train_inventory(split)
        self.assertTrue(set(quality.VIEWS) <= training.keys())
        first = next(row for row in split["images"] if row["name"] == quality.VIEWS[0])
        first["split"] = "final"
        with self.assertRaisesRegex(ValueError, "training split"):
            quality.train_inventory(split)

    def test_actual_project_image_bytes_and_pinned_runtime(self):
        train = quality.train_inventory(quality.document(quality.physical(quality.SPLIT), quality.SPLIT_SHA))
        image_root = quality.physical(quality.DATASET / "images_2", directory=True)
        self.assertEqual(set(quality.runtime_pins()), set(quality.RUNTIME))
        for name in quality.VIEWS:
            self.assertEqual(quality.digest(quality.physical(image_root / name, inside=image_root)), train[name])


if __name__ == "__main__":
    unittest.main()
