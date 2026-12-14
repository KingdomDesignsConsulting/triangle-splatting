# TS-T312 runtime-source parity failure

December 13, 2026 Pacific. One gated runtime-attempt-01 invoked the overnight TS-T312 worktree runner with the review-20261213 host, unchanged fixture driver and shader. The measured outcome is **FAIL for exact cutoff parity**. The controller recorded INCOMPLETE and returned 1 because the verifier aborted. Its JSON output is empty. No retry, promotion, fallback substitution or tolerance adjustment occurred. The host, driver, runner and shader hashes still matched the preceding CPU review. All owned jobs exited and the lease was released.

    python -B Testing/run.py Testing/worktrees/overnight-4k-to-6k-20261211/Testing/TS-T312_public-metal-forward/run_runtime.py --host Testing/TS-T312_public-metal-forward/build/review-20261213/forward --run runtime-attempt-01

This is the historical command. Use a new attempt name for future evidence. The controller passed spaced samples of 29, 14, 26 and 23 percent. The immediate gate passed on samples 15 through 22 at 24, 19, 25, 25, 21, 28, 12 and 18 percent. The native runtime backend reached the additional canaries after the 45 oracle invocations. The driver decodes backend ID 2 after the host checks Metal command completion and copies GPU output. The exception prevented the driver from persisting its accumulated device messages or a complete fixture summary.

On test_forward.py line 194, half coverage geometry and sigma 0.5, the first red element was 0.003921568859368563 instead of exact zero. This is binary32(1/255). The traceback leaves two possible input opacity words, 0x3bb5baad or 0x3bb5baae. The third expects a contribution and cannot be the zero case. CPU arithmetic with separately rounded binary32 operations gives coverage 0x3f3504f3 and product 0x3b808080 for either zero case. Increasing coverage by two ULPs for the first or one ULP for the second reproduces the observed product 0x3b808081. This sensitivity calculation does not identify which intermediate differed on the GPU.

Preserve the failure. A narrow follow-up should record all three input words, device and pipeline identity, normalized distance, powered coverage, rounded product, cutoff and branch words on CPU and GPU under the same math flags. Distinguish geometry, power and product rounding before changing code. Repeat the unchanged suite on a fresh candidate after a reviewed fix. Offline shader compilation remains separately blocked.

| Local artifact under Testing/TS-T312_public-metal-forward/runtime-attempt-01 | SHA-256 |
|---|---|
| input-pins.json | f76f8acb65606b35699f3b968902c02a6bbc5d3a776954947d083d84a0d8aae6 |
| readiness/gpu_slow_gate.json | 81751ea19f1474a41f50955e12c9d744056a9dc07bd499990a1855280980ad1f |
| readiness/gpu_gate.json | ce9e790b36d29c83bdb6a501f49dbd8ac6a22656805c269aeb7f7e80da732467 |
| runtime-verification.log | 0ab6997f7be706c2bbe905d6b555aec297586548dceb19702c768b337f61507d |
| controller-result.json | b7c4736dc41d1bc2061e483b8194e0a0139bfb2d1d638729736af51ee1ec163b |
