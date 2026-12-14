# Native viewer and run monitor

December 14, 2026 Pacific. The owner moved native Apple application integration ahead of the rest of Phase B, followed by a return to Phase B. This supersedes the order in [checkpoint 30](30-2026-12-14_NATIVE_APP_INTEGRATION.md) and [checkpoint 31](31-2026-12-14_OVERNIGHT_PHASE_B.md). Retain their technical gates and all prior holds.

## What runs

[TS-T328](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/b8b9b8d4d5f0e1f70ee60c820be94beaf52a5466/Testing/TS-T328_native-viewer/RESULT.md) provides a Swift package with an explicit engine lifetime, version negotiation, backend query, errors and fallback. Swift is the initial source-level boundary. No C ABI is promised. The macOS viewer renders a built-in 30-triangle scene, supports interactive navigation and reads and atomically writes versioned JSON. Use the [document and API guide](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/b8b9b8d4d5f0e1f70ee60c820be94beaf52a5466/Testing/TS-T328_native-viewer/README.md).

[TS-T329](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/b8b9b8d4d5f0e1f70ee60c820be94beaf52a5466/Testing/TS-T329_native-monitor/RESULT.md) adds a native read-only training monitor and completed snapshot preview. Open **Monitor Run…** and select a folder with complete steps.jsonl records. The observer reads bounded metadata and never loads a model checkpoint. The engine answers unsupported for start, pause, resume and cancellation. Closing the monitor stops polling without affecting training. A compatible producer must separately publish preview.json. Existing campaigns do not automatically export this format.

The local ad hoc signed bundle is at `Testing/TS-T329_native-monitor/app-01/Triangle Studio.app` under the physical checkout. CLI argument `--cpu` forces CPU selection. [Build and file instructions](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/b8b9b8d4d5f0e1f70ee60c820be94beaf52a5466/Testing/TS-T329_native-monitor/README.md) apply to an unused output directory. Preserve the tested app, sources, input pins and local receipts. Keep the existing production CLI intact.

## Verified scope

| Check | Evidence |
|---|---|
| Source and runtime | M4, Swift 6.4.2, Xcode 27.2, macOS SDK 27.2. Clean staged build from 15 files and final composition from 19. New Swift and runtime Metal implementation separate from the earlier quarantined source. |
| Scene and API | 16 tests including rejected inputs, versioning, document replacement, fallback selection, shutdown and unsupported training. |
| Monitoring | 27 total tests, including TS-T307 step 2,061 readback and adversarial file handling. The test producer published three revisions. The app consumed 1 and 3 and bounded work to one poll at a time. |
| Image checks | Seven native Metal frames agreed byte for byte with the Swift CPU reference including analytical cases and an orbit. |
| Window | Initial locked-screen timeout preserved. After owner wake, both versions passed resize, pan, zoom, orbit, fit, reset, save and reopen. The final app produced 25 timed presentations at 1×. Median and interpolated p95 were 15.406 and 28.613 ms for scripted edits. Four requests coalesced. No sustained display FPS claim. |
| Isolation | GPU work used the exclusive project lock and below-35% policy. Temporary caffeinate assertion ended after the last application display check. A sandboxed rerun verified project-local test scratch after elevated XCTest chose a system temporary path. |

The completed **read-only native milestone** permits a return to Phase B. App-driven training still requires a qualified trainer with safe control boundaries, restoration, interruption testing and proven live preview economics. No trainer promotion, distribution, manual accessibility sign-off, full checkpoint compatibility or production defaults. The earlier file-specific source and notice review remains open. Preserve TS-T310 HOLD and the sealed 37 views.

## Return to Phase B

[TS-T330](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/bbfc2500bafcb52c3068a25e8e796c1b530e8d43/Testing/TS-T330_native-ordered-tiles/RESULT.md) tested a 16×16 ordered tile list in a separate Swift diagnostic. All 35 images matched dense Metal. The candidate improved paired sparse 640×400 medians by 83.02% and 82.24% in two 300-frame windows. The synthetic 256-triangle scene is much smaller than the Bonsai benchmark and this evidence has no bearing on native application FPS.

[TS-T331](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/bbfc2500bafcb52c3068a25e8e796c1b530e8d43/Testing/TS-T331_native-density-screen/RESULT.md) compared sparse, demo, mixed and overflow workloads using the same compiled renderer objects. All 24 images matched. In the full 300-frame pairs, sparse median gains were 74.57% and 74.17%, and mixed gains were 52.61% and 53.98%. Demo results varied from a 16.41% regression to a 24.21% improvement below control spread. Six correct overflow fallbacks did not produce a qualifying speedup. TS-T331 passed image checks and missed seven of sixteen timing gates. Retain the dense viewer.

## Resume

Start in the physical checkout. Confirm remote heads and the [research ledger](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/bbfc2500bafcb52c3068a25e8e796c1b530e8d43/docs/EXPERIMENT_LEDGER.md), inspect the register and reconcile leases before reserving a fresh ID. Check the module and executable hashes in the TS-T330 and TS-T331 build records. Recheck the protected baseline, TS-T311 receipts, the TS-T313 inputs and compatibility aliases. Keep existing user changes intact.

```sh
git ls-remote --heads origin main experiment/ts-t301-backward-isolation
git status --short --branch
git worktree list
codesign --verify --strict "Testing/TS-T329_native-monitor/app-01/Triangle Studio.app"
```

Keep application sources and any future diagnostic changes isolated. The current application uses its original dense backend. For the next renderer comparison predeclare new poses, independent scenes, capacity boundaries and a baseline comparison. Include list construction, readback, tail time, memory, fallback and ordered image checks. Stop on unaccounted identity or image drift. No selector, new resource envelope or release can be adopted from a single synthetic screen.

At handoff the runtime main checkout is still at 7d53742 with prior layout changes. The overnight worktree remains detached at 2a50476 and the SIMD worktree at c6c7fae. Sources and compact receipts are on the research branch. No training, package installation or sibling edits. The native workers exited, the GPU lease was released and no recurring job was scheduled.
