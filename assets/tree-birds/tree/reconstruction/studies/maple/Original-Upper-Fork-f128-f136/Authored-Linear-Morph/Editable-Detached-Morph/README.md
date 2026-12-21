# Maple upper fork: editable original wood morph

A detached, four-mesh Blender 4.3.2 derivative of the published authored f128–136 Maple study at `e853bda26318757c1a1b2a1f5d6b35c76bc0f62c`. Each original wood actor keeps its identity, placement, and triangle ordering. There are four editable relative shape-key curves, LINEAR between f128 and f136 at 18 fps, for an exact 4/9-second transition. The three parent IDs within the segment are metadata, not a rig, active parenting, or welded joints.

The 116,760-byte file SHA-256 is `232c555827c94ae282cb034b0a75d261fcd711d18ac17d5d984fad7d9c6cbda7`. Static checks of the saved bytes verified both original endpoint shapes, 768 vertices at either endpoint, 1,520 triangle/flat flags, the four serialized curves, and normalized saved path fields. This is a standalone editable derivative, not a native master/reopen, rendered animation, whole plant, evaluated contacts or app asset. No foliage, terrain, original modifiers, or custom glTF normal morph were recreated.

The exact author uses the pinned published morph GLB and discrete original f128/f136 pair (at `2630fc5b8aa393aa2167e7189d5ea8cc3b3c5659`) only from a fresh offline factory Blender session. Inputs and timing are checked before save. The receipts record the saved artifact and offline byte inspection, not a viewer test.
