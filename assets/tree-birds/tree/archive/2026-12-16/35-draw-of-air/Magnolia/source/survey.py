"""Identify the existing donor meshes, optics and clock for focal leaf flex, without saving."""
import bpy,sys,json,hashlib,numpy as np
from pathlib import Path
R=sys.argv[sys.argv.index('--')+1:];D,P=map(Path,R[:2]);tag=R[2]
FROM='2327d539c51ceefd9581ad8e0a6b8eb2711317abb04b2590e208a682279b012b'
def sha(p):
 with open(p,'rb')as z:return hashlib.file_digest(z,'sha256').hexdigest()
assert sha(bpy.data.filepath)==FROM
D.mkdir(parents=True,exist_ok=True)
h=json.loads((P/f'old-leaf-register-{tag}.json').read_text())
s=next(x for x in bpy.data.scenes if x.name.startswith(tag))
bpy.context.window.scene=s
def arr(seq,k='co',n=3):
 a=np.empty(len(seq)*n,'f');seq.foreach_get(k,a);return a.reshape(-1,n)
def mod(o):return next(m for m in o.modifiers if m.type=='NODES'and m.node_group.nodes.get('Rooted to the branch'))
def clock(g):
 p=g.nodes['Season • day of year'].outputs[0].path_from_id('default_value')
 return next(fc for fc in g.animation_data.action.fcurves if fc.data_path==p)
def civil(y,d):return 1144+365*(y-2)+d
ar=[]
for alias,q in h['entries'].items():
 if alias=='nursery':continue
 age=16 if alias=='middle'else int(alias)
 name=q['emitter'];idx=q['index'];obj=s.objects[name];g=mod(obj).node_group;c=clock(g)
 o0=g.nodes['Original editable meshes']
 if o0.type!='COLLECTION_INFO':raise ValueError(o0.type)
 bank=o0.inputs['Collection'].default_value
 v=next(iter(q['photos'].values()));don=v['donor']
 o=bpy.data.objects[don];assert o in list(bank.all_objects)
 end=float(obj.data.attributes['end'].data[idx].value)
 form=float(obj.data.attributes['form'].data[idx].value)
 phase=float(obj.data.attributes['wind phase'].data[idx].value)
 start=next(f for f in range(civil(age,1),civil(age,366))if c.evaluate(f)>=q['data_start'])
 early=next(f for f in range(civil(age,1),civil(age,366))if c.evaluate(f)>=end)
 assert start==q['start_frame'] and early>start+50
 p=arr(o.data.vertices);L=float(np.ptp(p[:,0]));prior=np.asarray(v['source_matrix'])
 winds=g.nodes.get('Gentle wind')
 assert abs(winds.inputs[1].default_value-.092)<1e-4
 ar.append(dict(tag=tag,name=alias,age=age,emitter=name,raw_index=idx,original_donor=o.name,original_mesh=o.data.name,
  original_collection=bank.name,collection_linked=[a.name for a in bpy.data.scenes if bank.name in a.collection.children],
  data_start=q['data_start'],release_day=end,start=start,end=early,first_active=start+5,last_active=early-8,
  geo_xmin=float(p[:,0].min()),geo_xmax=float(p[:,0].max()),local_width=float(np.ptp(p[:,1])),
  point_wind_phase=phase,spatial_wind_phase=float(np.dot(prior[:3,3],[.93,.66,1.06])),
  form=form,donor_verts=len(p),registered_axis=q['axis'],source_rec=q))
 print(tag,alias,name,idx,don,start,early,bank.name,flush=True)
# Original first-year f-curves are read directly. Keep existing leaf action rows.
young=[]
D0=[(969,1087),(978,1091),(985,1095),(996,1090),(1005,1098),(1016,1101),(1046,1105),(1058,1109)]
for i,(birth,end)in enumerate(D0):
 n=f'{tag} / First Wood / Leaf {i:02d}';o=s.objects[n];P0=arr(o.data.vertices)
 assert len(o.data.shape_keys.key_blocks)==2 and 'Leaf expansion on the old petiole' in o.modifiers
 young.append(dict(name=n,idx=i,start=birth,end=end,first_active=birth+5,last_active=end-8,
    original_mesh=o.data.name,geo_xmin=float(P0[:,0].min()),geo_xmax=float(P0[:,0].max()),local_width=float(np.ptp(P0[:,1])),donor_verts=len(P0)))
out=dict(parent_sha=FROM,tag=tag,scene=s.name,old_canopy=ar,first_year=young)
(D/f'air-survey-{tag}.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
