# Yoshino optional Profile age-fit: render-helper correction proof

The unchanged Yoshino R10 Profile remains the source and original camera. This record verifies a separate, optional selectable portrait lens and one render-only correction. It does not release an optional Blender master or change the active camera, app, materials, lights, tree, bird rig or authored timeline.

The original rig mesh, Icosphere, is the custom shape of 11 bones. In the uncorrected frame-203 native baseline it hit 119 first-hit pixels with the original camera and 23,526 with the optional lens. The separate renderer fix keeps its rig references and viewport controls, and turns off only that helper's render visibility.

| Native witness | Corrected helper ID hits | Independent positive geometry control |
| --- | ---: | --- |
| f203 companion, full 390 × 844 frame | 0 | 460 bark ID hits with positive RGB and finite depth |
| f1385 companion, 29 × 31 native crop at 2× sampling | 0 in the crop | Four actual articulated skin ID hits, three with positive RGB, all with finite expected depth |

This is technical first-hit visibility at two dates, not a legibility or app-scale claim. The adult proof does not say the bird is recognizable at phone scale or that other frames, secondary rays, or the full animation were visually reviewed. The companion's prior native framing scope remains 23 sampled poses, including 10 independent held poses.

The signed Ubuntu/Blender 4.3.2 [read-only run 50657366510](https://github.com/GrapseeAgency/the-mystrious-chat-app/actions/runs/50657366510) reproduced the public optics, preserved the original scene and default camera, checked 2,254 source objects, 1,809 raw meshes and 1,713 referenced actions, matched complete decoded Blender byte streams after native lossless repack, and independently cold-opened the exact temporary 89,313,804-byte packed candidate. This workflow published no master or media. The [exact admitted JSON receipt](Yoshino-Profile-Helper-Fix-Native-Proof.json) was separately downloaded and matched the signed log digest.

- Receipt (11,007 bytes): SHA-256 b94fc5093abe2d68a517e2d77522fbe08ba21b3d3dadd8766fd791c40ac3a333
- Exact hosted artifact ZIP (3,647 bytes): SHA-256 af547573c7d88ce20c7d4c9a63acd632b33175163665bbad9984c72748fe367e
- Temporary packed candidate: SHA-256 bee1ce581c688b0384ab23dc3873f61d0cf19a229b4e766f8ccffa725d63fead
- Decoded native stream: SHA-256 f794bfa4f461d63aabd8e2035e62b9982017b10f1c869710c00f2571eeda02ba
