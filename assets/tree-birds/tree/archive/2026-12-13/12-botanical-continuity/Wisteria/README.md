# Kasumi | One flower at a time

Open **Wisteria-Kasumi.blend** in Blender 4.3.2 at frame **726**. Camera
**38** rides with one flower on the front hanging spray. **39** looks across
the neighbouring cascade. For the whole vine, select **20**, or start from
the cutting at frame **1** through **25**. The 1,092-frame scene is editable
and plays without a startup script, external image or linked library.

## A spring in close-up

[Play the flower study](Kasumi-One-Flower-at-a-Time.mp4) · 6.53 seconds,
15 fps, 98 successive Cycles frames, **670–767**. The camera changes,
but the scene clock never skips a frame. This is the flowering interval,
not a summary of all 1,092 frames.

- Follow the same front spray: [bud stage](Kasumi-Buds.png) →
  [opening](Kasumi-Opening.png) → [unfurled banner](Kasumi-Banner.png).
- Compare the [canopy](Kasumi-Cascade.png) with the
  [last buds at the tip](Kasumi-Tip.png).
- At **5.47 s** (frame 752) the upper petal near the centre is still
  attached. Compare [that instant](Kasumi-Before.png) to
  [three frames later](Kasumi-After.png).
- Step back to the [whole trained vine](Kasumi-Adult.png) or the
  [phone composition](Kasumi-Profile.png).

## What changes on the vine

Look down one spray in late spring. The first open flowers are nearest
the wood. Farther down, green-violet stalks stretch, small folded buds
turn outwards and the pale upper petals unfold. The opening travels down
the spray. Older flowers grow paler and tip forward before the fall.
Follow a cast petal in camera **41**. It leaves an opening on that flower.

In Mizue, two blossoms shared an insertion point and a clock. Here, both
are still present. Each of the original 179 axes carries its own succession
of flowers. The 3,153 two-flower controls now open into 6,306 separately
editable objects. Every flower retains its own inherited 152-vertex
control island, with five teeth added to the calyx. Select the original
carrier name for its first blossom. Its mate has the same **Kasumi pair**
value, but **Island** set to 1.

- The two wings fold around the shorter keel. A short claw, a split at the
  top of the banner and a light, streaked throat break up the earlier round
  spots. Each flower has its own shape, pigment, weight and unfolding time.
- The 156 previously animated loose banners now hand off the actual
  25-point sheet of their respective flower. Once the banner leaves, it is
  absent from the donor. The next spring restores that flower.
- The main stem, permanent training arms, retained winter buds, juvenile
  leaf scars, twisting renewal shoot, adult leaves, roots and seed pods
  were not replaced. The original 3,103-object early collection remains.

## Botanical basis and limits

The sequence down the hanging spray follows the
[New York Botanical Garden account](https://sweetgum.nybg.org/science/world-flora/monographs-details/?irn=7139).
For the elongated inflorescence, wing shape, folded keel, divided banner
and nectar guide see [Compton and Thijsse (2015)](https://doi.org/10.1111/curt.12114)
and [Compton et al. (2019)](https://pmc.ncbi.nlm.nih.gov/articles/PMC6610001/).
[Royal Botanic Gardens Victoria](https://hortflora.rbg.vic.gov.au/taxon/ad972a64-5340-11e7-b82b-005056b0018f)
describes the pale violet and yellow marking above the darker wings.

This is an artist's rendering of a trained garden plant. Some flowers are
deliberately large for legibility in a phone profile; their dimensions
and seasonal timing do not represent a measured botanical specimen.
Only the selected banners are carried individually through the air. Other
spent flowers recede into the canopy on the existing compressed clock.
The wind is animated, not a collision simulation. Branches, petals or leaf
edges may overlap, and fast-moving litter can pass behind text. Keep live UI
above the plant. The profile is a Blender mockup, not a live app or device.

## Source

Direct continuation of the
[verified Mizue archive](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/87f9aa2c595547152d876b8a36183b28afeb0659/assets/tree-birds/tree/archive/2026-12-13/11-living-tree/Wisteria).
Input Git blob `17a806a8850cd32d22a365f903e7c55c03cdb97b`, SHA-256
`592094a5353d609582606c0509f04ac22f560a4047682a4a6e85327da6b86808`.
[Reproduction and validation](source/REPRODUCTION.md) describes the edit,
native proof scripts, and the limits of the checks.

## Reopened file checks

The profile still uses its original right-hand stem, with the changing
canopy to the left. Compare **Mizue** and **Kasumi** on frame 726. The
overall size is almost unchanged. Open a spray close to see the difference.

| Frame | Still folded | Unfolding | Open shape | Visible controls |
| --- | ---: | ---: | ---: | ---: |
| 668 | 5,992 | 314 | 0 | 6,306 |
| 687 | 3,864 | 1,539 | 903 | 6,306 |
| 707 | 1,419 | 1,521 | 3,366 | 6,306 |
| 726 | 34 | 673 | 5,599 | 6,306 |
| 745 | 0 | 2 | 5,762 | 5,764 |
| 762 | 0 | 0 | 1,850 | 1,850 |
| 1,084 | 34 | 630 | 5,642 | 6,306 |

These are **In bud** key weights (≥0.95, between, ≤0.05). An open shape
can be fading or losing a banner. Controls may overlap or be behind leaves.

- The 12,254 opening-midpoint comparisons across the two springs all
  progressed down the spray. The middle interval between neighbouring
  openings was about 1.41 frames. At 726, neighbouring insertions had a
  median spacing of 9.42 mm along the local stem direction in world units.
  The median near-rim width across the fully open banners was 24.52 mm.
- In 20 poses, all 111,258 checked flower-stalk centres stayed within
  0.0021 mm of the animated axis on the native controls. The 156 cast
  banners were within 0.00025 mm of the donor's surface at its last full
  pose, before render smoothing. Each donor lost the sheet on the next
  frame and had it back on frame 1084. The incoming sheet's own keyed pose
  agrees with the dependency graph on its first visible frame.
- All 527 main-cane diameter samples match Mizue. As before, a 0.353 m
  cutting with a 6.48 mm central cane grows into a 5.424 m trained plant
  at frame 726, with a 155.69 mm central cane inside the braid. All 44 young
  leaves in the original leaf-fall study landed again.
- All 155 sampled frames were inside the three fixed views and the original
  tracking camera. The largest edge difference in the 752 × 1483 profile was
  under 0.46 px. The name and tabs are clear at frame 726. Other samples
  still record 19 frames with airborne geometry crossing interface zones.

See `attachment-check.json`, `lineage.json`, `cutting-checks.json`,
`blade-checks.json`, `verified.json` and `primary-growth.csv`. These are
checks of the shipping native file, not extrapolations from earlier studies.

