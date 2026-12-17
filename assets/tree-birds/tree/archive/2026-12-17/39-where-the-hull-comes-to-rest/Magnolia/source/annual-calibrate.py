"""Contact support sampled from original live ripe-body geometry in every modeled calendar year."""
from pathlib import Path
import bpy,numpy as np,sys,json,hashlib
O,C=map(Path,sys.argv[sys.argv.index('--')+1:])
base=json.loads(C.read_text());H=base['parent_SHA256']
with open(bpy.data.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==H
def B(v,k,n,t):
 x=np.empty(len(v)*n,t);v.foreach_get(k,x);return x.reshape(-1,n)
for tag,R in base['forms'].items():
 s=bpy.data.scenes[R['scene']];bpy.context.window.scene=s
 a=s.objects[R['actor']]; m=a.modifiers[0];g0=m.node_group
 g=m.node_group.copy();m.node_group=g
 N,L=g.nodes,g.links
 assert g.animation_data.action==g0.animation_data.action
 action=g.animation_data.action
 cf=next(f for f in action.fcurves if 'Season • day of year' in f.data_path)
 point=N['Do not move the live seat before detachment'].outputs[0]
 ident=N.new('GeometryNodeInputIndex').outputs[0]
 for typ,label,value in [('INT','Mature hull native point',ident),('FLOAT','Mature actual scale',N['Established'].outputs[0])]:
  u=N.new('GeometryNodeStoreNamedAttribute');u.data_type=typ;u.domain='POINT'
  u.inputs['Name'].default_value=label;L.new(value,u.inputs['Value']);L.new(point,u.inputs['Geometry']);point=u.outputs[0]
 L.new(point,N['Receptacle'].inputs['Points'])
 rz=N.new('GeometryNodeRealizeInstances');L.new(N['Fall of the original whole aggregate'].outputs[0],rz.inputs['Geometry']);L.new(rz.outputs[0],N['Field fruit'].inputs[0])
 grade=R['native_reference_ground_world_m']; outcome={}; receipts={}
 for y in range(2,26):
  first=1144+(y-2)*365
  choices=range(first+285,first+333)
  f=min(choices,key=lambda j:abs(cf.evaluate(j)-308.))
  s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get()
  e=a.evaluated_get(d);mesh=e.data
  frame_day=round(cf.evaluate(f),6)
  assert 306.25<frame_day<309.8,(tag,y,f,frame_day)
  age=N['Age • years'].outputs[0].default_value
  body={}
  if not(e.hide_render or e.hide_viewport) and len(mesh.vertices) and 'Mature hull native point' in mesh.attributes:
   assert abs(age-y)<.55,(tag,y,f,age)
   M=np.asarray(e.matrix_world)
   xyw=B(mesh.vertices,'co',3,'<f4')@M[:3,:3].T+M[:3,3]
   ids=B(mesh.attributes['Mature hull native point'].data,'value',1,'<i4').ravel()
   value=B(mesh.attributes['Mature actual scale'].data,'value',1,'<f4').ravel()
   for k in sorted(set(ids)):
    sel=ids==k; xs=xyw[sel]; uniform=value[sel]
    assert len(xs)>3500 and float(np.ptp(uniform))<2.e-6 and uniform[0]>.001
    body[str(int(k))]=float((xs[:,2].min()-(grade+.026))/uniform[0])
   assert max(abs(x)for x in body.values())<.25
  outcome[str(y)]=body;receipts[str(y)]=dict(actual_frame=f,actual_calendar_day=frame_day,actual_age_field=age if body else None,rooted_late_fertile_stations=len(body))
  if body:print(tag,'year',y,'native fertile stations',len(body),'frame',f,flush=True)
 assert len(outcome['25'])==len(R['grounded_scenes_measured_active_sites'])
 assert all(abs(outcome['25'][k]-R['contact_constants'][k])<18.e-6 for k in outcome['25'])
 R['annual_contacts']=outcome;R['annual_observed_date_receipts']=receipts
base['years_verified']=True
base['scope_annual']='These annual contact constants used only the actual published original registered fruit selection, never the earlier synthetic labeling probe. Every model year in each planting was sampled at its old absolute calendar day 308 nearest native pose. Nonfruit years have empty contact records.'
O.write_text(json.dumps(base,ensure_ascii=False,indent=2)+'\n')
