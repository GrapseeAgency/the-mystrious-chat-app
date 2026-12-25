# Reconstruct the exact Redbud Cambial Continuity C1 Blender source

This checkpoint contains five ordered **raw byte ranges** of one genuine native Blender-format seekable ZSTD `.blend`. The parts are not independent editable scenes or a ZIP. The original 27,670,580-byte native compact scene was opened successfully in stock Blender 4.3.2, with a separate actual nine-date topology inspect. A direct full-file transport did not return a matching SHA; therefore the repository publication uses exact parts only, not a claim that the standalone full file was uploaded.

Run from the `revision-c1-cambial` directory. With Python and `zstandard` 0.25.0 available, first validate the ordered bytes and entire decoded stream:

```sh
python3 -B proof/split_exact_c1.py verify
```

To create the exact stock Blender-readable file in an existing fresh output directory (do not put it in the parts directory or overwrite any existing file):

```sh
mkdir -p "$HOME/Redbud-C1-Reconstructed"
python3 -B proof/split_exact_c1.py reconstruct --output "$HOME/Redbud-C1-Reconstructed/Rising-Sun-Redbud-Cambial-Continuity-C1.portable.blend"
sha256sum "$HOME/Redbud-C1-Reconstructed/Rising-Sun-Redbud-Cambial-Continuity-C1.portable.blend"
```

Expected packed byte size: **27,670,580**; SHA-256 `5210907fd7784192a04bab2b36f44ae6bca265a1876a5784519144ac9424f457`. Entire native decoded stream: **58,970,722** bytes, SHA-256 `62f4cbc8f00805ea89b76c47abe2eb32f28bd8771044c4fc8838695ef7d1a4d1`. The verifier checks every part's exact offset, byte count and SHA, the native seek table and full decoded identity. Do not open `.part01` directly or use archive extraction. This preserves the precisely verified C1 source, not the original private UI-metadata save.
