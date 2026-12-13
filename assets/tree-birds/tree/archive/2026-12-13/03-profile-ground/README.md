# Anuxeve · Verge

Open **Anuxeve-Verge.blend** in Blender 4.3.2. The scene opens on the lower edge of the profile. Press **F12** for the Cycles render or orbit with the middle mouse button to inspect the bank. Use the official Blender build for OpenImageDenoise. No scripts, textures, add-ons, linked trees or network access are needed to use the asset.

## Planting and placement

Append the **VERGE / Root-collar origin** collection, not the studio. Align the tree to the circular empty at world **(0, 0, 0)**. Move the tree vertically until the outer root tips disappear into the soil. The ground and grass remain independently editable. Use Vertex Paint on **Pigment** to recolour a layer; select a blade in Edit Mode and use Select Linked to isolate it.

The root collar sits **86.6% from the left**. On a 390 × 844 profile it lands at (338, 780), measured from the top left. The highest grass reaches about 89 points from the bottom. Keep the ground pinned to the lower edge, scaling it by width, not by screen height.

- **Verge-Edge.png** is the transparent 2340 × 660 lower strip. At 390 points wide, it occupies 110 points including transparent clearance.
- **Profiles/** contains transparent, full-height ground-only frames for three sample layouts, each at 2×. The empty area is intentional.
- **Verge-Profile.png** is a 390 × 844 placement study at 2×, not a screenshot of the app. The mock controls are illustrative. A temporary copy of the separate Magnolia portrait tree, at frame 596, was placed at 1.14× scale with its origin 4.4 cm below the guide to show root contact. The right side of the crown is intentionally cropped. This proof does not contain any changes to the app or the tree file.
- **Studies/** shows the soil detail, full 3D volume and the same collar before and after placing the proof tree. Only the profile study and planted close-up include a tree.
- **verification.json** records the reopened model and checks on the three PNG frames. **Source/** contains optional Blender Python source. Running bank.py from a fresh background Blender session writes a new file under Source/Rebuilt, not over the delivered asset.

The fourteen mesh layers include a closed, contoured bank, soil clumps, grit, feeder roots, 40,678 individual grass blades, seed heads, clover, ribwort and fallen leaves. This is an editable art master, not a mobile runtime mesh. The seven orthographic cameras share the ground. To change views, select a camera, press Ctrl + Numpad 0, then set the output dimensions to match its name.
