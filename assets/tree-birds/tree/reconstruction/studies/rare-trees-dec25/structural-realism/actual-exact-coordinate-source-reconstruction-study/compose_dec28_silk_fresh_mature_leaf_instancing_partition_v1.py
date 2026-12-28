"""Exact new adult donor split at one physical pulvinus boundary,
allow per-instance adaptive root petiole without duplicating 2690
large compound mesh datablocks or shrinking any real distal leaflet."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,need,sha,hd
def main(out):
 B=D/'dec28-silk-fresh-mature-bipinnate-leaf-donors-v5';b=need(B/'fresh-silk-mature-bipinnate-leaf-donors.npz','43cd810e756e7b5c5f3bad2173a645c23fb18a4465e082d4bf8e337295f76f85');r=need(B/'fresh-silk-mature-bipinnate-leaf-donors-receipt.json','aedc3f1b96f3d290b3d577efc7a2ad41c37408ca33d3745a17f73acdbfe86aab')
 A=D/'dec28-silk-fresh-mature-whole-canopy-common-subset-v4';a=need(A/'fresh-silk-mature-whole-canopy-common-subset-source.npz','f2d0528b4d8a043c7b444ec685b51db640dbe19988fef5e5bc54d1d13c15a90a')
 Z=np.load(b,allow_pickle=False);J=json.loads(r.read_bytes());K=np.load(a,allow_pickle=False);assert J['actual_source_pass'];arr={};rows=[]
 for k in range(2,7):
  tag=f'donor_{k}';V=Z[tag+'_vertices'];F=Z[tag+'_triangles'];M=Z[tag+'_material_indices'];grp=Z[tag+'_group_ranges'][0];assert grp[0]==0 and grp[1]==65
  # primary tube first7 root ring and next7 pulvinus ring plus exact
  # original first base-cap center index63. All distal full leaf unchanged.
  roots=np.r_[np.arange(14),63];root_mask=np.all(np.isin(F,roots),axis=1);assert int(root_mask.sum())==21 and set(np.unique(F[root_mask]))==set(roots)
  dist=np.unique(F[~root_mask]);seam=np.intersect1d(roots,dist);assert seam.tolist()==list(range(7,14));assert np.array_equal(np.sort(np.r_[np.flatnonzero(root_mask),np.flatnonzero(~root_mask)]),np.arange(len(F)))
  def sub(verts,mask):
   mapping=np.full(len(V),-1,dtype='i4');mapping[verts]=np.arange(len(verts),dtype='i4');return V[verts],mapping[F[mask]],M[mask],mapping
  v0,f0,m0,map0=sub(roots,root_mask);v1,f1,m1,map1=sub(dist,~root_mask)
  def boundary(f):
   a=np.sort(np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])),axis=1);e,c=np.unique(a,axis=0,return_counts=True);assert np.all((c==1)|(c==2));return e[c==1]
  A0=np.sort(roots[boundary(f0)],axis=1);A1=np.sort(dist[boundary(f1)],axis=1);assert np.array_equal(np.unique(A0,axis=0),np.unique(A1,axis=0))and np.array_equal(v0[map0[seam]],v1[map1[seam]])
  arr.update({tag+'_root_vertices':v0,tag+'_root_triangles':f0,tag+'_root_material_indices':m0,tag+'_root_adaptive_vertex_indices':map0[np.arange(7)],tag+'_root_center_vertex_index':np.asarray(map0[63],dtype='i4'),tag+'_distal_vertices':v1,tag+'_distal_triangles':f1,tag+'_distal_material_indices':m1,tag+'_root_seam_indices':map0[seam],tag+'_distal_seam_indices':map1[seam]})
  ids=np.flatnonzero(K['source_actor_donor_variants']==k);q=K['source_actor_parent_radius_and_petiole_base'][:,ids,2];assert np.all((q>0)&(q<=1.000001))
  # Actual adaptive geometry scales first ring around exact base center,
  # keeps pulvinus seam/nectary/full leaflet mesh identical in all actors.
  for ratio in(q.min(),q.max()):
   v=v0.copy();xr=map0[np.arange(7)];c=v0[map0[63]];v[xr]=c+(v[xr]-c)*ratio;assert np.array_equal(v[map0[seam]],v1[map1[seam]]);assert np.all(np.linalg.norm(np.cross(v[f0[:,1]]-v[f0[:,0]],v[f0[:,2]]-v[f0[:,0]]),axis=1)>0)
  rows.append(dict(variant=k,actual_original_donor_faces=len(F),actual_exact_distal_mesh_faces=len(f1),actual_unique_small_adaptive_root_faces=len(f0),actual_exact_seam_vertices=len(seam),actual_source_actor_count=len(ids),actual_root_adaptive_size_range=[float(q.min()),float(q.max())],actual_distal_vertices_exact_sha256=hd(v1),actual_small_root_vertices_sha256=hd(v0)))
 assert not out.exists();out.mkdir();a=out/'fresh-silk-mature-leaf-instancing-partition-source.npz';np.savez_compressed(a,**arr);rr=out/'fresh-silk-mature-leaf-instancing-partition-source-receipt.json';rr.write_text(json.dumps(dict(scope='Exact source donor partition for whole adult native instancing. Adaptive first root ring only per actual physical canopy seat; shared distal pulvinus/nectary/whole real bipinnate leaf unchanged, both open seam boundaries coincide exactly, combined prior donor closed. No scene collisions/native/visual claim.',source_hashes={str(p.relative_to(D)):sha(p)for p in(b,r,a)if p!=a},source_canopy_sha256='f2d0528b4d8a043c7b444ec685b51db640dbe19988fef5e5bc54d1d13c15a90a',actual_source_pass=True,rows=rows,actual_archive_sha256=sha(a),actual_archive_bytes=a.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(sha(rr),sha(a))
if __name__=='__main__':main(Path(sys.argv[1]))
