# TS-T308 standalone CPU RGB/alpha fixture manifest

Inputs are the TS-T300 behavior contract, its pinned public CUDA behavior reference, and independent analytic fixtures. Matrices use row-major Python sequences that multiply column vectors, with an affine camera transform and +Z camera depth. Production stores transposed camera tensors. The adapter transposes those tensors before passing matrices in the oracle's column-vector convention. The standalone near plane defaults to float32 0.2. Fully behind triangles are culled. Near-crossing triangles and visible geometry with nonpositive homogeneous w raise an error. Integer centers follow the contract's NDC map. Coverage and projection arithmetic use Python double; inputs, depth keys, and separately rounded compositor arithmetic use IEEE binary32 without FMA. Equal float32 camera-centroid depths sort by original input index. Finite inputs that exceed the numerical range for derived geometry or binary32 RGB compositing raise ValueError. Legacy tile/bounding rectangle culling and historical GPU intermediate rounding are outside this standalone reference.

Run from this experiment directory with `python3 -B -m unittest -v test_oracle`. All fixtures are synthetic and consume no native or historical renderer.

| Check | Expected observable |
|---|---|
| Empty, all-behind, projected degenerate and off-screen triangles | Background RGB with zero alpha. |
| Near red and far green half-alpha layers over blue | RGB (.5, .25, .25), alpha .75, independent of submission order. |
| Equal float32 depth with reversed submission | First submitted color receives .5, second .25, alpha stays .75. |
| One float32 depth ULP | Near depth sorts first even when submitted second. |
| Equal centroids, different vertex depths | Exact centroid tie falls to input index. |
| Nonidentity camera | Camera transform reverses camera-depth order independently of projection. |
| Nonidentity homogeneous projection | Translate and divide by w to recover the analytic centered result. |
| Invalid homogeneous w and near crossing | Explicit ValueError for unsupported projection and geometry. |
| Edge, outside, inside and winding | Zero edge/outside contribution and invariant interior coverage under winding reversal. |
| Four samples across the 16-pixel seams | In the 32×24 fixture the red/alpha values are 1/6, 1/6, 1/6, and 1/3. |
| Sigma and partial off-screen coverage | The centered sample is red/alpha 1/18 when inradius is 3 and sigma is 2. |
| Alpha cutoff and adjacent float32 values | Below float32(1/255) is skipped, equality and one ULP above contribute. |
| Transmittance stop and adjacent opacity values | The stopping layer is excluded only when prospective transmittance is below float32(1e-4), with equality explicitly reached. |
| Opacity cap | A unit-opacity centered layer contributes float32(.99). |
| Layout and numerical validation | Nonpositive or excessive dimensions, invalid shapes and values, opacity outside range, and nonpositive sigma raise ValueError. |
| Finite vertices and matrix with overflowing projected area | Explicit ValueError before orientation or coverage calculation. |
| Finite projected area with overflowing edge distance | Explicit ValueError before coverage reduction. |
| Finite layer and backdrop colors with overflowing RGB result | Explicit ValueError before returning the nonfinite pixel. |
| Transposed camera storage adapter fixture | Transposing the stored affine and full projective tensors gives RGB (.5, .5, .5) and alpha .5. |
| Planar output | RGB [3,H,W] and alpha [1,H,W]. |

The oracle uses analytic winding-normalized edge distances and the triangle inradius, computed as twice-area divided by perimeter. Fixture values are independent of the implementation and use closed-form 3-4-5 triangles.
