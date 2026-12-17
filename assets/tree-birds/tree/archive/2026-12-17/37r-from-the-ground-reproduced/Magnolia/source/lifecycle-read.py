"""Read-only whole-life atlas of an exact specified Blender asset. Added explicit hash pin in the reproduction audit."""
from pathlib import Path
import bpy, sys, json, hashlib, collections, math
import numpy as np
r=sys.argv[sys.argv.index('--')+1:];D=Path(r[0]);tag=r[1];part=r[2]
S=next(s for s in bpy.data.scenes if s.name.startswith(tag));bpy.context.window.scene=S
H=r[3]; assert len(H)==64
with open(bpy.data.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==H
G=0. if tag=='01'else -.044
def cal(y,d):return 1144+(y-2)*365+d
def at(f):
 S.frame_set(f)
 bpy.context.view_layer.update()
 return bpy.context.evaluated_depsgraph_get()
def patch(m):
 a=np.empty(len(m.vertices)*3,'<f4')
 m.vertices.foreach_get('co',a);return a.reshape(-1,3)
def world(o,g):
 x=o.evaluated_get(g)
 if x.hide_render or x.hide_viewport or not len(x.data.vertices):return None
 y=patch(x.data);M=np.asarray(x.matrix_world)
 return y@M[:3,:3].T+M[:3,3]
def named_wood(o):
 return o.type=='MESH' and (o.get('V67 ID') or o.name.endswith(('Feather shoots','Spur wood')) or
  (o.name.startswith(tag+' / First Wood / ') and o.name.endswith(('Leader','Lateral'))))
root=next(o for o in S.objects if o.get('V67 ID')=='trunk')
young=tag+' / First Wood / '
wood=[o for o in S.objects if named_wood(o)]
def types(g):
 a=collections.Counter()
 for i in g.object_instances:
  if not i.is_instance:continue
  k=i.object.name.split()[0]; a[k]+=1
  if k=='Tepal':
   x=i.parent.name.removeprefix('P / ').removeprefix('Field / ').removeprefix('Profile / ')
   if x.startswith(('Flower • before leaves','Side flowers','Early cups')):a['attached_tepal']+=1
 return a
def core(f,y,d):
 g=at(f);a=types(g)
 frow=dict(frame=f,age=y,civil_model_day=d,
  blade=int(a['Blade']),attached_tepals=int(a['attached_tepal']),cup=int(a['Cup']),winter_buds=int(a['Bud']),
  inherited_ground_inventory=int(a['Afterlight']))
 if y==1:
  q=[o.evaluated_get(g)for o in S.objects if o.name.startswith(young+'Leaf ')]
  frow['first_blade_objects']=sum(bool(not(o.hide_viewport or o.hide_render) and o.matrix_world.to_3x3().col[0].length>1.e-5)for o in q)
  w=[world(S.objects[young+n],g)for n in ('Leader','Lateral')]
  frow['visible_wood_m']=max([float(v[:,2].max()-G)for v in w if v is not None],default=0.)
 elif d==182:
  v=[world(t,g)for t in wood if (t.get('first sampled age',0)<=y)]
  v=[p for p in v if p is not None and len(p)>0]
  frow['visible_wood_m']=max(float(p[:,2].max()-G)for p in v)
  frow['wood_actors_sampled']=len(v)
 return frow
def year_join(y):
 before=cal(y,365);after=cal(y+1,1)
 a=world(root,at(before));b=world(root,at(after))
 assert a is not None and b is not None
 r=dict(outgoing_year=y,frames=[before,after],tracked_trunk_vertex_count=[len(a),len(b)],
      trunk_top_m=[float(a[:,2].max()-G),float(b[:,2].max()-G)])
 r['trunk_top_jump_mm']=1000.*(r['trunk_top_m'][1]-r['trunk_top_m'][0])
 r['max_matching_trunk_world_vertex_jump_mm']=1000.*float(np.linalg.norm(a-b,axis=1).max()) if a.shape==b.shape else None
 return r
def project(f,camera):
 g=at(f)
 o=S.objects[camera];cam=o.evaluated_get(g)
 P=np.asarray(cam.calc_matrix_camera(g,x=752,y=1482,scale_x=1.,scale_y=1.))
 V=np.asarray(cam.matrix_world.inverted());T=P@V
 minx=miny=1.e3;maxx=maxy=-1.e3;counts=0
 def add(h):
  nonlocal minx,miny,maxx,maxy,counts
  valid=h[:,3]>1.e-8
  if not valid.any():return
  local=h[valid,:2]/h[valid,3,None];x,y=local.T
  minx=min(minx,float(x.min()));maxx=max(maxx,float(x.max()));miny=min(miny,float(y.min()));maxy=max(maxy,float(y.max()))
  counts+=len(local)
 for ob in S.objects:
  if not (named_wood(ob) or (ob.type=='MESH' and
   (ob.name.startswith(young) or 'Root flare ' in ob.name or 'Root verge 'in ob.name))):continue
  v=world(ob,g)
  if v is not None:add(v@T[:,:3].T+T[:,3])
 bins=collections.defaultdict(list);coords={}
 # Copy only during the live iterator, never retain Blender's borrowed item handles.
 for it in g.object_instances:
  if not it.is_instance:continue
  x=it.object;kind=x.name.split()[0]
  if kind not in ('Blade','Cup','Tepal','Bud','Fruit','Stamen') or x.type!='MESH' or not len(x.data.vertices):continue
  k=(x.name,x.data.name)
  if k not in coords:coords[k]=patch(x.data)
  bins[k].append(np.asarray(it.matrix_world,dtype='f').copy())
 for k,t in bins.items():
  p=coords[k]
  if not len(p):continue
  for j in range(0,len(t),96):
   z=T@np.asarray(t[j:j+96])
   h=np.einsum('kj,bij->bki',p,z[:,:,:3])+z[:,:,3][:,None,:]
   add(h.reshape(-1,4))
 assert counts>0
 return dict(frame=f,camera=camera,nominal_size=[752,1482],projected_wood_and_organ_vertices=counts,
  left_px=(1.+minx)*376, right_px=(1.-maxx)*376, top_px=(1.-maxy)*741, bottom_px=(1.+miny)*741,
  scope='Projected actual wood/organ vertices before rasterization. Border can include buried foundation, occulted material and dormant caps. Not an alpha/render or live app check.')
out={}
if part=='early':
 out['observations']=[core(f,1,None)for f in (962,978,1014,1058,1087,1107,1128,1144)]
elif part=='phone':
 assert tag=='04'
 a=next(o.name for o in S.objects if o.type=='CAMERA'and o.name.startswith('Seedbed •'))
 b=next(o.name for o in S.objects if o.type=='CAMERA'and o.name.startswith('Grove • full profile'))
 out['phone']=[project(f,a if f<=6436 else b)for f in (1058,1326,3516,6436,9617,9721,9826,9904)]
else:
 lo,hi=map(int,part.split('-'));ids=list(range(lo,hi+1))
 out['observations']=[]
 out['joins']=[]
 for y in ids:
  out['observations'] += [core(cal(y,d),y,d)for d in (78,182,295,365)]
  if y<25:out['joins'].append(year_join(y))
  print(tag,'complete sampled age',y,flush=True)
out.update(Blender=bpy.app.version_string,scene=S.name,tag=tag,part=part,master_sha256=H,
  scope='Reopened exact SHA-pinned Blender asset; finite native scene/date samples. No blend was saved, no application changed, biological motion and growth are authored model controls. Autumn Blade includes original in-flight/ground instances until dormant.')
(D/('whole-'+tag+'-'+part+'.json')).write_text(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
print('Verified SHA-pinned atlas segment',tag,part,flush=True)
