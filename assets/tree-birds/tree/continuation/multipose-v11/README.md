# Shared nine-sample leaf correction (research preview)

This additive replay preserves the published authored continuation. It does not replace the old replay or enable Profile.

Run from the repository root:

```sh
bash assets/tree-birds/tree/continuation/multipose-v11/rebuild.sh NEW_OUTPUT all
```

A single documented date can replace `all`. Blender 4.3.2 and Python with NumPy were used. Existing continuation inputs, author, original stage and leaf/bark prototypes at commit `68ffad510ed842e5a63377772db7ea45eed91b86` are dependencies. No private source or sketch is required. Compact serialized deltas reconstruct exactly the nine authored pose hashes against the published day1080 output; these are explicit dated fixtures, not an interpolation or biological growth model.

## Measured result

Dates: 1079, 1079.25, 1079.5, 1079.75, 1080, 1080.25, 1080.5, 1080.75, 1081.

Baseline detected crossing pairs: 4,3,3,1,0,3,7,6,10. With one shared policy: 0 at all nine dates, over 5,747,752 possible blade-pair observations. Sixteen evaluated leaves change at every date. All other evaluated leaf geometry and all wood geometry remain identical; attachment IDs, organ IDs, scales and socket locations are unchanged. Maximum measured stalk-base-center displacement is 2.486410087150353e-16 m. New corrections solved within 6-degree Euler components and half-weight original stalk-anchored flex. The earlier v10 correction remains represented in the baseline policy.

## Critical limitations

`BVHTree.overlap` detects the reported non-coplanar crossings but misses identical coplanar triangles. The included independent analytic regression deliberately documents this false negative at t=.25, where a triangle moving as z=-1+4t coincides with an identical fixed XY triangle. Endpoints and midpoint also miss the event. Thus zero detected pairs is NOT proof of no contact, adequate clearance, or continuous motion. The known failing real leaf pair replays from five triangle contacts to zero at day1079.

No quaternion/gust/wind sweep, continuous growth, physical load, bird perch, seasonal cohort clearance or native Profile acceptance is established. Seasonal source-state work is separate; raw seasonal poses still have detected intersections and must not inherit this acceptance. No calibrated physiology is claimed.

`evidence/contact-*.json` and `evidence/preservation-*.json` are independent evaluated Blender receipts. `evidence/interval-regression.json` is a separate regression, not a sweep certificate. `solve_shared.py` records optimization history; it needs evaluated state fixtures if rerun, but the deterministic correction replay does not require optimizer state or archives.
