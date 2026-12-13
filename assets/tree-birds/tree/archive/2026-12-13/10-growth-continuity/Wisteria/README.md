# Ibuki | The first years of a Japanese wisteria

Open **Wisteria-Ibuki.blend** in Blender 4.3.2. It opens at the inherited adult
bloom (frame 726). Switch to camera 25 and rewind to frame 1 to follow the young
cutting. Use 20 instead to compare its height against the mature vine at a fixed
scale. The complete 1–1092 scene is editable without running any Python.

## What to watch

| Frame | Detail |
|---|---|
| 1, 12 | Four young leaves and the first growth around the base of the cutting. |
| 46, 76 | The search of the growing tip. Its base stays put while the free end curves. |
| 95, 121 | Side shoots bend under open leaves, then the first leaves turn and fall. |
| 142, 163 | Leaf litter lies below the pruned framework; the plant enters its first rest. |
| 177, 206 | New copper and lime foliage unfolds from the surviving nodes. |
| 277, 307, 399 | New terminal leaf pairs follow the leader as the six upper arms develop in turn. |
| 527, 624 | The established collar and trained crown; later, the dormant structure. |
| 691, 726, 753 | Hanging flowers opening progressively, then shedding. |
| 832, 904, 978, 1084 | Pods, gold, winter and another flowering season. |

## What changed since Shizuku

- The original stem and its extending leader now carry an uneven searching motion
  near the tip. Eight temporary side shoots flex at different times. A young
  root flare meets the ground before the original surface roots take over.
- Seventy-seven existing juvenile leaves now open, tip towards the light and
  follow their own moving stem or shoot nodes. A fine vein pattern uses
  coordinates on each leaflet, so it stays in place when the blade unfolds.
- Forty-four of those compound leaves carry their own motion from autumn colour
  through release, tumbling, ground contact and drying. They are not swapped
  for still images. A single older stem leaf retained into adult years keeps
  its original release animation. The 28 upper tip shoots and their paired
  leaves now expand as the leader reaches across the crown.
- The mature cultivar, bark, flowering axes, floret meshes, return shoot and
  seasons are inherited. This edit is concentrated on the early years, not a
  redesign of the established plant.

Cameras 31–33 are detail lenses for the cutting, fallen foliage and reaching
shoot. Camera 21 provides the reference profile framing. The profile proof uses
a separate verge and reconstructed UI in the render process only.

## Interpretation and limits

This is an authored, compressed animation, not a biological clock or physics
solver. Training and pruning are implied; no trainer or stakes are rendered.
The first ground litter clears on an accelerated schedule. Leaflets can touch
or overlap, particularly as they fall. Numerical contact checks are on whole
frames, not every subframe. The profile mockup is not a live app or device test.

The compound foliage, timing of the hanging sprays and training as a standard
follow [NC State Extension](https://plants.ces.ncsu.edu/plants/wisteria-floribunda/)
and the [RHS wisteria guide](https://www.rhs.org.uk/plants/wisteria/growing-guide).
The growing-tip motion is an artistic application of
[circumnutation in twiners](https://pmc.ncbi.nlm.nih.gov/articles/PMC5696393/),
not a measured trajectory or growth rate for this specimen.

## Lineage

Direct continuation of GrapseeAgency/the-mystrious-chat-app, main commit
[57b63b11](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/57b63b11f4a9bc9f0118da1522060eea8131be3d/assets/tree-birds/tree/archive/2026-12-13/09-seasonal-detail/Wisteria).
Input: Wisteria-Shizuku.blend, Git blob 0c08fe52f3db0af217e91459ec9119c99720abfa,
SHA-256 d3daec4dd0e9b6c253bb3201715b20c369b9f60bce3a3f38d179a48755cb8f84.
Earlier scripts and design notes embedded in the file are historical records.
For exact reproduction and validation, see [source/REPRODUCTION.md](source/REPRODUCTION.md).

### Readback of the shipped file

At frame 1 the cutting stands 0.350 m above grade with a 6.48 mm primary
stem measured 84 mm up the axis. At frame 726 the trained plant reaches
5.422 m including foliage and flowers; the retained mature core measures
155.69 mm at that same section, excluding the braided stems. This records
the dimensions of the authored asset, not a universal growth model.

- [Cutting check](cutting-checks.json): 8,543 attached leaf bases, 1,104
  lateral bases and 1,012 tip contacts across all 398 early integer poses.
  Largest deviation among these checks: under 0.005 mm. All 44 revised
  casts land; their lowest observed resting surface is 18.28 mm above the
  scene origin on the 18 mm-high studio floor.
- [Lineage](lineage.json): the six arm emergence frames and all 527 primary
  thickness samples are unchanged. The last change at measured frame 456
  is less than half a pixel; from measured frame 471 onward the mature
  profile bounds match the source at the report's precision.
- [Framing](verified.json): all 149 sampled poses remain inside cameras
  20, 21, 22 and 25. No vertices enter the marked UI text zones through
  the training sequence or at the full-bloom frame. Inherited falling leaves
  and petals enter them at 19 later samples. Render text above the plant.
- [Flowers](attachment-check.json): 66,990 inherited pedicel contacts at 12
  spring poses were checked again; maximum offset below 0.002 mm.
