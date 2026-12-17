"""A reversible tissue treatment linked to the existing maple wings and their own colour clocks."""
import bpy,json,sys,hashlib
from pathlib import Path
D=bpy.data
BASE='8543e4de4adbb2b559628827b6fc8df01462bcbbcb1c9945f9cf4a6e4c9704c3'
PARENT_COMMIT='9651710f2bfd3d97660fbe8a6a27b410e61a8e65'
PARENT_GIT='7d9d5ba4c0fc5c38f17ad7675ae630bd626e005a'
M0='Acer | translucent wing'
M1='Acer | raised wing rib'
M2='Acer | nutlet turns umber'
NS='Maple | Threads Before the Wind · '
PROP='maple_rib_first_visible'
AMP=.61
def H(q):return hashlib.file_digest(Path(q).open('rb'),'sha256').hexdigest()
def clamp(x):return max(0.,min(1.,x))
def smooth(t):
 t=clamp(t);return t*t*t*(t*(6*t-15)+10)
def native_weight(f,birth):
 if f<birth or birth<2400.:return 0.
 age=(f-birth)%180.
 return AMP*(1.-smooth((age-33.)/26.))
def ed(g):
 return sorted((b.from_node.name,b.from_socket.identifier,b.to_node.name,b.to_socket.identifier)for b in g.links)
def kd(fc):
 return [(tuple(p.co),tuple(p.handle_left),tuple(p.handle_right),p.interpolation,p.easing,p.handle_left_type,p.handle_right_type)for p in fc.keyframe_points]
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
def new(g,t,l,x,y):
 n=g.nodes.new(t);n.name=n.label=NS+l;n.location=(x,y);return n
def put(g,n,k,v):
 if hasattr(v,'node'):g.links.new(v,n.inputs[k])
 else:n.inputs[k].default_value=v
def math(g,t,l,x,y,a,b):
 n=new(g,'ShaderNodeMath',l,x,y);n.operation=t;put(g,n,0,a);put(g,n,1,b);return n.outputs[0]
def mix(g,op,l,f,a,b,x,y):
 n=new(g,'ShaderNodeMixRGB',l,x,y);n.blend_type=op
 for k,v in enumerate((f,a,b)):put(g,n,k,v)
 return n.outputs[0]
def actor_registry(S,prior):
 O=sorted((o for o in S.objects if o.type=='MESH' and M1 in {m.material.name for m in o.material_slots if m.material}),key=lambda v:v.name)
 assert len(O)==90 and set(x.name for x in O)=={x['name']for x in prior['actual_primitive_owners']}
 rows=[]
 for o in O:
  assert PROP not in o and o.name.startswith('Windborne |') and [m.material.name for m in o.material_slots]==[M2,M0,M1]
  h=o.animation_data.action.fcurves.find('hide_render')
  k=o.data.shape_keys.animation_data.action.fcurves.find('key_blocks["Veined wing | folded before growth"].value')
  b=[float(p.co.x)for p in h.keyframe_points if p.co.y<.5]
  full=[min(float(p.co.x)for p in k.keyframe_points if p.co.y==0. and 20.<p.co.x-v<60.)for v in b]
  assert len(b)==len(full)==4 and all(abs((v-b[0])-i*180.)<.000015 and w-v==36. for i,(v,w)in enumerate(zip(b,full)))
  r=int(o['release_frame']);t=int(o['touchdown_frame'])
  assert 88.<r-b[0]<117. and 10<=t-r<=19
  assert all(native_weight(r+i*180.,b[0])==0. and native_weight(t+i*180.,b[0])==0. for i in range(4))
  o[PROP]=b[0]
  rows.append(dict(name=o.name,old_exact_shows_at=b,old_folded_shape_fully_open_at=full,stored_birth=b[0],original_release=r,original_touchdown=t,
    original_parent_stigma=o['parent_stigma'],original_shape_action=o.data.shape_keys.animation_data.action.name,original_placement_action=o.animation_data.action.name,
    original_mesh=o.data.name,original_slots=[m.material.name for m in o.material_slots]))
 return rows
def source_port():
 src=D.materials[M0].node_tree;orig=src.animation_data.action
 port=D.node_groups.new(NS+'Exact membrane samples','ShaderNodeTree')
 names=('Front membrane','Back membrane','Native frame')
 for label,kind in zip(names,('NodeSocketColor','NodeSocketColor','NodeSocketFloat')):
  port.interface.new_socket(name=label,in_out='OUTPUT',socket_type=kind)
 output=port.nodes.new('NodeGroupOutput');output.location=(540,0)
 act=D.actions.new(NS+'Inherited fruit colour and source frame');port.animation_data_create().action=act
 docs=[]
 for j,k in enumerate(('Fruit | colour 0','Fruit | colour 1')):
  old=src.nodes[k].outputs[0]
  n=new(port,'ShaderNodeRGB','Existing membrane face '+str(j),0,-220*j)
  now=n.outputs[0];now.default_value=tuple(old.default_value);port.links.new(now,output.inputs[names[j]])
  for i in range(4):
   f=orig.fcurves.find(old.path_from_id('default_value'),index=i);assert f and len(f.keyframe_points)==24,(j,i,len(f.keyframe_points)if f else None)
   dst=act.fcurves.new(now.path_from_id('default_value'),index=i);dst.extrapolation=f.extrapolation
   dst.keyframe_points.add(len(f.keyframe_points))
   for u,v in zip(f.keyframe_points,dst.keyframe_points):
    v.co=u.co;v.interpolation=u.interpolation;v.easing=u.easing
    v.handle_left_type=v.handle_right_type='FREE'
    v.handle_left=u.handle_left;v.handle_right=u.handle_right
   dst.update()
   dates=[k.co.x for k in f.keyframe_points]
   probes=[q for q in dates]+[(q+r)*.5 for q,r in zip(dates,dates[1:])]
   gap=max(abs(dst.evaluate(p)-f.evaluate(p))for p in probes)
   assert gap<=.000005,(j,i,gap)
   docs.append(dict(face=j,channel=i,original=f.data_path,added=dst.data_path,keys_sha256=digest(kd(f)),sample_count=len(probes),max_inherited_colour_proxy_delta=gap))
 n=new(port,'ShaderNodeValue','Only the existing scene timeline',0,-500)
 v=n.outputs[0];p=act.fcurves.new(v.path_from_id('default_value'),index=0)
 for f in (1,3120):
  k=p.keyframe_points.insert(f,f);k.interpolation='LINEAR'
 p.update();port.links.new(v,output.inputs[names[2]])
 return port,dict(original_membrane_action=orig.name,added_group=port.name,added_action=act.name,colour_channels=docs,added_frame_keys=[1,3120])
