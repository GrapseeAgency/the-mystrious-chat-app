"""Compose same-date independent 14 branch/24 donor rooted Rhodo source
with qualified parent8 five branches and 11 donors. Exact previous
geometry remains, actual local material aperture is sole replacement."""
import json,numpy as np
from pathlib import Path
from floral_ap3_rhodo_rooted_crown_parent41_dec29 import source as rooted
from floral_ap3_rhodo_parent8_living_crown_v10_dec29 import source as parent8
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
D=Path(__file__).resolve().parent
def source():
 X,F,rootpatch,crownpatch,prevpatch,A,B,_,md=rooted();p=json.load(open(D/'floral-ap3-rhodo-rooted-crown-parent41-f188-dec29-proof.json'));assert p['pass_local']and phash(X)==p['world_sha256']and fhash(F)==p['faces_sha256'];assert len(A)==10 and len(B)==14 and set(A).isdisjoint(B);old={**A,**B}
 C,H,V,J,G,R,host,original,new,mounts,meta=parent8();q=json.load(open(D/'floral-ap3-rhodo-parent8-crown-v10-f188-dec29-proof.json'));assert q['pass_local']and phash(C)==q['previous_world']and fhash(H)==q['previous_faces']and phash(V)==q['new_world']and fhash(J)==q['new_faces'];assert len(new)==11 and set(old).isdisjoint(new)
 for data,proof in [(old,p),(new,q)]:
  actual={x['name']:x for x in proof['actual_actors']};assert set(actual)==set(data)and all(phash(x['points'])==actual[n]['world_sha256']and fhash(x['faces'])==actual[n]['faces_sha256']for n,x in data.items())
 prior=rootpatch+crownpatch+prevpatch;base=len(C);rm={H[i]for i in R};overlap=rm-set(F);assert not overlap,('actual source patch overlap',len(overlap),[i for i in R if H[i] in overlap]);assert all(np.array_equal(X[list(f)],C[list(f)])for f in rm);used={i for f in G for i in f if i<base};assert all(np.array_equal(X[i],C[i])for i in used);assert np.array_equal(C,V[:base])and set(prior).isdisjoint(rm)
 shift=len(X)-base;W=np.concatenate((X,V[base:]));newpatch=[tuple(i if i<base else i+shift for i in f)for f in G];K=[f for f in F if f not in rm]+newpatch;assert np.array_equal(W[:len(X)],X)and set(prior)<=set(K)
 return W,K,prior,newpatch,old,new,[H[i]for i in sorted(R)],dict(actual_previous_rooted_world=phash(X),actual_previous_rooted_faces=fhash(F),actual_parent8_world=phash(V),actual_parent8_faces=fhash(J),actual_prior_24_donors_exact=True,actual_new_11_donors_exact=True,actual_parent8_original_material_vertices_exact=len(used),actual_material_faces_replaced=len(rm),actual_prior_material_overlap=0,new_branch_meta=meta,new_mounts=mounts)
