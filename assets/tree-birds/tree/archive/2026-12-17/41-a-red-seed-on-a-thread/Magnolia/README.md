# Magnolia · A Red Seed on a Thread

Continues the exact native *Each Branch Keeps Its Years*, published on main as `fadde8e7721ccdb5539ad62667614dfafbe3fe0c`, tag `tree-magnolia-40-each-branch-keeps-its-years`. Use the existing Orchard or Light-trained scene in Blender 4.3.2. The parent’s plants, bark, branches, flowers, first leaves, litter, season curves, and cameras are inherited, not recreated.

In the parent, the three fruit meshes open and expose their own red seeds. After they finish opening, the exposed seed geometry remains rigid relative to the cone, including through the cone’s later fall. Now one old red seed in each of the three sparse fruit donors eases a short way from its own slit, connected by a fine strand. All remaining seeds, the old shells, the attached fruit seats, inherited opening shape keys, cone fall and already verified wood/litter are untouched.

- Inspect the original orchard fruit seat 2 at frame 9822 for the close native change. Compare the prior spring/early growth with the orchard or light-trained cameras, not with a temporary crop.
- The visible red tissue comes from exactly 81 existing vertices per treated donor; no new seed is added. Full authored aril displacement in donor space is about 11.67 mm. The strand is procedural but uses a real point on the inherited slit and follows the seed’s same endpoint.
- This is a retained, early dispersal **appearance**, not free seed flight, germination, insect behavior, real climatic measurements, or a mobile app.

The [National Phenology Network’s saucer magnolia entry](https://mynpn.usanpn.org/npnapps/species/Magnolia/soulangeana) distinguishes actively splitting fruit exposing red seeds from later seed/fruit drop. The [USDA Forest Service seed reference](https://www.fs.usda.gov/nsl/Wpsm/Magnolia.pdf) describes the funiculus that suspends ripe magnolia seeds as a separate natural stage. The exact modeled frame timings, amplitude, and throat of the strand are authored, not field measurements.

For rollback within this candidate, disable the three new donor modifiers named **One original ripe seed on its own thread**. The prior published blend, which is the exact rollback, remains untouched.

For a reproducible author run, place the files from `source/` and the three approved pilot/visual-gate records from `proof/` together in a new scratch folder: use the filenames `01-seed-protected-readback.json`, `04-seed-protected-readback.json`, `seed-visual-gate.json`, and `seed-pilot-protected-geometry.json`. Invoke stock Blender on the exact parent with `--python-exit-code 7 --python <scratch>/seed-author.py -- <scratch>`. After authoring, run `seed-exact-reopen.py` on the exact parent with arguments `<scratch> <new-file> 01` and again with `04`. Do not overwrite either parent or candidate. Review images are intentionally temporary and are not dependencies.
