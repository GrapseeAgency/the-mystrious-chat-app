# Root-coordinated source-only reconstruction V4

This is an executable recipe, not a deployed GitHub Actions workflow.
It reconstructs fresh native Redbud and Copper Beech scenes from exact readable
source and independently reopens them. It does **not** recover identical
historical Blender binary bytes, publish a native release, or accept visuals.

## Runner preparation

- Check out the verified immutable GitHub commit with the source roster.
- Provide official Linux Blender 4.3.2 from the official Blender release.
  The recipe requires binary SHA-256
  `23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4`
  and bundled Python 3.11 SHA-256
  `8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85`,
  with bundled NumPy 1.24.3.
- The host needs `/usr/bin/python3`, `zstd`, standard Linux resource controls,
  two available CPUs, 5 GiB available memory and 600 MiB free disk for each
  native guard. Keep at least several GiB disk available for all sequential
  fresh native derivatives plus raw scene and numeric fixture files.
- All native stages use the preexisting bounded seccomp-offline guard and
  sole native lane lock. No guard fallback or script network access is
  introduced. A resource failure is a hold, not acceptance.

## Stage and preflight

Run from a verified checkout. `RARE_ROOT` is the checkout directory containing
the two species folders and `redbud-copper-root-reconstruction-feec6f`.
`STAGE` must not already exist and must be outside the checkout.

```bash
COMMON="$RARE_ROOT/redbud-copper-root-reconstruction-feec6f"
/usr/bin/python3 -I -B "$COMMON/stage_cold_species_source_checkout_v4.py" \
  --checkout-rare-tree-root "$RARE_ROOT" --out "$STAGE"
RUN="$STAGE/redbud-copper-root-reconstruction-feec6f/run_cold_reconstructed_species_recipe_v4.py"
/usr/bin/python3 -I -B "$RUN" --species rising-sun-redbud --blender "$BLENDER"
/usr/bin/python3 -I -B "$RUN" --species copper-beech --blender "$BLENDER"
```

Plan-only is the default. Actual local independent source-only staging and both
preflights were successful with 162 exact readable source members, the roster
and no raw/native/cache files. This does not prove a fresh remote GitHub native
execution, which has not been run.

After explicit root coordination and verified stage, the same commands can
execute each species serially by appending:

```bash
--execute --permit ROOT_COORDINATED_COLD_GITHUB_SOURCE_RECONSTRUCTION_RECIPE_ONLY
```

The recipe runs the fresh original factory author, independently reopens its
stock, applies the exact physical root source, and independently reopens the
root stock. It regenerates **new** private raw SDNA from that actual fresh
compressed native scene via bounded zstd decoding (512 MiB raw cap), and
regenerates and rehashes all original numeric leaf field tables.
Historical source proofs are fixed references, not claims of old raw bytes.
Native save bytes, raw memory-layout bytes and timing may differ; semantic
source hashes, original geometry/organ clocks/donor/terrain fields and all
numeric fixture contents must still match.

Redbud then independently regenerates the exact primary wood and bark sparse
tables plus 26 mature fascicle material seats. All 73 historical relative key
mismatches remain explicitly held; an independently computed **new** 282-key
adaptive physical source is regenerated and compared against its complete
immutable proof and numeric CSV hashes before use. The exact immutable prior
proof is copied into a separate gate directory, not substituted for the fresh
run's receipt. Redbud proceeds through direct leaf, primary adaptive and
four-buttress native authors and stock reopen. Copper proceeds through the
four-sector and detached leaf native authors and independent stock reopens.
Both then run the geometry-bound species bark source and independent full
material/wood stock reopen. Only after all stages pass is an actual final native
custody receipt created, including current (not historical) file hashes.

The output stays in each species' `cold-source-native-recipe-dec27` directory.
`STAGE-JOURNAL.json` records actual stage outcome and log SHA-256. An actual
failed stage stops the recipe with its log and previous stage left intact.
`COLD-NATIVE-SOURCE-FINAL-STOCK-RECEIPT.json` appears only after the full native
stock path passes. It still declares visual acceptance pending. This recipe
does not upload artifacts, alter the remote repository, or create a workflow. The V2 Redbud leaf author uses the exact preexisting immutable root-crest leaf_mass_contact source directory, correcting the observed first native import error. This correction was independently pure import-preflight checked but the worker did not retry native execution.

V3 also uses the V6.1 independent stock JSON reader scope correction, an AST
alpha-renaming only after the observed V6 native stock exit 19. All independent
stock predicates, original native offline caps and geometry/actor verification
remain unchanged. The worker has not executed native retry.

V4 adds the independently proven late-maturity Redbud V9 lower-bole and
aerial collar physical geometry after species bark material stock, followed
by an independent full scene stock reopen. The V9 actual source 854 affected
half-date rest/wind/grade checks and 8,724 original actor +506 additional
boundary/fractional actor checks passed; bundled NumPy matched all 35 actual
shape keys and new measured axial material coordinates. Native/optical output
is not claimed by the plan. Copper stage remains unchanged.
