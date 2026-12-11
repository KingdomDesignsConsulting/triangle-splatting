"""CPU contract tests using synthetic receipts and the real validation logic."""
from contextlib import ExitStack
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import validate_campaign as validator


class CampaignTest(unittest.TestCase):
    def setUp(self):
        self.experiment = Path(__file__).resolve().parent
        self.campaign = self.experiment / "campaign-example-001"
        self.folder = self.campaign / "run-a"
        self.start = datetime(2026, 12, 10, tzinfo=timezone.utc)
        self.files = {}
        protocol = dict(resume_sha256="a" * 64, until=1550,
                        binding=dict(split_sha256="b" * 64, renderer_sha256="c" * 64))
        self.save(self.folder / "protocol.json", protocol)
        inputs = dict(checkpoint="a" * 64, split="b" * 64, original_engine="c" * 64,
                      training_protocol=self.sha(self.folder / "protocol.json"),
                      simd_candidate="d" * 64, runner="e" * 64)
        steps = [dict(iteration=i, camera="dev", population=180268, structural_events=[],
                      pending_count=1530-i if i <= 1530 else 1785-i,
                      pending_sha256="f" * 64, refilled=i == 1531,
                      loop_flags={"new_round": 0, "removed_them": 0, "has_densified": 1})
                 for i in range(1501, 1551)]
        self.put("steps_complete.json", [
            dict(step, loss=0.02, loss_components={"image": 0.02},
                 adam_steps={k: step["iteration"] - 1 for k in validator.GROUPS},
                 gradient={k: {"rms": .01, "max_abs": .03} for k in validator.GROUPS})
            for step in steps])
        self.files[self.folder / "step_diagnostics.json"] = self.files[self.folder / "steps_complete.json"]
        self.put("gpu_slow_gate.json", self.gate(0, 30, [8, 8, 8, 8]))
        self.put("gpu_gate.json", self.gate(92, 1, [62, 9, 9, 9, 9, 9, 9, 9, 9]))
        self.put("restore_exact.json", dict(status="PASS", tensors_exact=35, iteration=1500))
        self.files[self.folder / "resume_1550.pt"] = b"synthetic checkpoint bytes"
        self.put("resume_1550.json", dict(
            iteration=1550, resumable=True, population=180268,
            sha256=self.sha(self.folder / "resume_1550.pt"), bytes=26))
        self.put("summary.json", dict(status="PASS", final_iteration=1550, steps=50,
                                     population=180268))
        self.manifest = dict(schema=1, experiment_id="TS-T305", campaign_id=self.campaign.name,
                             frozen_utc=self.utc(0), inputs=inputs, steps=steps,
                             loss_components=["image"], runs=[dict(id="run-a", arm="original"),
                                                            dict(id="run-b", arm="simd")])
        self.save(self.campaign / "campaign.json", self.manifest)
        self.expected_sha = self.sha(self.campaign / "campaign.json")
        self.receipt = dict(campaign_sha256=self.expected_sha, run_id="run-a", arm="original",
                            inputs=inputs, started_utc=self.utc(91), finished_utc=self.utc(103),
                            builder_sha256=inputs["original_engine"], slow_gate_checked_utc=self.utc(92))
        self.seal()
        self.second = self.campaign / "run-b"
        for path, data in list(self.files.items()):
            if path.parent == self.folder:
                self.files[self.second / path.name] = data
        fast = self.second / "gpu_gate.json"
        self.save(fast, self.gate(393, 1, [8] * 8))
        receipt = dict(self.receipt, run_id="run-b", arm="simd", started_utc=self.utc(388),
                       finished_utc=self.utc(403), builder_sha256=inputs["simd_candidate"],
                       slow_gate_checked_utc=self.utc(389),
                       sha256=dict(self.receipt["sha256"], **{"gpu_gate.json": self.sha(fast)}))
        self.save(self.second / "receipt.json", receipt)
        stack = self.enterContext(ExitStack())
        stack.enter_context(patch.object(validator, "checked_path", side_effect=self.check))
        stack.enter_context(patch.object(Path, "read_bytes", lambda path: self.files[path]))
        stack.enter_context(patch.object(validator, "digest", side_effect=self.sha))
        original_stat = Path.stat
        stack.enter_context(patch.object(Path, "stat", lambda path, **kw:
            SimpleNamespace(st_size=len(self.files[path]))
            if path in self.files else original_stat(path, **kw)))

    def check(self, path, *, directory=False):
        if path in self.files or (directory and path in (self.campaign, self.folder, self.second)):
            return path
        raise FileNotFoundError(path.name)

    def utc(self, offset):
        return (self.start + timedelta(seconds=offset)).isoformat()

    def gate(self, start, spacing, values):
        return dict(method=validator.IOREG, passed=True, samples=[
            dict(utc=self.utc(start + i * spacing), percent=value)
            for i, value in enumerate(values)])

    def sha(self, path):
        return hashlib.sha256(self.files[path]).hexdigest()

    def save(self, path, data):
        self.files[path] = json.dumps(data).encode()

    def put(self, name, data):
        self.save(self.folder / name, data)

    def seal(self):
        self.receipt["sha256"] = {
            path.name: self.sha(path) for path in self.files if path.parent == self.folder
            and path.name != "receipt.json"
        }
        self.put("receipt.json", self.receipt)

    def validate(self, sha=None):
        return validator.validate_campaign(self.campaign, sha or self.expected_sha, self.experiment)

    def test_accepts_fresh_receipt_with_initial_busy_reading(self):
        result = self.validate()
        self.assertEqual([run["arm"] for run in result["runs"]], ["original", "simd"])
        self.assertEqual(result["runs"][0]["checkpoint"], "run-a/resume_1550.pt")

    def test_rejects_stale_receipt(self):
        self.receipt["campaign_sha256"] = "f" * 64
        self.seal()
        with self.assertRaisesRegex(ValueError, "Run receipt does not bind"):
            self.validate()

    def test_rejects_wrong_builder(self):
        self.receipt["builder_sha256"] = "d" * 64
        self.seal()
        with self.assertRaisesRegex(ValueError, "Run receipt does not bind"):
            self.validate()

    def test_rejects_gate_that_missed_earlier_calm_streak(self):
        self.put("gpu_gate.json", self.gate(92, 1, [8] * 9))
        self.seal()
        with self.assertRaisesRegex(ValueError, "first calm streak"):
            self.validate()

    def test_rejects_changed_artifact(self):
        self.files[self.folder / "resume_1550.pt"] = b"unbound payload"
        with self.assertRaisesRegex(ValueError, "artifact hash mismatch"):
            self.validate()

    def test_rejects_gpu_gate_missing_eighth_calm_reading(self):
        self.put("gpu_gate.json", self.gate(92, 1, [2] * 7 + [30]))
        self.seal()
        with self.assertRaisesRegex(ValueError, "GPU gate exceeded"):
            self.validate()

    def test_rejects_population_or_topology_change(self):
        rows = json.loads(self.files[self.folder / "step_diagnostics.json"])
        rows[2]["structural_events"] = ["prune"]
        self.put("step_diagnostics.json", rows)
        self.seal()
        with self.assertRaisesRegex(ValueError, "structural event mismatch"):
            self.validate()

    def test_rejects_wrong_live_refill(self):
        rows = json.loads(self.files[self.folder / "step_diagnostics.json"])
        rows[30]["pending_sha256"] = "0" * 64
        self.put("step_diagnostics.json", rows)
        self.seal()
        with self.assertRaisesRegex(ValueError, "structural event mismatch"):
            self.validate()

    def test_rejects_wrong_frozen_manifest_hash(self):
        with self.assertRaisesRegex(ValueError, "manifest hash mismatch"):
            self.validate("0" * 64)

    def test_rejects_missing_gradient_metrics(self):
        rows = json.loads(self.files[self.folder / "step_diagnostics.json"])
        rows[5]["gradient"].pop("mask")
        self.put("step_diagnostics.json", rows)
        self.seal()
        with self.assertRaisesRegex(ValueError, "gradient evidence"):
            self.validate()


if __name__ == "__main__":
    unittest.main()
