"""Keep the same spring tepal. After grounding its width and flesh collapse faster than its midrib."""
import bpy,sys,json,hashlib
from pathlib import Path
P=Path(sys.argv[-1]);H='1530c7af0b502fff8de4de9e6725e150cb1792dec2390e6e163e34b60d3ad4c4'
def sha(p):
 with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(bpy.data.filepath)==H
old=bpy.data.node_groups['Flower • before leaves']
new=old.copy();new.name='Flower • before leaves • When the Cup Leaves the Tree'
old.use_fake_user=True
assert old.animation_data.action==new.animation_data.action
scenes={'01':('Flower • before leaves','Field / Side flowers','Field / Early cups'),
        '04':('P / Flower • before leaves','Profile / Side flowers','Profile / Early cups')}
copy_rows=[]
for tag,names in scenes.items():
 s=next(s for s in bpy.data.scenes if s.name.startswith(tag))
 for name in names:
  o=s.objects[name]
  m=next(m for m in o.modifiers if m.type=='NODES' and m.node_group==old)
  m.node_group=new;copy_rows.append([s.name,name,m.name])
N,L=new.nodes,new.links
F=N.new('NodeFrame');F.label='Fleshy spring tissue loses its width after landing • not a second petal'
def node(t,name,x,y):
 n=N.new(t);n.name=n.label=name;n.parent=F;n.location=(x,y);n.width=200;return n
def put(i,x):
 if isinstance(x,bpy.types.NodeSocket):L.new(x,i)
 else:i.default_value=x
def math0(name,op,a,b,x,y):
 n=node('ShaderNodeMath',name,x,y);n.operation=op;put(n.inputs[0],a);put(n.inputs[1],b);return n.outputs[0]
def ramp(name,v,l,h,x,y):
 n=node('ShaderNodeMapRange',name,x,y);n.interpolation_type='SMOOTHERSTEP';n.clamp=True
 for i,t in zip(n.inputs[:5],(v,l,h,0.,1.)):put(i,t)
 return n.outputs[0]
def complement(name,value,k,x,y):
 lost=math0(name+' • loss','MULTIPLY',value,k,x,y-140)
 return math0(name,'SUBTRACT',1.,lost,x,y)
days=N['Days at rest'].outputs[0];contact=N['Free of the spur'].outputs[0];remain=N['Let the floor clear'].outputs[0]
oldPose=N['Size on this day'].outputs[0];out=N['Pose scale'].inputs['Value']
assert len(out.links)==1 and out.links[0].from_socket==oldPose
late=math0('Read the original duration on this bed','MULTIPLY',N['Weight after landing'].outputs[0],.78,5,315)
late=math0('Retain an initially plump interval','MAXIMUM',late,.40,239,311)
dry=ramp('Let the loss develop continuously on the ground',days,.08,late,473,330)
fr=node('GeometryNodeInputSceneTime','Protect the earlier survey chapters',0,-115)
time=math0('Exact old survey dates','GREATER_THAN',fr.outputs['Frame'],1144.5,235,-130)
landed=math0('Settled endpoint only','GREATER_THAN',contact,.999999,240,92)
past=math0('No transition until there is settled age','GREATER_THAN',dry,1.e-6,473,105)
gate=math0('Keep the spring flight byte-for-byte','MULTIPLY',time,landed,717,0)
gate=math0('Only visible settled loss','MULTIPLY',gate,past,942,0)
r=math0('Use the old clearing envelope, not extra visible days','MAXIMUM',remain,.0001,6,650)
x=math0('Midrib remains recognizable until the original clearance','POWER',r,-.26,243,752)
y=math0('Lateral loss during clearing','POWER',r,.22,243,620)
z=math0('Less fleshy depth during clearing','POWER',r,.28,243,484)
w=complement('The soft margin collapses inward',dry,.22,717,363)
h=complement('Loss of turgor in the two original shells',dry,.30,715,780)
y=math0('A narrower blade, not a scaled-down flower','MULTIPLY',y,w,953,445)
z=math0('Thinner tissue during rest','MULTIPLY',z,h,953,647)
vec=node('ShaderNodeCombineXYZ','Native tepal basis: X midrib • Y breadth • Z thickness',1194,735)
for i,v in zip(vec.inputs,(x,y,z)):put(i,v)
v=node('ShaderNodeVectorMath','Use the existing individual size and open width',1410,690);v.operation='MULTIPLY'
put(v.inputs[0],oldPose);put(v.inputs[1],vec.outputs[0])
choose=node('GeometryNodeSwitch','Keep original formula until settled',1630,416);choose.input_type='VECTOR'
put(choose.inputs['Switch'],gate);put(choose.inputs['False'],oldPose);put(choose.inputs['True'],v.outputs[0]);put(out,choose.outputs[0])
F.location=(4900,-7110)
result=dict(parent_sha256=H,actors=copy_rows,old_group=old.name,new_group=new.name,
 shared_original_calendar=old.animation_data.action.name,
 retained={'visible_guard':'Tepal base size', 'old_retire_envelope':'Let the floor clear','original_trajectory':'From mount to ground','original_orientation':'Actual pose','survey_unchanged_before':1145},
 new_response={'duration_ratio':.78,'initial_settled_hold_modeled_days':.08,'minimum_response_window_end_modeled_days':.40,'breadth_loss_at_full_hold':.22,'thickness_loss_at_full_hold':.30,
 'clearing_scale_exponent_x':.74,'clearing_scale_exponent_y':1.22,'clearing_scale_exponent_z':1.28})
(P/'pilot-author.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
print('Prepared six same-native-flower geometry channels in memory',flush=True)
