# Maple: original upper-fork wood morph, frames 128–136

A short neutral portable clip of the four original young wood actors. One real position/normal morph per actor, rather than a sequence of stills. The source defines it: relative key 128 goes 1→0, key 136 goes 0→1, both saved LINEAR. The origin scene's saved clock is 18 fps at base 1.0; the glTF spans 8/18 s, or 4/9 s, encoded as a float32 timestamp. No synthetic plant velocity, retiming, frame extension, or repeated loop is authored.

The glTF uses the original world placement, unchanged triangle order, and pre-modifier f128/f136 shapes. The built-in authoring checks authenticate the original FCurves and clock, require identical topology for both endpoints and the independently published f132 intermediate sample, and compare the morph's f132 geometry to it within the float32 rounding gate. Normals blend between endpoint normals. The bundled receipt records the observed world-position rounding, not a rendered result.

This is **only stored base-shape wood growth**. Authentic scene modifiers are not replayed. Contact during the clip, canopy, leaves, season continuity, soil, camera visibility, rendered appearance and app integration are not claimed. This does not replace the canonical tree.

## Exact inputs

- [R11 Blender master](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master), authenticated by original producer.
- [Published f128/f136 pair and its source producer](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/2630fc5b8aa393aa2167e7189d5ea8cc3b3c5659/assets/tree-birds/tree/reconstruction/studies/maple/Original-Upper-Fork-f128-f136).
- [Published f132 authored midpoint](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/298092a3f606cf5ded27dbdc60f3caf1748d26cb/assets/tree-birds/tree/reconstruction/studies/maple/Original-Upper-Fork-f128-f136/Authored-f132-Midpoint).
- Python 3.12, NumPy 2.3.5, zstd with long-window support.

```sh
python3 -I -B make_upper_fork_morph.py make_upper_fork_pair.py ORIGINAL_R11.blend \
  Maple-Upper-Fork-f128-f136.glb Maple-Upper-Fork-f132.glb > Maple-Upper-Fork-f128-f136-Morph.glb 2> receipt.json
```
