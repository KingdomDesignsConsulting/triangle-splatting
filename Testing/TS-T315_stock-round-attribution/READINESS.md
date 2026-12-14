# GPU scheduling amendment · December 14, 2026 Pacific

The owner directed GPU utilization alone to determine readiness, then changed the cutoff to 35%. This supersedes process-watch rules and the 30% threshold in the frozen TS-T315, TS-T316 and TS-T317 protocols for fresh attempts. Historical receipts and protocol digests remain unchanged. TS-T315 continuous-train-01 and TS-T317 attempt-01 ended before native work under the previous policy.

Use [gpu_readiness.py](gpu_readiness.py), SHA-256 5acc322c88036ed26d266577c15d049dcf03469ed6dce5ec1849bfee134bc303. The policy field in both receipts is `gpu-utilization-only-lt35-20261214`. Retain the TS-T307 exclusive lease between project workers. Other process identities do not veto or interrupt a run. Never terminate unrelated jobs.

Require four readings 30 seconds apart, each strictly below 35%, with the last at most 300 seconds old. At launch require eight consecutive readings strictly below 35% at one-second intervals, capped at 40 readings. Exactly 35% breaks the streak. Use the existing ioreg sampler, fail closed on unavailable measurements, and apply no idle threshold to the running workload. Retain original per-phase budgets and fresh attempt directories. Keep numerical gates, camera split and release constraints unchanged. Record the readiness policy when comparing historical timing.
