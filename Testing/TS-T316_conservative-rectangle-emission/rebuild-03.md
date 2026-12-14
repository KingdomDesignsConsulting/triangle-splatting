# TS-T316 independent rebuild 03

December 14, 2026 Pacific. Non-author replication on the same Mac mini M4 and private runtime 7d53742. Compared the local frozen protocol and readiness amendment byte for byte against d2063c3e6661a01def82b2247f1cb5707ddaaf1c. Verified SIMD worktree c6c7fae1654805ec809978fcfe034483338683bd. The private build inputs are bound through the published preflight digest. No historical native source, binary or derivative is supplied for redistribution.

Rehashed all 32 original build, workload and auxiliary entries plus the runner before starting. Created a fresh build directory and cache-03. The unmodified build_checked.py with tag 03 reproduced candidate.mm, setup.py and the native module byte for byte. The CPU model and reference each passed 104 cases and three budget checks. The additional 19 order and seven excess checks passed. The CPU output matched the original log exactly. Six runner tests passed. Only the build folder, runner filename, manifest binding and test import differ. The preflight report matched after accounting for these names and the manifest and runner digests. No geometry, order, fixture, sampling, timing, eligibility or resource criteria changed.

Use the triangle_splatting environment with Python 3.11.16. Redirect HOME, CFFIXED_USER_HOME, TMPDIR, TEMP, TMP, XDG_CACHE_HOME, MPLCONFIGDIR, CLANG_MODULE_CACHE_PATH, TORCH_HOME, TORCH_EXTENSIONS_DIR and PYTHONPYCACHEPREFIX to the fresh physical experiment cache. The historical build command and following checks used these paths. Preserve the existing build tag.

    p=Testing/TS-T316_conservative-rectangle-emission
    python -B Testing/run.py "$p/rectangle_cpu.py"
    python -B Testing/run.py "$p/build_checked.py" 03
    python -B Testing/run.py "$p/run_rectangle_replica03.py" preflight
    python -B Testing/run.py "$p/check_runner_replica03.py"

| Record | SHA-256 |
|---|---|
| Original build script | 11d2d6d29f65f96f6bc5d618be651b1a6af6f99c4338793b60c0f48119ee232a |
| Original rectangle shader | dfa2d587a1b5b1c30e4ff110e5c1562b34e36effb3537b0e45fcdfc9447ac5fd |
| Generated Objective-C++ | 65ac17395c2df8ab3a449e468ad647f414d56333e0928de7b4956de69307b4aa |
| Generated setup | 785e675501bb5a9b4bb5138f28757133f264e50f831e81d0555e5ad8adeca8b9 |
| Native module | aab409687a72a9baab93f9981a81950ab41c38c57306f07e77c21b378b8d6772 |
| Build 03 manifest | 54e9960a762c81ac8a98b754ca6e65ca4d93ee80a3e85792e47e4da9a5f63f4b |
| Private replica runner | b5a6ee9d73329f796732dec4a67836480f28e75cfd5f35c186d2860d3082081b |
| Private replica tests | 4b15744f5c19e065afdfaf7dc28459867c5088603fceeab8669d4524cf3280d2 |
| Replica preflight | 5d2c7812f8e564d17473a64af49ab732c62e5c5e1274efb11d6be5b582438433 |

This establishes a same-environment private rebuild. Clean public checkout, source clearance, broader workload qualification, sustained performance, fallback and production integration are outside this scope.
