# R10 Magnolia Profile f6250 — exact whole-stage geometry

One genuine growing-crown pose at authored frame 6250 of **04 • Anuxeve | Light-trained form**, from the existing [R10 master](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/e61e1e44f10e8cec011ff05e6fff7f66e6aea969/assets/tree-birds/tree/reconstruction/r10/magnolia/Master/Magnolia-R10-Lower-Bough-Succession.blend). Blender 4.3.2 evaluated only this same live source view-layer frame, with scripts disabled. The master was not saved or modified.

The content-addressed parts reassemble the one original captured ZIP. We do not ship a second copy of the ZIP:

```sh
python3 join_capture.py f6250-R10-Profile.meshzip
```

The joined archive is 15,546,949 bytes, SHA256 `28db0287a3d520e91961e70ceb408c0bb9c11c0f97def452f102c1895e6293ac`. It has 1,029 source direct mesh rows, including 1,016 original wood owners, plus 5,262 original evaluated mesh instances and 1,059 unique evaluated geometry buffers. Original actor/carrier names, original wood owner references, native persistent instance IDs, exact world matrices, triangle and material face indices, corner normals, original slot identifiers and available UVs are preserved. Source affines are row-major, right-handed, Z-up metres; a consumer uses `(x,y,z)→(x,z,-y)` to display in right-handed Y-up without rescaling age/parts. Nothing is moved to a new root.

The ZIP is a format for source exchange, not an app-ready mesh. It fans 560,307 unique prototype triangles into 61,144,119 triangles with all instances; an independent mobile presentation requires clearly marked optimization and performance evidence. This is a `VIEWPORT` dependency-graph capture, not render-level geometry, exported shaders, lights, pixels, personalized profile data, continuous growth or a seasonal set. The original camera matrices are references, not a guarantee of framing or visible canopy. A standalone specimen must not replace personalized signed Profile geometry or visibility.
