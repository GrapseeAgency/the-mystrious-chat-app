"""Exact same-date rooted185 diagnostic from already qualified184
plus independently corrected2397. Original held2186 stays in source.
Both original old certificates and all185 current peers checked for
the changed2397, so no blanket new acceptance of held source."""
import json,hashlib
from pathlib import Path
from floral_ap3_camellia_core46_leaf2397_exact_dec29 import qualified_diagnostic
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,phash,fhash
from floral_ap3_camellia_typed_lossless_source_pack_dec29 import raw64
D=Path(__file__).resolve().parent
V,F,groups,held,ctx,base=qualified_diagnostic();A={n:x for g in groups.values()for n,x in g['actors'].items()};assert len(A)==185 and set(held)=={'leaf-2186'}
p184=load('floral-ap3-camellia-rooted28-184-composition-dec29-proof.json','a7b5c1f2df60d1bdf5dcfe5dbff2d67ef7974a000697b0c6a984b2fda49d6d4a');p2397=load('floral-ap3-camellia-core46-leaf2397-living-hinge-dec29-proof.json','25ae2099d8cd4c3eb54e339aa0c71a317cfc148edf35df88bd8044c70063423d');m=load('floral-ap3-camellia-rooted28-185-material-dec29-proof.json','7a27cc881c888c4adcb287d1a223be1abcf4479acbfb5e9f5ba917730d5f849b');assert p2397['pass_local']
old={r['name']:r for r in p184['actual_source_actors']};assert len(old)==184 and set(A)-set(old)=={'leaf-2397'}
assert all(raw64(A[n]['points'])==r['actual_float64_sha256']and phash(A[n]['points'])==r['world_sha256']and fhash(A[n]['faces'])==r['faces_sha256']for n,r in old.items())
assert raw64(held['leaf-2186']['points'])==next(r for r in p184['held_originals']if r['name']=='leaf-2186')['actual_float64_sha256']
b={r['name']:r for r in m['actual_actors']};assert set(b)==set(A) and all(phash(x['points'])==b[n]['world_sha256']and fhash(x['faces'])==b[n]['faces_sha256']for n,x in A.items())
assert raw64(V)==p184['actual_source_wood_float64_sha256'] and phash(V)==m['world_sha256']==p184['world_sha256'] and fhash(F)==m['faces_sha256']==p184['faces_sha256']
out=dict(scope='Exact source rooted28/185 diagnostic; previous184 word/face and float64 arrays unchanged, new qualified2397 plus full material fields; original held2186 not retired, remains separate exact geometry. Remaining124 visible actors=123 foliage+1 nonleaf; no full crown/native/lifecycle/optical acceptance.',actual_source_wood_float64_sha256=raw64(V),world_sha256=phash(V),faces_sha256=fhash(F),actual_branch_count=28,actual_visible_foliage_actor_count=185,actual_original_blades=sum(x['actual_original_blade_count']for x in b.values()),actual_remaining_original_visible_actors=124,actual_remaining_original_visible_foliage=123,actual_remaining_original_visible_nonleaf=1,actual_source_actors=[dict(name=n,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']),actual_float64_sha256=raw64(x['points']))for n,x in sorted(A.items())],held_originals=[dict(name=n,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']),actual_float64_sha256=raw64(x['points']),not_retired=True)for n,x in held.items()],actual_group_counts={k:len(g['actors'])for k,g in groups.items()},all_actor_geometry_preserved=True,all_prior_contact_scopes_composable=True,native_acceptance=False)
o=D/'floral-ap3-camellia-rooted28-185-composition-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),len(A),len(held),out['actual_original_blades'])
