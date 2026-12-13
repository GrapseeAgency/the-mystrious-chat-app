# Anuxeve · Forward meadow

Open **Anuxeve-Verge-Front.blend** in Blender 4.3.2 and press **F12**. Grass now reaches the bottom of the frame, with no exposed band of soil. The small worn patch on the right is intentional: it receives the tree’s root flare.

## Editing

The scene is self-contained. It uses actual meshes and procedural materials, with no linked assets, photo cards, add-ons or scripts required. The standard Blender build supports the saved Cycles denoising settings.

- In the **VERGE** collection, hide **06 Forward meadow + buried seam** to inspect the old bank. Switch it back on for the finished foreground. The new closed soil volume extends towards the camera, beneath 49,315 additional curved grass blades and small clover clusters.
- Select a mesh and use Vertex Paint on **Pigment** to change its colour. In Edit Mode, select a blade and use Select Linked to adjust it independently.
- To place the ground in another scene, append the full **VERGE** collection. Keep the collar guide at world origin. The phone cameras use a 6.24 m projection width, a 16° downward pitch and an anchor 1.023 m from the lower edge. The collar remains 86.6% across from the left.
- This is an editable studio asset, not an app runtime mesh. No trees are bundled in this scene.

## Native views

**Verge-Front.png** is the transparent 2340 × 660 edge render. Pin it to the bottom and scale it proportionally by width. At 390 points wide its frame is 110 points tall, including transparent headroom.

**Profiles/** contains four Cycles frames with transparent space above the grass. The reference crop is 752 × 1482 at 1×. The 360 × 640, 390 × 844 and 430 × 932 profiles are rendered at 2×. **Studies/** shows the unchanged collar, a grass close-up and an angled meadow view. In Blender, select a camera, press Ctrl + Numpad 0 and match the output dimensions to the camera name.

## Provenance and checks

The starting file is `03-profile-ground/Anuxeve-Verge.blend` from archive commit `48bee8e8b6a6a9c1e9108cb5971489ad2f66e3ad`. Its SHA-256 is recorded in **verification.json**. No picture was used as a surface or backdrop. The previous 14 meshes retained their geometry, transforms and pigment values. The new collection adds eight mesh layers.

The Blender check cast rays through the 1,544,400 pixel centres of the edge camera. With grass ignored, 489,604 rays reached the old bank face in the original geometry. All 489,604 meet the new ground surface first. Neither vertical soil face is visible along those rays. This check concerns the supplied framing, not arbitrary views from beneath the terrain.

### Optional reconstruction

Use the earlier file from the archived revision, not the supplied new scene, for the first command. The extend script checks its exact hash. Use fresh output directories.

```sh
blender -b --disable-autoexec /path/to/Anuxeve-Verge.blend --python-exit-code 1 -P Source/extend.py -- rebuilt
blender -b --disable-autoexec Anuxeve-Verge-Front.blend --python-exit-code 1 -P Source/render.py -- renders
blender -b --disable-autoexec /path/to/Anuxeve-Verge.blend --python-exit-code 1 -P Source/check.py -- checks
blender -b --disable-autoexec Anuxeve-Verge-Front.blend --python-exit-code 1 -P Source/check.py -- checks
```
