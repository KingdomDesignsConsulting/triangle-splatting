# TS-T320 host preparation

December 14, 2026 Pacific. Base 26812f955bf2432a4be7f649a78a5ac9b582fac5. Private isolated extension, CPU work only. No renderer edits, installation, model reads or MPS dispatch.

## Scope and controls

The extension accepts normalized directions and packed coefficients after the existing normalization. It computes one color channel per thread. It reads all fourteen scalar constants from the pinned Python definition at build time and rounds each to binary32. The CPU mirror and embedded Metal function use the same ordered expressions, including the degree branches, half-unit offset and lower clamp. Host compilation disables fast math and contraction. The runtime pipeline requests MTLMathModeSafe and precise math functions with contraction and reassociation disabled in the shader. Hardware compilation and actual numerical parity remain separate checks.

The exposed eval_sh call requires disabled gradient tracking, degrees zero through three and contiguous MPS float32 inputs with the same population, up to 276,454 rows. It supports empty inputs and uses each tensor's storage offset. Unsupported inputs raise an error within the extension. The runner owns eager fallback before invoking the restricted path.

## CPU evidence

The host build exited successfully after 11.673 seconds within the 150-second bound. Xcode reported a filesystem event-stream warning and a Darwin cache-directory lookup warning. The raw log stays local. The library contains the expected shader bytes and Python initialization symbol. Both entry points loaded successfully.

The compiled CPU mirror matched the pinned eager PyTorch 2.4.0 CPU implementation exactly on 116 checks and 3,480,108 color words, including 725,207 zeros. Cases included all four degrees, empty and partial groups, storage offsets, all individual signed basis terms, axes and zero directions, five adjacent binary32 coefficients around the clamp boundary and the maximum population. Thirteen expected rejection checks passed across the native and CPU interfaces. No MPS or hardware-equivalence conclusion follows from these checks.

The historical commands in the triangle_splatting environment were

    python -B Testing/run.py Testing/TS-T320_fused-sh-color/build/build.py
    python -B Testing/run.py Testing/TS-T320_fused-sh-color/build/test_cpu.py

HOME, CFFIXED_USER_HOME, TMPDIR, TEMP, TMP, XDG_CACHE_HOME, MPLCONFIGDIR, CLANG_MODULE_CACHE_PATH, TORCH_HOME, TORCH_EXTENSIONS_DIR and PYTHONPYCACHEPREFIX pointed to the fresh physical build/cache folder. Outputs consumed about 1 MiB. Preserve the existing evidence and keep source derivatives, scripts, binary and logs private.

| Item | SHA-256 |
|---|---|
| Production Python reference | aab75b61ca819f5a76c0ad72e4a2e186b4742f0d9233efe2f29eac057a744125 |
| Manifest | 8b98166d1f4315396102cfd025194cb57aeb1b6fc4b72b28231edfb343a9ad5b |
| Build script | 2d4719e1c4832296fd9232109df8d2b306970c345da9b2f3769a08d539eb5305 |
| Generated host source | f97fe6739a927bde553dd76d272a36dbf1147d86b67b44da4d3c108245feae9e |
| Embedded shader | 6d362de22e2e8c1e86bac3247fc782f2abd2af69c2f2bd49c411c35d420d8b2a |
| Module | 0832e5b41dfd5180686efb308bf10d10e753a42e05d021bd67227a3d1ba152a1 |
| CPU test script | 613e8c7b0286688bcc8d7a64e4497a6db873db9716780bf92982928fad641aff |
| CPU receipt | c9d398ed4bbffd837e278ad5ecdaeaa027547afdeed3a013d4ae402089b61000 |
