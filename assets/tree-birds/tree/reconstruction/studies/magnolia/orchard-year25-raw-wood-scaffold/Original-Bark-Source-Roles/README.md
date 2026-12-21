# Magnolia Orchard Year 25: original bark ownership

This source-only map joins the exact pinned Orchard archive's material ownership to every stable owner index in the [published raw Year 25 wood](https://github.com/GrapseeAgency/the-mystrious-chat-app/tree/3923759f54e62b702d8cbb69807f30a18d1ab4ae/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-year25-raw-wood-scaffold/). It records effective slot versus mesh fallback, exact named shader attribute reads, serialized node-routing fingerprints, and scope-limited source input fingerprints. It does not assign materials to, edit, or render any Blender file.

| Effective original material | Owner count | Original slot link |
| --- | ---: | --- |
| Silver Skin • living bark | 894 (885 axes and all 9 flares) | Mesh |
| Silver Skin • warm bearing tips | 122 | Mesh |
| Silver Skin • grain turns into this fork | 1 | Mesh |
| Imprint \| Silver Skin • living bark | 6 | Object overriding mesh fallback |
| Imprint \| Silver Skin • warm bearing tips | 2 | Object overriding mesh fallback |

There is one archived slot per owner and no saved FACE material-index attribute on this raw scope. The nine real flares use the original living-bark material, not a separate root texture. The sole fork-specific shader belongs to `trunk-lateSkirtLeft`. The five effective material roots and their nested groups reference no image IDs; the known bark image packs in other asset closures do not prove they feed these wood materials.

All 1,025 archive meshes carry authentic POINT `FW Cork born`, `FW Cork coordinates`, and `FW Mature cortex`; the PLY exports none of those channels. The original shaders also read other named values. Nine named Circlet modifiers contain a named store for `Velvet crease`, and the single original Forkline shoulder modifier contains named stores for that field plus `Forkline guide normal` and `Forkline light mixture`. These are static store candidates, not claims about evaluated values. The eight object overrides depend on original Imprint groups and source scars, station and clock inputs. Applying guessed PBR or replacing the override with its mesh fallback would not reproduce the archived look.

The reader uses Python 3.11+, zstandard and the [published SDNA archive parser](https://github.com/GrapseeAgency/the-mystrious-chat-app/blob/57284d50d7e779c05193db08b5ce321f374f8e87/assets/tree-birds/tree/reconstruction/studies/magnolia/orchard-cup-source-review/verify_orchard_station_ledger.py). It only reads the pinned serialized source and the published provenance. There is no renderer and no appearance deliverable.
