# Mizue | What remains when a wisteria drops its leaves

Open **Wisteria-Mizue.blend** in Blender 4.3.2. The scene opens on frame **726**,
the trained vine in flower. For the young plant choose camera **25** and go
back to **1**. Camera **20** holds the adult scale throughout for comparison.
The complete 1–1092 animation is editable, with no start-up script required.

**Mizue-Bud-to-Bloom.mp4** samples the full arc in 8.875 seconds. The
camera tracks the cutting before switching to the fixed adult view. The clip
uses 142 different native Cycles frames, at 432 × 768 and 16 fps. The 13
higher-resolution stills include close-ups of the bud, leaf scar, young
leaflets and spring return, plus the mature and profile views.

## Follow a single node

The young leaf named `Leaf • young lateral 01.03` grows from a shoot on the
vine's second training lateral. Follow it through the first autumn. The leaf
separates and comes to rest below the vine. A small cushion of wood, a scar and
a pointed bud stay on **that same node**. The shed leaf reaches the floor on frame 135. A new leaf opens at the original node the next spring.
Cameras **36** at frame **151** and **37** at **186** study those two moments.

| Frame | Camera | What to look for |
|---|---|---|
| 1 | 25, 35 | Four leaves, a thin cutting and a small bronze tip |
| 4, 12 | 34, 31 | Paired pinnae, uneven opening and the short stalk at each blade |
| 76 | 25 | New side shoots on the searching leader |
| 121, 142 | 25, 32 | First colour and fallen compound leaves |
| 151, 186 | 36, 37 | The surviving bud and the second flush on its original wood |
| 206, 307 | 25 | Reaching upwards, then training into a standard |
| 527, 624 | 20 | The old wood and the dormant structure |
| 691, 726, 753 | 20, 21, 27 | Opening, peak flower, then shedding |
| 832, 904, 978, 1084 | 20 | Hanging pods, autumn, winter and flowering again |

## The edit

The original shoot, its age and diameter track, the six permanent arms and the
hanging flower clusters stay in place. The new work is on the leaves and the
young wood carrying them.

- Each blade begins on a short, bare section of its own midrib rather than
  directly on the main leaf axis. Bases are asymmetric and the edges curl
  towards fine tips. The petiole of each leaf curves into the first pair.
  The existing paired, odd-pinnate structure is retained.
- The young leaflets ease apart at different times. In the canopy, the same
  surface coordinates travel with the veins, wax and pigment. A line of light
  on the new bronze leaves fades as the blade darkens.
- A bud and leaf scar now belong to the shoot, not the falling leaf. Folded
  primordia sit around the growing tip. Open collection **17** for these details.
- No permanent cut or simplification was made to the archived 3,103 objects
  inside the parent scene. The flower choreography and full native timeline
  remain available. This is a working horticultural animation, not a biological
  growth forecast or a collision simulation. Training and pruning are implied,
  and the litter clears on a compressed timescale.

For botany, compare the [Royal Botanic Gardens Victoria description](https://hortflora.rbg.vic.gov.au/taxon/ad972a64-5340-11e7-b82b-005056b0018f),
[Leiden's note on young foliage](https://hortusleiden.gardenexplorer.org/taxon-16835.aspx),
[Utah State Extension on emergent colour](https://extension.usu.edu/cwel/research/vines-in-the-landscape-japanese-wisteria)
and [NC State Extension on flowering and habit](https://plants.ces.ncsu.edu/plants/wisteria-floribunda/).
The short leaflet stalks follow the range illustrated by [Compton and Thijsse, 2015](https://doi.org/10.1111/curt.12114) at the unscaled control mesh; instance scale changes with growth.
Scale, exact bud shapes and the timing of each movement are authored for this
particular stylised standard, not a record of an observed specimen.

## Lineage

Direct edit of [the Ibuki archive](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/81a2534c5d8af3c808b695e798d572b35674296f/assets/tree-birds/tree/archive/2026-12-13/10-growth-continuity/Wisteria),
Git blob `a15cb366c18f1f1fc20f8e65d789c2f19bfbfc3e`, SHA-256
`a28fdda0d93201ba762a5c2714f34aed34db87d0d30b22a8e04f28835e296ac5`.
[Reproduction and validation](source/REPRODUCTION.md) describes the editable source,
native frame proofs, archive compression and checks.

## What was measured

The on-disk results below supersede the trial values in the embedded design notes.
On the final geometry the leading bud has a short skin joining it to the stem,
checked at 506 positions across 253 frames. Both ends remained within 0.001 mm
of their respective attachments. The midribs have been thickened at each joint.

- The first cutting stands 0.353 m high, with a 6.48 mm central cane measured at
  the 84 mm station. The same plant reaches 5.424 m at frame 726; the central
  cane alone is 155.69 mm across. All 527 primary diameter samples match Ibuki.
- 815 leaf objects share 717 meshes holding 12,333 distinct blades. Their 39,114
  stored midrib-to-axis checks agreed within 0.00010 mm in control-mesh space.
  On frames 1–398, all 11,290 checked bud pivots stayed within 0.00025 mm of
  the insertion point. The lower ring on each knuckle sits intentionally below
  the leaf. Its greatest measured distance to its stem axis was 0.222 mm.
  All 44 young leaves with cast animations reached the floor.
- Frame 726 has 712 visible compound leaves and 179 flowering axes. The 66,990
  evaluated flower contacts across twelve poses stayed within 0.0017 mm. The
  winter pose at frame 978 is leafless, and 720 compound leaves are visible
  in the following flowering season at 1084.
- The framing check covers 155 sampled poses across three fixed views plus the
  tracking lens. All were in frame. The smallest margin in the 752 × 1483
  profile was about 9 pixels. Frame 726 cleared the reference name and tabs;
  fallen foliage and petals can cross text areas on 19 other sampled poses.
  Keep the interface in front when integrating. The profile is a **native
  Blender mockup**, not a live app capture or device-performance result.

All numerical geometry checks use evaluated control meshes or recorded native keys. They do not
certify all subframes or rule out overlaps between neighbouring leaves.

