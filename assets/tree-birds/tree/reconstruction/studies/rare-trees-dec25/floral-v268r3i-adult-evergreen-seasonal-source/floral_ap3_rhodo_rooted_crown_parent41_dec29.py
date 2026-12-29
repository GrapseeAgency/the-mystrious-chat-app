"""One actual f188 rooted Rhododendron with 14 branch patches and 24 original
leaf identities. Compose two qualified exact sources; immutable original
parent41 common core and disjoint material face replacement. Source only."""
import json,numpy as np
from pathlib import Path
from floral_ap3_rhodo_rooted_crown_f188_v2_dec29 import source as rooted
from floral_ap3_rhodo_parent41_living_crown_dec29 import source as parent41
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
D=Path(__file__).resolve().parent
def source():
 X,F,rootpatch,crownpatch,A,md,raw=rooted();p=json.load(open(D/'floral-ap3-rhodo-rooted-crown-v2-f188-dec29-proof.json'));assert p['pass_local']and phash(X)==p['world_sha256']and fhash(F)==p['faces_sha256'];assert len(A)==10
 C,H,V,J,G,R,host,old,B,mounts,meta=parent41();q=json.load(open(D/'floral-ap3-rhodo-parent41-crown-v2-f188-dec29-proof.json'));assert q['pass_local']and phash(C)==q['previous_world']and fhash(H)==q['previous_faces']and phash(V)==q['new_world']and fhash(J)==q['new_faces'];assert len(B)==14 and set(A).isdisjoint(B)
 actual={x['name']:x for x in q['actual_actors']};assert set(actual)==set(B)and all(phash(x['points'])==actual[n]['world_sha256']and fhash(x['faces'])==actual[n]['faces_sha256']for n,x in B.items())
 # Source true original parent41 host unchanged in prior rooted crown.
 assert np.array_equal(C,raw);base=len(C);rm={H[i]for i in R};assert rm<=set(F);assert all(np.array_equal(X[list(f)],C[list(f)])for f in rm);used={i for f in G for i in f if i<base};assert all(np.array_equal(X[i],C[i])for i in used);assert np.array_equal(C,V[:base])
 shift=len(X)-base;W=np.concatenate((X,V[base:]));newpatch=[tuple(i if i<base else i+shift for i in f)for f in G];K=[f for f in F if f not in rm]+newpatch;assert np.array_equal(W[:len(X)],X)and set(rootpatch+crownpatch)<=set(K);assert set(rootpatch+crownpatch).isdisjoint(rm)
 return W,K,rootpatch,crownpatch,newpatch,A,B,[H[i]for i in sorted(R)],dict(actual_previous_rooted_world=phash(X),actual_previous_rooted_faces=fhash(F),actual_parent41_world=phash(V),actual_parent41_faces=fhash(J),actual_prior_10_donors_exact=True,actual_new_14_donors_exact=True,actual_parent41_original_material_vertices_exact=len(used),actual_material_faces_replaced=len(rm),new_branch_meta=meta,new_mounts=mounts)
