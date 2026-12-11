# Yoshino cherry: editable growth checkpoint

This is a self-contained Blender source checkpoint for the Anuxeve project, not a completed production tree or an app integration. It models the behavior of an established nursery graft of Yoshino cherry (Prunus × yedoensis). Stage ages are synthetic modeling inputs, not field-calibrated specifications. Deciduous seasonal states shown are explicit samples, not calendar predictions.

Use Blender 4.3.2 from this directory. No network, plugins, external textures, or pre-existing Blender file are required:

```sh
mkdir -p out
for phase in dormant bloom leaf-out; do
  blender -b -t 2 -P yoshino-start-v4-older-crown.py -- "$PWD/out" 12.1 "$phase" 0 cycles-cpu
  blender -b "out/yoshino-start-12.1-$phase.blend" -t 2 -P check-sakura-sampled-surfaces.py -- "out/audit-$phase.json" "$phase"
done
```

Set resolution to `384` instead of `0` to also render the fixed camera. The generated file keeps editable woody organs, numbered flowers, and leaf meshes separate. The independent audit distinguishes expected parent/child fork overlap from petal-to-petal and blade-to-blade crossings; it is not an all-pair, continuous-growth, wind, mobile, or production qualification. The attached receipts are for this exact base generator, not later private spatial-fit experiments. Known open requirements include some organ intersections, naturally rounded late maturity, the full progression between the explicit stages, and production integration. Do not use this package as evidence that those are complete.

Species and cultivar reference: [US National Park Service, Types of cherry blossom trees](https://www.nps.gov/subjects/cherryblossom/types-of-trees.htm) and [NC State Extension, Yoshino cherry](https://plants.ces.ncsu.edu/plants/prunus-x-yedoensis/).
