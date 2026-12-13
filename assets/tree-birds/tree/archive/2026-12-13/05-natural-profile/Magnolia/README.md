# Magnolia × soulangeana · Saucer study

Open **Magnolia-Saucer.blend** in Blender 4.3.2. The file opens at flowering in Scene 01. Jump to frame 1 and press Space to see the whole specimen grow. Use Rendered mode or F12 to see tissue colours, translucency and seasonal change. No script permissions, linked libraries, external textures or add-ons are needed.

**Magnolia-Profile-and-Detail.jpg** compares the whole tree with the Anuxeve placement and flower and leaf details. **Magnolia-Season-Study.jpg** shows the same camera through four seasons plus four close views. **Magnolia-Saucer.mp4** plays through growth, leaf fall, winter, bloom, tepal fall and fresh leaves.

## Two poses, one family of organs

- **01 · Magnolia | Saucer** continues the portrait edition’s planted root, divided fan and asymmetric low scaffold. This is the full specimen. The original three full-height cameras are retained. For the macro views, select **Cup** at 492, **Obovate** at 596 or **Collar** and **Cambium** at 764. Ctrl + Numpad 0 makes the selected camera active. Match the output aspect to the supplied PNGs.
- **02 · Earlier spring** preserves the older native spring checkpoint.
- **03 · Editable organ library** contains the shared 16 blades, 16 nine-tepal cups, six buds and one shed tepal. Editing these meshes affects both working poses.
- **04 · Anuxeve | Light-trained form** is a separately editable pose of the same named axes and stations. A longer clear trunk rises on the right, and individual branches follow different arcs towards the header. The intentional crop at the right edge belongs to this pose only. The transparent camera output contains the tree, not the screen or the grass. The profile presentation layers are independent so the trunk can be reused.

The rose outsides and light porcelain linings now have different silhouettes. Three spreading outer tepals, three ascending middle ones and three upright inner ones open at the shoot ends before the leaves. The cups relax as the first tepals begin to fall. Young blades unfold to a broad outline with a tapered tip; the midrib and fine veins move with them. Mature bark has small horizontal pores and raised, healed branch scars. The tips of the branches bend back upwards.

## Timeline

| Frame | Stage |
| --- | --- |
| 1 / 31 / 71 | Ages 2, 5 and 9, in summer |
| 111 / 151 / 191 / 231 | Ages 13, 17, 21 and 25 |
| 338 / 399 | First mature autumn and winter |
| 471 / 485 / 492 | Splitting buds, spring display and open saucers |
| 512 / 551 / 596 | Tepal fall, unfurling blades and summer |
| 704 / 714 / 764 | Gold, leaf drop and closed buds |
| 857 / 915 / 961 | Return of flowers, fresh growth and the next full canopy |

The first 231 frames compare summer poses, ten frames per year, then switch to a compressed seasonal calendar. These are authored timings, not a climate prediction. The lower branches, shoulders and fine shoots retain distinct motion. Each branch and station keeps the same attachment coordinate on its parent segment as the parent changes. The shape-key playback curves provide the easing. When editing, keep the annual clocks aligned and adjust the point carriers with their branches; see **Station index • JSON** in the Text Editor. The separate meshes overlap at the joints rather than forming one welded manifold.

Selected leaves and tepals follow explicit arcs that turn and settle. Other organs taper off at their end dates. This is animation, not a physical simulation of every falling organ. The video is a fixed-camera motion proof, not an assembly of stills. It uses 215 direct Blender Cycles renders across frames 1–600, with a smooth nonuniform time mapping. At 20 fps it runs 10.75 seconds. The proof reduces subdivisions and uses soft orientation lighting at 326 × 706. The stills use full studio materials and lighting.

## Anuxeve placement

The supplied phone design’s inner rectangle measures **752 × 1482**. The two **Magnolia-Profile-…png** studies use those proportions, with the avatar over the header edge and the tabs clear below. The raw tree plates in **renders/** are native 752 × 1482 RGBA output. The profile pose and the independent grass foreground share the same 6.24 m-wide field, 16° elevation and collar at 86.6% of the width. **Verge-Front.png** is the grass-covered lower edge rendered separately from the revised Anuxeve Verge. The illustrative controls and sky are recreated from layout measurements, not from a captured app or a live phone. No app files were changed.

**profile-safe-areas.json** measures the raw tree alpha in seven rectangular control areas for both displayed poses. This does not test all frames or all possible text lengths. **views.json** contains the separate whole-tree camera guides. **verification.json** gives the reopened-file measurements and their scope.

### Reopened geometry

Both poses retain 1,016 named axes. In the whole-tree pose the first arm starts at 1.90 m and the tallest woody tip reaches 9.28 m. In the profile pose the first arm starts at 6.24 m and the tallest tip reaches 11.55 m. These are different modeled forms, not camera crops of one identical pose.

The support check samples 58 growth frames per pose, including all annual keys and every halfway point. The largest measured branch-root offset from a parent control centerline is below 0.002 mm; so is the largest eligible leaf-station offset. These measurements are on the pre-subdivision control cages. They do not certify every final surface or every time between samples.

Scene 01 grows from eight leaf instances at frame 1 to 22,759 at frames 231, 596 and 961. At both 399 and 764 the last 52 leaf instances are on the ground, not in the canopy. At 414 and 779 the litter has cleared, leaving only 1,796 bud instances. The open and opening cup count is 1,776 at both 492 and 857. Both displayed profile frames showed zero tree pixels within the seven measured control rectangles.

## Provenance and sources

The starting point was read directly from commit **48bee8e8b6a6a9c1e9108cb5971489ad2f66e3ad**, path **assets/tree-birds/tree/archive/2026-12-13/02-portrait-refinements/Magnolia/Magnolia-Portrait.blend**, blob **32c7d8d1d5daa1fe5cd329e3eb150cca1f0098cc**. Its SHA-256 is **a87d4b40029e16cf8758a074eaefb24462b07e7f14953a714757f190fd15cdb5**. The previous native file is unchanged. It is needed only to reproduce the edits from source, not to use this edition. The companion revised grass master’s SHA-256 is **741ae7d4d8f336740bfbd1ce8442fc59bf507e190b59c1630452d63d73ac9476**. The included grass plate’s hash is checked by the presentation script.

See **source/REPRODUCE.md** for exact commands. This file is an editable Blender master, not a runtime mesh or a device-performance assessment.
