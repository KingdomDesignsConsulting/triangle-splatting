# TS-T317 half-power fixture · CPU and first readiness attempt

December 14, 2026 Pacific. Candidate CPU parity passed. The initial runtime-source attempt was deferred before dispatch.

The private candidate changes the power operation only for exact binary32 sigma 0.5. The build used the unchanged TS-T312 build driver, Objective-C++ host and Metal entry point, Xcode 27.2 build 27B52, SDK 27.2, Apple clang 21.0.0, arm64, -fno-fast-math and -ffp-contract=off. The original fixture driver and both TS-T308 modules remained byte-identical in an isolated layout. Python 3.11.16 with assertions enabled reproduced all 20 tests across 45 invocations, 13 expected errors, 25 canaries and forced device unavailability. Maximum original-fixture absolute image difference was 5.960464477539063e-8 under the original 2e-6 absolute or 2e-5 relative tolerances with exact reference zeros. The three direct replay controls gave skip, skip, blend. All 24 generated half-power and 12 other-power controls passed full-plane and branch checks.

The controller recorded a 0% initial reading with its existing process watch active. The lead requested stopping the pending wait after the owner's scheduling change. SIGTERM reached the identified controller before the immediate gate. It recorded DEFERRED, exited 130 and released the shared lease. No native GPU fixture ran in attempt-01. All jobs exited. Preserve this receipt and use a new attempt for any subsequent run. Source clearance, the optional offline compiler, independent confirmation and representative parity remain open.

The recorded commands below use the triangle_splatting interpreter and temporary files, user, module and application caches redirected within the private experiment. The build and attempt names already exist.

    t=Testing/TS-T317_half-power-parity
    export TS317_PINS=7b7b27546c5cadd5b09c83d44042c3db12daeeb5df2b62549978619c627ea787
    python -B Testing/run.py "$t/prepare.py"
    (cd "$t/fixture" && python -B Testing/run.py Testing/TS-T312_public-metal-forward/build.py half)
    host="$PWD/$t/fixture/Testing/TS-T312_public-metal-forward/build/half/forward"
    python -B Testing/run.py "$t/suite.py" "$host" --backend cpu
    python -B Testing/run.py "$t/controller.py" --host "$host" --preflight
    python -B Testing/run.py "$t/controller.py" --host "$host" --run attempt-01

| Evidence | SHA-256 |
|---|---|
| Initial worktree protocol | 89ae1afe7d0d77c5d35c8228b11c6fda0a9d1e46dfb4436e051bf4a4198f0237 |
| Private manifest | 7b7b27546c5cadd5b09c83d44042c3db12daeeb5df2b62549978619c627ea787 |
| Modified private Blend.h | c84f9de1865279329d192fbf66a9b695c1c7cf0ebc60e11fb0135640a5472cb4 |
| Candidate host | 2692881b469bf48f23ede077d693a0887f0256a8b33ab66f27dd89b4661e332c |
| CPU receipt | 0923cedbfe851a22decd522a0f674eb0d7cc473fdf975fc3fb174019a913d97f |
| First readiness window | 775395dc54433130fbd54a9b99543c62e74d16c420a20217cecd9aa1aaede52c |
| First controller result | 9353b2aea8b5e979760d7a5c4ac336b41e5371a70457738911b276db5c7be303 |
