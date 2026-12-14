# Velvet · which branch the camera follows

[Corrected fork plate](Magnolia-A-Living-Fork-Corrected.jpg) · [Original Velvet release](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/8f9954071c6716d60038d6118181a935063e72f0/assets/tree-birds/tree/archive/2026-12-14/17-close-up/Magnolia)

The original fork caption and the **Fork** paragraph quoted the measurements of a different branch. The arm in the six pictures is the lower one, **1.8908 m up the trunk**. Here is its diameter across the first control ring at the end of each selected year:

| Branch | Year 7 | Year 14 | Year 25 |
|---|---:|---:|---:|
| Shown: `trunk-lateSkirtLeft`, 1.8908 m | 24.63 mm | 117.40 mm | 277.56 mm |
| Not shown: `trunk-0`, 2.7102 m | 15.09 mm | 122.91 mm | 312.89 mm |

The [original Heel path](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/c75744472b97fbc2785132b5da1ce300d39b78d3/assets/tree-birds/tree/archive/2026-12-14/16-restored-proof/Magnolia/source/circlet.py#L369-L394) targets `trunk-lateSkirtLeft`. Hem copies that path with a longer lens. Measurements come from the orchard (`01`) in [unions.json](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/8f9954071c6716d60038d6118181a935063e72f0/assets/tree-birds/tree/archive/2026-12-14/17-close-up/Magnolia/unions.json) and [verification.json](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/8f9954071c6716d60038d6118181a935063e72f0/assets/tree-birds/tree/archive/2026-12-14/17-close-up/Magnolia/verification.json). These are ring measurements, not apparent widths in the photograph.

Only the text below the six photographs changes. The Blender project, underlying measurements and original renders do not change. The film labels identify the view and year without quoting a diameter. No other plate needs a numeric correction. The original `source/plates.cjs` will reproduce the old caption; use `node correct-fork.cjs /path/to/Velvet/Magnolia` with Node, sharp, Inter and Cormorant Garamond to reproduce this correction separately.