def tissue(g,clock):
 p=new(g,'ShaderNodeGroup','Read the existing membrane',3320,-3120);p.node_tree=clock
 x=new(g,'ShaderNodeAttribute','Birth from this actual wing',3320,-3620);x.attribute_type='OBJECT';x.attribute_name=PROP
 b=x.outputs['Fac'];f=p.outputs['Native frame']
 difference=math(g,'SUBTRACT','Read actual time since attachment',3550,-3560,f,b)
 age=math(g,'FLOORED_MODULO','Same four original growing windows',3770,-3560,difference,180.)
 live=math(g,'GREATER_THAN','Only original wings carry the field',3548,-3910,b,2400.)
 exists=math(g,'GREATER_THAN','Never before original mounting',3770,-3905,difference,-.0001)
 s=math(g,'MULTIPLY','Rooted in the existing fruit',3980,-3905,live,exists)
 n=new(g,'ShaderNodeMapRange','Thin living tone before the wing dries',3970,-3480);n.clamp=True;n.interpolation_type='SMOOTHERSTEP'
 for i,q in enumerate((age,33.,59.,AMP,0.)):put(g,n,i,q)
 armed=math(g,'MULTIPLY','Exact dry material after the fresh window',4210,-3510,n.outputs[0],s)
 ends=[]
 for j,(node,key,name)in enumerate((('Principled BSDF','Base Color','Front membrane'),('Acer | raised wing rib | tender back','Color','Back membrane'))):
  t=g.nodes[node].inputs[key];assert len(t.links)==1
  old=t.links[0].from_socket;assert old.node.name=='Fruit | sunlit vein '+str(j)
  fresh=mix(g,'MULTIPLY','The same membrane, thicker through the fiber '+str(j),1.,p.outputs[name],(.52,.64,.89,1.),4300,-3080-430*j)
  final=mix(g,'MIX','Keep the original ridge and blend its young blush '+str(j),armed,old,fresh,4530,-3090-430*j)
  g.links.new(final,t)
  ends.append(dict(from_before=[old.node.name,old.identifier],to=[node,t.identifier]))
 return ends
def edit(survey):
 assert H(D.filepath)==BASE
 x=json.loads(Path(survey).read_text());assert x['parent_sha256']==BASE
 S=D.scenes['Maple | Between the Lobes'];m=D.materials[M1];g=m.node_tree;old=ed(g)
 assert not g.animation_data and not any(n.name.startswith(NS)for n in g.nodes)
 actors=actor_registry(S,x);group,clocks=source_port();routes=tissue(g,group)
 restored=[q for q in ed(g)if not q[0].startswith(NS)and not q[2].startswith(NS)]
 restored.extend(tuple(d['from_before']+d['to'])for d in routes)
 assert sorted(restored)==old
 result=dict(parent_commit=PARENT_COMMIT,parent_sha256=BASE,parent_git_blob=PARENT_GIT,
  unchanged_native_membrane=M0,treated_existing_rib=M1,unchanged_nutlet=M2,actors=actors,clocks=clocks,original_rib_edges_sha256=digest(old),
  replaced_edges=routes,annual_original_cycle=180,original_full_extension_delay=36,fresh_window_nominal_age=[33,59],maximum_new_mix=AMP,
  scope='Optical tissue continuity only: the same raised ridge already on each growing wing reads as part of its neighbouring membrane. Original shape, first mounting, flights, release, landing, existing camera and other organs remain unchanged. Variety and natural tissue colour differ; this is not a field calibration.')
 print('WING TISSUE AUTHORED IN MEMORY',len(actors),len(clocks['colour_channels']),flush=True)
 return result
if __name__=='__main__':
 v=map(Path,sys.argv[sys.argv.index('--')+1:]);survey,dest,report=v
 assert not dest.exists() and not report.exists()
 t=edit(survey)
 D.texts.new(NS+'Native tissue ledger').from_string(json.dumps(t,indent=2,ensure_ascii=False))
 D.texts.new(NS+'Reproducible author code').from_string(Path(__file__).read_text())
 bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
 bpy.ops.wm.save_as_mainfile(filepath=str(dest.resolve()),compress=True)
 with report.open('x')as f:json.dump(t,f,ensure_ascii=False,indent=2);f.write('\n')
 print('NATIVE WING TISSUE SAVED',dest.stat().st_size,flush=True)
