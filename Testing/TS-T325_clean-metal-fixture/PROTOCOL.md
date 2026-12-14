# TS-T325 · Isolated offline rebuild and boundary controls

December 14, 2026 Pacific. Existing campaign from f3ea081. Verify [TS-T323](../TS-T323_compensated-coverage/RESULT.md) independently of its shader author with fresh private files. The prior TS-T323 operator owns this rebuild and replay. Disclose that operator overlap. This isolated source staging test does not substitute for a public clean checkout or grant distribution clearance.

## Isolation

Stage only allowlisted Forward.mm (original TS-T312), unchanged Forward.metal, compensated Blend.h, test_forward.py and the two TS-T308 oracle modules. Pin each source against published file inventories or tracked Git blobs. Check dependency and linked library inventory. Verify compiler, SDK, flags, host executable, AIR and metallib by digest. Reject any unexpected dependency or reuse of the previous host or library. Verify fresh output paths and direct offline loading. Keep original binaries, sources, production and every earlier receipt unchanged.

## Tests

Run the complete TS-T323 synthetic set on the fresh CPU host and the new offline GPU library. Require the same 20 tests over 45 invocations, 13 expected rejections, 25 extra canaries, forced unavailability and all 53 tagged additional cases with unchanged packet identities. Preserve full plane and trace hashes for successful primary native responses. Enforce TS-T308 reference zeros and branch decisions, existing absolute 2e-6 or relative 2e-5 limits and all historical controls. Check the TS-T323 offline receipt d5008c3748f4204a27ba8e60aa06ca793ee6ce3e30607241438d562601454b89 and the corrected header 88050df6541d32a2a0651685d10cc9655076df693cce48e62d1f44a7db7fd460.

Exercise invalid magic, zero dimension, nonfinite opacity and nonpositive sigma. Reject missing and invalid metallib without implicit fallback. Exercise the exact maximum 262,144 pixels on empty input and maximum 4,096 primitives at 2,048 pixels (8,388,608 pairs) with all behind the near plane. Verify full background, alpha and order trace against the analytic expectations. These are admission limits with empty visible sets, not dense rendering performance. Keep existing beyond-cap rejections. Never exhaust hardware resources to simulate a failure.

Use the existing interpreter and Testing/run.py under physical TS-T325 with confined caches. Allow 150 s per build, 500 s readiness and 240 s GPU worker, 512 MiB local evidence. Use installed tools and the [exclusive GPU-only 35% rule](../TS-T315_stock-round-attribution/READINESS.md). No CPU build during timed comparisons. Stop on unexpected input drift, budget, runtime or verification error. Preserve deferrals and partial results. Keep authorship, notices and source rights unresolved where the evidence does not establish them.
