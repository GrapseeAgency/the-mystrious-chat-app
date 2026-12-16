"""Identify the exact moving native wood/leaf lattice shared in the published tree."""
from pathlib import Path
import bpy,json,sys,hashlib,numpy as np
sys.dont_write_bytecode=True
SCRIPTS=Path(__file__).resolve().parent
sys.path.insert(0,str(SCRIPTS if (SCRIPTS/'cage_reference.py').exists() else SCRIPTS.parent/'release'/'Source'))
from cage_reference import make,CHANNELS
D=bpy.data;W=bpy.context.window;P=Path(sys.argv[-1]);src=Path(D.filepath)
assert hashlib.sha256(src.read_bytes()).hexdigest()=='0b0d4a671f470c65149dfd1172641d6b433e51b54442402f19a4d2156297aaf1'
S=D.scenes['Maple | Between the Lobes'];S0=D.scenes['Maple | Where the Wing Fell · origin']
roles=('Acer | young leaf pairs · original node stations','Acer | sheltered lateral fans','Acer | cohort stations 4','Kaede | fine paired mounts','After the Rain | Three pairs on new wood')
def tree_mod(m):
 return dict(type=m.type,name=m.name,group=m.node_group.name if m.type=='NODES'and m.node_group else None,
   lattice=m.object.name if m.type=='LATTICE'and m.object else None,
   lattice_strength=m.strength if m.type=='LATTICE'else None,
   lattice_vertex_group=m.vertex_group if m.type=='LATTICE'else None)
actors={k:dict(verts=len(D.objects[k].data.vertices),id=D.objects[k].data.name,rotation_mode=D.objects[k].rotation_mode,
  matrix=[list(r)for r in D.objects[k].matrix_world],mods=[tree_mod(m)for m in D.objects[k].modifiers],
  attrs=[(a.name,a.domain,a.data_type)for a in D.objects[k].data.attributes])for k in roles}
lat={q['lattice']for k,h in actors.items()for q in h['mods']if q['type']=='LATTICE'}
poses={}
members={}
for o in S.objects:
 if o.type!='MESH':continue
 for m in o.modifiers:
  if m.type=='LATTICE'and m.object and m.object.name in lat:
   members.setdefault(m.object.name,[]).append(o.name)
for k in lat:
 o=D.objects[k];l=o.data
 poses[k]=dict(transform=[list(r)for r in o.matrix_world],dims=[l.points_u,l.points_v,l.points_w],
   keys=[x.name for x in l.shape_keys.key_blocks]if l.shape_keys else [],
   actions=[x.data_path for x in l.shape_keys.animation_data.action.fcurves]if l.shape_keys and l.shape_keys.animation_data and l.shape_keys.animation_data.action else [],
   direct_actors=len(members.get(k,[])),example_members=members.get(k,[])[:10])
def coords(m):
 v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);return v.reshape(-1,3)
def array(m,key):
 a=m.attributes[key];v=np.empty(len(a.data),'f');a.data.foreach_get('value',v);return v
def qnorm(p):return list(np.percentile(np.linalg.norm(p,axis=1)*1000,[0,10,50,90,100]))
Q=D.scenes.new('WIND | transient unaltered lattice survey');W.scene=Q
for k in lat:Q.collection.objects.link(D.objects[k])
assert len(lat)==1
original=D.objects[next(iter(lat))]
still,record=make(original,Q.collection)
cages={}
for f in (1,17,23,31,122,725,730,1090,2250,2450,2650,2696,2700,2704,2820,2930,2982,3004,3078,3098):
 Q.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 u=original.evaluated_get(g).data.shape_keys.key_blocks
 v=still.evaluated_get(g).data.shape_keys.key_blocks
 assert all(q.value==v[q.name].value for q in u if q.name not in CHANNELS),(f,'a retained crown channel changed')
 assert all(v[k].value==0.0 for k in CHANNELS),(f,'the reference still moves one of the sampled wind channels')
 cages[str(f)]={j.name:float(j.value)for j in u if j.name in CHANNELS}
pending={}
for k in roles:
 a=D.objects[k];mod=next((m for m in a.modifiers if m.type=='LATTICE'and m.object),None)
 if mod is None:continue
 mat=a.matrix_world.copy();M=a.data
 # Reproduce just the previous lattice deformation on an explicit subset
 # of native source coordinates; no new force or structural topology.
 data=coords(M);ids=np.arange(len(data)).astype('i')
 first=array(M,'first_flush');last=array(M,'last_flush')
 vec0=np.empty(len(M.vertices)*3,'f');M.attributes['rest_facing'].data.foreach_get('vector',vec0);rot=vec0.reshape(-1,3)
 picks=set(i for i in ids if first[i]<-1550 and last[i]>-1790)
 picks.update(int(z)for z in np.linspace(0,len(ids)-1,min(720,len(ids))).round())
 ids=np.array(sorted(picks),dtype='i')
 mesh=D.meshes.new('Native seat queries · '+k);mesh.from_pydata(data[ids].tolist(),[],[]);mesh.update()
 o=D.objects.new(mesh.name,mesh);Q.collection.objects.link(o);o.matrix_world=mat
 m=o.modifiers.new('Exact inherited deformation only','LATTICE');m.object=mod.object;m.strength=mod.strength
 if mod.vertex_group:
  g0=a.vertex_groups[mod.vertex_group];g1=o.vertex_groups.new(name=g0.name)
  for i0,j in enumerate(ids):
   try:
    v=g0.weight(int(j))
   except RuntimeError:continue
   if v>0.:g1.add([i0],v,'REPLACE')
  m.vertex_group=g1.name
  if hasattr(m,'invert_vertex_group'):m.invert_vertex_group=mod.invert_vertex_group
 reference=o.copy();reference.name='Matching native socket queries without old wind only · '+k
 Q.collection.objects.link(reference);reference.modifiers[-1].object=still
 pending[k]=(o,reference,data[ids],ids,first[ids],last[ids],mod.object.name,rot[ids])
results={k:[]for k in pending};samples={}
for f in (1,17,23,31,122,725,730,1090,2250,2450,2650,2696,2700,2704,2820,2930,2982,3004,3078,3098):
 Q.frame_set(f);g=bpy.context.evaluated_depsgraph_get()
 for k,(o,reference,co,idx,l,h,n,rot)in pending.items():
  m=o.evaluated_get(g).data;q=coords(m);a=q-co
  quiet=coords(reference.evaluated_get(g).data);wind=q-quiet
  vis=(l<f-1800)&(h>f-1800)
  results[k].append(dict(frame=f,index_count=len(a),active=int(vis.sum()),delta_all_mm=qnorm(a),
   delta_active_mm=qnorm(a[vis])if vis.any()else None,direction_active=np.mean(a[vis],axis=0).tolist()if vis.any()else None,
   original_wind_only_mm=qnorm(wind[vis])if vis.any()else None))
  samples.setdefault(k,[]).append(wind)
for k,v in samples.items():
 o,reference,co,idx,l,h,n,rot=pending[k]
 np.savez_compressed(P.parent/('wind-data-%02d.npz'%list(samples).index(k)),coordinates=co,indices=idx,first=l,last=h,deformations=v,rest_facing=rot)
P.write_text(json.dumps(dict(source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),actors=actors,lattices=poses,results=results,origin_scene=S0.name,wind_key_samples=cages,still_cage_record=record),indent=2,ensure_ascii=False))
print('NATIVE WIND SEPARATED FROM GROWTH',len(actors),len(lat),len(pending),flush=True)
