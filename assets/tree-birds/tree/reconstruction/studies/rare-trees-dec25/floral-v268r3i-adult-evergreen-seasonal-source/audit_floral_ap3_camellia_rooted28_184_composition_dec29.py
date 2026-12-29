"""Verified same-date 184-donor source diagnostic derived from exact
rooted140 and 44 local contact-qualified actors. Prior second23 proof
tested entire prior163 including original held leaf2186; both actual
held donors retained exact in distinct source, never hidden/deleted or
claimed accepted. No native or full crown claim."""
import hashlib,json
from pathlib import Path
from floral_ap3_camellia_core46_exact_source_dec29 import qualified_diagnostic
from floral_ap3_camellia_typed_crown140_compact_exact_dec29 import load,phash,fhash
from floral_ap3_camellia_typed_lossless_source_pack_dec29 import raw64
D=Path(__file__).resolve().parent
V,F,groups,held,ctx,base=qualified_diagnostic()
A={n:x for g in groups.values()for n,x in g['actors'].items()};assert len(A)==184 and set(A).isdisjoint(held)
R=load('floral-ap3-camellia-typed-crown140-compact-exact-dec29-proof.json','55a386d892760598cf541eab5aabe22bee7f379bbfcba360253889fc2bd99188');p1=load('floral-ap3-camellia-core23-living-contacts-dec29-proof.json','119094823176e8a4e8c75091cb448599f144622da1e8b6305700e05b12ab6fcc');p2=load('floral-ap3-camellia-typed-core-pioneer-group2-compact-dec29-proof.json','c81e547d4b89475ae7f4a53a0e6e2e3a3c6910897fbeba4c5c4f0466d1cef3fa')
allrows={r['name']:r for p in (R,p1,p2)for r in p['actual_actors']};assert len(allrows)==186
assert all(phash(x['points'])==allrows[n]['world_sha256'] and fhash(x['faces'])==allrows[n]['faces_sha256']for n,x in (A|held).items())
assert phash(V)==R['actual_source_world_sha256']==p1['world_sha256']==p2['world_sha256'] and fhash(F)==R['actual_source_faces_sha256']==p1['faces_sha256']==p2['faces_sha256']
for p in (p1,p2):
 good={n for n in p['checks'][0]['actual_actor_rows'] if all(c['actual_actor_rows'][n]['pass_local']for c in p['checks'])};assert len(good)==22 and good<=set(A)
 for c in p['checks']:
  for n in good:
   row=c['actual_actor_rows'][n];assert not(row['actual_forbidden_wood']or row['actual_prior_peer_contacts']or row['actual_new_peer_contacts'])and row['actual_intended_root']>0
out=dict(scope='Exact compact same-date 28/184 source diagnostic: prior140 plus44 actual original physically qualified actors. Both held actors exact separately recorded; original full visible remainder125 actors includes holds, 124 foliage+1 nonleaf. No native, full canopy, full life or art acceptance.',actual_source_wood_float64_sha256=raw64(V),world_sha256=phash(V),faces_sha256=fhash(F),actual_branch_count=28,actual_visible_foliage_actor_count=184,actual_remaining_original_visible_actors=125,actual_remaining_original_visible_foliage=124,actual_remaining_original_visible_nonleaf=1,actual_source_actors=[dict(name=n,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']),actual_float64_sha256=raw64(x['points']))for n,x in sorted(A.items())],held_originals=[dict(name=n,world_sha256=phash(x['points']),faces_sha256=fhash(x['faces']),actual_float64_sha256=raw64(x['points']),not_retired=True)for n,x in sorted(held.items())],actual_group_counts={k:len(g['actors'])for k,g in groups.items()},all_actor_geometry_preserved=True,all_prior_contact_scopes_composable=True,native_acceptance=False)
o=D/'floral-ap3-camellia-rooted28-184-composition-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),len(A),len(held))
