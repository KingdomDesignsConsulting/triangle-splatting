# Selected 4,000-step intervention

Freeze the stock recipe with one changed resolved option, `densify_until_iter=2001` in place of 1001. This adds a stock growth event at step 2,000 in place of the scheduled prune at that boundary and extends the existing size regularizer through step 2,000. The same stock prune rules still apply at 3,000 and 4,000.

Use exactly the same training image bytes, map, resolution, seed, camera order policy, nominal horizon and renderer as the sealed TS-T351 run. Compare the new full 4,000 result to the prior 4,000 result at the same fixed accepted walkthrough poses. The fresh run measures the combined effect of the stock recipe change, including its longer growth and size-regularizer window. Record the actual structural events and terminal result.

The 12 training-view CPU mechanism screen found broad projected triangle support contributing most of the alpha, including around visible edges. Deleting wide triangles or multiplying sigma to steepen their falloff reduced training fidelity in the unchanged checkpoint. Proceed with the growth candidate to increase the model's chance of fitting local detail while retaining broad support. The CPU proxy selected this candidate without access to held-out outcomes.
