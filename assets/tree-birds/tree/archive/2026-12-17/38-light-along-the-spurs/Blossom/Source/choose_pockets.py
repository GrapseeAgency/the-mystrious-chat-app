"""Choose close proof lenses on genuinely occupied original stations, never change a source camera."""
from pathlib import Path
import json,sys,runpy,math
import bpy
import numpy as np
from mathutils import Vector
from mathutils.kdtree import KDTree
a=sys.argv[sys.argv.index('--')+1:];draft=Path(a[0]);dest=Path(a[1]);native=Path(a[2])
r=json.loads(draft.read_text());S=bpy.context.scene;D=bpy.data
f=1594
S.frame_set(f);bpy.context.view_layer.update();DG=bpy.context.evaluated_depsgraph_get()
vis={}
for q in DG.object_instances:
 if not q.parent or not q.is_instance:continue
 n=q.parent.original.name
 if n not in ('03 • Axillary clusters','Fan | clustered flowers'):continue
 M=q.matrix_world.copy()
 if abs(M.to_3x3().determinant())<=1e-12:continue
 k=M.to_scale().length;pos=tuple(M.translation);name=q.object.original.name
 vis.setdefault(n,[]).append((pos,k,name))
layout={}
beams=[Vector((.94,-.29,.19)),Vector((.18,-.9,.33)),Vector((-.71,.66,.24)),Vector((.61,.35,.71))]
for j,side in enumerate(('warm','cool')):
 options=[]
 for B in r['chosen_site_summary']:
  name=B['flower'];pts=vis[name];kd=KDTree(len(pts))
  for i,(p,s,t)in enumerate(pts):kd.insert(p,i)
  kd.balance()
  for x in B[side]['extreme_sites']:
   p,i,err=kd.find(x['co']);pos,scale,obj=pts[i]
   if err>.12 or not(.20<scale<1.42):continue
   n=len(kd.find_range(p,.215))
   if n<6:continue
   for v in beams:
    u=v.normalized()
    d=0.86;origin=p+u*d
    hit,z,normal,s,ob,M=S.ray_cast(DG,origin,-u,distance=d+.04)
    cone=1.
    if hit:
     dt=(origin-z).length
     if dt<d-.15:cone=.35
     elif dt<d-.09:cone=.67
    rating=(n/(1+(n-13)**2*.014))*cone*(.92+.12*abs(x['relative']))*math.exp(-12*err**2)
    options.append((rating,[float(v)for v in p],list(u),n,dict(basis_frame=f,original_bank=name,template=obj,original_open_scale=scale,projected_nearest_m=float(err),prior_raw_index=x['id'],relative=x['relative'])))
 assert options,side
 # Exclude duplicate location even if one type's principal bloom spans the whole camera.
 out=max(options,key=lambda p:p[0]);_,p,u,n,e=out
 layout[side]=dict(site=p,beam=u,distance=.86,lens=69.,original_nearby_corymbs=n,**e)
 native.write_text(json.dumps(layout,ensure_ascii=False,indent=2)+'\n')
 print('REGISTERED LENS ON ORIGINAL BRANCH',side,name,len(options),layout[side],flush=True)
p=Path(__file__).with_name('capture.py')
sys.argv=[str(p),'--',str(dest),'before',str(native),'warm@1594','cool@1594']
runpy.run_path(str(p),run_name='__main__')
