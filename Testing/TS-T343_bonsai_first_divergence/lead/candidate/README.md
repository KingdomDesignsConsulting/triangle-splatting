# Signed-edge adapter for a future matched screen

CPU staging only. This folder has no role in the TS-T343 stock training runs. No GPU, trainer update, optimizer, camera sampler or model checkpoint was invoked by this test.

The existing TS-T342 objective measures errors in signed horizontal and vertical luminance differences. Edge weights use the fixed target and detail boost 1. The adapter loads only the pinned differentiable_edge_loss function from the original source AST. It leaves the loss module, renderer, trainer source and evaluation functions on disk unchanged.

## Integration

In a separately registered single-process experiment, pin this adapter and each dependency before import. Use the existing stock launcher, original loss module and original scheduler. Within each isolated worker, enter the context before the instrumented launcher copies the stock module namespace. Supply the entire expected sequence of iteration and camera records. Use one fresh empty records list per arm.

```python
records = []
with adapter.staged(stock, loss, mode, expected, records):
    horizon.main()
```

The mode is either `stock` or `edge`. The stock path delegates to the original SSIM implementation. The edge path substitutes `SSIM - 0.5 * signed_edge` only at the pinned training call. At the stock weight 0.2 this adds 0.1 times the signed-edge loss. Other callers, including reporting, still receive original SSIM. The proxy is an objective term and may fall outside the range of a reported similarity metric. Neither mode enables custom or packed SSIM. No target gradients, clamping, extra normalization, or cross-frame state are introduced.

The controller must retain its existing lease, GPU readiness, resource, engine, schedule, and checkpoint checks. Persist the objective identity, coefficient, unmodified source hashes, scheduled calls and mode in separate receipts. The stock checkpoint binding alone cannot distinguish this adapter. Keep candidate checkpoints private and isolated from stock continuation. Test a complete gate-stop rehearsal with a separately authorized controller before any training. The context temporarily patches one imported function in process memory and restores it on exit. It is unsuitable for concurrent workers sharing a Python interpreter.

## CPU evidence

The single-thread FP32 test reused all seven saved DSCF5566 frames and the constant target from TS-T315 continuous development scoring. It executed the four stock image-loss AST assignments in an isolated namespace, checked reporting passthrough, and compared to explicit addition. The stock proxy produced bit-identical weighted image losses and image gradients on every frame. Edge proxy gradients matched explicit-addition gradients bitwise. Three of seven scalar results differed by 7.450580596923828e-9 from explicit addition due to arithmetic grouping. The remaining four matched exactly. Eleven malformed contracts were rejected, including insufficient spatial extent, shape, dtype, detached prediction, target requiring gradient and invalid edge outputs. The matched, displaced and reversed-edge checks passed.

The archive contains clamped saved RGB. Live training uses direct renderer outputs, which can differ from saved RGB. This screen establishes no MPS, renderer gradient, parameter gradient, checkpoint, convergence, timing or photorealism result. Future work requires fresh matched stock controls, development-view scoring on the same 12 views, and the existing acceptance gates. Final views remain sealed.

The raw evidence is in `screen-01.json`. Its SHA-256 is `e81363a85b339e26cbdd47276b5748b525b462bf6c844fe84d7308a0f74eb368`. The adapter SHA-256 is `3963a91e2bf1ad2bcf6877f9d61c296adb369e335867f0fa4f616d286169ed5c`. The CPU test SHA-256 is `a8169d6f536a52c4e1f4c953a898ce2c3e6c8963e267cb81efe91b3729660256`. The test uses Testing/run.py with the triangle_splatting Python environment and confined caches. It creates the receipt exclusively to preserve evidence.
