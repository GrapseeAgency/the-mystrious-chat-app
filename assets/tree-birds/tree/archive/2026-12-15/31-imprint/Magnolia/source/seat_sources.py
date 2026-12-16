"""Resolve each adult observation to the true old blade point and its original seasonal clock."""
import bpy,sys,numpy as np,math,json,hashlib
from collections import defaultdict
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
D=Path(sys.argv[sys.argv.index('--')+1]);p=sys.argv[sys.argv.index('--')+2]
OLD='0825f34d2b37da193d482f3b0e9da09aa706a8937dbc961bba40e41d3f66a92a'
assert hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest()==OLD
s=next(x for x in bpy.data.scenes if x.name.startswith(p));bpy.context.window.scene=s
prior=json.loads((D/('survey-'+p+'.json')).read_text());assert prior['parent']==OLD
def array(seq,k='co',n=3):
 a=np.empty(len(seq)*n,dtype='f');seq.foreach_get(k,a);return a.reshape(-1,n)
def civil(y,d):return 1144+(y-2)*365+d
def live_at(f):
 s.frame_set(f);bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
def get_mod(o):return next(m for m in o.modifiers if m.type=='NODES' and m.node_group and m.node_group.nodes.get('Rooted to the branch'))
def probe(o):
 q=o.copy();t=get_mod(q);g=t.node_group.copy();t.node_group=g;s.collection.objects.link(q);q.hide_render=True
 root=g.nodes['Rooted to the branch'];l=g.links
 save=g.nodes.new('GeometryNodeStoreNamedAttribute');save.data_type='FLOAT';save.domain='POINT';save.inputs['Name'].default_value='Imprint original selection'
 l.new(root.inputs[0].links[0].from_socket,save.inputs[0])
 l.new(root.inputs['Selection'].links[0].from_socket,save.inputs['Value'])
 l.new(save.outputs[0],next(n for n in g.nodes if n.type=='GROUP_OUTPUT').inputs[0])
 return q,g
def timelines(o,y):
 t=get_mod(o).node_group
 a=t.nodes.get('Season • day of year')
 if a is None:return None
 q=a.outputs[0]
 z=t.animation_data
 if z and z.action:
  path=q.path_from_id('default_value')
  fc=next((x for x in z.action.fcurves if x.data_path==path),None)
  if fc:
   seen=np.asarray([fc.evaluate(civil(y,day))for day in range(1,366)])
   if seen[-1]>340 and seen[0]<10 and min(np.diff(seen))>-.045:return seen
 return None
def f_for(values,y,value,fallback):
 if values is None:return civil(y,fallback)
 ix=np.flatnonzero(values>=value)
 return civil(y, int(ix[0])+1)if len(ix)else civil(y,fallback)
