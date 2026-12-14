# TS-T312 three-neighbor cutoff diagnostic

December 14, 2026 Pacific. **Diagnostic complete. Runtime parity failed.** The unchanged Apple M4 runtime-source endpoint reproduced the false contribution at the middle opacity. The instrumented host and shader matched the corresponding original RGBA and trace words for every CPU and GPU request. All three CPU outputs matched the frozen oracle exactly.

The first differing captured field was powered coverage. Distance, normalized distance and sigma all had word 3f000000 (0.5). The CPU returned 3f3504f3 for the power and runtime Metal returned 3f3504f4, one binary32 ULP higher. Independently rounding the captured coverage multiplied by opacity reproduced every actual product. Both paths used the inclusive threshold 3b808081. Hex words below are binary32.

| Opacity | CPU product | GPU product | CPU decision | GPU decision |
|---|---|---|---|---|
| 3bb5baad | 3b808080 | 3b808080 | Skip | Skip |
| 3bb5baae | 3b808080 | 3b808081 | Skip | Blend |
| 3bb5baaf | 3b808081 | 3b808082 | Blend | Blend |

The middle red value was 0.003921568859368563 instead of exact zero. The upper neighbor red differed by one ULP within the existing fixture tolerance. The attribution holds for this input and runtime compilation. No broader power-error bound or offline compiler behavior follows. A candidate should retain the threshold and test half-power rounding with a correctly rounded square root implementation against adjacent and non-half fractional powers, then repeat the full suite and independent checks. No fix or release decision was made.

The isolated private probe retained the reviewed host flags and runtime shader options. One controller attempt launched six one-pixel GPU requests after spaced 14, 20, 14, 16% and immediate 0, 15, 15, 14, 17, 27, 15, 14% readings. All jobs exited. Shared lease released. All input hashes revalidated. No scene input, training, shader installation or production edits. Original candidate and prior failure were preserved.

Local evidence is in Testing/TS-T312_public-metal-forward/cutoff-20261214. The historical commands below require the project Python and local cache environment. The existing attempt name is sealed.

    q=Testing/TS-T312_public-metal-forward/cutoff-20261214
    host=Testing/TS-T312_public-metal-forward/build/review-20261213/forward
    export TS312_PINS=7a22b202e7bdb24c0b3d8c39fe35d44bff52cfe9fc243de85fdff0118fc67b95
    python -B Testing/run.py "$q/capture.py" "$host" --backend cpu
    python -B Testing/run.py "$q/controller.py" --host "$host" --preflight
    python -B Testing/run.py "$q/controller.py" --host "$host" --run attempt-01

| Evidence | SHA-256 |
|---|---|
| PROTOCOL.md | 375e8dd1356edbb5f08f1dbaffaf063f2e8924813f4185ebbfe9e80f53fd6272 |
| pins.json | 7a22b202e7bdb24c0b3d8c39fe35d44bff52cfe9fc243de85fdff0118fc67b95 |
| cpu.json | 52222d59f05ccd3976fcc25d694bc4d8e9d1ff9149f9b4c9ae09df52de39f941 |
| attempt-01/runtime-verification.json | 1a8110dd57abee886e00766ad815a4873cb37ee104a50369f0dbe004d7386cf6 |
| attempt-01/controller-result.json | cbb33c65e12130cd70a91eb45d0ce8ced62b5d774c76d409c6c146f6f1dbfa91 |
| attempt-01/readiness/gpu_slow_gate.json | 70cfbb1c77b0a9304499ee4fd334e2bc28139af24a99d5130149d7f1d9a1a6a4 |
| attempt-01/readiness/gpu_gate.json | a05919b2497c7ec3bbe4005be4b386fc4d42135cd71b86d08aa303affec40bfa |
