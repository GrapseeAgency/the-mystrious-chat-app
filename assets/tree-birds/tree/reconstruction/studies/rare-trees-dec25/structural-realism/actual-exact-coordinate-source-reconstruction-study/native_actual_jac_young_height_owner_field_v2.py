"""Native source helper for future stocked actual Jac integrated root crown.
All original visible wood owners get a common animated positive abovegrade
height field; their existing local actions/data and actual organ parents
stay exact. Root GN compensates below-plane physical root points so parent
group affine leaves them world-identical. No external save/run or caller
approval here. Requires separate complete actual source and native stock."""
from pathlib import Path
import json,hashlib
import numpy as np,bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent
from verify_reauthored_v1_native_editable_stock_v1 import coords
from author_reconstructed_supported_emergence_v1 import fingerprint,readfc,set_points,preserve_local,boolean_curves
from native_actual_silk_early_apical_bud_local_delta_v2 import graph
NAME='Actual Jac biological young height owner'
GN='Actual Jac root belowground affine compensation'
SOURCE='6aba40d0dd13e80b022234079f15525b11789d963681f6daecaac4c4301e7ef5'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def source():
 p=D/'actual-jac-young-vertical-growth-field-v1.json';assert sha(p)==SOURCE;P=json.loads(p.read_bytes());d=np.asarray(P['actual_positive_monotone_growth_clock'],dtype='f4');assert hd(d)==P['actual_growth_clock_sha256'];return d,float(P['actual_fixed_initial_original_ground_plane_m'])
def build_group(clock,plane):
 assert GN not in bpy.data.node_groups
 t=bpy.data.node_groups.new(GN,'GeometryNodeTree');t.is_modifier=True;t.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');t.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 N=t.nodes;L=t.links
 def node(typ,name):q=N.new(typ);q.name=name;q.label=name;return q
 def math(op,name,a,b):
  q=node('ShaderNodeMath',name);q.operation=op
  for x,s in ((a,q.inputs[0]),(b,q.inputs[1])):
   if isinstance(x,(float,int,np.floating)):s.default_value=float(x)
   else:L.new(x,s)
  return q.outputs[0]
 i=node('NodeGroupInput','Exact existing root mesh');o=node('NodeGroupOutput','Only original underground root compensation')
 time=node('GeometryNodeInputSceneTime','Actual original lifecycle source frame').outputs['Frame']
 # Linear clock as sum of segment gains, each strictly clamped across its
 # true source dates; exact same source clock as the owner action.
 h=float(clock[0,1])
 for j,(a,b)in enumerate(zip(clock[:-1],clock[1:])):
  if a[1]==b[1]:continue
  t0=math('DIVIDE',f'Actual clock interval {j}',math('SUBTRACT',f'Actual source time offset {j}',time,a[0]),b[0]-a[0]);v=math('MINIMUM',f'Positive interval ceiling {j}',math('MAXIMUM',f'Positive interval floor {j}',t0,0.),1.)
  term=math('MULTIPLY',f'Exact growth increment {j}',v,float(b[1]-a[1]));h=math('ADD',f'Accumulate physical growth {j}',h,term)
 pos=node('GeometryNodeInputPosition','Current exact physical source root vertex');sep=node('ShaderNodeSeparateXYZ','Actual local root Z');L.new(pos.outputs['Position'],sep.inputs['Vector'])
 below=math('MINIMUM','Only below original soil plane',math('SUBTRACT','Root vertex relative original soil',sep.outputs['Z'],plane),0.)
 inv=math('SUBTRACT','Exact positive inverse affine compensation',math('DIVIDE','Inverse actual height scale',1.,h),1.)
 dz=math('MULTIPLY','Zero aboveground; preserve belowground world',below,inv)
 vec=node('ShaderNodeCombineXYZ','Only root local Z correction');L.new(dz,vec.inputs['Z'])
 p=node('GeometryNodeSetPosition','Preserve original buried roots under animated parent');L.new(i.outputs['Geometry'],p.inputs['Geometry']);L.new(vec.outputs['Vector'],p.inputs['Offset']);L.new(p.outputs['Geometry'],o.inputs['Geometry'])
 return t
def actor_sig(o):
 a=o.animation_data.action if o.animation_data else None
 return {f'{f.data_path}:{f.array_index}':fingerprint(f)for f in a.fcurves}if a else {}
