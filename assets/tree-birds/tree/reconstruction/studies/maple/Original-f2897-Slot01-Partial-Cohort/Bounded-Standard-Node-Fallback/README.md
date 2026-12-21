# Optional f2897 leaf subset without the instancing extension

This source-only generator takes the exact published `Maple-R11-f2897-Slot01-Partial-Cohort.glb` from `a13afa0479431d3d40983ff20fe760faae8197c8` and writes a smaller, separate standard glTF binary using ordinary nodes. It is for inspection by a viewer that lacks `EXT_mesh_gpu_instancing`, not a replacement or an app handoff claim. It defaults to 16 specimens and admits 6–32 only. One real occurrence from each of the six original owner banks is selected first by a deterministic identity digest; remaining occurrences follow that rank. This is a bounded subset, not a visually representative or whole-tree scene.

Each node references the same exact prototype mesh. Its published TRS values, original source index, owner/occurrence tuple and original little-endian float64 Blender matrix remain unchanged. Only metadata and the selected matrix slices are repacked: no geometry is repeated per node. Materials remain neutral and keep their captured original numeric slot partition. The available archive names are name-sorted, not proven in slot order. No name-to-slot association has been invented.

```sh
python3 make_bounded_standard_node_cohort.py Maple-R11-f2897-Slot01-Partial-Cohort.glb > Maple-f2897-Leaf-Subset.glb
```

The author input is capped at the exact 582,664-byte source; output is capped at 150,000 bytes and 32 separately submitted nodes. A viewer may internally duplicate meshes; no runtime memory or performance is claimed. The upper triangle count before culling is 224,192 at the maximum (112,096 by default). Use `--receipt-only` to derive the same output digest without saving or emitting geometry. The source-only mapping receipt is not a renderer compatibility or mobile test. No wood or branch seating is present.
