"""Exact actual source reference-pose root exterior crest and seating audit.
No native run or source edits. Test all six existing root toe vertices
against both actual trunk shells and both actual soil triangulations,
before and after the separately proven readable root-foot cap correction.
A vertex witness is not an optical or full surface coverage proof.
"""
from pathlib import Path
import json,hashlib,sys
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
folder=base/'structural-realism/actual-root-lateral-source-audit'
src=folder/'actual_root_collar_and_lateral_structure_audit.py'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(src)=='6799c2df5dcbd0d9492513deaf29c1dc5d5765a205e08026a6bc715c2904eed3'
text=src.read_text();sep='\nwith np.load(npz,allow_pickle=False)as z:';assert text.count(sep)==1
sys.argv=[str(src),str(base),slug];exec(compile(text.split(sep)[0],src.name,'exec'))
patch=base/'structural-realism/native-root-safe-trunk-cap-study'/('jacaranda-v33-root-safe-trunk-cap-readable-patch.json'if slug=='jac'else'persian-v42-root-safe-trunk-cap-readable-patch.json')
pins={'jac':'4c8434924f4d1454cb07a6a4397977409e20769fde0c13193e9a03460b26904c','silk':'36c5e079065a2695d994eead7e4304e27678f7a8324716fe535c548a91bfb666'}
assert sha(patch)==pins[slug];pt=json.loads(patch.read_text());assert pt['source_master_sha256']==M and pt['source_author_sha256']==A
def h(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
with np.load(npz,allow_pickle=False)as z:
 d=z['axis_0000_dates'];v=z['axis_0000_rings'];j=int(np.flatnonzero(d==frame)[0])
 row=next(q for q in pt['actual_source_patch_rows']if q['source_stored_frame']==frame)
 assert j==row['source_stored_native_key_index'] and h(v[j,0])==row['exact_original_native_first_ring_float32_sha256']
 oldtr=v[j].copy();tr=oldtr.copy();tr[0,:,2]=np.asarray(row['actual_target_new_Z_m'],dtype='f4')
 assert h(tr[0])==row['exact_target_native_first_ring_float32_sha256'] and np.array_equal(oldtr[1:],tr[1:])
 F,lh,oh=mesh_faces(0,*tr.shape[:2]);P0=[tris2(oldtr.astype('f8').reshape(-1,3),F,i)for i in (0,1)];P1=[tris2(tr.astype('f8').reshape(-1,3),F,i)for i in (0,1)]
 # All root vertices fit the local source bed; use exact actual pressure
 # key at this mature source pose, not a manufactured soil plane.
 rows=[]
 for i in roots:
  d=z['axis_%04d_dates'%i];r=sample(d,z['axis_%04d_rings'%i],frame)
  F,lh,oh=mesh_faces(i,*r.shape[:2]);x=r.reshape(-1,3)
  soil_levels=np.array([[soil_height(q,t)for t in soiltris]for q in x])
  above=x[:,2]-soil_levels.max(1)
  b0=np.column_stack([skin_batch(x,p)for p in P0]);b1=np.column_stack([skin_batch(x,p)for p in P1])
  # A confirmed visible-eligible vertex must be exterior under both
  # source shell fans AND above both actual pressure-soil fans.
  e0=(b0.min(1)>.0001)&(above>.0001);e1=(b1.min(1)>.0001)&(above>.0001)
  ext1=(b1.min(1)>.0001);k=r.shape[1];stats=[]
  for j0 in range(len(r)):
   sl=slice(j0*k,(j0+1)*k);mask=ext1[sl]
   stats.append(dict(source_ring=j0,actual_corrected_parent_exterior_vertices=int(mask.sum()),actual_old_exterior_above_soil_vertices=int(e0[sl].sum()),actual_corrected_exterior_above_soil_vertices=int(e1[sl].sum()),actual_corrected_confirmed_exterior_crest_height_m=float(above[sl][mask].max())if mask.any()else None,actual_all_root_ring_top_clearance_m=float(above[sl].max())))
  rows.append(dict(root_axis=i,actual_root_native_name=W[i]['native_object'],old_exterior_above_soil_vertex_count=int(e0.sum()),corrected_exterior_above_soil_vertex_count=int(e1.sum()),corrected_exterior_above_soil_rings=[j for j,s in enumerate(stats)if s['actual_corrected_exterior_above_soil_vertices']>0],actual_root_cap_above_soil_exterior_count_after=int(e1[:k].sum()),actual_source_ring_witnesses=stats))
 print(json.dumps(dict(scope='Actual reference-pose existing six root toe exterior/soil crest eligibility, exact separately proven source foot-cap patch. No root toe moved, no invented roots or soil, no native author or visual acceptance.',source_master_sha256=M,source_author_sha256=A,actual_source_frame=frame,exact_root_foot_patch_sha256=sha(patch),actual_original_and_corrected_cap_first_ring_sha256=[h(oldtr[0]),h(tr[0])],actual_root_exterior_crest_rows=rows,actual_all_new_root_cap_exterior_above_soil_count=sum(q['actual_root_cap_above_soil_exterior_count_after']for q in rows),actual_root_toe_geometry_unchanged=True),ensure_ascii=False,separators=(',',':')))
