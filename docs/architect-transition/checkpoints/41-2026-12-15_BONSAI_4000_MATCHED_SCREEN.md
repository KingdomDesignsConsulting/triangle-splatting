# Checkpoint 41 · Matched Bonsai 4,000-step results

December 15, 2026 Pacific. [TS-T345](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/79841c01e775ce186e2a361765a53a37c6f73e6b/Testing/TS-T345_bonsai_signed_edge_smoke/RESULT.md) passed both live signed-edge objective checks. [TS-T346](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/79841c01e775ce186e2a361765a53a37c6f73e6b/Testing/TS-T346_bonsai_4000_matched_screen/RESULT.md) then completed stock and signed-edge arms at nominal step 4,000. Both passed endpoint structure checks, including 939 ordered camera draws, 938 Adam updates and the terminal prune.

Both arms passed six of eight development quality checks. Mean detail MAE fell 3.837% for stock and 3.799% for signed edge against a 5% requirement. Worst-camera PSNR at DSCF5566 fell 0.515 dB and 0.498 dB respectively against a 0.25 dB maximum drop. Signed edge improved that camera 0.017 dB against stock and slightly increased the mean detail and fine-band errors. The candidate stays experimental. Preserve both new checkpoints and all previous baselines.

The follow-up [TS-T347](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/79841c01e775ce186e2a361765a53a37c6f73e6b/Testing/TS-T347_bonsai_initial_operation/PROTOCOL.md) directly tests the first observed historical split at step 3,062 using the common step-3,061 entry state. [Checkpoint 40](40-2026-12-15_BONSAI_OPERATION_ISOLATION.md) preserves the direct 3,065 result and the separate cross-state forward difference.

TS-T310 stays on hold. The 4,000-step milestone completed physically. Fidelity qualification and the independent continuation gates still apply. All 37 final views remain sealed.
