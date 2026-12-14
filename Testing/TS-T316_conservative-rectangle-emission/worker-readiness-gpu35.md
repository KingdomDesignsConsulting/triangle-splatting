# TS-T316 readiness amendment · December 14, 2026 Pacific

At the owner's direction the utilization gates now use a strict 35% threshold and no competing-process filter. This changes launch scheduling only. The retained earlier readiness record and runners are historical. The TS-T307 exclusive lock, four readings spaced by at least 30 seconds, five-minute freshness, eight consecutive immediate readings under 35% within 40 one-second samples, separate correctness and timing windows, limits and numerical criteria remain mandatory. Both receipts require policy gpu-utilization-only-lt35-20261214. Use the new private runner with TS-T315 gpu_readiness.py pinned at 5acc322c88036ed26d266577c15d049dcf03469ed6dce5ec1849bfee134bc303.

CPU preflight and six checks passed. The runner checksum is 9bc053641f472a36ac4d0f187039efbef7c1548208636adea92e041bea77cfe6. The current receipt preflight-gpu35-02.json has SHA-256 1e8a48e9cb048a8636872e1adf64abfcd167d63884d0cd18947f5840cee38873. No native execution or timing claim from these CPU tests.

Run in triangle_splatting Python from the physical project root with confined experiment caches. Use a fresh name and lead clearance for each GPU phase.

    p=Testing/TS-T316_conservative-rectangle-emission
    python -B Testing/run.py "$p/run_rectangle_gpu35.py" preflight
    python -B Testing/run.py "$p/check_runner_gpu35.py"
    python -B Testing/run.py "$p/run_rectangle_gpu35.py" parity --run parity-01
    python -B Testing/run.py "$p/run_rectangle_gpu35.py" timing --run timing-01 --parity-run parity-01 --parity-sha256 "$VERIFIED_DIGEST"

Timing requires the reviewed parity evaluation/summary.json digest. Retain all private derivatives and historical evidence under the physical experiment.
