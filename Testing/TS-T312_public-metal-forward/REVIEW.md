# TS-T312 independent host and provenance review

December 13, 2026 Pacific. Renderer worker, physical runtime 7d53742, overnight worktree detached 2a50476, compared against experiment/ts-t301-backward-isolation at 81e09cf. Candidate files were untracked in that worktree at review. The reviewed scope is the bounded synthetic RGB/alpha endpoint only.

## Result

The arm64 CPU build reproduced the historical executable and JSON receipt byte for byte. Python 3.11.16 ran 20 oracle tests across 45 invocations, including 13 expected errors, plus 25 canaries. Forced device unavailability passed. Maximum absolute image difference across the oracle invocations was 5.960464477539063e-8 at the existing absolute and relative tolerances of 2e-6 and 2e-5. Assertions were enabled. Runtime controller preflight passed. No GPU work was requested during this review and all CPU and compiler jobs exited.

Xcode 27.2 (27B52), macOS SDK 27.2 and Apple clang 21.0.0 (clang-2100.4.1.1) built the host. Both sandbox and elevated xcrun --sdk macosx metal --version returned “cannot execute tool 'metal' due to missing Metal Toolchain”. No installation, AIR or metallib. The host-only reproduction used isolated allowlisted copies, pending independent checkout of an audited candidate commit, offline build, native qualification, explicit command/buffer failure tests and rollback. Runtime compilation remains a separate diagnostic.

## File evidence

The candidate README attributes this experiment's implementation to the TS-T300 behavior contract, TS-T308 synthetic fixtures, bounded Metal plan and Apple interfaces. See checkpoints 12 and 23 at 5a22c71. The following inventory describes observed dependencies and identities. Each hash is SHA-256.

| File | Role and source evidence | Digest |
|---|---|---|
| Forward.mm | Standalone wire decoder, double geometry and ordering, CPU and Apple Metal host. Uses Blend.h, standard C++ and Apple headers. Includes a compensated summation algorithm with half-way rounding correction. No separate author history for this routine was present. | 81d3eee35b025314cccedc48c96672cf1701b4e76e8b76dce839fcf46fe520d9 |
| Blend.h | Scalar binary32 coverage, blending and trace logic shared by CPU and GPU. Includes cmath or metal_stdlib. | 68dba8a7919fa422ebcfa45def14cc6b49a31a6ef315fe17586f88539615e882 |
| Forward.metal | Standalone render_pixels entry point using Blend.h, embedded only in runtime mode. | 7f757488db38400715c24bae6eff8d41409f9fece84b7270e1c9a3b81832d8bd |
| build.py | Python standard library and Apple compiler driver. Names exactly the three previous files. | c67785fdabb80c240d3b46892ebdd09c3f8c22d217659dafa915b39c43656468 |
| test_forward.py | Python standard library fixture adapter, pinned TS-T308 modules and analytic boundary canaries. | 103afb2ffe09016f814b81fe8aa9cf3bb70f1abcd53aac73214721bab3b944fe |
| run_runtime.py | Worktree version of local TS-T312 controller. Changes source resolution and physical root validation relative to the preserved physical copy e4bec10790a177825a091e41e879ead0040f75c79370a01cd108d2994e13196b. Uses the TS-T307 controller and monitor for scheduling, outside native build inputs. | e4226e7aa795be1dd12cd0bbc891576c22c42519abc8756a870168e9d3994e1e |
| README.md | Experiment description, collective authorship statement and wire format. | c46dabb68eeecd30b3b6de010c0f2e74046e8456380f7cde738181a18d043fe9 |
| cpu-verification.json | Generated compact evidence independently reproduced. | ed635eea11a45bd393777f4b75d4c467647f74262e598b4ce3b5823b567f94b0 |

The oracle.py and test_oracle.py blobs extracted from 81e09cf matched the worktree and fixture pins 58f909e220e3e862866348f2b75805afe6508afa0c6aaa70409a31876f615b66 and 4df6143843af2d21c81ab852c01120da6a1f359f3e210ee28f336558ebed7452 respectively. The local TS-T307 controller matched 81e09cf at 13c9dd679658c910d5d34628174b9ea24c18584d67bff87753a10d217de7f4d3. A matching clang -M traversal resolved 1,688 dependency entries, all under Xcode except the copied Forward.mm and Blend.h. The executable linked only Foundation, Metal, CoreFoundation, libobjc, libc++ and libSystem. No historical renderer input was found. No SDK, system library, executable or raw dependency trace is included for redistribution.

At 81e09cf, LICENSE.md (483246737d4e18f4ab3b040f4df37c6c48855e9e6e6683456085eb6e5e74fc90) contains Apache 2.0 and the 2024 University of Liege, KAUST and University of Oxford notice. LICENSE_GS.md (c2297cb5b2dd996979a6031ae7c5e112be310f87595c1dc40340be820e0d67e5) separately identifies Inria and MPII. Preserve both. The candidate has no file-specific licensing statement, separate contribution history or specific declaration of retained third-party code. The observed dependencies support build isolation. They cannot establish authorship or redistribution authority. Hold candidate source publication pending confirmation of authorship, any borrowed material, applicable terms and notices. Keep TS-T300 quarantined. The sanitized evidence and source identities can stand separately.

## Local replication

From the physical checkout use the triangle_splatting interpreter and a fresh build tag. Isolate caches, temp, HOME and CFFIXED_USER_HOME under the experiment. Use the worktree path for src, a fresh isolated directory for a containing the three native files, build.py and test_forward.py, and a sibling TS-T308_cpu-renderer-oracle directory with the two pinned modules. The recorded tag is review-20261213. Never reuse it.

    python -B Testing/run.py "$a/build.py" "$tag"
    host="Testing/TS-T312_public-metal-forward/build/$tag/forward"
    python -B Testing/run.py "$a/test_forward.py" "$host" --backend cpu
    python -B Testing/run.py "$src/run_runtime.py" --host "$host" --preflight

Host d9919d3d2672e1ac17e820817538cacfc6d1a5c92b1f972573547d331dfc5631. Build receipt fcc61a42d9679e8da849afa752f15f07d1c709971ba761424b898392f1a645e5. Runtime preflight 87af9aba216ce646ceb6f8c35085403aba729a8a9e5a21fd0265837e7836d6a3. Local raw records remain under Testing/TS-T312_public-metal-forward/review-20261213 and build/review-20261213. No source edits, commits or promotion.
