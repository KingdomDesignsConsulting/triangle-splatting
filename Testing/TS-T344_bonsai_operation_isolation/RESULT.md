# TS-T344 · Bonsai operation isolation

December 15, 2026 Pacific. Four fresh stock Metal workers restored two sealed step-3,064 Bonsai states, twice per state, and performed the DSCF5835 update. All passed exact 35-tensor restore, camera and RNG checks, one Adam update, checkpoint validation and both strict under-35% GPU gates. One spaced window was deferred at 63%. All 37 final views stayed sealed.

## First differing operation

Within each fixed input, renderer RGB, the image loss gradient, all 18 native tensor arguments, all three scalar arguments and the operation route matched bitwise. The first difference was at the return from `raster_backward_full_tilelist_simd`. Seven of nine returned gradients had different fingerprints in both fixed-state pairs. Differences propagated to all six leaf gradients and five parameter groups. The retained raw tensors and saved checkpoint parameters and moments stayed within their frozen numeric tolerances. Hash-only gradient captures show which buffers differed.

The independently verified Metal source embedded in the executing binary performs SIMD reductions followed by float32 atomic accumulation for these outputs. This is consistent with threadgroup-dependent addition order. The operation-level attribution covers the instrumented step 3,065. Internal arrival order and the first historical bitwise mismatch at step 3,062 remain unmeasured. See [paired readback](verify/attempt-01-paired.json) and [embedded-source fingerprint](verify/embedded.json).

## The larger coordinate deviation

Every cross-state comparison reproduced the historical step-3,065 gap. The watched vertex coordinate had the same parameter on entry, 1.2773575783. Its actual gradient was about −3.7438e−5 from A1 and −2.7493e−5 from A2. The final coordinate difference was 4.38690e−5 against the 2.75505e−5 tolerance. Both repeats from each state yielded that state's exact historical value at the coordinate. The greatest within-state gradient variation at the coordinate was 1.965e−10, with an identical updated coordinate.

The two step-3,064 input states already differed. Their RGB differed before loss and exceeded tolerance in 73 components. Four native edge-normal components, three geometry-gradient components and one saved coordinate then exceeded tolerance. Fourteen native arguments differed, including the tile primitive list. The retained fingerprints cannot distinguish a change in primitive membership from a change in order. The large coordinate gap is state-sensitive and its first measured out-of-tolerance signal is forward RGB.

## Next milestone

[TS-T345](../TS-T345_bonsai_signed_edge_smoke/PROTOCOL.md) checks live signed-edge objective connectivity against the sealed A1 pair. [TS-T346](../TS-T346_bonsai_4000_matched_screen/PROTOCOL.md) is the next matched fidelity screen and ends at step 4,000. Keep TS-T338's repeatability miss, frozen 4,000 gates, and TS-T310's hold. See the [qualification plan](lead/4K-qualification.md).
