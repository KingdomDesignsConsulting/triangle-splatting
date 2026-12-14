# TS-T312 independent failure readback · December 13, 2026 Pacific

Runtime-source fixture parity **FAIL**. The runtime-attempt-01 controller recorded INCOMPLETE because the verifier exited 1 before writing its aggregate JSON. This was a numerical rejection after dispatch. The runtime backend returned a complete response with backend ID 2 and the expected dimensions. The host requires successful command-buffer completion before returning that response. There is no surviving per-call device name or independent GPU reproduction.

## Evidence checks

Rehashed the fresh host, all three source inputs, test driver, build receipt and both oracle files. The recorded input pins matched. The four spaced readings were 29, 14, 26 and 23 percent, separated by at least 30 seconds without recorded Splat-Apple activity. The immediate gate reached 24, 19, 25, 25, 21, 28, 12 and 18 percent in the last eight of 22 readings. The readiness receipt matches the calm record.

| Evidence | SHA-256 |
|---|---|
| input-pins.json | f76f8acb65606b35699f3b968902c02a6bbc5d3a776954947d083d84a0d8aae6 |
| build.json | fcc61a42d9679e8da849afa752f15f07d1c709971ba761424b898392f1a645e5 |
| host | d9919d3d2672e1ac17e820817538cacfc6d1a5c92b1f972573547d331dfc5631 |
| test_forward.py | 103afb2ffe09016f814b81fe8aa9cf3bb70f1abcd53aac73214721bab3b944fe |
| readiness/gpu_slow_gate.json | 81751ea19f1474a41f50955e12c9d744056a9dc07bd499990a1855280980ad1f |
| readiness/gpu_gate.json | ce9e790b36d29c83bdb6a501f49dbd8ac6a22656805c269aeb7f7e80da732467 |
| controller-result.json | b7c4736dc41d1bc2061e483b8194e0a0139bfb2d1d638729736af51ee1ec163b |
| runtime-verification.log | 0ab6997f7be706c2bbe905d6b555aec297586548dceb19702c768b337f61507d |

## Localization

Independent CPU enumeration of the pinned 20 oracle tests counted 45 invocations. These included 32 positive cases, 10 native validation errors and three adapter-only errors. The traceback reaches check_canaries at test_forward.py line 194, so the main loop completed and the first nine canaries passed by control flow. There is no independent per-case GPU output archive.

The failing 1×1 red triangle over black had projected vertices (−0.5,−1), (3.5,−1), (−0.5,2), depth 1 and sigma 0.5. Its 3–4–5 geometry gives inradius 1 and minimum inward distance 0.5 at (0,0). Plane element 0 was 0.003921568859368563 where exact zero was required. This is binary32(1/255), the first admitted alpha. Failure occurred in compare_planes before trace comparison. Preserve the exact-zero requirement and the existing 2e−6 absolute and 2e−5 relative tolerances.

Independent binary32 arithmetic gives coverage 0x3f3504f3 after rounding sqrt(0.5). The last column is a sensitivity calculation assuming separately rounded binary32 multiplication. No device intermediate was retained.

| Frozen opacity bits | Expected product bits | Expected branch | Coverage increase that yields the observed product |
|---|---|---|---|
| 0x3bb5baad | 0x3b808080 | skip | 2 ULP |
| 0x3bb5baae | 0x3b808080 | skip | 1 ULP |
| 0x3bb5baaf | 0x3b808081 | contribute | 0 ULP |

The failing input is either the first or second opacity. The third has nonzero expected red and is excluded. The log omits the loop index. The available evidence cannot distinguish the first two or prove a specific pow, multiplication or compiler cause. Next capture input identity, device, normalized distance, powered coverage, product, cutoff bits, trace and full planes for all three inputs in a separate gated diagnostic. Compare the instrumented path against the unchanged endpoint. Require the complete unchanged fixture suite after any correction. Offline artifact, failure injection, independent clean rebuild and broader qualification remain open.

Read-only CPU review of evidence only. No native rerun, GPU lease, source change or outstanding job.
