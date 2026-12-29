"""Compact actual Albizia f553 qualified complete flowering scene recipe.
Distal anthesis geometry shared unchanged; exact six adaptive proximal
ring vertices and their incident source faces only per organ. Pure ordinary
generator, no binary encoded payload or native scene mutation."""
from pathlib import Path
import json,sys,numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def build():
 p=need(D/'dec29-silk-actual-f553-flowering-cohort-v4/silk-actual-f553-flowering-cohort-receipt.json','74aa021cfb2a7327386ac54dc84f3c7b55634babcafcd9d4048531b4e64a1490')
 d=need(D/'dec28-silk-fresh-mature-reproductive-donors-v2/fresh-silk-mature-reproductive-donors.npz','6163926b6f61d9a3f27aa5529999ff0f833f60af09cf6ee5d7131e9a8f9aaa52')
 Q=np.load(d);J=json.loads(p.read_bytes());assert J['actual_complete_qualified_flower_cohort_count']==117
 donors={};rows=[]
 for r in J['actual_rows']:
  k=r['actual_compact_donor_variant'];tag=f'flower_{k}_anthesis';V=Q[tag+'_vertices'];F=Q[tag+'_triangles'];M=Q[tag+'_material_indices']
  assert hd(F)==r['actual_exact_donor_faces_sha256'] and hd(M)==r['actual_exact_donor_material_indices_sha256']
  if k not in donors:
   rm=np.any(F<6,axis=1);ri=np.unique(F[rm]);di=np.unique(F[~rm]);rf=np.searchsorted(ri,F[rm]);df=np.searchsorted(di,F[~rm]);assert set(np.intersect1d(ri,di)).isdisjoint(range(6))
   donors[k]=dict(V=V,F=F,M=M,rm=rm,ri=ri,di=di,rf=rf,df=df)
  B=donors[k];b=np.array(r['actual_compact_source_basis']);l=np.array(r['actual_compact_source_location']);q=r['actual_peduncle_root_scale'];v=V.astype('f8').copy();v[:6,:2]*=q
  w=(v@b.T+l).astype('f4');assert hd(w)==r['actual_compact_world_geometry_sha256']
  w0=(v[B['ri']]@b.T+l).astype('f4');w1=(V[B['di']].astype('f8')@b.T+l).astype('f4')
  pair=np.zeros_like(w);pair[B['ri']]=w0;pair[B['di']]=w1;assert np.array_equal(w,pair)
  tri=np.empty_like(F);tri[B['rm']]=B['ri'][B['rf']];tri[~B['rm']]=B['di'][B['df']];assert np.array_equal(F,tri)
  rows.append(dict(actor=r['actual_original_flower_source_index'],variant=k,source_location=l.tolist(),source_basis=b.tolist(),root_ratio=q,exact_world=hd(w),exact_root_local=hd(v[B['ri']]),shared_distal_local=hd(V[B['di']]),exact_source_faces=hd(F),exact_material=hd(M)))
 return p,d,donors,rows
def main(out):
 p,d,donors,rows=build();assert not out.exists();out.mkdir()
 x=out/'silk-actual-f553-shared-flower-partition-receipt.json'
 z=dict(scope='117 actual f553 complete anthesis head donor partition; exact local distal mesh shared, only original adaptive six proximal ring points moved. Actual reconstructed full world vertices and ordered original faces/material identities byte-exact. Full original flowering population and native scene remain held.',source_hashes={str(f.relative_to(R)):sha(f)for f in(p,d)},actual_source_pass=True,actual_unique_shared_distal_donors=len(donors),actual_independent_head_count=len(rows),actual_donors={k:dict(actual_root_vertex_count=len(a['ri']),actual_root_face_count=int(a['rm'].sum()),actual_shared_distal_vertex_count=len(a['di']),actual_shared_distal_face_count=int((~a['rm']).sum()),actual_shared_distal_hash=hd(a['V'][a['di']]),actual_root_index_hash=hd(a['ri']),actual_distal_index_hash=hd(a['di']))for k,a in donors.items()},actual_rows=rows)
 x.write_text(json.dumps(z,indent=2)+'\n');print(sha(x),len(rows),len(donors),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
