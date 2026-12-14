# TS-T326 · Explicit CPU recovery and Metal redraw

December 14, 2026 Pacific. PASS for [separate CLI invocations](PROTOCOL.md) on Apple M4. The test host differed only by the selector and seven controlled fault substitutions. Use the unmodified TS-T325 executable and offline shader as controls. Four CPU checks matched before GPU authorization. The lead verified 48 pinned files, reviewed the substitutions and checked all 35 recorded calls.

[Compact build and execution evidence](offline-01-compact.json)

| Case | Count | Observation |
|---|---:|---|
| Original and probe forced unavailable | 2 | Explicit Metal unavailability |
| Geometry and output allocation | 2 | Buffer failure |
| Queue, command buffer and encoder | 3 | Command creation failure |
| Simulated failed completion | 1 | Command error with no diagnostic after real successful completion |
| Null readback | 1 | Missing readback |

Each failed with exit code 1, expected diagnostic and zero stdout. Each subsequent explicit CPU invocation and fresh offline draw matched its own pre-fault raw bytes, including backend and trace. The eight before and after controls and 18 recovery calls used the same visible one-pixel packet. No automatic fallback. The test simulates host branches without triggering real allocation pressure or driver errors. In-process recovery, cancellation, large workloads and production entry points remain unqualified.

Recorded private invocation under confined caches after build and checks

```sh
p=Testing/TS-T326_metal-failure-rollback
export TS326_PIN=316e9de7885cc068ecd88d3a6f9752fe44731acd3ec80b0a8861b33de13e58df
export TS326_PREFLIGHT=e1ffd576eaeaae501cfb5d94c8e13901abc65049ec98d57921d0d81644aafff8
export TS325_RUN=offline-01
export TS325_SUMMARY=05e29a3641c441a6229b826101f2493b9ea930fd001347d36c010312c3b76fe7
python -B Testing/run.py "$p/operator/controller326.py" offline --run offline-01
```

Summary SHA-256 5f13b4ab26e86cad824b5d8dd844ed4a2f1feafcf6df496d15c199b59eba418e.
