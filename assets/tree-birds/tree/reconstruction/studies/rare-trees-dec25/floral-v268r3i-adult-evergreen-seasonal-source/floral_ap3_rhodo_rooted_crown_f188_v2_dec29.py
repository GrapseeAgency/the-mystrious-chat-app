"""Same actual f188 Rhododendron root5/6 and six source-qualified crown
branches/ten original donors. Exactly compose disjoint root and crown
material face changes, retain source geometry and physical identities."""
import json,numpy as np
from pathlib import Path
from floral_ap3_rhodo_root56_temporal_material_v3_dec29 import source as roots,context
from floral_ap3_rhodo_larger_three_legacy_crown_v4_dec29 import source as crown
from floral_ap3_rhodo_native_order_double_readback_dec28 import phash,fhash
D=Path(__file__).resolve().parent
def source():
 W,F,U,J,m=roots(188,context());pr=json.load(open(D/'floral-ap3-rhodo-root56-temporal-material-v3-f188-dec29-proof.json'));assert pr['pass_local']and phash(U)==pr['actual_world']and fhash(J)==pr['actual_faces']
 C,H,Z,G,R,A,meta,tags,detail=crown();K=[x for j,x in enumerate(H)if j not in R]+G;pc=json.load(open(D/'floral-ap3-rhodo-larger-three-legacy-crown-v4-f188-dec29-proof.json'));assert pc['pass_local']and phash(Z)==pc['new_wood_sha256']and fhash(K)==pc['new_faces_sha256'];assert len(A)==10
 B=len(W);root_changed=set(np.flatnonzero(np.any(U[:B]!=W,axis=1)));crown_changed=set(np.flatnonzero(np.any(Z[:B]!=W,axis=1)));assert not root_changed&crown_changed and not crown_changed,('actual common raw core differs',len(crown_changed))
 S=set(F);root_remove=S-set(J);crown_remove=S-set(K);assert not root_remove&crown_remove and root_remove<=set(K)and crown_remove<=set(J)
 newroot=[x for x in J if x not in S];newcrown=[x for x in K if x not in S];out=np.concatenate((Z,U[B:]));out[list(root_changed)]=U[list(root_changed)];shift=len(Z)-B;remapped=[tuple(i if i<B else i+shift for i in x)for x in newroot];faces=[x for x in K if x not in root_remove]+remapped
 other=list(set(range(len(Z)))-root_changed);assert np.array_equal(out[other],Z[other])and np.array_equal(out[list(root_changed)],U[list(root_changed)])and np.array_equal(out[len(Z):],U[B:]);assert set(newcrown)<=set(faces)
 rr=set(remapped);cc=set(newcrown);rp=[x for x in faces if x in rr or root_changed.intersection(x)];cp=[x for x in faces if x in cc];assert not set(rp)&set(cp)
 return out,faces,rp,cp,A,dict(actual_root_world=phash(U),actual_root_faces=fhash(J),actual_crown_world=phash(Z),actual_crown_faces=fhash(K),actual_root_clock_grade=m,actual_root_changed_vertices=len(root_changed),actual_crown_branch_meta=meta,actual_crown_axis17_clearance=detail,actual_root_material_removals=len(root_remove),actual_crown_material_removals=len(crown_remove),actual_original_root_removed_faces=[x for x in F if x in root_remove]),W
