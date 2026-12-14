# TS-T324 · Prepared inference scene

December 14, 2026 Pacific. Apple M4. [Frozen design](PROTOCOL.md). The unprepared control U uses the TS-T321 C stack. P moves only camera-independent geometry, attributes and packed features into a versioned inference scene. Both recompute each camera. No training, presentation or final views.

## Correctness

Parity PASS. Independent readback confirmed all 144 returned tensor pairs across 12 cases and 48 motion captures, 72 optimized calls and no fallback. All seven native outputs matched. The checks include sampled traces, synthetic color tests, builder cases, capacity fallback and guard tests. Retain only for sealed models. External unversioned writes are outside the contract. Retained storage was 61,925,696 bytes. Parity summary SHA-256 3883aa20374959ee9a7706611712b140da93b81068e0ee34913ce188b2e33ad9 and review ac2930ff52d1a9e2c35665db39a6ddbbf9c30270f0d9535d14d116ca09ea5bf1.

## Sustained synchronized draws

Each 300-frame arm follows 12 warmups. First 100 frames are nested. Order U1, P1, P2, U2. Each row gives median and linear p95 in ms, plus counts at or below the three budgets. No discarded draws.

### small-01 · PASS

| Arm | Frames | Median | p95 | 50 ms | 33.33 ms | 16.67 ms |
|---|---:|---:|---:|---:|---:|---:|
| U1 | 100 | 26.88 | 27.723 | 100 | 100 | 0 |
| U1 | 300 | 27.024 | 28.104 | 300 | 300 | 0 |
| P1 | 100 | 24.909 | 26.092 | 100 | 100 | 0 |
| P1 | 300 | 24.967 | 25.989 | 300 | 300 | 0 |
| P2 | 100 | 24.77 | 25.792 | 100 | 100 | 0 |
| P2 | 300 | 24.752 | 25.838 | 300 | 300 | 0 |
| U2 | 100 | 26.917 | 28.249 | 100 | 100 | 0 |
| U2 | 300 | 27.171 | 28.461 | 300 | 300 | 0 |

100 frames, paired median reductions in block order 7.33% (pass) and 7.98% (pass).

300 frames, paired median reductions in block order 7.61% (pass) and 8.9% (pass).

Setup 59.444 ms. Setup memory PASS. Charging once, prepared mean ms versus control and estimated crossover in frames follow.

| Frames | P including setup | U | Crossover |
|---|---:|---:|---:|
| 100 | 25.736 | 26.943 | 34 |
| 300 | 25.259 | 27.128 | 29 |
| 600 | 25.072 | 27.201 | 27 |

Summary SHA-256 64d0f801112505258ee08e5823f54cb7f0b87191d6f4324580a5246405056259.

### motion-01 · PASS

| Arm | Frames | Median | p95 | 50 ms | 33.33 ms | 16.67 ms |
|---|---:|---:|---:|---:|---:|---:|
| U1 | 100 | 31.937 | 33.243 | 100 | 98 | 0 |
| U1 | 300 | 31.869 | 33.356 | 300 | 283 | 0 |
| P1 | 100 | 29.891 | 31.486 | 100 | 100 | 0 |
| P1 | 300 | 29.833 | 31.279 | 300 | 300 | 0 |
| P2 | 100 | 29.71 | 31.234 | 100 | 100 | 0 |
| P2 | 300 | 29.761 | 31.286 | 300 | 300 | 0 |
| U2 | 100 | 32.153 | 33.722 | 100 | 86 | 0 |
| U2 | 300 | 32.119 | 33.619 | 300 | 263 | 0 |

100 frames, paired median reductions in block order 6.4% (pass) and 7.6% (pass).

300 frames, paired median reductions in block order 6.39% (pass) and 7.34% (pass).

Setup 67.057 ms. Setup memory PASS. Charging once, prepared mean ms versus control and estimated crossover in frames follow.

| Frames | P including setup | U | Crossover |
|---|---:|---:|---:|
| 100 | 30.502 | 31.823 | 34 |
| 300 | 29.953 | 31.857 | 32 |
| 600 | 29.868 | 31.964 | 31 |

Summary SHA-256 450e166714d37d1f5176cf78db10e83554e92068ec6a99849badd489b1f18506.

## Decision

PASS for private prepared inference. The fixed 585×390 DSCF5811 view had zero misses at 33.33 ms in either arm. In the 780×520 six-pose sequence U missed 54 times, 47 on DSCF5697. P missed zero times, with worst frame 32.948 ms. No draw met 16.67 ms. With setup charged, first-100 mean gains were 4.48% fixed and 4.15% moving. The sustained median test excludes setup. Do not extrapolate to short sessions, continuous navigation or training.

Both timing phases added 61,926,144 idle tensor bytes and zero sampled driver growth during setup. After invalidation tensor and driver deltas returned to zero. RSS remained 18,186,240 and 30,244,864 bytes above pre-setup idle respectively. During motion sampled P peak RSS was 716,374,016 bytes vs U1 at 686,047,232. Sampled driver peak stayed at 1,140,686,848 bytes. Measure longer-session retention before broader use.

Each run directory contains a compact receipt with module identities, gate samples and parity or timing details. See [independent reviews](verify/). The lead recomputed statistics, comparisons, per-view misses and amortization and checked sampled tensors against parity. Earlier TS-T320 failure stands. No production default change.

Recorded invocations from the physical checkout with confined caches and triangle_splatting Python. Names are write-once.

```sh
p=Testing/TS-T324_prepared-inference-scene
python -B Testing/run.py "$p/run_prepared.py" parity --run parity-01
for phase in small motion
do
  python -B Testing/run.py "$p/run_prepared.py" "$phase" --run "$phase-01" \
    --parity-run parity-01 \
    --parity-sha256 3883aa20374959ee9a7706611712b140da93b81068e0ee34913ce188b2e33ad9 \
    --review-sha256 ac2930ff52d1a9e2c35665db39a6ddbbf9c30270f0d9535d14d116ca09ea5bf1
done
```