def verify_structural_early_leaf_readback(hist):
 """Expected structural source arrays must match actual future parent native
 binary before any young height author. The 51 original early source actors
 include every active early organism; native/optic held before actual."""
 p=D/'actual-jac-early-structural-leaf-source-actions-v1/actual-jac-early-structural-leaf-source-actions-receipt-v1.json';assert sha(p)=='ff392ebbcf7dc9941d40f16e0cb1f1a4cf92506b16411f004b801094aa580359'
 R=json.loads(p.read_bytes());n=p.parent/'actual-jac-early-structural-leaf-source-actions-v1.npz';assert sha(n)==R['actual_numeric_archive_sha256']
 e=D/'actual-jac-early-original-leaf-source-actions-pure-v2/actual-jac-early-original-leaf-source-actions-receipt-v2.json';assert sha(e)==R['actual_original_early_leaf_source_sha256'];E=json.loads(e.read_bytes());donor={x['donor']:x for x in E['donors']}
 expected={}
 with np.load(n,allow_pickle=False)as z:
  for r in R['rows']:
   o=bpy.data.objects[r['actor']];assert o.parent==bpy.data.objects[hist[r['axis']]['native_object']] and o.data.name==r['actual_native_donor'] and not o.modifiers
   assert hd(coords(o.data.vertices,'co',3))==donor[o.data.name]['actual_exact_living_v2_recipe_xy_position_sha256']
   assert preserve_local(o)==r['actual_structural_source_local_action_fingerprint'],r['actor']
   g=boolean_curves(o);assert hd(g)==r['actual_expected_supported_gate_sha256'];assert np.array_equal(g,z[r['actual_native_source_curves']['hide_render:0']['array']])
   expected[o.name]=r['actual_structural_source_local_action_fingerprint']
 assert len(expected)==51
 return expected
def author(scene,hist):
 clock,plane=source();assert len(hist)==802 and NAME not in bpy.data.objects and GN not in bpy.data.node_groups
 roots=[bpy.data.objects[w['native_object']]for w in hist];root=roots[0]
 assert len(root.data.vertices)==4225 and len(root.data.shape_keys.key_blocks)==58 and np.array_equal(np.asarray(root.matrix_world,dtype='f8'),np.eye(4))
 visible=[root]+roots[7:];assert len(visible)==796 and all(o.parent is None and not o.constraints for o in visible)
 structural=verify_structural_early_leaf_readback(hist)
 old={o.name:actor_sig(o)for o in visible};before={o.name:o.data.name for o in visible};org={ch.name:ch.parent.name for o in visible for ch in o.children}
 group=bpy.data.objects.new(NAME,None);group.empty_display_type='PLAIN_AXES';scene.collection.objects.link(group);group.animation_data_create();group.animation_data.action=bpy.data.actions.new('Actual Jac positive young growth clock')
 a=group.animation_data.action
 f=a.fcurves.new('scale',index=2);set_points(f,clock,'LINEAR')
 f=a.fcurves.new('location',index=2);set_points(f,np.column_stack((clock[:,0],np.float32(plane)*(1.-clock[:,1]))),'LINEAR')
 for o in visible:o.parent=group;o.matrix_parent_inverse=Matrix.Identity(4)
 t=build_group(clock,plane);mod=root.modifiers.new(GN,'NODES');mod.node_group=t
 assert all(actor_sig(o)==old[o.name]and o.data.name==before[o.name]for o in visible)and org=={ch.name:ch.parent.name for o in visible for ch in o.children}
 assert all(o.parent is None for o in roots[1:7]);return group,root,visible,dict(actual_original_owner_action_signatures=old,actual_original_mesh_names=before,actual_original_organ_parent_ids=org,actual_node_graph_sha256=graph(t),actual_exact_native_structural_early_leaf_source_action_fingerprints=structural)
def verify_graph(scene,hist,expected):
 clock,plane=source();group=bpy.data.objects[NAME];roots=[bpy.data.objects[w['native_object']]for w in hist];root=roots[0];visible=[root]+roots[7:]
 assert group.parent is None and group.type=='EMPTY' and len(group.children)==796 and all(o.parent==group and np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f8'),np.eye(4))for o in visible)
 assert all(o.parent is None for o in roots[1:7])
 a=group.animation_data.action;assert len(a.fcurves)==2 and np.array_equal(readfc(a.fcurves.find('scale',index=2),'LINEAR'),clock)and np.array_equal(readfc(a.fcurves.find('location',index=2),'LINEAR'),np.column_stack((clock[:,0],np.float32(plane)*(1.-clock[:,1]))))
 mod=root.modifiers[GN];assert mod.show_render and mod.show_viewport and graph(mod.node_group)==expected['actual_node_graph_sha256']
 assert all(actor_sig(o)==expected['actual_original_owner_action_signatures'][o.name]and o.data.name==expected['actual_original_mesh_names'][o.name]for o in visible)
 assert expected['actual_original_organ_parent_ids']=={ch.name:ch.parent.name for o in visible for ch in o.children}
 assert verify_structural_early_leaf_readback(hist)==expected['actual_exact_native_structural_early_leaf_source_action_fingerprints']
 return group,root,visible
