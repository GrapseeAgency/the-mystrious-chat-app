"""One actual f188 rooted Camellia with 18 branch patches and 80 original
leaf identities. Compose two qualified exact sources; immutable original
parent100 common core and disjoint material face replacement. Source only."""
import json,numpy as np
from pathlib import Path
from floral_ap3_camellia_rooted_crown_parent70_dec29 import source as rooted
from floral_ap3_camellia_parent100_axis123_clearance_v2_dec29 import source as parent100
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent
def source():
 X,F,rootpatch,crownpatch,patch70,A0,B0,_,md=rooted();crownpatch=crownpatch+patch70;A={**A0,**B0};p=json.load(open(D/'floral-ap3-camellia-rooted-crown-parent70-v2-f188-dec29-proof.json'));assert p['pass_local']and phash(X)==p['world_sha256']and fhash(F)==p['faces_sha256'];assert len(A)==62
 C,H,W,V,J,G,R,host,old,B,mounts,meta,detail=parent100();q=json.load(open(D/'floral-ap3-camellia-parent100-crown-v5-f188-dec29-proof.json'));assert q['pass_local']and phash(C)==q['previous_world']and fhash(H)==q['previous_faces']and phash(V)==q['new_world']and fhash(J)==q['new_faces'];assert len(B)==18 and set(A).isdisjoint(B)
 actual={x['name']:x for x in q['actual_actors']};assert set(actual)==set(B)and all(phash(x['points'])==actual[n]['world_sha256']and fhash(x['faces'])==actual[n]['faces_sha256']for n,x in B.items())
 # Source true original parent100 host unchanged in prior rooted crown.
 base=len(C);rm={H[i]for i in R};assert rm<=set(F);assert all(np.array_equal(X[list(f)],C[list(f)])for f in rm);used={i for f in G for i in f if i<base};assert all(np.array_equal(X[i],C[i])for i in used);assert np.array_equal(C,V[:base])
 shift=len(X)-base;W=np.concatenate((X,V[base:]));newpatch=[tuple(i if i<base else i+shift for i in f)for f in G];K=[f for f in F if f not in rm]+newpatch;assert np.array_equal(W[:len(X)],X)and set(rootpatch+crownpatch)<=set(K);assert set(rootpatch+crownpatch).isdisjoint(rm)
 return W,K,rootpatch,crownpatch,newpatch,A,B,[H[i]for i in sorted(R)],dict(actual_previous_rooted_world=phash(X),actual_previous_rooted_faces=fhash(F),actual_parent100_world=phash(V),actual_parent100_faces=fhash(J),actual_prior_62_donors_exact=True,actual_new_18_donors_exact=True,actual_parent100_original_material_vertices_exact=len(used),actual_material_faces_replaced=len(rm),new_branch_meta=meta,new_mounts=mounts,actual_axis123_clearance=detail)
