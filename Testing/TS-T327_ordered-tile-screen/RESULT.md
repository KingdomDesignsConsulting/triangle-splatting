# TS-T327 · Conservative ordered tile screen

December 14, 2026 Pacific. PASS for [synthetic CPU selection](PROTOCOL.md) only. [Frozen identities](freeze-01/freeze.json) and [results](score-01/summary.json). Newly authored C++ with a separate NumPy dense oracle. No earlier kernels, real scenes or GPU execution. Keep private implementation local.

The builder rejects a rectangle only when the same signed edge is nonpositive at all four outer integer centers. Each separated rounded operation is monotone in each coordinate with fixed coefficient signs and finite intermediates. The bounded input envelope rejects invalid dimensions, excessive coordinates, degenerate area, short edges and nonfinite depth. Two passes count then emit depth and index ordered lists with checked offsets. Omitted records become skips when reconstructing the dense inside test.

Across 21 cases, dense checks compared 2,571,299 pixel and primitive pairs including 1,134,997 positives. Zero ordering or decision errors. Both sparse 780×520 builds for 276,454 small triangles emitted 961,927 references across 1,617 tiles with identical output hashes. Lists used 3,860,652 bytes plus 1,105,816 bytes for global order. At most 705 references in one tile. Candidate visits were 243,131,808 of 112,129,742,400 dense pairs (0.217%). Dense overflow required 8,388,996 entries and was rejected before allocating IDs against the 8,388,608 cap. The lead checked the code, duplicate output hashes, trace lengths, positive counts and visit arithmetic.

A sparse synthetic scene cannot predict actual frame time. Real projected geometry, Metal arithmetic, skip-inclusive compositing traces, image parity and dense fallback remain open. Preserve the existing standalone endpoint limits.

Recorded private commands in the physical checkout with triangle_splatting Python and confined caches

```sh
p=Testing/TS-T327_ordered-tile-screen
python -B Testing/run.py "$p/screen.py" freeze freeze-01
python -B Testing/run.py "$p/screen.py" score freeze-01 score-01 f44e3d34d29b74c0f18458aecec1415fc481814cea506db6907f58ad08268cfe
```

Summary SHA-256 b964dd5583e83a4ade90f4ae21e14e476dcdab20030412643e4bc7df24910b02.
