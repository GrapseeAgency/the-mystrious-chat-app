"""Add a short weighted lag to the inherited supported green pods only."""
from pathlib import Path
from collections import Counter
import numpy as np,bpy,json,hashlib,os,math
D=bpy.data; s=bpy.context.scene
PARENT='828dd4e017e80349c2296a08449b7b04be01a9896b72fa158d7b7a1a97e693b7'
MOD='Tare · supported pod weight';CTRL='Tare · body response '; COLL='99 / Tare · supported pod response'
with open(D.filepath,'rb')as f:assert hashlib.file_digest(f,'sha256').hexdigest()==PARENT
assert s.name.startswith('Awase •') and (s.frame_start,s.frame_end)==(1,1092)
p=json.loads(Path(os.environ.get('TARE_PLAN','tmp/pod-response-plan-v3.json')).read_text())
assert p['parent_sha256']==PARENT and 12<=p['eligible']<=68
B=D.node_groups.new(MOD,'GeometryNodeTree'); B.is_modifier=True
B.description='The furthest green pod hangs back a little as its own support moves. The root neighbourhood stays exact; the response ends before its first visible seed.'
B.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
B.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
inputs=[]
for n,ini,mx in [('Fixed contact radius',.003,.028),('Pedicel yield width',.014,.080),('Rock X',0.,.09),('Rock Y',0.,.09),('Rock Z',0.,.09)]:
 v=B.interface.new_socket(name=n,in_out='INPUT',socket_type='NodeSocketFloat')
 v.default_value=ini;v.min_value=-mx if n.startswith('Rock') else 0.;v.max_value=mx
 inputs.append(v.identifier)
def link(x,y):
 if isinstance(x,bpy.types.NodeSocket):B.links.new(x,y)
 else:y.default_value=x
def add(kind,label,x,y):
 n=B.nodes.new(kind);n.label=label;n.location=(x,y);return n
def m(op,label,x,y,q,z=0.):
 n=add('ShaderNodeMath',label,x,y);n.operation=op
 link(q,n.inputs[0]);link(z,n.inputs[1])
 return n.outputs[0]
