"""Spaced GPU-only check for TS-T315–317, per owner direction 2026-12-14."""
import time

POLICY = "gpu-utilization-only-lt35-20261214"


def observe(run, deadline, stem, reserve):
    from monitor import sample
    from run_common import atomic_json

    window = 0
    while time.time() + 100 + reserve < deadline:
        window += 1
        rows = []
        for index in range(4):
            if index:
                time.sleep(30)
            rows.append(sample())
            if not 0 <= rows[-1]["percent"] < 35:
                break
        calm = len(rows) == 4 and all(0 <= row["percent"] < 35 for row in rows)
        evidence = run / "calm" / f"{stem}-window-{window:03d}.json"
        if evidence.exists() or evidence.is_symlink():
            raise FileExistsError(evidence)
        status = "CALM" if calm else "DEFERRED"
        atomic_json(evidence, dict(policy=POLICY, status=status, samples=rows))
        print(stem, status, [row["percent"] for row in rows], flush=True)
        if calm:
            return evidence
        time.sleep(45)
    raise TimeoutError("No usable GPU window remains before the campaign deadline")


def qualified_gpu(output, stability):
    """Verify freshness and require eight consecutive one-second readings below 35%."""
    from datetime import datetime
    import json
    from monitor import Deferred, sample, now
    from run_common import atomic_json

    data = json.loads(stability.read_bytes())
    rows = data["samples"]
    stamps = [datetime.fromisoformat(row["utc"]) for row in rows]
    if (data.get("policy") != POLICY or data["status"] != "CALM" or len(rows) != 4
            or any(not 0 <= row["percent"] < 35 for row in rows)
            or any((b-a).total_seconds() < 30 for a, b in zip(stamps, stamps[1:]))
            or not 0 <= (now()-stamps[-1]).total_seconds() <= 300):
        raise Deferred("Expired or invalid GPU readiness")
    atomic_json(output / "gpu_slow_gate.json", data)
    series = []
    streak = 0
    for index in range(40):
        if index:
            time.sleep(1)
        try:
            row = sample()
        except RuntimeError as error:
            raise Deferred("Cannot verify GPU utilization") from error
        series.append(row)
        streak = streak + 1 if 0 <= row["percent"] < 35 else 0
        if streak == 8:
            break
    atomic_json(output / "gpu_gate.json", dict(method="ioreg AGXAccelerator Device Utilization %",
                                              policy=POLICY, samples=series, passed=streak == 8))
    if streak < 8:
        raise Deferred("GPU utilization did not settle below 35%")
    print("GPU gate passed", [row["percent"] for row in series], flush=True)
    return series


def install():
    """Scope to the calling experiment process. Historical monitor files stay intact."""
    import monitor
    monitor.qualified_gpu = qualified_gpu
