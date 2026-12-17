"""Neutralize the old canopy field at fruit touch-down, preserving exact earlier poses."""
import sys,json,hashlib
from pathlib import Path
import bpy
C,P=map(Path,sys.argv[sys.argv.index('--')+1:])
if not json.loads(C.read_text()).get('years_verified'):
 print('Broad annual native lookup is still being verified; no narrow source save.',flush=True);raise SystemExit(0)
P.mkdir(parents=True,exist_ok=True)
H='002fa23474244fcae5739b3ac081c2a03ab86849b94708885104d7693c6ceb52'
COMMIT='cc33c5fe457f1102639bda72dd235e2b9e05622b'
TAG='tree-magnolia-38-the-falling-follicle'
bpy.context.preferences.filepaths.save_version=0
def h(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert h(bpy.data.filepath)==H
cal=json.loads(C.read_text());assert cal['parent_SHA256']==H
rows=[]
for tag,r in cal['forms'].items():
 s=bpy.data.scenes[r['scene']];o=s.objects[r['actor']];m=o.modifiers[0]
 Old=m.node_group; assert 'Falling Follicle' in Old.name
 # Keep both old fruit groups fully editable; no mesh attributes or action banks altered.
 Old.use_fake_user=True
 G=Old.copy();G.name=tag+' • Where the Hull Comes to Rest';m.node_group=G
 assert G.animation_data.action==Old.animation_data.action
 N,L=G.nodes,G.links
 box=N.new('NodeFrame');box.label='One tree, two motion regimes: moving branch → tangent ground'
 def node(t,n,x,y):
  z=N.new(t);z.name=z.label=n;z.parent=box;z.location=(x,y);z.width=190;return z
 def s0(pin,v):
  if isinstance(v,bpy.types.NodeSocket):L.new(v,pin)
  else:pin.default_value=v
 def M(n,op,a,b,x,y):
  q=node('ShaderNodeMath',n,x,y);q.operation=op;s0(q.inputs[0],a);s0(q.inputs[1],b);return q.outputs[0]
 def V(n,op,a,b,x,y):
  q=node('ShaderNodeVectorMath',n,x,y);q.operation=op;s0(q.inputs[0],a);s0(q.inputs[1],b);return q.outputs[0]
 def S(n,v,x,y,e):
  q=node('ShaderNodeVectorMath',n,x,y);q.operation='SCALE';s0(q.inputs[0],v);s0(q.inputs['Scale'],e);return q.outputs[0]
 def ramp(n,v,a,b,x,y):
  q=node('ShaderNodeMapRange',n,x,y);q.interpolation_type='SMOOTHSTEP';q.clamp=True
  for pin,value in zip(q.inputs[:5],(v,a,b,0.,1.)):s0(pin,value)
  return q.outputs[0]
 ident=node('GeometryNodeInputIndex','Existing fertile seat row',0,200).outputs[0]
 pos=node('GeometryNodeInputPosition','Position field sampled in each geometry',0,20).outputs[0]
 fixed=node('GeometryNodeSampleIndex','Same shaped seat before live sway',220,160)
 fixed.data_type='FLOAT_VECTOR';fixed.domain='POINT'
 L.new(N['Fertile terminals'].outputs[0],fixed.inputs['Geometry']);L.new(pos,fixed.inputs['Value']);L.new(ident,fixed.inputs['Index'])
 difference=V('Independent of moving canopy at rest','SUBTRACT',fixed.outputs[0],pos,460,160)
 horizontal=V('Do not change the old vertical path here','MULTIPLY',difference,(1.,1.,0.),690,160)
 phase=N['Protect older preview chapters'].outputs[0]
 clear=ramp('Ease away from sway only in the last 64 percent of flight',phase,.36,1.,690,420)
 catch=S('Same original drift, fixed final XY on the substrate',horizontal,945,175,clear)
 def scale_lookup(vals,label,x0,y0):
  node0=node('GeometryNodeIndexSwitch',label,x0,y0);node0.data_type='FLOAT'
  n=len(o.data.vertices)
  while len(node0.index_switch_items)<n:node0.index_switch_items.new()
  L.new(ident,node0.inputs[0])
  for k in range(n):node0.inputs[k+1].default_value=vals.get(str(k),-.026)
  return node0.outputs[0]
 stage=M('Read current completed growing year','SUBTRACT',N['Age • years'].outputs[0],2.,240,790)
 indexage=node('ShaderNodeMath','Author year unchanged',460,805);indexage.operation='ROUND';L.new(stage,indexage.inputs[0])
 ypick=node('GeometryNodeIndexSwitch','Mature rest tangent measured separately each year',460,-240);ypick.data_type='FLOAT'
 while len(ypick.index_switch_items)<24:ypick.index_switch_items.new()
 L.new(indexage.outputs[0],ypick.inputs[0])
 ykeys=r['annual_contacts']
 for y in range(2,26):
  if ykeys.get(str(y)):
   v0=scale_lookup(ykeys[str(y)],f'Original Year {y:02d} · physical settled hull surface',-220-(y%2)*195,-275-720*((y-2)//2))
   L.new(v0,ypick.inputs[y-1])
  else:ypick.inputs[y-1].default_value=-.026
 # Normalize tangent by actual existing stage scale. The closest vertex now grazes
 # the model datum even when the parent's post-rest visibility envelope retreats.
 size=N['Established'].outputs[0]
 lowest=M('Actual bent mature hull low point','MULTIPLY',ypick.outputs[0],size,485,-135)
 trim=M('Carry tangent on same local substrate','SUBTRACT',.00045-.026,lowest,690,-135)
 close=ramp('Stay on the prior path until the last fifth',phase,.8,1.,695,-390)
 adjust=M('Remove old grade hover or penetration only at touch-down','MULTIPLY',trim,close,940,-130)
 dz=node('ShaderNodeCombineXYZ','Native tangent offset Z',1175,-130);L.new(adjust,dz.inputs['Z'])
 delta=V('No movement after the old curved roll comes to rest','ADD',catch,dz.outputs[0],1405,35)
 authored=N['Whole donor travels; no shrinking in the air'].outputs[0]
 endpoint=V('Preserve stock before release and the old drift','ADD',authored,delta,1635,35)
 L.new(endpoint,N['Do not move the live seat before detachment'].inputs['Offset'])
 box.location=(2670,-725)
 rows.append(dict(scene=s.name,actor=o.name,existing_group=Old.name,additive_group=G.name,
  stationary_tangent_clearance_model_m=.00045,native_form_ground=r['native_reference_ground_world_m'],existing_stations=len(o.data.vertices),actual_sampled_fruit_years=sorted(int(y) for y in ykeys if ykeys[y]),
  blend_out_original_canopy_sway=[.36,1.],final_contact_window_only=[.8,1.],fall_calendar_from_source=True))
t=bpy.data.texts.new('Magnolia | Where the Hull Comes to Rest')
t.write('Only the existing two mature fruit emitters are forked from Falling Follicle, again with their original donor meshes, planting dates, sizes, release timing and branch motion intact. The traveling fruit eases away from the canopy field before contact. At rest it uses the same pre-wind source seat and prior fall drift. Its low surface is calibrated from the actual ripe original aggregate geometry. Calibration measures native model grade, not collisions or field dispersal. Original leaf litter and first winter Afterlight remain unchanged.')
bpy.context.window.scene=bpy.data.scenes[rows[0]['scene']]
bpy.context.scene.frame_set(9849)
F=P/'Magnolia-Where-the-Hull-Comes-to-Rest.blend';assert not F.exists()
bpy.ops.wm.save_as_mainfile(filepath=str(F),compress=True,check_existing=False)
(P/'authoring.json').write_text(json.dumps(dict(parent_SHA256=H,parent_commit=COMMIT,parent_tag=TAG,master_SHA256=h(F),master_bytes=F.stat().st_size,
 Blender_version=bpy.app.version_string,calibration_SHA256=h(C),author_python_SHA256=h(__file__),changes=rows),indent=2,ensure_ascii=False)+'\n')
