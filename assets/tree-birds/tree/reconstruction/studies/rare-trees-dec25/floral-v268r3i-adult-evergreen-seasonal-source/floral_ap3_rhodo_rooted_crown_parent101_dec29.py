"""Compose same-date independent 19 branch/35 donor rooted Rhodo source
with qualified parent101 five branches and 3 donors. Exact previous
geometry remains, actual local material aperture is sole replacement."""
import json,numpy as np
from pathlib import Path
from floral_ap3_rhodo_rooted_crown_parent8_dec29 import source as rooted
from floral_ap3_rhodo_parent101_living_crown_dec29 import source as parent101
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
D=Path(__file__).resolve().parent
def source():
 X,F,oldpatch,prevpatch,A,B,_,md=rooted();p=json.load(open(D/'floral-ap3-rhodo-rooted-crown-parent8-f188-dec29-proof.json'));assert p['pass_local']and phash(X)==p['world_sha256']and fhash(F)==p['faces_sha256'];assert len(A)==24 and len(B)==11 and set(A).isdisjoint(B);old={**A,**B}
 C,H,V,J,G,R,host,original,new,mounts,meta=parent101();q=json.load(open(D/'floral-ap3-rhodo-parent101-crown-v1-f188-dec29-proof.json'));assert q['pass_local']and phash(C)==q['previous_world']and fhash(H)==q['previous_faces']and phash(V)==q['new_world']and fhash(J)==q['new_faces'];assert len(new)==3 and set(old).isdisjoint(new)
 for data,proof in [(old,p),(new,q)]:
  actual={x['name']:x for x in proof['actual_actors']};assert set(actual)==set(data)and all(phash(x['points'])==actual[n]['world_sha256']and fhash(x['faces'])==actual[n]['faces_sha256']for n,x in data.items())
 prior=oldpatch+prevpatch;base=len(C);rm={H[i]for i in R};overlap=rm-set(F);assert not overlap,('actual source patch overlap',len(overlap),[i for i in R if H[i] in overlap]);assert all(np.array_equal(X[list(f)],C[list(f)])for f in rm);used={i for f in G for i in f if i<base};assert all(np.array_equal(X[i],C[i])for i in used);assert np.array_equal(C,V[:base])and set(prior).isdisjoint(rm)
 shift=len(X)-base;W=np.concatenate((X,V[base:]));newpatch=[tuple(i if i<base else i+shift for i in f)for f in G];K=[f for f in F if f not in rm]+newpatch;assert np.array_equal(W[:len(X)],X)and set(prior)<=set(K)
 return W,K,prior,newpatch,old,new,[H[i]for i in sorted(R)],dict(actual_previous_rooted_world=phash(X),actual_previous_rooted_faces=fhash(F),actual_parent101_world=phash(V),actual_parent101_faces=fhash(J),actual_prior_35_donors_exact=True,actual_new_3_donors_exact=True,actual_parent101_original_material_vertices_exact=len(used),actual_material_faces_replaced=len(rm),actual_prior_material_overlap=0,new_branch_meta=meta,new_mounts=mounts)
