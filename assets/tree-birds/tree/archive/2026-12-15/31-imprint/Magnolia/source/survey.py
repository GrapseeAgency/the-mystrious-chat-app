"""Read the old plant only. Find actual supported leaf origins on candidate twigs."""
import bpy, numpy as np, sys, math, json, hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from mathutils.geometry import barycentric_transform
D=Path(sys.argv[sys.argv.index('--')+1]);D.mkdir(parents=True,exist_ok=True)
OLD='0825f34d2b37da193d482f3b0e9da09aa706a8937dbc961bba40e41d3f66a92a'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==OLD
COORD='FW Cork coordinates'
def arr(seq,key='co',cols=3):
 a=np.empty(len(seq)*cols,dtype='f');seq.foreach_get(key,a);return a.reshape(-1,cols)
def on(s,fr):
 bpy.context.window.scene=s
 s.frame_set(fr);bpy.context.view_layer.update()
 return bpy.context.evaluated_depsgraph_get()
def bark(o,dg):
 e=o.evaluated_get(dg);M=np.array(e.matrix_world);m=e.data
 P=arr(m.vertices)@M[:3,:3].T+M[:3,3]
 if not len(P) or COORD not in m.attributes:return None
 m.calc_loop_triangles();T=arr(m.loop_triangles,'vertices').astype(int) if False else np.array([list(x.vertices) for x in m.loop_triangles])
 C=arr(m.attributes[COORD].data,'vector');raw=arr(o.data.attributes[COORD].data,'vector')
 centre=np.array([*raw[:,:2].mean(0),0.])
 span=float(np.ptp(raw[:,2]))
 B=BVHTree.FromPolygons(P.tolist(),T.tolist(),all_triangles=True)
 return P,T,C,centre,span,B
def read(tree,L):
 P,T,C,centre,span,B=tree
 hit,norm,i,dist=B.find_nearest(Vector(L))
 if i is None:return None
 tri=T[i]
 c=np.array(barycentric_transform(hit,*[Vector(u)for u in P[tri]],*[Vector(q)for q in C[tri]]))
 uv=c-centre
 return dict(distance_mm=1000*dist,world=list(hit),out=list(norm),cork=list(c),angle=float(np.arctan2(uv[1],uv[0])),
  ridge_mm=float(1000*np.linalg.norm(uv[:2])),arc_relative=float((c[2]-C[:,2].min())/span))
def juven(s,code):
 g=on(s,1077)
 a=[s.objects[code+' / First Wood / '+n]for n in ('Leader','Lateral')]
 T={o.name:bark(o,g)for o in a}
 out=[]
 for i in range(8):
  l=s.objects[code+' / First Wood / Leaf %02d'%i]
  M=l.evaluated_get(g).matrix_world
  age=next(q for q in l.animation_data.action.fcurves if q.data_path=='hide_render')
  dates=sorted([int(k.co.x)for k in age.keyframe_points if age.evaluate(k.co.x)<.5])
  assert len(dates)==2,(l.name,dates)
  o=a[i>=6];z=read(T[o.name],M.translation)
  z.update(object=o.name,leaf=l.name,leaf_time=dates,root=list(M.translation),axis_center=T[o.name][3][:2].tolist())
  print('FIRST',code,i,o.name,round(z['distance_mm'],3),round(z['arc_relative'],3),dates,flush=True)
  out.append(z)
 return out
def adults(s,code,y):
 f=1144+(y-2)*365+182
 g=on(s,f)
 insts=[]
 for it in g.object_instances:
  if not it.is_instance or not it.object.name.startswith('Blade') or 'Afterlight' in it.parent.name:continue
  p=it.matrix_world.translation.copy()
  insts.append((p,it.object.name,it.parent.name,list(it.persistent_id)[:4]))
 leaf=KDTree(len(insts))
 for i,a in enumerate(insts):leaf.insert(a[0],i)
 leaf.balance()
 axes=[o for o in s.objects if int(o.get('branch order',-1)) in (2,3,4)
  and y>=int(o['first sampled age']) and COORD in o.data.attributes and not o.hide_render]
 pmap={}
 for o in axes:
  # Known authored wood, located by its actual age-specific evaluated bounding box.
  ev=o.evaluated_get(g);b=np.array([ev.matrix_world@Vector(q)for q in o.bound_box])
  p=b.mean(0)
  rank=abs(p[0])*.58+p[1]*.76+abs(p[2]-(1.25+.11*y))*.42
  if o['V67 ID']=='trunk-1-late1-3-2':rank-=12
  if o['V67 ID'].startswith('trunk-1-late1-3'):rank-=1
  pmap[o.name]=(rank,b,p)
 A=sorted(axes,key=lambda o:pmap[o.name][0])[:110]
 selected=[]
 for o in A:
  rank,b,p=pmap[o.name]
  r=max(np.linalg.norm(b-p,axis=1))+.026
  cc=leaf.find_range(Vector(p),float(r))
  if not cc:continue
  T=bark(o,g)
  if not T or T[4]<.022:continue
  mats=[m.name for m in o.data.materials if m]
  if len(mats)!=1 or not ('Silver Skin' in mats[0] or 'First Wood' in mats[0]):continue
  rows=[]
  for _,j,_ in cc:
   xyz,n,carrier,index=insts[j]
   row=read(T,xyz)
   if not row or row['distance_mm']>4.8 or not .075<row['arc_relative']<.95:continue
   row.update(leaf=n,body=carrier,instance_index=index,root=list(xyz))
   rows.append(row)
  if not rows:continue
  rows.sort(key=lambda r:(r['distance_mm'],r['arc_relative']))
  keep=[]
  for r in rows:
   if any(abs(r['arc_relative']-a['arc_relative'])*T[4]<.0085 for a in keep):continue
   keep.append(r)
  if len(keep)<2:continue
  selected.append(dict(object=o.name,axis=o['V67 ID'],branch_order=int(o['branch order']),first_age=int(o['first sampled age']),
                  m=mats[0],centre=T[3][:2].tolist(),stations=sorted(keep[:5],key=lambda a:a['arc_relative']),world_scope=p.tolist(),rank=float(rank)))
  if len(selected)>=8:break
 print('GROWTH',code,y,len(insts),[(q['axis'],len(q['stations']),round(min(r['distance_mm']for r in q['stations']),2))for q in selected],flush=True)
 return selected
for S in [s for s in bpy.data.scenes if s.name[:2] in ('01','04')]:
 code=S.name[:2]
 result={'seedling':juven(S,code)}
 for y in (8,16,24):result[str(y)]=adults(S,code,y)
 (D/('survey-'+code+'.json')).write_text(json.dumps(dict(parent=OLD,scene=S.name,**result),ensure_ascii=False,indent=2)+'\n')
