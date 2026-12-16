# Checkpoint 46 · Private capture camera coverage

December 15, 2026 Pacific. [TS-T351](https://github.com/KingdomDesignsConsulting/triangle-splatting/blob/9731987859f0723d54aedd54e5419526f9fee031/Testing/TS-T351_living_room_coverage/RESULT.md) found that many excluded training photos had strong features inside disconnected camera components. Match support was weak across the boundaries of the retained camera sequence. Most rejected walkthrough samples had too few reliable scene-landmark matches.

Intermediate exposures from the original training video supported camera solving. They stayed out of optimization and were removed from the final training map. The connected map rose from 185 to 239 original photographs, retaining all previous camera views and closing the previously empty temporal interval. The revised stock model reached step 4,000 and passed local export checks.

Five of 12 walkthrough samples registered in both maps. Average PSNR rose 0.259 dB on the five pose fits and 0.575 dB on the two stricter shared camera poses. Fine-band error rose in both comparisons and edge outcomes were mixed. Smearing remains visible. Broader coverage and the refitted camera map improved pixel agreement. Consistent sharpness improvement remains undecided. Preserve both local models and keep the private source images, poses, renders and scene geometry local.

Keep the strict shared under-35% GPU rule and existing longer-run decisions.
