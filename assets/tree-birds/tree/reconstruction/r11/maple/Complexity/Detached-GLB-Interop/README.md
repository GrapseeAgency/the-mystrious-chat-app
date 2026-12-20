# Maple R11: detached leaf GLB interoperability proof

One diagnostic GLB with three separate one-leaf scenes: 04 (five lobes), and
08 and 15 (distinct seven-lobed native forms). These are the exact frozen
f2897 prototype sources. They are not three leaves mounted together on a
fork, a full tree, a scene camera, a device/App proof, or an adopted
production format. The original Blender archives and app remain unchanged.

Two signed Blender 4.3.2 processes read only the immutable detached input
archives, no original scene. Official Khronos glTF Validator
2.0.0-dev.3.10 reported **0 errors, 0 warnings, 0 infos, 0 hints**. The
independent pygltflib 1.16.5 process decoded all three separate scenes and
verified exact inverse position bytes, order/winding restored by original
face ordinals, all 12 authored POINT channels, original local-zero origins,
876 physical open edges per leaf, smooth-bit metadata and native material
identity mapping. Coordinate conversion is the proper right-handed
(X,Y,Z) → (X,Z,−Y); native author vector channels stay uninterpreted in their
source basis. glTF unit convention is used as a numerical 1:1 test, not
evidence of physical mounted leaf scale.

| Measured transport or decoded data | Exact bytes |
| --- | ---: |
| GLB file | 1,142,604 |
| Original author provenance sidecar | 54,404 |
| GLB + provenance | 1,197,008 |
| GLB BIN payload | 1,129,608 |
| Decoded float32 xyz positions | 85,968 |
| Decoded uint16 ordered indices, before provenance regrouping | 69,336 |
| Decoded original per-vertex POINT channels | 974,304 |

Original unique mesh buffers are 7,164 vertices and 11,556 triangles across
the three independent scenes. Khronos' summed per-primitive accounting in the
raw report counts references to shared per-leaf accessors, not unique
vertices, simultaneous scene work or measured device draw calls. No textures,
normals, UVs, animation or renderer budget is claimed. Three neutral GLB
materials keep native identity and graph digests as metadata, not native
shader parameters in use, procedural appearance or native clock playback.
The sidecar records original material slots and per-face ordinal/smoothing.
The prototypes retain their *local* anchors. Original mounted world seats,
root/fork, overall tree and whole-scene color/lighting/motion were not sampled.

## Exact inputs and reproducibility

- [04/08 frozen library, assembly and cold receipts](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/1e9c379a45e2ac07f43282019d688e68ffff101b/assets/tree-birds/tree/reconstruction/r11/maple/LOD/Seat-Locked-Set):
  381,375 bytes, SHA-256 f66fb2b75fa9a27525f35b638ba8d850838ebc0ccdd9ded705c6ef2c73824e33.
- [15 frozen library, assembly and cold receipts](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/539032edbe29011f60cd3aef5064640f274bfc78/assets/tree-birds/tree/reconstruction/r11/maple/LOD/Seat-Locked-Slot-15):
  266,084 bytes, SHA-256 be6d5e3c4c9df4cd15ccfd5a5413de95667927c5995e9787809abfee4593aa41.
- [Original provenance only](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/5593abf167cb595431aa0c5a9ca3071004fd7b8c/assets/tree-birds/tree/reconstruction/r11/maple/Master):
  exact R11 SHA-256 9c0b5d037dc1d7a6a229dc44f33240a4216f2dd2f1afd3ac8c645877a1af68e1;
  no master is needed or opened. Capture pins all six bundle artifacts and
  reuses the [already published native helper](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/1e9c379a45e2ac07f43282019d688e68ffff101b/assets/tree-birds/tree/reconstruction/r11/maple/LOD/Seat-Locked-Set/Source/native_helpers.py)
  SHA-256 ba05222c9a405b7c9e2def5631e7cea83b5b7d1ba0997f275d3aba97d213a443, not duplicated.

Signed Debian Blender 4.3.2 executable SHA-256
0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4;
Python 3.12.16 / NumPy 2.3.5 and Node 24.24.0 were used. The official
[Khronos validator project](https://github.com/KhronosGroup/glTF-Validator)
(its pinned npm package declares Apache-2.0) and
[pygltflib](https://github.com/samaust/pygltflib) 1.16.5 (its pinned wheel
declares MIT) are external tools only. Evidence/package-integrity.receipt.json
preserves exact official registry origins and hashes for the validator,
decoder and eight-wheel set. No third-party binaries, source, wheels,
install/bootstrap scripts or license relicensing are shipped here. The tools
were unpacked only after artifact checks; no package lifecycle scripts ran.
This proof does not assign a new license to the source art.

In a new scratch working directory with Source from this folder, a hash-checked
PAIR holding the first pinned bundle, SINGLE holding slot15, the specified
packages locally available, and no original R11 master open:

    blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 23 --python Source/capture_detached.py -- pair "$PAIR/Maple-R11-Summer-Leaf-04-and-08-Seat-Locked.blend" "$PAIR/Evidence/assembly.receipt.json" "$PAIR/Evidence/independent-cold.receipt.json" "$PAIR/Source/native_helpers.py" capture
    blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 23 --python Source/capture_detached.py -- slot15 "$SINGLE/Maple-R11-Summer-Leaf-15-Seat-Locked.blend" "$SINGLE/Evidence/assembly.receipt.json" "$SINGLE/Evidence/independent-cold.receipt.json" "$PAIR/Source/native_helpers.py" capture
    python Source/encode_glb.py capture proof
    node Source/validate_khronos.cjs proof/Maple-R11-Detached-04-08-15-Interoperability.glb proof/khronos.report.json
    python Source/decode_verify.py proof capture

No visual render or performance test occurred. The validator timestamp records the
actual validation run and is not expected to match on future runs.
