"""Exact published edit opened read-only. Temporary GN labels only for native contact calibration."""
from pathlib import Path
import bpy,numpy as np,sys,json,hashlib
O=Path(sys.argv[sys.argv.index('--')+1])
H='002fa23474244fcae5739b3ac081c2a03ab86849b94708885104d7693c6ceb52'
with open(bpy.data.filepath,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==H
def B(v,k,n,t):
 x=np.empty(len(v)*n,t);v.foreach_get(k,x);return x.reshape(-1,n)
def get(s,f):
 s.frame_set(f);bpy.context.view_layer.update();return bpy.context.evaluated_depsgraph_get()
def number(n):
 return n.name
out={}
for tag,name,grade in [('01','Field / Fruit set',0.),('04','Profile / Fruit set',-.044)]:
 s=next(a for a in bpy.data.scenes if a.name.startswith(tag));bpy.context.window.scene=s
 a=s.objects[name];m=a.modifiers[0];G=m.node_group
 assert 'Falling Follicle' in G.name
 parent=G
 G=m.node_group.copy();m.node_group=G
 N,L=G.nodes,G.links
 # Before changing outputs, record exact old actual body parity at the proven dates.
 baseline={};cal={}
 for f in (9838,9844,9846,9849,9851):
  deps=get(s,f);b=[]
  for i in deps.object_instances:
   if i.is_instance and i.parent.name==a.name and i.object.name.startswith('Fruit '):
    M=np.asarray(i.matrix_world).copy(); ref=i.object.data.vertices
    z=B(ref,'co',3,'<f4')@M[2,:3]+M[2,3]
    b.append(dict(donor=i.object.name,center=M[:3,3].tolist(),near_skin=float(z.min()),scale=i.matrix_world.to_scale().x))
  baseline[f]=b
 point=N['Do not move the live seat before detachment'].outputs[0]
 index=N.new('GeometryNodeInputIndex').outputs[0]
 def stamp(geometry,kind,k,v):
  o=N.new('GeometryNodeStoreNamedAttribute');o.data_type=kind;o.domain='POINT'
  o.inputs['Name'].default_value=k;L.new(geometry,o.inputs['Geometry']);L.new(v,o.inputs['Value']);return o.outputs[0]
 point=stamp(point,'INT','Fruit study index',index)
 point=stamp(point,'FLOAT','Fruit study scale',N['Established'].outputs[0])
 L.new(point,N['Receptacle'].inputs['Points'])
 r=N.new('GeometryNodeRealizeInstances')
 L.new(N['Fall of the original whole aggregate'].outputs[0],r.inputs['Geometry'])
 L.new(r.outputs[0],N['Field fruit'].inputs[0])
 # The existing selection is untouched for these samples.
 for f in (9117,9481,9844,9846,9849,9851):
  deps=get(s,f);e=a.evaluated_get(deps);M=np.asarray(e.matrix_world)
  mesh=e.data
  if not len(mesh.vertices):cal[f]=[];continue
  co=B(mesh.vertices,'co',3,'<f4')@M[:3,:3].T+M[:3,3]
  i=B(mesh.attributes['Fruit study index'].data,'value',1,'<i4').ravel()
  scale=B(mesh.attributes['Fruit study scale'].data,'value',1,'<f4').ravel()
  z=[]
  for k in sorted(set(i)):
   sel=i==k;x=co[sel];w=scale[sel];assert float(np.ptp(w))<2.e-6
   z.append(dict(index=int(k),bounds_xy=[x[:,:2].min(axis=0).tolist(),x[:,:2].max(axis=0).tolist()],local_grade_reference=grade+0.026,
    scale=float(w[0]),lowest_skin=float(x[:,2].min()),normalized_contact=float((x[:,2].min()-(grade+.026))/w[0])))
  cal[f]=z
 # Calibration only: field on otherwise latent source stations, never rendered or saved.
 # All original selection and scale links remain unchanged in the production authoring.
 for name in ('Selection','Scale'):
  pin=N['Receptacle'].inputs[name]
  for link in tuple(pin.links):L.remove(link)
  pin.default_value=True if name=='Selection' else (1.,1.,1.)
 scale_node=N['Receptacle'].inputs['Points'].links[0].from_node
 pin=scale_node.inputs['Value']
 for link in tuple(pin.links):L.remove(link)
 pin.default_value=1.
 deps=get(s,9846);e=a.evaluated_get(deps);M=np.asarray(e.matrix_world);mesh=e.data
 co=B(mesh.vertices,'co',3,'<f4')@M[:3,:3].T+M[:3,3]
 i=B(mesh.attributes['Fruit study index'].data,'value',1,'<i4').ravel();rr={}
 for k in sorted(set(i)):
  pts=co[i==k]; rr[int(k)]=float(pts[:,2].min()-(grade+.026))
 print(tag,'physical native donor contact constants',len(rr),flush=True)
 assert len(rr)==len(a.data.vertices)
 exact={}
 for f in (9844,9846,9849,9851):
  for q in cal[f]:
   k=q['index']; val=q['normalized_contact']
   if k in exact:assert abs(exact[k]-val)<25.e-6,(tag,f,q,exact[k])
   exact[k]=val
 assert len(exact)==len(baseline[9846]) and len(exact)>4
 used=rr.copy();used.update(exact)
 out[tag]=dict(actor=a.name,scene=s.name,native_reference_ground_world_m=grade,active_native_contact=cal,latent_station_debug_only=rr,
   contact_constants=used,grounded_scenes_measured_active_sites=sorted(exact),master_stock_actual_instances=baseline)
O.write_text(json.dumps(dict(parent_SHA256=H,scope='Unaltered published asset reopened. Native if-and-only-if active mature fruit verifies calibrated body bounds; an additional hidden diagnostic mode labels dormant donor sites for future authoring. Nothing saved or rendered.',forms=out),ensure_ascii=False,indent=2)+'\n')
