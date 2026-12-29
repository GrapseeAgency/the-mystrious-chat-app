"""Actual f188 independently qualified growing root pair + ten actual
legacy branch crown and 42 original local donors. Preserve both exact
geometry sources with disjoint original material removals and immutable
source identities. No native or whole lifecycle acceptance."""
import json,collections,numpy as np
from pathlib import Path
from floral_ap3_camellia_root23_temporal_material_v2_dec29 import source as roots,context
from floral_ap3_camellia_parent40_coherent_crown_v2_dec29 import source as crown
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent
def source():
 W,F,U,J,m=roots(188,context());pr=json.load(open(D/'floral-ap3-camellia-root23-temporal-material-v2-f188-dec29-proof.json'));assert pr['pass_local']and phash(U)==pr['actual_world']and fhash(J)==pr['actual_faces']
 C,H,V,Z,K,G,R,host,A,old,new,mounts,meta,detail=crown();pc=json.load(open(D/'floral-ap3-camellia-parent40-coherent-crown-v2-f188-dec29-proof.json'));assert pc['pass_local']and phash(Z)==pc['new_wood_sha256']and fhash(K)==pc['new_faces_sha256'];actors={**A,**new};by={x['name']:x for x in pc['actual_actor_rows']};assert len(actors)==42 and all(phash(x['points'])==by[n]['world_sha256']and fhash(x['faces'])==by[n]['faces_sha256']for n,x in actors.items())
 B=len(W);root_changed=set(np.flatnonzero(np.any(U[:B]!=W,axis=1)));crown_changed=set(np.flatnonzero(np.any(Z[:B]!=W,axis=1)));assert not root_changed&crown_changed,('existing actual root edits overlap crown source',len(root_changed&crown_changed))
 S=set(F);root_remove=S-set(J);crown_remove=S-set(K);assert not root_remove&crown_remove and root_remove<=set(K) and crown_remove<=set(J)
 newroot=[x for x in J if x not in S];newcrown=[x for x in K if x not in S]
 out=np.concatenate((Z,U[B:]));out[list(root_changed)]=U[list(root_changed)]
 shift=len(Z)-B;remapped=[tuple(i if i<B else i+shift for i in x)for x in newroot];faces=[x for x in K if x not in root_remove]+remapped
 assert np.array_equal(out[:len(Z)][list(set(range(len(Z)))-root_changed)],Z[list(set(range(len(Z)))-root_changed)])
 assert np.array_equal(out[list(root_changed)],U[list(root_changed)])and np.array_equal(out[len(Z):],U[B:]) and set(newcrown)<=set(faces)
 # Collision independence requires testing both changed regions including
 # original faces whose vertices move, not only new added topology.
 rr=set(remapped);cc=set(newcrown);rp=[x for x in faces if x in rr or root_changed.intersection(x)]
 cp=[x for x in faces if x in cc or crown_changed.intersection(x)]
 assert not set(rp)&set(cp)
 return out,faces,rp,cp,actors,dict(actual_root_source_world=phash(U),actual_root_source_faces=fhash(J),actual_crown_source_world=phash(Z),actual_crown_source_faces=fhash(K),actual_disjoint_root_changed_vertices=len(root_changed),actual_disjoint_crown_changed_vertices=len(crown_changed),actual_root_removed_faces=len(root_remove),actual_crown_removed_faces=len(crown_remove),actual_crown_original_42_donors_exact=True,actual_root_source_material_exact=True,actual_root_clocks_and_grade=m,actual_crown_parent40_geometry=meta,actual_crown_axis41_clearance=detail)
