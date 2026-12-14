# Winter Wood · source checkpoint

**In progress.** A restored authoring pass on both exact [A Flower Opens masters](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/1478f3051fab09f2ac8391cddd7599f10ede77ed/assets/tree-birds/tree/archive/2026-12-13/14-roots-and-flowers/Blossom), not the missing unpublished draft file. Neither input was changed.

Blender has constructed the two sets of 282 and 754 bud stations, the eight folded-bud templates, and skin on 4,727 six-vertex rings. It has identified 3,973 leaf positions and 1,957 first-season leaf sites. Source syntax, the two parent hashes, and the local bud geometry have passed their initial checks. The editable scenes, independent saved-file audit and visual proof are **not** certified by this checkpoint. The included proof and verification scripts are staged for those checks and rely on the later renders.

To author to a new empty folder, copy Source there, set OLD to the A Flower Opens directory and run Blender 4.3.2:

```bash
blender -b "$OLD/Yoshino-A-Flower-Opens.blend" --disable-autoexec -t 1 --python-exit-code 7 -P Source/winter.py -- Yoshino-Winter-Wood.blend
blender -b "$OLD/Yoshino-A-Flower-Opens-Profile.blend" --disable-autoexec -t 1 --python-exit-code 7 -P Source/winter.py -- Yoshino-Winter-Wood-Profile.blend
```
