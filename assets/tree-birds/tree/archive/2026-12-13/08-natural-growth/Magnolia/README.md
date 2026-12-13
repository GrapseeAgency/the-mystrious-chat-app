# Annual Rings · Saucer magnolia

Open **Magnolia-Rings.blend** in Blender 4.3.2. It opens in spring on the original orchard tree. Jump to **frame 1** and scrub to **231**. The **Years** camera pulls back as the stem grows. Switch to **Field** for the unchanged long shot, or choose **Scene 04** to keep the tree fixed at the right of the profile. Use F12 for the lit view. This is editable native geometry; it needs no add-on, external texture directory or script execution to play.

The **Through the Years** sheet compares summer proportions. **Profile Years** uses the same locked framing at four ages, and **Bloom** puts the mature study beside the trained pose. **Magnolia-Rings.mp4** samples the actual scene camera from the second summer through one complete mature seasonal turn. The 384-pixel motion proof is for timing; inspect the native file for fine twigs that fall below a pixel in wide views.

## What changed

The old main arm `trunk-0` appeared low on the stem and rode upwards as the stem lengthened. In the new study, the young plant has only two short temporary side shoots. Older sections thicken in place as the leader lengthens. Each permanent arm starts only once the stem has reached its attachment height. Lower, temporary shoots thin out as permanent wood shades them. This maintains continuity between ages instead of substituting another tree.

| Frame | Summer | Woody height | Stem width | Permanent arms | Leaves |
| ----: | -----: | -----------: | ---------: | -------------: | -----: |
| 1 | 2 | 0.47 m | 13 mm | 0 | 18 |
| 31 | 5 | 2.23 m | 50 mm | 0 | 259 |
| 71 | 9 | 4.67 m | 146 mm | 5 | 1,601 |
| 111 | 13 | 6.56 m | 308 mm | 9 | 7,528 |
| 151 | 17 | 8.12 m | 474 mm | 10 | 23,791 |
| 231 | 25 | 9.63 m | 693 mm | 10 | 45,624 |

These are **Scene 01** measurements from the reopened master, not biological predictions. Height is the highest evaluated wood, not the tip of the highest leaf. Stem width is the mean of the two horizontal spans of the trunk section 12 cm above the origin, excluding the nine separate root flares. It is not breast-height diameter. The first permanent lateral appears at 1.891 m in summer 6. The existing arm `trunk-0` now starts at 2.710 m in summer 7, and is still at 2.710 m in summer 25. All ten direct forks in both poses retain their heights to within 0.001 mm on the annual control rings. The evaluated stem width increases between every annual pair in each pose.

## Calendar and cameras

- **1–231:** the same season at different ages, ten frames per year. Temporary leaf flushes, young terminal scales and smooth olive-brown wood precede older silver bark and pronounced basal fluting. The order of each flush is local to its own shoot.
- **338, 399, 414:** colour, fallen leaves, then bare wood with winter casings.
- **471, 485, 492, 512:** first bloom, open cups before foliage and falling tepals. **Cup** is the close camera for 492.
- **530, 551, 596:** leaf expansion and summer. **Obovate** is the leaf camera for 596.
- **704, 714, 764, 779, 857, 961:** colour, leaf fall, litter, winter dormancy, returning bloom and summer. The reopened file has 7,288 cups in Scene 01 and 3,403 in Scene 04 at both 492 and 857. At 779 both have only buds on the instance carriers.
- **Scene 02** keeps the previous spring checkpoint. **Scene 03** holds the shared editable organ meshes. **Scene 04** keeps the original, higher-trained pose, fixed 752 × 1482 camera and separate foreground verge. Its first permanent arm appears at 6.159 m, leaving space for the reading column; its proportions are deliberately different from an open-grown tree.

## Editing and verification

Both forms preserve all 1,016 individually named axes. The existing 8,389 subordinate limbs in the orchard and 2,410 in the trained pose are still in **Spur wood**. **Feather shoots**, **Nursery flush** and **Young tips** are temporary carriers. They are controlled by ordinary keyed meshes, per-point attributes and editable Geometry Nodes. The two **Feather history** text blocks map each shoot to its support. Keep wood and organ keys aligned when editing. The two **Spur index** texts give the retimed permanent shoot maps. The **Year** shape keys drive extension. Wood thickness and emergence are separate from organ age and seasonal colour. The lighting and mature landscape remain the Orchard setup.

**verification.json** records 24 summer samples and 17 additional seasonal frames per pose, packed-map hashes, measured stem sections, fork coordinates, organ counts and soft terminal leaf attachment residuals. These are control and mesh checks, not exhaustive tests of every interpolated frame, collision or joint. The forks are overlapping surfaces, not one welded shell. In the five rendered profile states (31, 91, 151, 485, 596), the seven original control rectangles all returned zero tree alpha, as recorded in **profile-safe-areas.json**. The study models summer growth first and then two **mature** calendar turns. It does not simulate flowering at each age, local weather, soil chemistry or user activity. Selected leaves and tepals fall individually; others taper away. This is a Blender master and profile study, not a deployed app or a mobile performance test.

## Lineage

The source is GitHub main at commit **3fa80e41baf05438e63d9dae99458c1aba51af5e**, file `assets/tree-birds/tree/archive/2026-12-13/07-species-realism/Magnolia/Magnolia-Orchard.blend`, Git blob **7a1c92dc5e304f0a3c07541de4edec9e877705ee**, SHA-256 **acbb7f048ce68231a1be3ca9f65e6431f0b59035aa6221495b109e8a9a2bc992**. The source script verifies this input before any edits. The separate front grass from its renders directory is unchanged.

The seasonal and structural references are [UF/IFAS, Magnolia × soulangeana](https://ask.ifas.ufl.edu/publication/ST386) and [UNH Extension, How Trees Grow](https://extension.unh.edu/blog/2025/01/how-trees-grow-part-i). Growth rates, dimensions and shoot counts are visual choices for these existing poses. The packed landscape is Sergej Majboroda’s [Meadow 2](https://polyhaven.com/a/meadow_2). The inherited shading includes Charlotte Baglioni’s [Japanese Camphor Bark](https://polyhaven.com/a/japanese_camphor_bark), [Japanese Hackberry Bark](https://polyhaven.com/a/japanese_hackberry_bark) and [Grass Ground](https://polyhaven.com/a/grass_ground). These [CC0 Poly Haven assets](https://polyhaven.com/license) provide lighting and surface texture; none substitutes for the tree model.

See **source/REPRODUCE.md** for the native authoring and proof commands.
