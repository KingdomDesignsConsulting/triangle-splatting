# TS-T329 · Native integration acceptance record

December 14, 2026 Pacific. This extends [the original application](../TS-T328_native-viewer/README.md) with read-only observation. The observer and tests use original Swift code. See the [interface and build instructions](README.md).

## CPU checks

The independent sandboxed Swift test run passed 27 of 27 tests, including the authentic TS-T307 block 01 continuous record in the [protocol](PROTOCOL.md). The panel's data source recovered step 2,061, 97.9335670840228 seconds, loss 0.07373340427875519 and 142,224 triangles with a matching receipt. This was historical evidence. No live trainer or model payload was opened. The 19-file manifest was identical between the lead and independent builds. Its SHA-256 is 6c1915aa13a480ca30976b0126c1f76cba5b0b0035d31ddfafda5bc1a397868a. Final test log SHA-256 643adc1c03d42fa0ce72452067ed01267942f477066cc9dbf744702a489d63b2.

The first release test run failed nine observer tests. Elevated XCTest supplied a system temporary path through a symbolic link despite the configured environment. The observer correctly refused it. Two temporary probe directories were confirmed absent afterward. Subsequent tests used verified physical project-local temporary paths and sandboxed execution. The harness resolved the scratch path before creating fixtures. Link protections remain intact. The first build warned about mutable observer ownership. The final observer serializes access with a lock. The final release app compiled without warnings.

For reproduction set TS329_HISTORY to the physical TS-T307 continuous-attempt-01 directory and TS329_SCRATCH and TMPDIR to the same dedicated physical project-local test directory. Confirm Foundation temporaryDirectory resolves there before running sandboxed Swift tests. A missing history input does not qualify the history check.

## Device and window

The locally signed application executable has SHA-256 c528cef4cb9b7624c2b08d89293bff17c185eb6a13c1f5a5ab9b6bc774285df0. The private driver checked the package, executable and controllers before and after each diagnostic. The two passes each require a fresh project lock, spaced and immediate GPU readings below 35%.

[Metal and completion checks](renderer/verify-01-compact.json) exercised `--verify-metal` and `--verify-offscreen`. All seven primary images matched CPU exactly. AppKit resized, navigated, saved and reloaded the scene. The monitor consumed completed test snapshots 1 and 3 after rapid publication of 2 and 3. It displayed the latest revision. The fixture exercised UI transport, without any claim of training progress or end-to-end reconstruction. Eight command completions, six coalesced requests. The completion-only check uses an AppKit window and does not require a presentation timestamp.

The separate [visible window run](renderer/window-01-compact.json) exercised `--verify-window` on the unlocked 1× display. It completed 29 draws across two sizes with four coalesced requests. All 25 scripted edits had presentation timestamps. Engine-return median and linear p95 were 0.964 and 1.392 ms. Edit-to-presentation median, linear p95 and maximum were 15.406, 28.613 and 42.607 ms. Peak RSS reached 82,575,360 bytes. Nearest-rank p95 differs from interpolated p95. These measurements include discrete scripted actions and give no continuous frame rate guarantee.

## Decision

PASS for local native viewing, read-only progress, snapshot transport, document handling and the tested controls. Independent Debug tests and a separate lead release build used the [same 19 files](lead/freeze-03.sha256). The operator verified the bundled executable and signatures. The lead rechecked device images, round trip, history evidence, gates, display statistics and code signature.

The native read-only milestone is complete. The owner requested returning to Phase B. Keep app-driven training, pause, resume, cancellation, real trainer-to-preview publication, throughput and time-to-quality with previews, manual accessibility, additional display scales and public distribution open. There is no automatic export from TS-T307. Do not use the viewer as a checkpoint editor.
