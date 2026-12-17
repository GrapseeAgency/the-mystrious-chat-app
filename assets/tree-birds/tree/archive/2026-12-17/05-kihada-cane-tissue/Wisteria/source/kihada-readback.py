"""Independent stock Blender comparison: native coordinates, exact inherited shape keys, and the reversible new surface."""
import os,math,json,hashlib,sys,bpy,numpy as np
from pathlib import Path
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
D=bpy.data;S=bpy.context.scene
P=Path(os.environ['KIHADA_AUTHOR']);old=os.environ['KIHADA_VARIANT']=='old'
R=json.loads(P.read_text()); Q=R['selected']
FIELDS=['Kihada · known internode station','Kihada · fixed surface grain']
with open(D.filepath,'rb')as f: sha=hashlib.file_digest(f,'sha256').hexdigest()
if old:assert sha==R['parent_sha256']
else:assert sha==os.environ['KIHADA_EXPECT_SHA']
keep={D.objects[n]for n in Q}|{D.objects['A · stem']}
for name in ('21 · Wisteria | Anuxeve profile','25 · Juvenile pullback | not fixed scale','26 · Young wood | constant scale'):
 keep.add(D.objects[name])
sc=0
cameras=sorted([x for x in keep if x.type=='CAMERA'],key=lambda o:o.name)
attrs={}
shape_material={}
for name,q in Q.items():
 o=D.objects[name]
 assert o.data.materials[0].name==q['material'] and o.data.users==1
 if old:
  assert o.material_slots[0].material.name==q['material'] and o.material_slots[0].link=='DATA'
  assert not any(n in o.data.attributes for n in FIELDS)
  continue
 assert o.material_slots[0].link=='OBJECT'and o.material_slots[0].material.name==R['material_copies'][q['material']]
 assert o.material_slots[0].material['Kihada · original material']==q['material']
 assert not o.animation_data.drivers
 A,C=[o.data.attributes[x]for x in FIELDS]
 assert [(a.domain,a.data_type,len(a.data))for a in [A,C]]==[('POINT','FLOAT_VECTOR',len(o.data.vertices))]*2
 vectors=np.empty(3*len(o.data.vertices),'f');A.data.foreach_get('vector',vectors)
 n=q['stride'];t=np.asarray(q['abscissa'],dtype='f')
 z=np.repeat(np.stack([np.asarray(q['arrival_frame'])+np.asarray(q['hold_off']),t,q['duration']],axis=-1),n,axis=0).astype('f')
 z[:,1]=np.interp(z[:,1],[0.,q['heel_zero'],q['heel_full'],1.],[0.,.020,.125,1.]).astype('f')
 assert np.array_equal(z,vectors.reshape(-1,3))
 C.data.foreach_get('vector',vectors)
 exact=np.empty_like(vectors);o.data.vertices.foreach_get('co',exact);assert np.array_equal(vectors,exact)
 attrs[name]=dict(verified_stations=q['rings'],old_inlet_distance=0.,reverted_including_patches=q['guaranteed_reversion_by'])
 sc+=q['rings']
if not old:
 assert len([m for m in D.materials if m.name.startswith('Kihada · ')])==2
 for p,n in R['material_copies'].items():
  mat=D.materials[n]; exact=D.materials[p]; t=mat.node_tree;x=exact.node_tree
  p0=next(a for a in x.nodes if a.type=='BSDF_PRINCIPLED')
  p1=t.nodes[p0.name]
  for a in x.nodes:
   assert a.name in t.nodes and t.nodes[a.name].type==a.type
  ig={'Base Color','Roughness','Normal'}
  def linked(g):
   return {(k.from_node.name,k.from_socket.name,k.to_node.name,k.to_socket.name)for k in g.links
     if not any(s.startswith('Kihada · ')for s in (k.from_node.name,k.to_node.name)) and not(k.to_node.name==p0.name and k.to_socket.name in ig)}
  assert linked(t)==linked(x)
  for s in ig:
   original=p0.inputs[s];candidate=t.nodes['Kihada · '+s+' • old wood or new tissue']
   a=candidate.inputs[1]if s=='Base Color'else next(a for a in candidate.inputs if a.name=='A' and a.type==('VALUE'if s=='Roughness'else 'VECTOR'))
   if original.is_linked: assert (a.links[0].from_node.name,a.links[0].from_socket.name)==(original.links[0].from_node.name,original.links[0].from_socket.name)
   elif s=='Normal':assert a.links[0].from_node.type=='NEW_GEOMETRY'
   else:assert a.default_value==original.default_value
   assert p1.inputs[s].links[0].from_node==candidate
  assert t.animation_data.drivers[0].driver.expression=='frame'