i=add('NodeGroupInput','Original edited bud, fruit and terminal valve geometry',-1150,210)
o=add('NodeGroupOutput','Original seed release and old wood remain',1120,300)
pos=add('GeometryNodeInputPosition','Pinna unaffected; native fruit geometry only',-1040,670).outputs[0]
dist=add('ShaderNodeVectorMath','Distance from the actual hanging seat',-790,670);dist.operation='LENGTH';link(pos,dist.inputs[0])
q=add('ShaderNodeCombineXYZ','Rotation derived from the native support movement',-800,220)
for k in range(3):link(i.outputs[3+k],q.inputs[k])
rot=add('ShaderNodeVectorRotate','Turn the body while preserving the stem inlet',-490,200)
rot.rotation_type='EULER_XYZ';link(pos,rot.inputs['Vector']);link(q.outputs[0],rot.inputs['Rotation'])
offset=add('ShaderNodeVectorMath','Difference in local pose only',-228,230);offset.operation='SUBTRACT';link(rot.outputs[0],offset.inputs[0]);link(pos,offset.inputs[1])
radius=dist.outputs['Value']
r0=m('ADD','Allow the actual pedicel to yield',-510,700,i.outputs[1],i.outputs[2])
u=add('ShaderNodeMapRange','Smoothly leave the unchanged root',-263,700)
u.clamp=True;u.interpolation_type='SMOOTHSTEP'
link(radius,u.inputs['Value']);link(i.outputs[1],u.inputs['From Min']);link(r0,u.inputs['From Max'])
f=add('ShaderNodeVectorMath','Very small inertial roll',17,380);f.operation='SCALE';link(offset.outputs[0],f.inputs[0]);link(u.outputs['Result'],f.inputs['Scale'])
gross=add('ShaderNodeVectorMath','No changes outside native active window',-425,-137);gross.operation='LENGTH';link(q.outputs[0],gross.inputs[0])
active=m('GREATER_THAN','Only actual nonzero measured response',-169,-120,gross.outputs['Value'],1.e-8)
above=m('GREATER_THAN','Preserve every vertex at the actual stem inlet',-127,25,radius,i.outputs[1])
safe=m('MULTIPLY','Do not touch the original at the seam',117,180,active,above)
a=add('GeometryNodeSetPosition','Whole pod reacts below preserved local contact',776,345)
link(i.outputs['Geometry'],a.inputs['Geometry']);link(safe,a.inputs['Selection']);link(f.outputs[0],a.inputs['Offset']);link(a.outputs['Geometry'],o.inputs['Geometry'])
C=D.collections.new(COLL);s.collection.children.link(C);C.hide_render=True
def get(o,p):return o.animation_data.action.fcurves.find(p)if o.animation_data and o.animation_data.action else None
R={}
for j,(n,r) in enumerate(sorted(p['donor_pods'].items())):
 a=D.objects[n];assert a.parent.name==r['parent'] and 'Grain · floral axis'in a
 assert math.isclose(a['Grain · open'],r['split']) and len(a.modifiers)==1 and len(r['seed_names'])==3
 assert abs(a.delta_rotation_euler.length if hasattr(a.delta_rotation_euler,'length')else sum(abs(z)for z in a.delta_rotation_euler))<1.e-7
 assert a.delta_location.length<1.e-7
 assert r['last_nonzero']<r['terminal_zero_before_kernel']<=r['first_seed_visible']-3 and r['terminal_zero_before_kernel']<=r['split']-8
 F=r['frames']
 assert F[0][1:]==[0]*3 and F[-1][1:]==[0]*3 and max(row[0]for row in F)>r['terminal_zero_before_kernel']
 source_action=a.animation_data.action.name;og=a.modifiers[0].name
 c=D.objects.new(CTRL+str(j).zfill(2),None);C.objects.link(c)
 c.empty_display_size=.006;c.hide_render=True;c['Tare · existing supported fruit']=n
 c['Tare · original support']=r['parent'];c['Tare · last affected native date']=r['last_nonzero'];c['Tare · first original visible seed']=r['first_seed_visible']
 act=D.actions.new(c.name+' | native response');c.animation_data_create().action=act
 for axis in range(3):
  f=act.fcurves.new(data_path='location',index=axis);f.extrapolation='CONSTANT'
  f.keyframe_points.add(len(F))
  # Linear 30fps pose fields keep interpolated angular motion within the exact
  # authored range and return to base smoothly. The zero envelope carries both ends.
  q=np.asarray([[p[0],p[axis+1]]for p in F],dtype='f');f.keyframe_points.foreach_set('co',q.ravel())
  for k in f.keyframe_points:k.interpolation='LINEAR'
  f.update()
 aa=a.modifiers.new(MOD,'NODES');aa.node_group=B
 aa[inputs[0]]=r['pod_upper_radius_mm']*.001;aa[inputs[1]]=r['pod_hinge_taper_mm']*.001
 for axis,socket in enumerate(inputs[2:]):
  aa[socket]=0.0
  fc=a.driver_add(aa.path_from_id()+'["'+socket+'"]');dr=fc.driver;dr.type='SCRIPTED';dr.expression='bend'
  var=dr.variables.new();var.name='bend';var.type='SINGLE_PROP'
  v=var.targets[0];v.id=c;v.data_path='location['+str(axis)+']'
  assert dr.is_simple_expression
 R[n]=dict(controller=c.name,old_action=source_action,old_geometry=og,additional_curves=3,start=r['first_nonzero'],end=r['last_nonzero'],
     anchor_m=aa[inputs[0]], first_kernel=r['first_seed_visible'],first_shell=r['first_shell_visible'],
     closest_sample=r['strongest_frame'],max_tilt_degrees=r['largest_tilt_degrees'])
assert len(R)==p['eligible']
print('TARE IN-MEMORY RESPONSE READY',len(R),p['date_span'],sum(len(p['donor_pods'][n]['frames'])for n in R)*3,flush=True)
out=dict(authored_from=PARENT,author_plan_hash=hashlib.sha256(Path(os.environ.get('TARE_PLAN','tmp/pod-response-plan-v3.json')).read_bytes()).hexdigest(),
 affected_native_pods=len(R),inputs=inputs,phase_native_dates=p['date_span'],verified_controller_sites=R,
 scope='The same live pod is slightly freer below the original preserved stem inlet, only before any visible seed. Inherited Awase flowering foliage, flowers, release/landing phases, old fruit stalks, review dates and cameras stay intact.')
Path(os.environ.get('AUTHOR','tmp/tare-author.json')).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
s.name='Tare • Japanese wisteria'
s['Tare exact Awase lineage']=PARENT
s['Tare scope']='The same native green fruit hangs softly below the old attachment, without modifying its inherited action, season, seed opening or ground route.'
x=D.texts.new('Tare | The weight after bloom')
x.write('TARE\n\nAn additive native response to the already published Awase. Original growing cane, trained arms, leaf folds, flowers, ripe-seed release and shell landing are untouched. Only some hanging native pods can respond before their original visible-seed and opening phases. Visual motion from the existing support animation; no measured plant mechanics or app runtime is claimed.\n')
if os.getenv('NOSAVE')!='1':
 t=Path(os.environ['TARGET']).resolve();assert not t.exists() and str(t)!=D.filepath
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(t),compress=True)
