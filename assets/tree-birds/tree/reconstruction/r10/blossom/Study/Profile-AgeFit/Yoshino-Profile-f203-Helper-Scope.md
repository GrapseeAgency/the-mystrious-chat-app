# Yoshino Profile: rig-helper camera visibility at frame 203

The optional age-fit portrait was **not released**. The exact published R10 Profile remains unchanged. This is a one-frame diagnostic of the existing rig, not a final portrait, app change, or verification of a corrected variant.

| Native Cycles camera | Helper ID pixels | Positive trunk/scaffold ID pixels |
| --- | ---: | ---: |
| Original Profile, 390 × 844 | 119 | 849 |
| Optional age-fit companion, 390 × 844 | 23,526 | 460 |

Both renders used the [exact published R10 Profile](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/466d4ace97822c9538bf83e893dc6c7911159b8d/assets/tree-birds/tree/reconstruction/r10/blossom/Master/Yoshino-R10-Nursery-Cork-Profile.blend) and the same native ViewLayer. Both scans cover all 329,160 pixels. Each helper hit was accompanied by positive raw RGB and finite depth consistent with its native mesh. The original helper hits hug the rightmost six columns. The companion exposes the helper across a much larger portion of the frame. The actual feather mesh is separately identified and authored render-hidden at frame 203 in both views.

Blender identified the 42-vertex Icosphere as the custom shape of 11 rig bones and as an independently linked, render-enabled scene object. The run did not change helper visibility, plant, bird, lighting, or any published master. A separate variant that keeps the rig controls and excludes only the helper from render would need its own validation.

- [GitHub Actions run 50654540316](https://github.com/GrapseeAgency/the-mystrious-chat-app/actions/runs/50654540316)
- Exact admitted [native ID/depth receipt](Yoshino-Profile-f203-Helper-Native-ID.json): SHA-256 c9af7500503c74e8d21c73b631a83a29ff804984873011b818b853a3ccf2897a
