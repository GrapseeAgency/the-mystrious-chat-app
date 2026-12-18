"""Check the original and alternate casing tissue from the reopened exact master side by side."""
import bpy,sys,json,hashlib,numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
P=Path(sys.argv[-1]); A=json.loads((P/'authoring.json').read_text())
with open(bpy.data.filepath,'rb')as f: assert hashlib.file_digest(f,'sha256').hexdigest()==A['master']
C=bpy.data.collections['Bud casings • V67']; output={}
for r,o in enumerate(sorted(C.objects,key=lambda o:o.name)):
 a=bpy.data.objects[f'Vegetative {r:02} • close winter hairs']; d0=o.data;d1=a.data
 assert [(tuple(p.vertices),p.material_index)for p in d0.polygons]==[(tuple(p.vertices),p.material_index)for p in d1.polygons]
 assert [x.name for x in d0.materials]==[x.name for x in d1.materials]
 assert d0.shape_keys.animation_data.action==d1.shape_keys.animation_data.action
 assert [(m.name,m.node_group.name)for m in o.modifiers]==[(m.name,m.node_group.name)for m in a.modifiers]
 basis=d0.shape_keys.reference_key.data
 shell=[tuple(p.vertices)for p in d0.polygons if p.material_index==0]
 bearings={j for p in d0.polygons if p.material_index==1 for j in p.vertices}
 hairs=[]
 for p in d0.polygons:
  if p.material_index<2: continue
  j=tuple(p.vertices)
  pair=min(((j[0],j[1],j[2]),(j[1],j[2],j[0]),(j[2],j[0],j[1])),key=lambda v:(basis[v[0]].co-basis[v[1]].co).length_squared)
  hairs.append(pair)
 assert len(bearings)==18 and len(hairs)==981
 quality={}
 for old,new in zip(d0.shape_keys.key_blocks,d1.shape_keys.key_blocks):
  Q=[[p.co for p in key.data]for key in (old,new)]
  z0,z1=Q; assert old.name==new.name
  assert all(z0[i]==z1[i]for i in bearings)
  trees=[BVHTree.FromPolygons(z,shell,all_triangles=False,epsilon=0.)for z in Q]
  freq=[[],[]]; lengths=[]
  for j,k,t in hairs:
   points=[(v[j]+v[k])*.5 for v in Q]
   for z,bpt in enumerate(points):
    v,nn,idx,dist=trees[z].find_nearest(bpt)
    freq[z].append(dist*1000)
   lengths.append((z1[t]-points[1]).length/(z0[t]-points[0]).length)
  change=np.array(freq[1])-freq[0]
  assert max(lengths)<.45 and min(lengths)>.15
  quality[old.name]=dict(heeling_tissue_vertices_exact=len(bearings),
    native_hairs_measured=len(hairs),new_over_old_3d_lengths_mm_ratio_p01_p50_p99=np.percentile(lengths,[1,50,99]).tolist(),
    original_root_to_casing_mm_p01_p50_p99=np.percentile(freq[0],[1,50,99]).tolist(),
    new_root_to_casing_mm_p01_p50_p99=np.percentile(freq[1],[1,50,99]).tolist(),
    added_root_offset_mm_p99=float(np.percentile(change,99)),max_added_root_offset_mm=float(max(change)))
 output[o.name]=quality
(P/'hinge.json').write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
print(json.dumps(output,ensure_ascii=False),flush=True)
