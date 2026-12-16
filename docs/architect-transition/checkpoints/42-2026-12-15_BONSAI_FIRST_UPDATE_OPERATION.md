# Checkpoint 42 · Bonsai first divergent operation

December 15, 2026 Pacific. The [TS-T346](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/8b59e313e7dc633fdf7fdfb874eaa7299c06b9e5/Testing/TS-T346_bonsai_4000_matched_screen/RESULT.md) matched arms reached step 4,000 before this replay. Both missed the detail and worst-camera fidelity checks. Preserve both qualified execution receipts, all historical baselines and the TS-T310 hold.

[TS-T347](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/8b59e313e7dc633fdf7fdfb874eaa7299c06b9e5/Testing/TS-T347_bonsai_initial_operation/RESULT.md) directly replayed the first historical divergent step, 3,062, from two exact copies of the same sealed step-3,061 state at DSCF5771. RGB, loss, image-gradient seed and all 18 native backward tensors and three scalars matched exactly. The first bitwise split was the `raster_backward_full_tilelist_simd` return. Seven outputs, all six leaf gradients and five updated parameter groups differed. Retained numeric gradients, parameters and moments stayed within tolerance. The verified Metal binary embeds floating-point atomic accumulation after SIMD reduction.

[Checkpoint 40](40-2026-12-15_BONSAI_OPERATION_ISOLATION.md) records the larger step-3,065 coordinate difference. The two starts at step 3,064 already differed, and the first tolerance breach between them appeared in forward RGB. The ordered tile list differed. Membership versus ordering remains unresolved.

The next Bonsai fidelity work must address the remaining worst-view and detail gates at nominal step 4,000. Keep all 37 final views sealed and the shared strict under-35% GPU launch rule. Require a qualified 4,000 result and the 4,081 restart/refill gate before proceeding to 6,000.
