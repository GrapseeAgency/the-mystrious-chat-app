# Magnolia × soulangeana

Open **Magnolia.blend** in Blender 4.3.2. The file opens on the main tree at full bloom. Jump to frame 1 and press Space to see it grow. No add-ons, external textures or script permissions are needed. Use Rendered view or F12 to see the seasonal colour, translucency and light. Solid view shows the geometry but not the colour animation.

## Where to look

| Frame | Stage |
| ---: | --- |
| 1 | Age 2. The leader is about 54 cm tall. Use the Sapling camera to see the small leaves. |
| 31 / 71 | Ages 5 and 9. The first scaffold limbs branch out. |
| 111 / 151 / 191 | Ages 13, 17 and 21. The lower arms spread as the trunk thickens. |
| 231 | Age 25. The highest woody tip is about 5.44 m above the base. |
| 338 / 399 | First autumn and winter at maturity. |
| 415 / 471 | New year and bud break. |
| 492 | Open cups on bare branches. The Cup camera gives a close view of one flower. |
| 551 / 596 | Leaf expansion and summer canopy. |
| 704 / 714 | Autumn pigment and staggered leaf release. |
| 764 | Bare branches with closed bud casings. |

The first 231 frames compare summer growth, ten frames per year. The mature tree then runs through the end of that year and a new seasonal cycle, one frame per day. Frames 415 to 764 show the mature calendar from day 1 to 350. The short bare interval between flowering and leaf-out is deliberate. Calendar timing and age are art controls, not a forecast for a particular climate.

The **Portrait** camera stays fixed across ages. The **Fixed source framing** camera uses the original 245° direction and 8.8 m orthographic scale. **Sapling**, **Cup** and **Trunk** are separate close-up cameras. To switch, select a camera in the Outliner and use Ctrl + Numpad 0. Return to Portrait before playing the full sequence.

## Editing

- **01 · Living study** contains the working specimen. Move the whole plant with the specimen-origin empty. The individual woody axes retain their source names, hierarchy and yearly shape keys. Edit the relevant shape key rather than changing the object transform in isolation.
- **02 · Earlier spring** keeps the opening checkpoint for comparison. Its geometry is separate from the animated tree.
- **03 · Editable organ library** holds the 16 blades, 16 double-surface flowers and six bud exemplars used by the main scene. A template edit affects its instances. To change flowering or leaf timing, edit the named attributes on the seasonal point meshes. The Text Editor's **Station index • JSON** gives the point-to-organ lookup.
- The leaf and flower anchors have their own keyed point positions. Moving a branch alone does not automatically move those keys. For a large structural revision, edit the source and regenerate, or adjust the corresponding points and verify joins afterwards.
- The lighting stage, floor and cameras are in their own collection. Hide the floor and turn on Film > Transparent for an isolated tree.
- Supplied stills use Cycles CPU with OpenImageDenoise. In a Blender distribution without that feature, leave denoising off and raise the sample count.

## What was continued

Source: GrapseeAgency/the-mystrious-chat-app, revision cf183ac9dfa7dafa67983e1ce06a2c3799b121d6. The newer magnolia/lifecycle directory contains the V67 authoring source, not a native scene. The native starting point was the recovered Magnolia-Spring-Bloom.blend, Git blob c6b9b469df43489793f6fadc0b3eaf76e4a959b7. The original 319 branch objects continue into the expanded 1,016-axis framework built from V67 seed 92381. The earlier V46 draft was not used.

The growth rig samples the V67 woody paths at each whole year from 2 to 25 and follows the original leaf and flowering stations. It adds surface irregularity, root flares, collars, neighbouring blades, lateral flower spurs, veins, stamens and seasonal animation. The new fit therefore does not inherit the earlier model's collision or flower-size certificates. Some overlapping foliage and cups are possible. Selected leaves drift and settle; others disappear as they shed. This is an authored Blender sequence, not a physical simulation of wood, wind, fruiting or decay.

**verification.json** records the checks performed on the saved file. The reported distances compare actual instance origins to the named woody control axes before surface subdivision. They do not certify every triangle contact or every in-between frame. There was no runtime export, app integration, mobile profiling or GitHub change.
