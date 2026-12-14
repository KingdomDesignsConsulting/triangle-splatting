# TS-T328 · Native viewer acceptance

December 14, 2026 Pacific. PASS for the opt-in native viewer on the declared synthetic scenes. [Source inventory](lead/freeze-01.sha256) SHA-256 63245f49cda878b06a3c1e9717de1898013c97cdca0c4cca5bf0963032d7a0f2. Research use only. No Phase B promotion or trainer qualification.

## Evidence

- All 16 CPU tests passed in Debug and an independent clean Release staging build. This was an allowlist rebuild on one host. The independent test product differed from the release executable in hash and exported symbols. Release XCTest log SHA-256 e4a1f9f6259301286785a6873d85549ae77da0750698de3d9b22fb7cb2e35687.
- [Locked display attempt](renderer/verify-01-partial.json) passed seven Metal cases but timed out after two draws and zero presentation timestamps. The owner woke the display. [Unlocked verification](renderer/verify-02-compact.json) repeated with unchanged inputs. Both gates used the project lock and GPU readings strictly below 35%. Both attempts matched all seven CPU frames exactly, including analytical background, coverage, overlap and the 640×400 demo.
- A real M4 window resized between 640×420 and 570×426 renderer pixels at 1× display scale. The script exercised orbit, zoom, pan, save, fit, reload and reset. The saved scene matched after reopening. Peak RSS was 80,805,888 bytes. There were 29 completed draws, four coalesced requests and 25 measured scripted edits. A coalesced request is not a measured display drop.
- Median and linearly interpolated p95 were 0.984 and 1.154 ms from engine invocation through GPU readback. Edit to drawable presentation was 27.242 and 40.607 ms, including resize and document actions. The compact verifier also reports nearest-rank statistics. These sparse edits do not measure continuous input or sustained frame rate.

## Reproduction

Use a fresh project-local scratch directory with caches and temporary files confined to it. From the package directory with Swift 6.4.2 and a dedicated absolute scratch path in SCRATCH

```sh
swift build --scratch-path "$SCRATCH/build" --disable-dependency-cache --manifest-cache none -c release
swift test --scratch-path "$SCRATCH/tests" --disable-dependency-cache --manifest-cache none
```

Use sandboxed tests after verifying Foundation resolves the temporary directory inside the project. Elevated XCTest may ignore TMPDIR. The later TS-T329 probe found transient system temporary directories, with no remaining test directories on follow-up. The initial entry point needed a main actor correction, a newline fix and build authorization for debug symbols. Preserve failed build logs locally.

Only after the approved GPU readiness and lease checks, the local controller ran the frozen TriangleViewer executable with `--verify-metal` followed by `--verify-window`. The lead independently checked the raw frame receipts and latency arrays. The executable SHA-256 was f25f2471894a9a52599c8dfae667b3a3d2b807a7f8f9adfca4f4c1cbdb27b293.

The application supports a versioned Swift API, forced CPU selection and a bounded JSON document. No hardware-loss recovery claim, 2× display test, legacy checkpoint import, manual accessibility audit, or production training support. Renderer timings here cannot substitute for 276,454-triangle measurements.
