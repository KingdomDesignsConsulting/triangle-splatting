"""Contract and boundary tests for the TS-T307 practical score."""

from copy import deepcopy
from decimal import Decimal
import json
import unittest

from score_campaign import BLOCK_IDS, CAMERAS, ROLES, distinct_keys, score_campaign


def fixture():
    bases = (Decimal("26"), Decimal("27"), Decimal("28"))
    return [
        {
            "block": name,
            "runs": {
                role: {
                    "checkpoint_sha256": f"{4 * idx + arm + 1:064x}",
                    "psnr_db": {
                        cam: base + Decimal(arm) / 1000
                        for cam, base in zip(CAMERAS, bases, strict=True)
                    },
                }
                for arm, role in enumerate(ROLES)
            },
        }
        for idx, name in enumerate(BLOCK_IDS)
    ]


class ScoreCampaignTest(unittest.TestCase):
    def test_all_original_and_atomic_contrasts(self):
        result = score_campaign(fixture())
        self.assertEqual(result["passing_blocks"], 3)
        self.assertTrue(result["passes_screen"])
        self.assertEqual(result["legacy_repeat_abs_camera_delta_range"],
                         {"min_db": "0.001", "max_db": "0.001"})
        row = result["blocks"][0]
        self.assertEqual(len(row["comparisons"]), 6)
        self.assertEqual(row["comparisons"]["atomic-resumed_vs_continuous"]["mean_delta_db"], "0.003")
        self.assertEqual(row["comparisons"]["atomic-resumed_vs_legacy-a"]["mean_delta_db"], "0.002")
        self.assertEqual(row["comparisons"]["atomic-resumed_vs_legacy-b"]["mean_delta_db"], "0.001")

    def test_mean_margin_is_strict_and_camera_floor_inclusive(self):
        blocks = fixture()
        runs = blocks[0]["runs"]
        runs["atomic-resumed"]["psnr_db"] = {
            cam: value - Decimal("0.01") for cam, value in runs["continuous"]["psnr_db"].items()
        }
        result = score_campaign(blocks)
        self.assertFalse(result["blocks"][0]["mean_pass"])
        self.assertFalse(result["passes_screen"])
        runs["atomic-resumed"]["psnr_db"] = {"DSCF5592": Decimal("25.95"),
                                             "DSCF5750": Decimal("27.02"),
                                             "DSCF5828": Decimal("28.02")}
        self.assertTrue(score_campaign(blocks)["blocks"][0]["passes_screen"])
        runs["atomic-resumed"]["psnr_db"]["DSCF5592"] -= Decimal("0.000000001")
        self.assertFalse(score_campaign(blocks)["blocks"][0]["camera_floor_pass"])

    def test_rejects_missing_or_duplicate_blocks_and_roles(self):
        blocks = fixture()
        with self.assertRaisesRegex(ValueError, "three complete blocks"):
            score_campaign(blocks[:2])
        duplicate = deepcopy(blocks)
        duplicate[1]["block"] = duplicate[0]["block"]
        with self.assertRaisesRegex(ValueError, "Expected block block-02"):
            score_campaign(duplicate)
        del blocks[2]["runs"]["legacy-b"]
        with self.assertRaisesRegex(ValueError, "Wrong run roles"):
            score_campaign(blocks)

    def test_rejects_malformed_identity_or_camera(self):
        blocks = fixture()
        arm = blocks[0]["runs"]["atomic-resumed"]
        arm["checkpoint_sha256"] = "A" * 64
        with self.assertRaisesRegex(ValueError, "Invalid checkpoint SHA-256"):
            score_campaign(blocks)
        arm["checkpoint_sha256"] = "a" * 64
        del arm["psnr_db"][CAMERAS[1]]
        arm["psnr_db"]["another"] = 10
        with self.assertRaisesRegex(ValueError, "Wrong development cameras"):
            score_campaign(blocks)

    def test_rejects_nonfinite_boolean_or_string_scores(self):
        blocks = fixture()
        scores = blocks[0]["runs"]["legacy-a"]["psnr_db"]
        for bad in (Decimal("NaN"), float("inf"), True, "28.4"):
            with self.subTest(bad=bad):
                scores[CAMERAS[0]] = bad
                with self.assertRaisesRegex(ValueError, "Nonfinite or nonnumeric"):
                    score_campaign(blocks)

    def test_duplicate_json_key_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Duplicate JSON key: blocks"):
            json.loads('{"blocks":[],"blocks":[]}', object_pairs_hook=distinct_keys)

    def test_identical_checkpoint_content_is_valid(self):
        blocks = fixture()
        runs = blocks[0]["runs"]
        runs["atomic-resumed"] = deepcopy(runs["legacy-a"])
        self.assertTrue(score_campaign(blocks)["passes_screen"])


if __name__ == "__main__":
    unittest.main()
