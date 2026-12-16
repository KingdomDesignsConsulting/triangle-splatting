# TS-T351 · Private indoor capture coverage replay

The original solve discarded 101 of 286 training photos. Sixty landed in separate camera components, 37 linked to the candidate graph without registering in the selected map, and four were isolated. Eight of 13 adjacent transitions between a registered and unregistered photo had fewer than 40 geometrically verified correspondences, versus two of 178 transitions between retained photos. Feature and sharpness readbacks show substantial detail in some excluded components. Weak connections between overlapping views were a major registration problem. Some excluded frames also had poor feature support.

The revised solve used 169 intermediate frames from the original training video to bridge weak intervals. Supplemental cameras and observations were stripped before training. The selected map retained all 185 previous camera views and added 54, for **239 of 286 original photos**. The previously empty interval contributed 22 original photos. The audited map contained 70,613 original-supported points. Median reprojection error at map resolution was 0.89 pixels, compared with 0.82 before. Some solver steps reported transient linear-system warnings. The final map passed independent finite geometry, observation, error and color checks.

The improved map reached step 4,000 under the same stock training recipe and shared GPU safeguards. The training loop took 518.95 seconds, including 140.47 seconds for the last 1,000. The terminal prune retained 71,079 triangles. An indexed RGB PLY and appearance-bearing local export passed independent validation.

## Separate walkthrough

The original and revised maps accepted the same five of 12 frozen walkthrough samples. Six rejected samples had fewer than 30 unique map-landmark matches in the baseline. The seventh had 20 pose inliers, below the minimum of 30. The expanded map did not recover a new reliable pose. Five independent per-map pose fits support the broader comparison. Two of those passed the stricter same-camera geometry check as well.

| Comparison | Mean PSNR change | Mean LPIPS change | Mean fine-band error change |
|---|---:|---:|---:|
| Five matched samples with per-map poses | +0.259 dB | +0.0093 | +0.0028 |
| Two shared camera poses | +0.575 dB | −0.0032 | +0.0364 |

Positive LPIPS and fine-band error changes indicate worse results. For the five independently fitted views, matched edge widths stayed about the same at 2.94 to 3.00 pixels of excess width and retained contrast fell from 28.62% to 27.32%. For the two shared poses, excess width fell from 3.23 to 2.52 pixels, while edge displacement grew from 0.77 to 1.29 pixels. These edge measurements cover detected edges with paired valid profiles and use means of per-view medians.

The wider map improved average pixel agreement at step 4,000. Fine-detail and edge results were mixed. Smearing remains visible and consistent reduction remains unverified. The fitted map and registered optimizer views changed together. Preserve both local outputs and all rejected-view records. No longer training was launched. Photos, video, camera poses, comparison images and model bytes stayed local.
