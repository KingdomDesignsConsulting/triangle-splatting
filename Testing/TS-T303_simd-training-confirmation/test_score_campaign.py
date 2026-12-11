"""Prospective PSNR rule tests. Synthetic data only."""
from decimal import Decimal
import unittest

from score_campaign import expected_order, score_campaign


SCHEDULE = ("PVS", "PSV", "VPS", "VSP", "SPV", "SVP") * 2 + ("PVS", "PSV", "VPS", "SVP")
CAMERAS = ("cam-1", "cam-2", "cam-3")


def fixture(deltas):
    blocks, validated, evaluation = [], [], []
    for number, (order, delta) in enumerate(zip(SCHEDULE, deltas, strict=True), 1):
        ids = {letter: f"run-{number}-{letter.lower()}" for letter in order}
        psnr = dict(zip(CAMERAS, (Decimal("25") + Decimal(v) / 1000 for v in delta), strict=True))
        blocks.append(dict(primary=ids["P"], variability=ids["V"], candidate=ids["S"],
                           run_order=[ids[letter] for letter in order]))
        for letter in order:
            run_id = ids[letter]
            arm = "simd" if letter == "S" else "original"
            validated.append(dict(id=run_id, arm=arm, sha256=f"{run_id}-artifact"))
            evaluation.append(dict(id=run_id, checkpoint_sha256=f"{run_id}-artifact",
                                   psnr_db=psnr if letter == "S" else dict.fromkeys(CAMERAS, 25)))
    contract = dict(development_cameras=CAMERAS, blocks=blocks, evaluator_sha256="evaluator",
                    camera_manifest_sha256="cameras")
    validation = dict(campaign_sha256="campaign", runs=validated)
    receipt = dict(campaign_sha256="campaign", original_engine_sha256="engine",
                   evaluator_sha256="evaluator", camera_manifest_sha256="cameras", runs=evaluation)
    return contract, validation, receipt, "engine"


class ScreenTest(unittest.TestCase):
    def test_twelve_wins_pass_and_eleven_fail(self):
        for count in (11, 12):
            trials = [(-9, -10, -10)] * count + [(-10, -10, -10)] * (16 - count)
            result = score_campaign(*fixture(trials))
            self.assertEqual(result["wins"], count)
            self.assertEqual(result["passes_screen"], count == 12)

    def test_exact_mean_margin_is_a_loss(self):
        result = score_campaign(*fixture([(-9, -10, -11)] * 16))
        self.assertEqual(result["wins"], 0)

    def test_exact_camera_floor_passes_and_below_fails(self):
        for worst in (-50, -51):
            trials = [(0, 0, 0)] * 15 + [(worst, 25, 26)]
            result = score_campaign(*fixture(trials))
            self.assertEqual(result["wins"], 16)
            self.assertEqual(result["passes_screen"], worst == -50)

    def test_incomplete_block_set_fails(self):
        with self.assertRaisesRegex(ValueError, "16 complete blocks"):
            expected_order([])

    def test_rejects_substituted_checkpoint(self):
        args = fixture([(0, 0, 0)] * 16)
        args[2]["runs"][0]["checkpoint_sha256"] = "old"
        with self.assertRaisesRegex(ValueError, "Evaluated checkpoint differs"):
            score_campaign(*args)

    def test_rejects_camera_omission(self):
        args = fixture([(0, 0, 0)] * 16)
        args[2]["runs"][0]["psnr_db"].pop("cam-1")
        with self.assertRaisesRegex(ValueError, "camera set differs"):
            score_campaign(*args)


if __name__ == "__main__":
    unittest.main()
