# Saucer magnolia · Orchard

Open **Magnolia-Orchard.blend** in Blender 4.3.2. It opens on the whole tree in spring. Press F12 for the Cycles render. Jump to frame 1 and press Space to watch the tree grow. No add-ons, linked libraries or automatic scripts are needed. The detailed mesh is a Blender master, not a mobile runtime asset.

**Magnolia-Orchard-and-Profile.jpg** pairs the complete tree with the 752 × 1482 profile study. **Magnolia-Seasons-and-Detail.jpg** shows the four seasons, flowers, leaves and bark. The original Blender renders, including the two transparent profile trees, are in **renders/**.

## Editing

- **Scene 01 · Orchard.** Eight main arms retain their original origins and now take different routes into the crown. Low loaded branches reach out before turning up. The crown has overlapping fans, longer solitary tips and open sections where the branch structure shows through. The highest woody control point is 9.64 m above the origin, with a spread of about 10.62 m along the local X axis. The first major fork is at 1.90 m.
- **Scene 02** retains the earlier spring checkpoint. **Scene 03** contains the editable organ library shared by both working poses. Changing a template here affects both trees. Select the **Cup** camera in Scene 01 at frame 492 or **Obovate** at 596 for views of actual growing tips.
- **Scene 04 · Light-trained form.** This is the existing taller pose, not the whole tree squeezed into a phone. It keeps the same right-hand collar, header crop, camera and original branch identities. The lowest main branch is at 6.24 m in this pose. The two lowest sprays rise a little sooner to leave the avatar and name clear. The approved foreground grass is a separate, unchanged layer.

Each working pose retains 1,016 individually named axes. **Field / Spur wood** adds 8,389 subordinate limbs and fine shoots, and **Profile / Spur wood** adds 2,410 in Scene 04. Edit their edge cages with the Geometry Nodes modifier visible to see the tapered surfaces. The two **Spur index** texts record the parent axis, position along it, first year, vertex count and starting vertex for every new shoot. **Station index • JSON** identifies the original leaf and flower stations. Keep the annual shape keys and the matching station carriers aligned when making structural edits. Branch surfaces overlap at forks; this is not one welded mesh.

The broad bole has a weight-bearing flare, shallow fluting, healed wounds, pale patches and grain that changes with age of the wood. Nine curved tepals enclose the raised centre of each magnolia flower. Their shapes, inclination and opening times vary. The young leaves unfurl, droop, colour and fall. Small replacement buds form before the winter casings reach full size.

## Timeline and checks

The first 231 frames show the same summer season from ages 2 to 25, one year every ten frames. The mature cycle follows an authored calendar rather than a live climate model.

| Frames | What to look for |
| --- | --- |
| 1, 31, 71, 111, 151, 191, 231 | Seedling through mature canopy |
| 338, 399, 414 | Autumn, litter on the ground, then bare wood with buds |
| 471, 485, 492, 512 | Opening cups, bloom and falling tepals |
| 530, 551, 596 | Green tips, unfolding leaves and full summer foliage |
| 704, 714, 764, 779 | Colour change, leaf fall and winter rest |
| 857, 915, 961 | Returning bloom and the next summer |

On reopening, the whole tree went from 8 leaf instances to 45,624. It showed 7,288 open or opening cups at both 492 and 857. The profile pose reached 29,570 leaves and showed 3,403 cups at the corresponding peaks. At frame 764, all remaining leaf origins were at ground level or below; at 779 there were only closed buds. Selected leaves and tepals follow individual paths. Others taper away on the calendar. This is not a physical simulation of every organ.

**verification.json** records the Blender readback. It samples 58 growth times per pose for the original control geometry and 24 annual poses per set of additional shoots. The maximum measured branch-root and eligible leaf-station offsets were below 0.002 mm on those control cages. This does not test every interpolated frame, final smoothed surface or collision. The instance names “Falling”, “Field” and “P” in the report refer to released tepals from the inherited, added and profile carriers respectively.

**profile-safe-areas.json** measures the uncomposited tree alpha. At frames 485 and 596, all seven measured control rectangles had zero alpha in both 752 × 1482 renders. **Magnolia-Profile-Bloom.png** and **Magnolia-Profile-Leaf.png** add the same sky, foreground and illustrative controls used for the previous study. These are not live app screenshots or device tests. The three other cameras listed in **views.json** remain whole-specimen studies, not contextual layouts. No mobile code was changed.

## Provenance

The input is from commit **0bdd2085697cd06e14362d120a20db9c0e9fc4ce**, path **assets/tree-birds/tree/archive/2026-12-13/05-natural-profile/Magnolia/Magnolia-Saucer.blend**, blob **b1818b8fdaae937b45d52574ee0b2b23a78a47e6**. Its SHA-256 is **a40471a6f9c77060ebdbb309f8ce0b28981d81c4f4ee2162ce9adfa77e67cffc**. The original file is unchanged. Its **Verge-Front.png** is included byte-for-byte, SHA-256 **4b3272c2063c9157e641bf77a478bdb0f4e71db5a793cb49409ace002c210e88**.

The magnolia is native animated geometry, not a photograph mapped onto a plane. The distant landscape and ambient light use Sergej Majboroda’s [Meadow 2](https://polyhaven.com/a/meadow_2). The bark blends the existing shader with Charlotte Baglioni’s [Japanese Camphor Bark](https://polyhaven.com/a/japanese_camphor_bark) and [Japanese Hackberry Bark](https://polyhaven.com/a/japanese_hackberry_bark) colour and relief maps. These are material references, not a scan of the magnolia. The separate field study uses a modeled foreground and [Grass Ground](https://polyhaven.com/a/grass_ground) by Charlotte Baglioni. The seven packed maps are [CC0 assets from Poly Haven](https://polyhaven.com/license). They are not dependencies of the app.

For exact source and render commands see **source/REPRODUCE.md**.
