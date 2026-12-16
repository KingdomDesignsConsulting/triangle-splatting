# TS-T347 · Bonsai first divergent update

December 15, 2026 Pacific. Two fresh stock Metal workers restored the same sealed continuous step-3,061 checkpoint. Each restored all 35 checked tensors exactly, drew DSCF5771 and completed one Adam update through step 3,062. One GPU readiness window deferred at 59%. Both launches eventually passed the strict under-35% checks and all 37 final views stayed sealed.

## Operation isolated

Rendered RGB, scalar loss, image loss gradient, all 18 native backward tensor arguments, three scalar arguments and native route matched exactly. The first difference was the return from `raster_backward_full_tilelist_simd`. Seven of nine outputs differed bitwise, followed by all six leaf gradient tensors and five updated parameter groups. The same native outputs differed in the later TS-T344 fixed-state pairs.

The largest absolute difference in the three retained native geometry gradients was 1.86e−9. The largest composed point gradient difference was 1.19e−8. The retained raw arrays and all checkpoint parameters and moments passed the frozen numeric limits. Both diagnostic checkpoints also matched both historical TS-T343 step-3,062 checkpoint states within tolerance. The remaining raw gradients were fingerprinted and their difference magnitudes remain unmeasured. See the [paired readback](verify/attempt-01-paired.json).

The [verified embedded Metal source](verify/embedded.json) uses floating-point atomic accumulation after SIMD reduction. Its implementation is consistent with the matched-input bitwise drift. Internal execution order remains unmeasured. At step 3,065, the larger historical coordinate failure followed the differing entry states and first breached tolerance in forward RGB. That later forward mechanism remains unresolved. See [TS-T344](../TS-T344_bonsai_operation_isolation/RESULT.md).

[TS-T346](../TS-T346_bonsai_4000_matched_screen/RESULT.md) completed both 4,000-step arms before this diagnostic. Both missed detail and worst-camera fidelity gates. TS-T310 stays on hold.
