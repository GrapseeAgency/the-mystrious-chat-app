# Camellia V2.1 independent winter phenology verification

**Read-only new verifier candidate. No native execution in this source-only checkpoint; the earlier reopen failed. The exact V2.1 editable clean Blender master and its author, growth, organ, graph and material source remain unchanged.**

The original V2.1 independent verifier successfully passed its preceding canonical graph, connected anatomy/topology, root/shape, and true petal mesh morph assertions; it stopped at f648 on a shared rule expecting visible dormant buds and *zero flowers by scale*. That gate conflates flower-object scale with actual open-petal geometry. The exact sanitized failure receipt records the reached stage and provides no forged success/numerical values. The private actual failure log is retained separately.

## Species-specific winter bloom

Missouri Botanical Garden's [Camellia japonica Plant Finder](https://plantfinder.mobot.org/PlantFinderDetails.aspx?basic=Camellia+japonica&isprofile=0&taxonid=287331) notes that the species can flower during the latter part of winter in warm winter settings and later in spring in cooler locations. The [NC State Extension species account](https://plants.ces.ncsu.edu/plants/camellia-japonica/) describes an evergreen shrub/small tree flowering in late winter into early spring. The [Rhododendron Species Botanical Garden](https://rhodygarden.org/eb-rhododendron-arboreum/) documents spring-flowering R. arboreum. The scene itself states a sheltered temperate/subtropical garden; the illustrative animation frames are developmental time, not a claim of precise calendar dates or a named cultivar.

The exact unchanged source gives Camellia return opening starts f635–677 and Rhododendron starts f661–695. Camellia's existing uniform f648 timeline marker `Winter dormant flower buds` is imprecise, but its actual staggered Camellia geometry is biologically reasonable. This source-only revision does not modify the native file or marker. It distinguishes closed protective buds from emerging folded petals and subsequently truly unfolded flowers. The old source still correctly has no enlarged corollas by f628. Source-derived expected counts (not native verification):

| Frame | Closed bud sites | Partially emerging, enlarged corolla | Substantially unfolded (>60%) | Almost full (>90%) |
| --- | ---: | ---: | ---: | ---: |
| 628 | 515 | 0 | 0 | 0 |
| 648 | 389 | 99 | 0 | 0 |
| 659 | 236 | 226 | 0 | 0 |
| 680 | 0 | 289 | 226 | 109 |
| 710 | 0 | 0 | 559 | 500 |
| 720 | 0 | 0 | 559 | 559 |

At f648 there are 559 visible protective bud meshes, including the early transition sites; 389 sites are still closed, 99 enlarged corollas are partially emerging, and the largest *actual corolla unfold position fraction* is about 0.3103. Source-selected earliest returning flower site 152 is visibly emerging; later site 2096 remains closed. Both have fully open tissue by f720. At f648 Rhododendron has 524 still-closed bud sites, no enlarged corolla. This is an explicit difference in species biology and source timing, not a general exemption from seasonal checks.

## Stronger native test, exact same master

The candidate keeps all prior independent graph, topology, shape, true first-cycle petal morph, adult evergreen growth, fruit and scene integrity checks. At six Camellia winter frames it compares 559 individual flower sites across four evaluated native values each (bud scale, corolla scale, fruit scale, geometric petal position fraction): 13,416 numeric checks against the exact authored sampled F-curves, with 5e-5 numerical tolerance and exact discrete cohort counts. Pure-source thresholds have margins greater than this tolerance. Actual native evaluated mesh vertex positions at early and late sites f648 and f720 independently confirm true partial, closed and fully open tissue shape. Biological progression and distinct cohorts are mandatory. The earlier misleading scale-based `states.open_corolla_instances` remains an old quantity for comparison; the new `camellia_winter_native_cohorts` is authoritative for actual petal opening.

No new authored scene, no file changes to old source or master, no renderer, no app claim. The verifier-only guard is strictly narrowed to Camellia, reopen mode and exact clean SHA. Native binary, all network/CPU/memory/wall limits unchanged. The original failed execution is not retried under its old guard.

Run only after explicit sole native-lane grant from root, fresh paths, source pins, exact clean read-back hash and host lock confirmed. `$D` is this exact new source directory and `$P` the Camellia workspace.

```bash
flock -n /tmp/anuxeve-native.lock /usr/bin/python3 -I -B "$D/guard_native_author.py" \
  --permit ROOT_COORDINATED_CAMELLIA_V21_WINTER_PHENOLOGY_REOPEN_ONLY --mode reopen --species camellia-japonica \
  --input "$P/native-v21-anatomy-codec-clean/Camellia-Japonica-Winter-Rose-v2.1-Anatomy.blend" \
  --sha256 c6ad2c5ed9b4fdd903414bd8da2fd082f3575e6b6d0f7b3fa7ef66580cf8be51 \
  --output "$P/native-v21-camellia-winter-reopen" --state "$P/native-v21-camellia-winter-reopen-state"
```

Same 150s reopen wall cap, 2 CPUs, 6 GiB AS, 2,800 MiB RSS, 4.5 GiB host floor, 96 MiB file limit, and network-denial guard. No retry, author/save/render, second species or concurrent job. Successful native evaluation and actual visual scout remain distinct future steps.