def trace(axes,n):
 # Match the actual old renderer's blade origin and point ID, not an arbitrary
 # feature of a newer stage. The graph probes are temporary and never saved.
 carriers={k:s.objects[k] for k in {i['body']for a in axes for i in a['stations']}}
 temp={k:probe(o)for k,o in carriers.items()}
 F=civil(n,182);g=live_at(F);owner=defaultdict(list)
 for it in g.object_instances:
  if it.is_instance and it.parent.name in carriers and it.object.name.startswith('Blade '):
   owner[it.parent.name].append((it.object.name,it.matrix_world.copy()))
 data={}
 for k,(q,t)in temp.items():
  z=q.evaluated_get(g);m=z.data
  flag=array(m.attributes['Imprint original selection'].data,'value',1)[:,0]
  ix=np.flatnonzero(flag>.5);S=owner[k]
  assert len(ix)==len(S),(n,k,len(ix),len(S))
  P=array(m.vertices)[ix];M=np.array(z.matrix_world);V=P@M[:3,:3].T+M[:3,3]
  actual=np.asarray([tuple(T.translation)for _,T in S])
  assert np.max(abs(actual-V))<3e-5
  raw=carriers[k].data
  assert 'start' in raw.attributes and 'end' in raw.attributes
  start=array(raw.attributes['start'].data,'value',1)[:,0]
  end=array(raw.attributes['end'].data,'value',1)[:,0]
  # The old station register is stable: remapped visible indices naturally
  # occupy the same raw point array. Our lookup is pinned by the old origins.
  row_keys={}
  for j,(o,T) in enumerate(S):
   row_keys[(o,tuple(round(x,7)for x in T.translation))]=j
  data[k]=(S,ix,start,end,row_keys,timelines(carriers[k],n))
 for a in axes:
  o=s.objects[a['object']];e=o.evaluated_get(g);m=e.data;M=np.array(e.matrix_world)
  v=array(m.vertices)@M[:3,:3].T+M[:3,3];m.calc_loop_triangles()
  t=np.array([list(q.vertices)for q in m.loop_triangles]);C=array(m.attributes['FW Cork coordinates'].data,'vector')
  b=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
  kept=[]
  for row in a['stations']:
   k=row['body'];S,ix,start,end,lookup,clock=data[k]
   j=lookup.get((row['leaf'],tuple(round(x,7)for x in row['root'])))
   if j is None:continue
   leaf,T=S[j];idx=int(ix[j]);assert np.linalg.norm(np.array(T.translation)-row['root'])<3e-7
   z=T.to_3x3().col[0].normalized();p0=T.translation
   # A blade's native +X is the outward petiole direction. Take the first
   # outward wood intersection toward that blade rather than guessing a face.
   hit,N,face,_=b.ray_cast(p0+z*.010,-z,.015)
   if hit is None:continue
   gap=float((hit-p0).length)
   if gap>.005 or (hit-p0).dot(z)<-.0008:continue
   tri=t[face];c=np.asarray(barycentric_transform(hit,*map(Vector,v[tri]),*map(Vector,C[tri])))
   uv=c[:2]-a['centre'];arc=(c[2]-C[:,2].min())/np.ptp(C[:,2])
   if not .066<arc<.965 or np.linalg.norm(uv)<.00035:continue
   if any(abs(z0['cork'][2]-c[2])<.0062 for z0 in kept):continue
   o_f=f_for(clock,n,float(start[idx]),130)+5
   d_f=f_for(clock,n,float(end[idx]),350)
   # Control channels are illustrative dates, verified to be before/after
   # the modeled flush and bare interval; they are not field observations.
   o_f=max(civil(n,86),min(civil(n,177),o_f))
   d_f=max(civil(n,240),min(civil(n,360),d_f))
   kept.append(dict(**{q:t for q,t in row.items()if q not in ('world','out','cork','angle','arc_relative','ridge_mm')},
    world=list(hit),out=list(N),cork=c.tolist(),angle=float(math.atan2(uv[1],uv[0])),arc_relative=float(arc),ridge_mm=float(1000*np.linalg.norm(uv)),
    original_carrier_point=idx,captured_on=F,stipule_frame=o_f,leaf_loss_frame=d_f,leaf_ray_gap_mm=1000*gap,uses_animated_clock=clock is not None,
    original_open_value=float(start[idx]),original_drop_value=float(end[idx])))
  a['stations']=sorted(kept,key=lambda d:d['arc_relative'])
  print(p,n,a['axis'],len(kept),[(q['original_carrier_point'],q['stipule_frame'],q['leaf_loss_frame'],round(q['leaf_ray_gap_mm'],2),q['uses_animated_clock'])for q in kept],flush=True)
 for q,t in temp.values():
  bpy.data.objects.remove(q,do_unlink=True);bpy.data.node_groups.remove(t)
 return [a for a in axes if len(a['stations'])>=2]
out=dict(parent=OLD,scene=s.name,seedling=prior['seedling'])
for key in ('8','16','24'):
 arr=prior[key]
 if key=='16':arr=arr[:5]
 if key=='24':arr=arr[:5]
 out[key]=trace(arr,int(key)) if arr else []
(D/('seats-'+p+'.json')).write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
