# Maple R10: two independent source views

This offline CLI resolves **one** existing source age at a time, with a contained 390:844 viewport and a deliberately chosen camera. It does not render, add an app entry, create a packet, switch ages automatically, or animate the plant.

- **f74 / Cotyledons in the light:** existing standard glTF 2.0 GLB and renderer manifest. Use its authored PO camera node 15, keeping the separate root group. The accepted original framing was above grade; roots may show without terrain.
- **f760 / established:** the source camera JSON is exact. `authored-pl-original` keeps its native horizontal crop; `derived-whole-crown-review` shows the same archived geometry with a separately derived camera. This is neither original-Profile acceptance nor an age change. A rejoined archive is explicitly source-only until packed; an optional previously generated raw or gzip `AXMPGPU1` input must decode to the one exact published raw hash. The packet requires a suitable renderer, not a glTF loader.

    python3 -I -B select_maple_r10_stage.py --viewport 390 640 seedling-f074 --glb Maple-R10-PO-f074-Whole-Seedling.glb --manifest Maple-R10-PO-f074.renderer.json
    python3 -I -B select_maple_r10_stage.py --viewport 390 640 established-f760 --cameras f760-review-cameras.json --camera authored-pl-original --archive f760-R10-Established-Geometry-Not-Profile.meshzip
    python3 -I -B select_maple_r10_stage.py --viewport 390 640 established-f760 --cameras f760-review-cameras.json --camera derived-whole-crown-review --draw-packet local-review.bin.gz

Use the existing [f74 portable asset and manifest](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/5ea358ea4032cbf1ee4624eb4f0b4992099045dc/assets/tree-birds/tree/reconstruction/studies/maple/r10-po-f074-portable-specimen) and [f760 camera, packer and exact archive link](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/a4672a8b7867c225384e6d3f72748913191af9d7/assets/tree-birds/tree/reconstruction/studies/maple/r10-f760-two-camera-lossless-batch). The input selector does not re-download or duplicate them.

The inherited root has the same original organ ID and 144 local vertices at both ages, but f74 has 544 polygon corners, 130 faces and 284 triangles on that actor; f760 has 528 corners, 129 faces and 270 triangles. A direct full topology/index match is disproven, even before the 12-to-2,189 occurrence difference. These sampled archives carry per-frame geometry, not a verified continuous native visibility, contact or deformation stream. No intermediate geometry, held frame, camera transition, zoom-as-growth, seasonal color change, original shader or device performance is claimed.
