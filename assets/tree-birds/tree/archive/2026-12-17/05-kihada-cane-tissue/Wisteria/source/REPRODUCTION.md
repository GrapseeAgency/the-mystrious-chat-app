# Reproducing the native Kihada surface

Start with **exact** Ochiba at published main `fadde8e7721ccdb5539ad62667614dfafbe3fe0c`, tag `tree-wisteria-04-ochiba-late-descent`, native file SHA-256 `347b310abd6d7d0f2b60cbe5a4a9cf01f28cdaf2932e1274abd0d63c3a476e8d`.

Run stock Blender 4.3.2 with a new destination via `KIHADA_MASTER=/private/new.blend KIHADA_AUTHOR=/private/author.json blender -b /path/Wisteria-Ochiba.blend --python-exit-code 17 --python source/author-kihada.py`. `growth-tubes.py` confirms actual quad tube groups and single one-valued inherited keyed growth poses. A ring's authored maturation uses when the measured neighboring segment first reaches one third of its existing last extent. It follows the geometry through the inherited position field; the rule is for this artwork, not an observed wisteria internode duration. Very short or unsampled forms are not inferred.

Both Kihada age/grain fields are ordinary editable per-point named attributes; two separate material wrappers preserve the original material input and use a stock frame driver. There are no external images, libraries or scripts needed to open and render the final native file. A new light or rendered review lens is never saved. On fully hardened frames, the stock material link is exactly what feeds the closure.

Research anchor: [Compton et al., PhytoKeys primary taxonomic treatment](https://pmc.ncbi.nlm.nih.gov/articles/PMC6610001/) describes Wisteria's young green pubescent stems and the grey or reddish-brown mature stems in its genus description. [NC State Extension botanical description of Wisteria floribunda](https://plants.ces.ncsu.edu/plants/wisteria-floribunda/) gives the green and grey stem range and clockwise habit. No claim to add a literal pubescence geometry pass, infer an exact natural maturation time, or simulate any app behavior. The color and small roughness changes echo fresh versus aged tissue on the existing vine.

`compress-once.py` uses the existing Blender Zstandard seekable framing; decode is exact to the raw native Blender save. Blender verification compares the publication portable bytes reopened, not only the authoring process.
