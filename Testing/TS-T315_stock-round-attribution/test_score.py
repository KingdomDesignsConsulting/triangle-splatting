"""CPU checks for the TS-T315 scorer, using only development evidence."""
import copy
import unittest

import numpy as np

import score


class Scoring(unittest.TestCase):
    def test_floor_and_recovery(self):
        row = dict(zip(score.SAMPLES, [-.25, -.26, -.25, -.27, 0.0], strict=True))
        decision = score.classify(row)
        self.assertEqual(decision["first_miss"], "3315")
        self.assertEqual(decision["recoveries"], ["3570", "pre_4000"])
        self.assertFalse(decision["endpoint_reproduced"])
        row["pre_4000"] = -.251
        self.assertTrue(score.classify(row)["endpoint_reproduced"])

    def test_receipt(self):
        data = dict(experiment_id="TS-T315", status="PASS", role="continuous", run="continuous-train-01")
        score.bind(data, "continuous", data["run"])
        for field, value in dict(experiment_id="TS-T309", status="INCOMPLETE",
                                 role="resumed", run="continuous-train-02").items():
            with self.assertRaises(ValueError):
                score.bind(data | {field: value}, "continuous", data["run"])

    def test_historical_comparison(self):
        refill, prune, audit = score.dependencies()
        _, old, images, *_ = refill.prepare(prune, audit)
        folder = refill.EXPERIMENT / "diagnostic-attempt-01/evaluation"
        new = audit.document(folder / "evaluation.json", score.REFERENCE)
        pixels = folder / "DSCF5566-step3061-float32.npz"
        self.assertEqual(audit.digest(pixels), new["spatial_rgb_sha256"])
        with np.load(pixels, allow_pickle=False) as mid:
            for role in prune.ROLES:
                refs = {"3000": old["checkpoints"][prune.BASELINE], "3061": new["checkpoints"][role]}
                # Synthetic round repeats permit checking the historical total without new renders.
                results = dict.fromkeys(score.SAMPLES, refs["3061"]) | refs
                rgb = dict.fromkeys(score.SAMPLES, mid[role]) | {"3000": images[prune.BASELINE],
                                                               "target": mid["target"]}
                for label in ("pre_4000", "post_4000"):
                    results[label] = old["checkpoints"][role + "_pre_4000"]
                    rgb[label] = images[role + "_pre_4000"]
                read = score.compare(audit, prune, results, rgb, refs, images["target"])
                self.assertEqual(read["primary"]["first_miss"], "pre_4000")
                phase = read["comparisons"]["pre_4000"]["adjacent"]
                self.assertEqual(phase["comparison"]["delta_direction"], "pre_4000 minus 3825")
                expected = new["lineages"][role]["spatial_attribution"]["full_frame_mse_delta"]
                self.assertAlmostEqual(phase["mse_delta"], expected["step_3061_to_4000_pre_prune"], 12)
                wrong = copy.deepcopy(refs)
                wrong["3061"]["per_camera"][prune.ELIGIBLE]["psnr"] += .002
                with self.assertRaisesRegex(ValueError, "Reference mismatch"):
                    score.compare(audit, prune, results, rgb, wrong, images["target"])
                with self.assertRaisesRegex(ValueError, "target"):
                    score.compare(audit, prune, results, rgb, refs, images["target"] + 1)


if __name__ == "__main__":
    unittest.main()
