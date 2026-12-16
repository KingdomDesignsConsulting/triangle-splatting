# TS-T350 · Private indoor video reconstruction

A stock Triangle Splatting worker reached step 4,000, saved the verified pre-prune and post-prune checkpoints, and completed 3,999 Adam updates. The final 1,000 steps took 122.09 seconds against the 570-second limit. The connected training map used 185 of 286 extracted photos and 47,473 sparse points. The remaining photos stayed preserved. The model contains 48,450 post-prune triangles. A local indexed RGB PLY passed independent parsing. The native CPU reader also rendered three views from the appearance-bearing export.

The separate walkthrough never entered map fitting or training. Five of 12 fixed temporal samples met the frozen camera-pose criteria. Paired comparison on those five gave mean PSNR 13.05 dB at 3,000 and 13.09 dB at 4,000. Mean SSIM changed from 0.612 to 0.615 and mean LPIPS from 0.498 to 0.487. Detail errors and visual artifacts remain at both checkpoints. Seven views stayed unscored because camera localization fell below the acceptance criteria. The evaluation covers the five accepted frames. Full-route fidelity remains unverified.

Training and scoring passed the strict under-35% shared GPU launch checks. The input media, poses, test comparisons, and verified model artifacts remain local. Retain the 4,000 result as the first local capture checkpoint. No longer training was launched.
