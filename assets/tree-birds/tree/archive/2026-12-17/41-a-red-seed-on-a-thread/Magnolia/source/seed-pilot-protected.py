"""Non-saving pilot: sparse retained seeds flex out on their own thread in a ripe cone."""
import bpy,sys,json,hashlib,math,numpy as np
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(sys.argv[-1]); H='4cd5ea7799fe8c13be9d73dad83ba3d7aea2a513acca784f4f3ec80b661f06ad'
with open(bpy.data.filepath,'rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==H
ground=json.loads((P/'prior-ground-sample.json').read_text())
c=bpy.data.collections['Fruit • knobbly follicles']
field=bpy.data.objects['Field / Fruit set'].modifiers[0].node_group
prof=bpy.data.objects['Profile / Fruit set'].modifiers[0].node_group
F=lambda n:next(f for f in n.animation_data.action.fcurves if 'Season • day of year' in f.data_path)
assert all(a.co[:]==b.co[:] and a.handle_left[:]==b.handle_left[:] and a.handle_right[:]==b.handle_right[:] for a,b in zip(F(field).keyframe_points,F(prof).keyframe_points))
attr_name='A retained seed • existing aril island'
mat=bpy.data.materials.new('Funicle • browned pale vascular silk')
mat.diffuse_color=(.39,.28,.14,1);mat.use_nodes=True
pr=mat.node_tree.nodes.get('Principled BSDF');pr.inputs['Base Color'].default_value=(.37,.22,.12,1.)
pr.inputs['Roughness'].default_value=.68
stats={}
for idx,o in enumerate(sorted(c.objects,key=lambda q:q.name)):
 if o.type!='MESH' or not o.name.startswith('Fruit 0'): continue
 mesh=o.data; open_m=mesh.shape_keys.key_blocks['Opening follicles']
 assert not o.modifiers and open_m.relative_key==mesh.shape_keys.reference_key
 p0=[p.co.copy() for p in open_m.data]
 parents={}
 def root(i):
  while parents[i]!=i:i=parents[i]
  return i
 shell=[]
 for poly in mesh.polygons:
  matkey=mesh.materials[poly.material_index].name
  if not matkey.startswith('Seeds'):
   shell.append(list(poly.vertices));continue
  vv=list(poly.vertices)
  for i in vv:parents.setdefault(i,i)
  for i in vv[1:]:parents[root(i)]=root(vv[0])
 all_islands={}
 for i in parents:all_islands.setdefault(root(i),[]).append(i)
 assert all(i not in parents for f in shell for i in f)
 b=BVHTree.FromPolygons(p0,shell,all_triangles=False,epsilon=0)
 acts=ground.get(o.name,[])
 assert acts,(o.name,'no published ground samples')
 axes=np.array([m['matrix'][2][:3]for m in acts])
 limits=np.array([[m['low']-m['matrix'][2][3]]for m in acts]).ravel()
 proof_axes=np.linalg.norm(axes,axis=1)
 attempts=[]
 for island in all_islands.values():
  cen=sum((p0[i] for i in island),Vector())/len(island)
  if not .027<cen.z<.106:continue
  d=Vector((cen.x,cen.y,0.))
  if d.length<.009:continue
  rad=d.normalized()
  move=.0080*rad+Vector((0.,0.,-.0085))
  anchor0,normal,_,dist=b.find_nearest(cen+Vector((0.,0.,.006)))
  pole=max((p0[i] for i in island),key=lambda p:(p-cen).dot((anchor0-cen).normalized()))
  anchor,normal,_,gap=b.find_nearest(pole)
  minimum=100; intersections=0
  for j in (0.5, .75, 1.):
   shift=move*j
   for i in island:
    v0=p0[i]+shift
    q,n,_,dist=b.find_nearest(v0)
    # The opening is not a watertight shell; signed nearest gap only counts obvious
    # peel-inside or re-entry where the nearest surface is within a seed radius.
    if dist<.004 and (v0-q).dot(n)<-.00025:intersections+=1
    minimum=min(minimum,dist)
  if gap>.012 or (pole+move-anchor).length>.022:continue
  origin=anchor+normal*.00016
  raw=np.asarray([p0[i] for i in island])
  new_seed=raw+np.asarray(move)
  a=np.min(new_seed@axes.T,axis=0)-limits
  seg=np.asarray([origin,pole+move])
  b1=np.min(seg@axes.T,axis=0)-limits-.00018*proof_axes
  clearance=float(min(float(a.min()),float(b1.min())))
  if clearance<-.00031:continue
  attempts.append((intersections, -minimum, gap, island,cen,rad,move,pole,anchor,clearance))
 assert attempts,(o.name,'no seed safely near an exposed mouth')
 attempts.sort(key=lambda a:a[:3]); hits,worst,gap,ids,cen,rad,move,pole,anchor,clearance=attempts[0]
 assert hits==0,(tag if 'tag' in locals() else '',o.name,'a seed did not clear the original pericarp at the sampled poses')
 mask=[False]*len(mesh.vertices)
 for i in ids:mask[i]=True
 mesh.attributes.new(attr_name,'BOOLEAN','POINT').data.foreach_set('value',mask)
 g=bpy.data.node_groups.new(f'Fruit {idx:02d} · a fine seed thread','GeometryNodeTree')
 g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 m=o.modifiers.new('One original ripe seed on its own thread','NODES');m.node_group=g
 N,L=g.nodes,g.links
 def make(t,name,x,y):
  q=N.new(t);q.name=q.label=name;q.location=(x,y);q.width=185;return q
 def wire(p,v):
  if isinstance(v,bpy.types.NodeSocket):L.new(v,p)
  else:p.default_value=v
 def fun(name,op,a,b,x,y):
  q=make('ShaderNodeMath',name,x,y);q.operation=op
  wire(q.inputs[0],a);wire(q.inputs[1],b);return q.outputs[0]
 def vec(name,op,a,b,x,y):
  q=make('ShaderNodeVectorMath',name,x,y);q.operation=op
  wire(q.inputs[0],a);wire(q.inputs['Scale'] if op=='SCALE' else q.inputs[1],b);return q.outputs[0]
 I=make('NodeGroupInput','The unchanged opening fruit before the sling',0,500)
 O=make('NodeGroupOutput','Exact old pericarp with one retained seed',1520,500)
 J=make('GeometryNodeJoinGeometry','Keep the same living fruit',1310,500);wire(O.inputs[0],J.outputs[0])
 timing=make('ShaderNodeValue','Season • day of year',5,165)
 A=g.animation_data_create(); A.action=bpy.data.actions.new(f'Fruit {idx:02d} · inherited seasons for its seed')
 F0=F(field);F1=A.action.fcurves.new(timing.outputs[0].path_from_id('default_value'));F1.extrapolation=F0.extrapolation
 F1.keyframe_points.add(len(F0.keyframe_points))
 for a,b0 in zip(F0.keyframe_points,F1.keyframe_points):
  b0.co=a.co;b0.interpolation=a.interpolation
  b0.handle_left_type='FREE';b0.handle_right_type='FREE'
  b0.handle_left=a.handle_left;b0.handle_right=a.handle_right
 F1.update()
 phase=make('ShaderNodeMapRange','Ease from the slit into the exposed seed posture',225,160);phase.interpolation_type='SMOOTHERSTEP'
 d0=272.+idx*1.7;d1=282.+idx*.8
 for socket,v in zip(phase.inputs[:5],(timing.outputs[0],d0,d1,0.,1.)):wire(socket,v)
 T=make('GeometryNodeInputSceneTime','No new thread in archived survey chapters',5,-130)
 ok=fun('Only the retained tree calendar','GREATER_THAN',T.outputs['Frame'],1144.5,225,-115)
 u=fun('Stem and thread move together','MULTIPLY',phase.outputs[0],ok,445,170)
 mov=vec('A few millimetres outward and down','SCALE',tuple(move),u,655,175)
 sel=make('GeometryNodeInputNamedAttribute','Read only this original aril',445,495);sel.data_type='BOOLEAN';sel.inputs['Name'].default_value=attr_name
 sp=make('GeometryNodeSetPosition','Do not move other seeds or pericarp',885,495)
 wire(sp.inputs['Geometry'],I.outputs[0]);wire(sp.inputs['Selection'],sel.outputs['Attribute']);wire(sp.inputs['Offset'],mov);wire(J.inputs[0],sp.outputs[0])
 anchor=anchor+normal*.00016
 end=vec('Thread ends at the moving pole','ADD',tuple(pole),mov,880,180)
 line=make('GeometryNodeCurvePrimitiveLine','Thread seated on the original follicle lip',1095,165);wire(line.inputs['Start'],tuple(anchor));wire(line.inputs['End'],end)
 circ=make('GeometryNodeCurvePrimitiveCircle','Thin vascular cross section',880,-100);circ.inputs['Resolution'].default_value=5;circ.inputs['Radius'].default_value=.00018
 skin=make('GeometryNodeCurveToMesh','One quiet organic filament',1320,150);wire(skin.inputs['Curve'],line.outputs[0]);wire(skin.inputs['Profile Curve'],circ.outputs[0])
 sm=make('GeometryNodeSetMaterial','Mature dry thread',1520,130);sm.inputs['Material'].default_value=mat;wire(sm.inputs['Geometry'],skin.outputs[0])
 yes=fun('Only show after emergence','GREATER_THAN',u,.11,655,-115)
 sw=make('GeometryNodeSwitch','No thread outside the original ripe stage',1730,115);sw.input_type='GEOMETRY';wire(sw.inputs['Switch'],yes);wire(sw.inputs['True'],sm.outputs[0]);wire(J.inputs[0],sw.outputs[0])
 stats[o.name]=dict(orig_seed_vertices=len(ids),opened_source_seed_center=list(cen),opened_source_pole=list(pole),origin_lip=list(anchor),candidate_shift_m=list(move),surface_test_insides=hits,closest_evaluated_seed_to_old_shell_m=-worst,old_lip_gap_m=gap,prior_contact_orientations=len(acts),min_predicted_gap_to_old_support_m=clearance,clock=[d0,d1],rig=g.name)
(P/'seed-pilot-protected-geometry.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False))
print(json.dumps(stats),flush=True)
