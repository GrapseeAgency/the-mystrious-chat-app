"""A removable late-season correction on the exact existing fruit emitters only."""
import bpy,sys,hashlib,json
from pathlib import Path
O=Path(sys.argv[sys.argv.index('--')+1]);O.mkdir(parents=True,exist_ok=True)
BASE='8c9df85f8475c5a14632b56fb4ff289c8df50d77f07b2952a73ea132e0ba9eb1'
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(bpy.data.filepath)==BASE
bpy.context.preferences.filepaths.save_version=0
old=bpy.data.node_groups['After the cup • sparse fruits']
old.use_fake_user=True  # Store the original editable group for direct rollback.
meta=[]
for tag,name,ground in [('01','Field / Fruit set',0.0),('04','Profile / Fruit set',-.044)]:
 s=next(x for x in bpy.data.scenes if x.name.startswith(tag)); ob=s.objects[name]
 mod=next(m for m in ob.modifiers if m.node_group==old)
 G=old.copy()
 G.name=f'{tag} • The Falling Follicle · old fruit sites'
 mod.node_group=G
 # The copied node tree shares the sealed inherited animation action, never writes to it.
 assert G.animation_data.action==old.animation_data.action
 N,L=G.nodes,G.links
 box=N.new('NodeFrame');box.label='Late-season fruit only · independent retirement from the original woody seat'
 def node(t,n,x,y):
  c=N.new(t);c.name=c.label=n;c.parent=box;c.location=(x,y);c.width=178;return c
 def setv(s,v):
  if isinstance(v,bpy.types.NodeSocket):L.new(v,s)
  else:s.default_value=v
 def M(n,op,a,b=None,x=0,y=0):
  o=node('ShaderNodeMath',n,x,y);o.operation=op;setv(o.inputs[0],a)
  if b is not None:setv(o.inputs[1],b)
  return o.outputs[0]
 def V(n,x,y,z,px,py):
  o=node('ShaderNodeCombineXYZ',n,px,py)
  for p,v in zip(o.inputs,(x,y,z)):setv(p,v)
  return o.outputs[0]
 def ramp(n,v,a,b,c,d,x,y,interp='SMOOTHSTEP'):
  o=node('ShaderNodeMapRange',n,x,y);o.interpolation_type=interp;o.clamp=True
  for p,w in zip(o.inputs[:5],(v,a,b,c,d)):setv(p,w)
  return o.outputs[0]
 ix=node('GeometryNodeInputIndex','Stable original fruit row',0,50).outputs[0]
 def rand(n,const,a,b,y):
  o=node('FunctionNodeRandomValue',n,200,y);o.data_type='FLOAT'
  setv(o.inputs[2],a);setv(o.inputs[3],b);setv(o.inputs['ID'],ix);setv(o.inputs['Seed'],const)
  return o.outputs[1]
 rel=rand('Individual release days: 288–304',427,288.,304.,-40)
 dx=rand('Short lateral drift X',432,-.12,.12,-270);dy=rand('Short lateral drift Y',513,-.15,.15,-510)
 span=rand('Sub-day fall duration',903,.66,.91,-745)
 phase=rand('Husk roll direction',811,-.60,.60,-980)
 clock=N['Season • day of year'].outputs[0]
 ft=node('GeometryNodeInputSceneTime','Only real annual timeline',0,-90).outputs['Frame']
 newer=M('Growth chapters only','GREATER_THAN',ft,1144.5,200,205)
 since=M('Days from each original station’s release','SUBTRACT',clock,rel,400,0)
 u=M('Flight clock','DIVIDE',since,span,610,0)
 t=ramp('Clamp to the travel interval',u,0.,1.,0.,1.,820,0,'LINEAR')
 effective=M('Protect older preview chapters','MULTIPLY',newer,t,1040,110)
 grav=M('Accelerating fall','MULTIPLY',effective,effective,1220,120)
 sqrt=ramp('Horizontal movement eases at the floor',effective,0.,1.,0.,1.,1220,-100)
 sx=M('Lateral motion X','MULTIPLY',dx,sqrt,1450,-100);sy=M('Lateral motion Y','MULTIPLY',dy,sqrt,1450,-235)
 p=node('GeometryNodeInputPosition','Existing fruit seat position',1200,-445).outputs[0]
 q=node('ShaderNodeSeparateXYZ','Read original crown height',1440,-445);L.new(p,q.inputs[0])
 # Use existing planting datum, not a new ground or a collision system.
 # Every calibrated husk stays far above its original seat till the release;
 # near the datum the original donor is turned onto its side.
 descend=M('Fall to the old planting datum','SUBTRACT',.026,q.outputs['Z'],1655,-445)
 dz=M('Lower the fruit only after release','MULTIPLY',descend,grav,1850,-445)
 offset=V('Whole donor travels; no shrinking in the air',sx,sy,dz,2048,-180)
 origin=N['Bend with branch'].outputs[0]
 move=node('GeometryNodeSetPosition','Do not move the live seat before detachment',2270,30)
 L.new(origin,move.inputs['Geometry']);L.new(offset,move.inputs['Offset'])
 L.new(move.outputs[0],N['Receptacle'].inputs['Points'])
 dryness=ramp('Minor hull drying before the fall',clock,286.,301.,1.,.94,400,600)
 # Final cleanup of the brief spent husk stand-in occurs on the old date, never on the branch.
 onground=ramp('Retire only after the short ground rest',clock,309.,314.,1.,0.,605,570)
 dry=M('Dry body with the original winter cutoff','MULTIPLY',dryness,onground,824,590)
 S=node('GeometryNodeSwitch','Exact legacy preview / annual autumn',1040,570);S.input_type='FLOAT'
 L.new(newer,S.inputs[0]);L.new(N['Husk shed'].outputs[0],S.inputs[1]);L.new(dry,S.inputs[2])
 L.new(S.outputs[0],N['Attached fruit'].inputs[1])
 ang=M('Turn onto the side during flight','MULTIPLY',effective,1.645,1450,420)
 tw=M('Modest asymmetric roll','MULTIPLY',phase,effective,1450,260)
 rot=V('Final attitude of the same woody body',ang,.0,tw,1650,340)
 rotate=node('GeometryNodeRotateInstances','Fall of the original whole aggregate',2470,30)
 L.new(N['Receptacle'].outputs[0],rotate.inputs['Instances']);L.new(rot,rotate.inputs['Rotation'])
 rotate.inputs['Local Space'].default_value=True
 L.new(rotate.outputs[0],N['Field fruit'].inputs[0])
 box.location=(-400,-730)
 meta.append(dict(scene=s.name,actor=ob.name,previous_group=old.name,active_group=G.name,ground_datum_local_m=0.0,ground_datum_world_m=ground,
  station_count=len(ob.data.vertices), release_day_range=[288,304],release_duration_model_days=[.66,.91],
  allowed_hull_dry_contraction=.06,retire_at_old_winter_cutoff=314))
 t=bpy.data.texts.get('Magnolia | Falling Follicle notes')
 if t is None:t=bpy.data.texts.new('Magnolia | Falling Follicle notes')
 t.clear(); t.write("Only the two existing fruit emitters are forked. Through day 286 the old authored fruit is exact. Do not reset the existing season clock, fruit donor, wood, camera, litter or prior growth. Original fruit stems release on different autumn days. These dry bodies travel and rest near the existing authored grade for a brief end beat; no collisions, seed transport, or new ecology are simulated. Restore the old node group to undo this authored change.\n")
f=O/'Magnolia-The-Falling-Follicle.blend'; assert not f.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(f),compress=True,check_existing=False)
(O/'authoring.json').write_text(json.dumps(dict(parent_commit='2e15fa0829b5780c6c5b1332a5451a6c7e909bb5',parent_tag='tree-magnolia-37r-from-the-ground',parent_SHA256=BASE,master_SHA256=sha(f),master_bytes=f.stat().st_size,Blender_version=bpy.app.version_string,actors=meta),ensure_ascii=False,indent=2)+'\n')
