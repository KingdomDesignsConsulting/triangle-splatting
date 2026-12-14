"""Exercise the GPU-only spaced sampler without polling a device."""
from pathlib import Path
from types import SimpleNamespace
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

import gpu_readiness as gate


class Readiness(unittest.TestCase):
    def check_windows(self, values, budget):
        clock = [0]
        def advance(seconds):
            clock[0] += seconds
        def sample():
            return dict(percent=next(values), utc=clock[0])
        def emit(path, data):
            path.write_text(json.dumps(data))
        modules = dict(monitor=SimpleNamespace(sample=sample), run_common=SimpleNamespace(atomic_json=emit))
        root = Path.cwd() / "Testing/TS-T315_stock-round-attribution"
        with tempfile.TemporaryDirectory(dir=root) as folder, patch.dict(sys.modules, modules),                 patch.object(gate, "time", SimpleNamespace(time=lambda: clock[0], sleep=advance)):
            run = Path(folder)
            (run / "calm").mkdir()
            out = gate.observe(run, budget, "test", 0)
            return json.loads(out.read_text())

    def test_boundary(self):
        result = self.check_windows(iter([0, 2, 12, 35, 34, 30, 0, 1]), 500)
        self.assertEqual(result["policy"], gate.POLICY)
        self.assertEqual([row["utc"] for row in result["samples"]], [135, 165, 195, 225])
        self.assertEqual(result["status"], "CALM")

    def test_timeout(self):
        with self.assertRaises(TimeoutError):
            self.check_windows(iter([35, 35, 100]), 200)


    def test_immediate(self):
        from datetime import datetime, timedelta, timezone
        now = datetime.now(timezone.utc)
        values = iter([34] * 7 + [35] + [30] * 8)
        samples = [dict(utc=(now - timedelta(seconds=i)).isoformat(), percent=34)
                   for i in [91, 61, 31, 1]]
        records = {}
        def emit(path, data):
            records[path.name] = data
        def sample():
            return dict(utc=now.isoformat(), percent=next(values))
        monitor = SimpleNamespace(sample=sample, now=lambda: now, Deferred=RuntimeError)
        source = SimpleNamespace(read_bytes=lambda: json.dumps(
            dict(policy=gate.POLICY, status="CALM", samples=samples)))
        with patch.dict(sys.modules, dict(monitor=monitor, run_common=SimpleNamespace(atomic_json=emit))), \
                patch.object(gate, "time", SimpleNamespace(sleep=lambda _: None)):
            self.assertEqual(len(gate.qualified_gpu(Path("."), source)), 16)
            self.assertTrue(records["gpu_gate.json"]["passed"])
            values = iter([35] * 40)
            with self.assertRaisesRegex(RuntimeError, "settle"):
                gate.qualified_gpu(Path("."), source)
            self.assertFalse(records["gpu_gate.json"]["passed"])
            samples[-1]["percent"] = 35
            with self.assertRaisesRegex(RuntimeError, "invalid"):
                gate.qualified_gpu(Path("."), source)


if __name__ == "__main__":
    unittest.main()
