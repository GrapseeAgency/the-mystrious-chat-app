# Why a larger span was not a fuller crown

This is a second **private, offline** comparison on the synthetic profile-tree trajectory. There is no route, user/account data read, schema update, biological-age claim, art mesh, native mount, feed or production change. Start with [the same-bud study](profile_tree_bud_continuity.md). Do not splice these separate plants together as one lineage. Run `bash tools/run_profile_tree_crown_space.sh EXISTING_DIR`; it requires local Go, Node 20+ and `sha256sum`, creates a private output directory, and does not use a database or the network.

## Distribution, not a longer whip

The preceding wide study did produce two metres of woody extent, but an independent render revealed what its initial maximum-span metric had missed: 266 of 324 leaf mounts with positive display area sat within 0.30 m horizontally of the collar; all 32 beyond 0.50 m were in one 45° sector. After rotating sector boundaries 22.5°, they occupied only two. Width alone did **not** establish a useful fuller crown.

The new selector scores already eligible buds against **existing support distribution**. Its short look along each registered bud direction is a hypothetical extension query, not knowledge of a future shoot. The local-space term discourages repeatedly filling the same volume. A soft angular term discourages adding all long supports to one side; it has no prescribed compass sectors or foliage shell. A fork term gives an already-extending shoot a chance to produce another axis. The old eligibility, existing current energy and the bounded one-birth opportunity still decide whether *any* child can grow. The live reducer does not call this policy.

Height, woody span, projected convex hull enclosing leaf **centrelines**, median and upper-quartile leaf distance, outer occupied sectors in two orientations and actual wood forks are recorded separately. The hull is **not leaf surface, density, interception, collision, coverage of the enclosed area or a species habit score**.

| Seed 47, 720 days, 164 wood supports / 324 positive-area leaves | Old wider | Distributed reach alone | Distributed reach + forks |
|---|---:|---:|---:|
| Height × maximum woody span (m) | 1.468 × 1.894 | 1.549 × 2.066 | 1.474 × 1.797 |
| Median leaf horizontal radius (m) | 0.128 | 0.377 | 0.321 |
| Leaves within 0.30 m | 266 | 120 | 148 |
| Leaves beyond 0.50 m | 32 | 128 | 76 |
| Outer 45° sectors with at least two leaves | 1 | 8 | 7 |
| Projected convex hull of positive leaf mounts (m²) | 0.454 | 2.154 | 1.272 |
| Current supports with ≥2 actual children | 47 | 31 | 55 |

The third arm is the **preferred private visual candidate**, not because it has the largest span but because it spreads foliage while adding actual forks. To avoid settling on one attractive seed, eight new full 256-bit keys were fixed by hashing the indexed strings `anuxeve-private-maple-sector-holdout-v1/0` to `/7`. All were retained. At day 720 all eight gained fork count (old 46–48 vs 58–70), median leaf radius (0.098–0.162 vs 0.255–0.401 m), enclosing area (0.353–0.562 vs 0.856–1.491 m²) and outer-sector count (1–2 vs 5–7). The upper quartile increased on 7/8. **Absolute width was smaller in 7/8; height increased in only 3/8.** These tradeoffs and every arm's earlier checkpoints are in the JSON. A narrower but better-distributed tree can be preferable for this specific defect; only a visual review can tell if it now looks alive.

The preferred fixture has 420 possible bud IDs and 163 commitments. Reference subtrajectory: day 156 height/woody span 0.785/0.565 m; day 335 1.052/0.918; day 515 1.186/1.085; day 720 1.474/1.797. Units are metres, RH Y-up. Use the existing `sample_profile_tree_buds.mjs` reader. Its fractional and taper checks on this specific fixture cover 1,441 integer/half-day poses, 53,378 terminal joins, 68,771 lateral-diameter comparisons and 1,112,310 sampled axial radii. These are **geometry/source** checks, not bark/leaf-patch collision, device rendering, mechanical loading or a mature plant.

## Local bud enlargement instead of a seasonal blanket

The earlier exported global warm cue labelled **324/327** unopened buds as ‘swelling’ on the old wide tree's last day (and **254/257** in the new branched lineage). It did not distinguish a local expansion from a saturated cue held for many observed summer days.

A separate prospective ledger now starts from eligible, already known sites, using at most two ordinary near-budget candidates plus one geometric preference. This horizon is a **design limit**, not the observed maximum number of buds that swell on an actual maple. The ledger distinguishes a closed bud, currently increasing display size, set/resting tissue, scale opening, emergence and exposed shoot. Recorded shell accumulation does not reset or shrink when a different bud is selected. A warm outage gives no new evidence and preserves the pre-existing state. No outcome or future receipt selects a past bud; scale opening still begins at the actual same-ID wood commitment. The presentation filter eases only **after** a new sealed extent exists. Potential sites that never break are retained in the report, not thrown out.

Wide control: 154/163 eventual buds had a visible enlargement beforehand; 9 did not. Five locally enlarged buds had not opened by day 720. In the ramified treatment 136/163 were announced, 27 were not, and 18 enlarged buds remained uncommitted. At day 720 **one** latent bud was enlarging in the wide plant, **zero** in the ramified one. The actual source can produce an unannounced abrupt commitment; an artist must not backfill a false earlier expansion for those 27. Independent checks of all 2,881 quarter-day poses of each lineage preserved geometry and leaves exactly, and checked that the visual expansion never begins before its receipt. The original all-buds archives and hero macro stay unchanged.

Use `readLocalBudDisplay(parentJSON,localJSON)` from `tools/sample_profile_tree_bud_activation.mjs`. It refuses mismatched parents and companions by SHA-256. Local phase and `retainedBudSizeQ` (source), `displayBudSizeQ` (causal presentation) replace old global cues. No shell thickness/size in millimetres is supplied.

## Independent field data: check the domain before claiming calibration

The [USDA Urban Tree Database (McPherson, van Doorn & Peper, updated 2020)](https://www.fs.usda.gov/rds/archive/Catalog/RDS-2016-0005) has 14,487 inventory rows in the published CSV. Directly filtering the exact scientific name *Acer palmatum* found **38** records, **35** with positive height, average crown diameter and DBH. In that subset the observed heights range **1.9–12.0 m** (median 6.8 m). The shortest positive example was 1.9 m high, 1.1 m average crown diameter, 3.5 cm diameter at breast height. No qualifying record overlaps the reference fixture's ≤1.474 m height. The raw archive was checked against its published SHA-256 `c0c888e2531ca58b673b7c18a30a01cbd33e90bd8b041fb3483e394bd8664faf`. Reproduce with `python3 tools/audit_profile_tree_maple_reference.py LOCAL_PUBLISHED_ZIP RAMIFIED_JSON`; no addresses or fine locations are read into output, and no raw data need be committed.

That field height excludes erratic leaders; average crown diameter uses two perpendicular directions and excludes erratic branches. DBH is measured at 1.37 m or, for a low fork, just above the flared base below the fork; it is not root-collar diameter. Age there is **time since planting**, not the tree's actual age. Hence this is an **out-of-domain check**, not calibration or evidence this plant is adult. The earlier independent 11.78 cm seedling girth comparison still misses (1.64 mm vs approximately 1.8–2.1 mm). Further calibration requires actual compatible individuals with repeated stem/collar, bud position and canopy measurements, not another span threshold, adding artificial leaves, or fitting the withheld value after seeing it.
