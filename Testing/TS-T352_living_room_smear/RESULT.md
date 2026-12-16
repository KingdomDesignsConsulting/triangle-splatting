# TS-T352 · Private capture smearing test

December 15, 2026 Pacific. The prior stock scene used the improved, sealed 239-photo camera map. On the held-out baseline, 54 detected edges displaced by at most one pixel still had a median 2.74 pixels of excess transition width. A CPU proxy on 12 training views found wide projected triangles supplied most of the opacity-weighted edge coverage. Edges dominated by that wide support retained 44% of reference contrast and were 4.72 pixels wider. The other edges retained 82% and were 2.17 pixels wider. This association implicates broad low-contrast support alongside remaining pose and visibility limitations. Deleting wide triangles or uniformly steepening falloff reduced faithfulness in the training-view proxy.

The chosen experiment used the same 239 training images, camera order, map, resolution, nominal horizon, seed, optimizer, and Metal renderer. The sole resolved setting change was `densify_until_iter=2001`, which enabled a second stock growth event and kept the size regularizer active through step 2,000. At that growth event 76,981 triangles were removed. The oversized footprint mask flagged 67,659. There were 19,406 retained parents and 77,624 triangles after growth. Step 4,000 kept 43,334 triangles, versus 71,079 after the original stock run.

Training completed 4,000 steps and verified the camera sequence, 3,999 Adam calls, terminal skip, final ordered survivors and sealed checkpoints. The initial verifier incorrectly expected a net increase at every growth event. A separate CPU recovery checked the logged growth and loss of geometry along with all original checkpoint, budget, structural, and strict GPU launch evidence. The original result and all worker files stayed intact. Training-loop time was 491.64 seconds and the final 1,000 steps took 116.97 seconds.

## Same-view Metal comparison

The unchanged stock rerender reproduced every archived scoring metric exactly. Both models used the same frozen poses, intrinsics, pixels, and evaluator. The five accepted walkthrough poses and two stricter shared poses were analyzed separately.

| Comparison | Mean PSNR change | Worst PSNR change | Retained edge contrast | Excess edge width |
|---|---:|---:|---:|---:|
| Five walkthrough poses | −2.181 dB | −3.881 dB | 27.3% → 13.2% | 3.61 → 5.14 px |
| Two stricter shared poses | −2.781 dB | −3.898 dB | 30.7% → 11.6% | 2.58 → 4.83 px |

No view improved in PSNR. In the five-view comparison, mean LPIPS increased 0.0508 and edge detection fell from 94 to 77 of 148 reference edges. Sharpening via the stock second growth event failed. Its broad-support culling is consistent with the worse coverage and detail, and the experiment also includes the longer size-regularizer window. The individual contribution of each change remains unmeasured.

Keep the original TS-T351 step-4,000 model as the reference. The worst −3.898 dB change missed the −0.25 dB continuation floor. Status for step 5,000 is HOLD. The experiment's exact structural inputs and outputs, private comparisons, source images, cameras, and models remain local. The shared GPU lease was released.
