# Triangle Splatting overnight closeout

December 10, 2026 · Pacific time · local confirmation state verified at 8:52 p.m.

| Track | Disposition | Recorded evidence |
|---|---|---|
| TS-T302 evaluator smoke | **PASS** | Independent readback matched six finite PSNR values, the original renderer, three training-camera identities, two sealed checkpoints and both GPU gate receipts. Mean SIMD-minus-original difference −0.00000406 dB. |
| TS-T303 confirmation package | **READY** | Registered physical directory. Frozen 16-block/48-slot manifest, seeded balanced arm order, reviewed inputs, 15 CPU tests, controller and execution command. Independent technical go under a fresh GPU gate. |
| TS-T303 confirmation run | **DEFERRED · 0/48** | Host approval call ended before command execution. The physical campaign had zero run directories, attempt records, GPU-readiness records or training logs, and no controller result. All frozen slots remain available. |
| TS-T304 synthetic checkpoint | **PASS within CPU scope** | Four checks passed for save/reload, interrupted and corrupt generation recovery, Adam rebinding and continuation, and queue refill. Independent historical sampler and prune replay establish inputs for the separate live Bonsai comparison. |
| TS-T300 source/behavior package | **Delivered · source clearance INCOMPLETE** | File-level disposition, independently reviewed standalone RGB/alpha contract, and clean-checkout acceptance gates. Historical wrapper, native host, embedded kernels and dependent build inputs remain quarantined. |

The formal campaign was a stretch item after the ready-to-run deliverables. The latest host run had already ended when the next approval was requested. No command session was active at closeout. The fork holds the source, pre-observation manifest, and compact evidence. The Mac tracking ref at the last readback was `65662e6`. Its physical TS-T303 files and manifest were validated before publication. Fetch the recorded research state before a fresh approved launch. Keep the original half-resolution development split and sealed final views.

## Existing confirmation command

Run from the physical Triangle Splatting checkout with the original PyTorch 2.4 runtime, one approved GPU lease, and a prospectively selected deadline that leaves a reserve for child-process completion.

```sh
experiment=Testing/TS-T303_simd-training-confirmation
campaign="$experiment/campaign-confirmation-20261210"
python -B "$experiment/confirmation.py" run "$campaign" \
  --manifest-sha256 d0ddd2f419221a7bfe4aff2465d30c3e082b7d8342dd5c56ebc359e047a4559c \
  --deadline-utc "$DEADLINE_UTC"
```

[Source, readiness and resume evidence](11-2026-12-10_OVERNIGHT_READINESS.md) · [Renderer behavior and clean-build contract](12-2026-12-10_TS-T300_PUBLIC_RENDERER_CONTRACT.md)
