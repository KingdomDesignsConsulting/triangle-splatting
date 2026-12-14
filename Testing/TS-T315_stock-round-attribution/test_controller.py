"""CPU-only controller checks and optional loader rehearsal, via Testing/run.py."""
import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone, timedelta
from pathlib import Path
from unittest.mock import patch

import controller as c


class Checks(unittest.TestCase):
    def setUp(self):
        base = c.physical(c.EXP / "quality-20261214")
        self.tmp = tempfile.TemporaryDirectory(dir=base)
        self.addCleanup(self.tmp.cleanup)
        self.run = Path(self.tmp.name) / "continuous-train-01"
        self.run.mkdir()
        self.path = self.run / "training-receipt.json"

    def test_alias(self):
        link = self.run / "alias"
        link.symlink_to(self.run)
        with self.assertRaises(ValueError):
            c.physical(link)

    def test_confined(self):
        for bad in ("../continuous-train-01", "resumed-train-01", "continuous-score-01"):
            with self.assertRaises(ValueError):
                c.directory("continuous", "train", bad)

    def invalid_receipt(self, **changes):
        data = dict(experiment_id="TS-T315", run=self.run.name, status="PASS", role="continuous",
                    source_sha256=c.STATES["continuous"], protocol_sha256=c.PINS[c.HERE / "PROTOCOL.md"],
                    reference_trace_sha256=c.TRACES["continuous"], files_sha256={})
        c.write(self.path, data | changes)
        with self.assertRaisesRegex(ValueError, "Wrong training receipt identity" if changes else "Missing"):
            c.receipt(self.run, "continuous", c.sha(self.path))

    def test_id(self):
        self.invalid_receipt(experiment_id="TS-T309")

    def test_role(self):
        self.invalid_receipt(role="resumed")

    def test_wrong_state(self):
        self.invalid_receipt(source_sha256=c.STATES["resumed"])

    def test_missing(self):
        self.invalid_receipt()

    def test_stale(self):
        now = datetime.now(timezone.utc)
        rows = [{"utc": (now-timedelta(seconds=i)).isoformat(), "percent": 20}
                for i in [91, 61, 31, 1]]
        calm = {"status": "CALM", "samples": rows, "policy": "gpu-utilization-only-lt35-20261214"}
        c.calm_check(calm, now)
        with self.assertRaises(ValueError):
            c.calm_check(calm, now+timedelta(seconds=301))

    def test_gpu_only(self):
        readiness = c.module(c.HERE / "gpu_readiness.py")
        now = datetime.now(timezone.utc)
        rows = [{"utc": (now-timedelta(seconds=i)).isoformat(), "percent": 34}
                for i in [91, 61, 31, 1]]
        data = dict(samples=rows, status="CALM", policy=readiness.POLICY)
        c.calm_check(data, now)
        for bad in (data | {"policy": "unknown"}, data | {"samples": rows[:3]},
                    data | {"samples": [*rows[:3], rows[-1] | {"percent": 35}]}):
            with self.assertRaises(ValueError):
                c.calm_check(bad, now)

    def test_live_gate_receipt(self):
        now = datetime.now(timezone.utc)
        policy = c.module(c.HERE / "gpu_readiness.py").POLICY
        slow = self.run / "gpu_slow_gate.json"
        c.write(slow, dict(policy=policy, status="CALM", samples=[
            dict(utc=(now-timedelta(seconds=n)).isoformat(), percent=34) for n in [91, 61, 31, 1]]))
        c.write(self.run / "completion.json", dict(status="PASSED"))
        fast = self.run / "gpu_gate.json"
        rows = [dict(utc=(now+timedelta(seconds=n)).isoformat(), percent=34) for n in range(8)]
        data = dict(policy=policy, passed=True, samples=rows)
        c.write(fast, data)
        c.gates(self.run, slow)
        rows[-1]["percent"] = 35
        fast.write_text(json.dumps(data))
        with self.assertRaises(ValueError):
            c.gates(self.run, slow)

    def test_gate_and_trace(self):
        for role in c.STATES:
            history = c.reference(role)
            c.validate_trace(history, history)
            with self.assertRaises(ValueError):
                c.validate_trace(history[:-1], history)
            bad = [history[0] | {"camera": "wrong"}, *history[1:]]
            with self.assertRaises(ValueError):
                c.validate_trace(bad, history)
            arm = c.CAMPAIGN / f"extend-{role}-attempt-01"
            c.gates(arm, arm / "gpu_slow_gate.json")
            self.assertEqual(sum("mps_driver_bytes" in r for r in history), 10)

    def test_adam(self):
        import torch
        from types import SimpleNamespace
        calls = []
        def training(iteration):
            triangles = SimpleNamespace(optimizer=torch.optim.Adam([torch.tensor([1.], requires_grad=True)]))
            viewpoint_cam = SimpleNamespace(image_name="DSCF5771")
            triangles.optimizer.step()
        observer = c.observe_adam(torch, calls, c.reference("continuous"))
        with patch.object(torch.optim.Adam, "step", observer):
            training(3062)
            self.assertEqual(calls, [3062])
            with self.assertRaisesRegex(ValueError, "Unexpected Adam"):
                training(4000)

    def test_no_review(self):
        with self.assertRaises(ValueError):
            c.check_review(None, None)


def rehearsal():
    # Stop immediately at the fully resolved binding check. No device work or gate call.
    class Boundary(Exception):
        pass
    def stop(*_):
        raise Boundary
    role = "continuous"
    binding = c.preflight(role)
    run = c.physical(c.EXP / "quality-20261214") / ("rehearsal-" + os.urandom(5).hex())
    run.mkdir()
    (run / "cache").mkdir()
    calm = run / "unused.json"
    c.write(calm, {})
    original = c.module
    def controlled_loader(path):
        obj = original(path)
        if path == c.BASE / "horizon.py":
            successor = obj.successor_main
            def runner(legacy, nominal):
                fn = successor(legacy, nominal)
                import monitor
                if fn.__globals__["qualified_gpu"] is not monitor.qualified_gpu:
                    raise AssertionError("Trainer did not import the updated gate")
                fn.__globals__["qualified_gpu"] = stop
                return fn
            obj.successor_main = runner
        return obj
    with patch.object(c, "module", controlled_loader):
        try:
            c.train(run, role, calm)
        except Boundary:
            protocol = c.read(run / "training/protocol.json")
            c.require(protocol["binding"] == binding and protocol["checkpoint_steps"] == c.STEPS,
                      "Unmatched runtime protocol")
            print(json.dumps({"loader": "PASS", "stop": "before GPU gate", "attempt": run.name}))
        else:
            raise AssertionError("Expected loader stop")


if __name__ == "__main__":
    if sys.argv[1:] == ["--rehearse"]:
        rehearsal()
    else:
        unittest.main()