for _ in range(7):
 before=len(keep)
 for o in list(keep):
  if o.parent:keep.add(o.parent)
  for c in o.constraints:
   if getattr(c,'target',None):keep.add(c.target)
  for k in (o.animation_data,o.data.shape_keys.animation_data if o.type=='MESH'and o.data.shape_keys else None):
   if not k:continue
   for fc in k.drivers:
    for v in fc.driver.variables:keep.update(t.id for t in v.targets if isinstance(t.id,bpy.types.Object))
 if len(keep)==before:break
# Hold off purging inherited material IDs, including originals underlying override slots.
D.batch_remove(ids=[o for o in D.objects if o not in keep])
frames=[1,29,94,129,155,178,217,269,295,320,341,354,368,382,399,420,440,465,489,512,527,544,567,602,622,686,726,776,810,863,910,955,978,1016,1084,1092]
out={}
for f in frames:
 S.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 rows={};now={'active_names':[],'max_flexible_fraction':0.,'held_old_inlets':0,'pinned_zero_vertex_count':0}
 for name,q in Q.items():
  o=D.objects[name];e=o.evaluated_get(g);d=e.data
  x=np.empty(3*len(d.vertices),'f');d.vertices.foreach_get('co',x);mat=np.asarray(e.matrix_world,dtype='d')
  w=x.reshape(-1,3)@mat[:3,:3].T+mat[:3,3];k=bool(e.hide_render)
  rows[name]=[hashlib.sha256(w.tobytes()).hexdigest(),not k,len(w)]
  if not old:
   m=o.material_slots[0].material;t=m.node_tree.evaluated_get(g)
   age=t.nodes['Kihada · unchanged source frame'].outputs[0].default_value
   assert age==f,(m.name,age,f)
   v=np.empty(3*len(d.vertices),'f');d.attributes[FIELDS[0]].data.foreach_get('vector',v)
   v=v.reshape(-1,3);raw=(f-v[:,0])/v[:,2]
   # Shader has <=3.4 authored frame jitter. This is a conservative max independent of texture sampling.
   r=np.clip((f-v[:,0]-3.4)/v[:,2],0.,1.);yb=np.clip((v[:,1]-.020)/.105,0.,1.)
   smoother=lambda x:x*x*x*(x*(x*6-15)+10)
   env=(1-smoother(r))*smoother(yb)
   assert np.max(env[:q['stride']])==0.
   now['held_old_inlets']+=1;now['pinned_zero_vertex_count']+=int(np.count_nonzero(env==0))
   t=0. if k else float(env.max())
   now['max_flexible_fraction']=max(now['max_flexible_fraction'],t)
   if t>0.:now['active_names'].append(name)
   if f>=622: assert not np.any(env)
 take=[]
 for cam in cameras:
  e=cam.evaluated_get(g);take.append([[v for v in row]for row in e.matrix_world])
 out[f]=dict(geometry=rows,camera=take,**({}if old else {'living_surface':now}))
print('NATIVE ALL-CANE COMPARISON',len(frames),len(Q),sc,flush=True)
Path(os.environ['KIHADA_RESULT']).write_text(json.dumps(dict(version=os.environ['KIHADA_VARIANT'],sha256=sha,
 actors=len(Q),checked_station_count=sc,attribute_evidence=attrs,source_and_camera_poses=out),ensure_ascii=False,indent=2)+'\n')
