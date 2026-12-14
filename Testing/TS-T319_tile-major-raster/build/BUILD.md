# TS-T319 host build and mapping

December 14, 2026 Pacific. Research base 9adf19408b7b11d2f8b6ecb33d81543ecaccccfe. CPU preparation on the M4 host passed. Runtime shader compilation, hardware parity and timing require separate gated evidence.

The rebuilt control uses the exact production native source. The two setup files differ only by extension name. Each compiled Python 3.11 module contains its expected module initialization symbol and exact embedded Metal source. The production binary also contains the control library text. These byte checks leave hardware execution untested.

The candidate assigns a 256-thread group to each 16 by 16 tile. Lanes outside the image exit before buffer access. The row-major pixel address is retained. From the first range read through the last output store the shader is unchanged. The host checks input dimensions, population, tensor sizes, association capacity, device thread limit and 32-lane execution width before dispatch. The TS-T316 builder remains responsible for validated order, per-tile counts, ranges and fallback. The candidate has no internal alternate dispatch.

The CPU mapping model visited 2,464,294 real pixels across 104 shapes, including 780×520, 585×390, narrow, tile-aligned, partial and odd cases. Every pixel appeared exactly once with the same output address and tile as the row-major reference. Each case skipped exactly the padded slots.

The historical command in the existing triangle_splatting environment was

    python -B Testing/run.py Testing/TS-T319_tile-major-raster/build/build_native.py

Both builds used separate fresh source and output directories and a shared experiment-local cache under build/cache. HOME, CFFIXED_USER_HOME, TMPDIR, TEMP, TMP, XDG_CACHE_HOME, MPLCONFIGDIR, CLANG_MODULE_CACHE_PATH, TORCH_HOME, TORCH_EXTENSIONS_DIR and PYTHONPYCACHEPREFIX pointed there. The control build logged Xcode filesystem-event and Darwin cache-lookup warnings. Host builds exited successfully in 12.18 s and 7.92 s, respectively, under a 150 s limit each. The build tree occupied about 4.3 MiB. No GPU work, installation or production edits. Keep all native inputs, generated sources, build script, binaries and raw logs private. Preserve the original directories.

| Item | SHA-256 |
|---|---|
| Manifest | 32187651eb5a715dabaf6e12e3e849ccd9549e35b64b04d008a3df943c14fd9a |
| Build script | d6a1674f718e9d44fa8d232bcd2f50eee8908ab8a50b6edbb1bfca6a9467684b |
| CPU mapping | 153dc826061f54d110feb4bf8103213040f698b36becf05cb4b72e3d23d18bec |
| Original binary | 3e97595e39034e0cb69bbfa9c19ec0fbc89868f54a55d769695f3d7618720fc7 |
| Control source | 8fb7a924377d2760dc19efa3b453b3742b8c4f72cee49b2ff102f63d11f4fd6b |
| Control embedded library | 9abe57a3c0c9159d44553628208ee1c84a80a7a53c2e19a38ae540062250ea63 |
| Control module | ddf7691872e6b836528ad81e34124470a12c5c5c57448bfe8f53d520ba7fe64a |
| Tile source | 87dd2ea6ddc6d88d9de2c014c7f71554ba18899dbe0b7ddcacb334cd1d6ee029 |
| Tile embedded library | 9efb2293ad4c7696e1e828bc1aa335a14cd69b1adbf634c1e93257098e15ce1a |
| Tile module | d33c85e833c62387abe940961015f7354d4aa661216f7d4ac1a4e67f58ef9097 |
