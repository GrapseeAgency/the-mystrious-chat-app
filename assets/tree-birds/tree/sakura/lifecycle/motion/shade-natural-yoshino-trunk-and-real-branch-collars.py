"""A material-only bark and real measured shoulder pass; geometry stays exact."""
import bpy,math,json,sys,hashlib,struct
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1])
W=bpy.data.collections['01 Woody organs'];tr=W.objects['TRUNK']
def geometry_stamp():
 h=hashlib.sha256()
 for label in ('01 Woody organs','02 Pedicels','03 Single flowers','04 Alternate blades'):
  for o in sorted(bpy.data.collections[label].objects,key=lambda p:p.name):
   h.update(o.name.encode()+b'\0')
   for v in o.data.vertices:h.update(struct.pack('<fff',*(o.matrix_world@v.co)))
   for p in o.data.polygons:h.update(struct.pack('<I',len(p.vertices)));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 return h.hexdigest()
before=geometry_stamp()
def surface(o):
 m=o.data;m.calc_loop_triangles()
 vs=[o.matrix_world@v.co for v in m.vertices]; ts=[tuple(x.vertices) for x in m.loop_triangles]
 return vs,BVHTree.FromPolygons(vs,ts,all_triangles=True)
conn=[]; tv,TS=surface(tr)
for o in sorted(W.objects,key=lambda x:x.name):
 if o['parent_id']!='TRUNK':continue
 v,Q=surface(o)
 # Only authored, externally verified owner surfaces are eligible for a collar.
 if not TS.overlap(Q):continue
 n=o.get('facets_authored',6);root=sum(v[:n],V())/n;ring_next=sum(v[n:2*n],V())/n
 radius=sum((p-root).length for p in v[:n])/n
 axis=(ring_next-root).normalized()
 p,norm,idx,dist=TS.ray_cast(root+axis*.001,axis,.4)
 if p is None:p,norm,idx,dist=TS.find_nearest(root)
 if p is None:continue
 conn.append({'branch':o.name,'actual_trunk_surface_coordinate_m':list(p),'axis':list(axis),'base_branch_radius_m':radius,'shade_radius_m':max(.039,min(.118,2.6*radius))})
assert len(conn)==8
orig=tr.data.materials[0]
M=orig.copy();M.name='Yoshino established gray-brown bark and restrained horizontal lenticels';tr.data.materials[0]=M
N=M.node_tree.nodes;L=M.node_tree.links
A=next(n for n in N if n.type=='BSDF_PRINCIPLED')
prior=A.inputs['Base Color'].links[0].from_socket if A.inputs['Base Color'].is_linked else None
before_color=tuple(A.inputs['Base Color'].default_value)
normal=A.inputs['Normal'].links[0].from_socket if A.inputs['Normal'].is_linked else None
G=N.new('ShaderNodeNewGeometry');G.label='Fixed world metres: no gamma-space geometric displacement'
def noise(scales,detail,rough,label):
 P=N.new('ShaderNodeVectorMath');P.operation='MULTIPLY';P.inputs[1].default_value=scales
 L.new(G.outputs['Position'],P.inputs[0])
 n=N.new('ShaderNodeTexNoise');n.label=label;n.inputs['Scale'].default_value=1.
 n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough
 L.new(P.outputs[0],n.inputs['Vector']);return n.outputs['Fac']
base=noise((37.,42.,8.8),2.2,.55,'Older vertical shallow bark striation, slow along stem')
horizontal=noise((61.,71.,228.),1.3,.52,'Short horizontal Yoshino lenticel grain, native 3D scale')
rough=noise((93.,93.,118.),1.6,.47,'Fine close-up unstylized natural pore variation')
band=N.new('ShaderNodeMapRange');band.clamp=True;band.interpolation_type='SMOOTHSTEP';band.label='Subtle only some shallow lenticels'
band.inputs['From Min'].default_value=.56;band.inputs['From Max'].default_value=.81
L.new(horizontal,band.inputs['Value'])
tone=N.new('ShaderNodeValToRGB');tone.label='Muted natural trunk grain under fixed light'
tone.color_ramp.elements[0].position=.17;tone.color_ramp.elements[0].color=(.72,.70,.68,1)
tone.color_ramp.elements[1].position=.84;tone.color_ramp.elements[1].color=(1.10,1.04,1.03,1)
Vt=tone.color_ramp.elements.new(.53);Vt.color=(.95,.91,.89,1)
L.new(base,tone.inputs[0])
mix=N.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=.55
if prior:L.new(prior,mix.inputs[1])
else:mix.inputs[1].default_value=before_color
L.new(tone.outputs[0],mix.inputs[2])
dark=N.new('ShaderNodeMixRGB');dark.label='Short shallow dark lenticels, not painted bands'
L.new(band.outputs[0],dark.inputs[0]);L.new(mix.outputs[0],dark.inputs[1]);dark.inputs[2].default_value=(.095,.077,.062,1.)
previous=None
for h in conn:
 d=N.new('ShaderNodeVectorMath');d.operation='DISTANCE';d.label='Measured shoulder '+h['branch'];d.inputs[1].default_value=h['actual_trunk_surface_coordinate_m'];L.new(G.outputs['Position'],d.inputs[0])
 n=N.new('ShaderNodeMapRange');n.label='Soft geometric shoulder shade only';n.clamp=True;n.interpolation_type='SMOOTHSTEP'
 n.inputs['From Min'].default_value=.008;n.inputs['From Max'].default_value=h['shade_radius_m']
 n.inputs['To Min'].default_value=.165;n.inputs['To Max'].default_value=0.;L.new(d.outputs['Value'],n.inputs['Value'])
 if previous is None:previous=n.outputs[0]
 else:
  p=N.new('ShaderNodeMath');p.operation='MAXIMUM';L.new(previous,p.inputs[0]);L.new(n.outputs[0],p.inputs[1]);previous=p.outputs[0]
final=N.new('ShaderNodeMixRGB');final.label='Eight modest contact shoulder contours at actual junctions'
L.new(previous,final.inputs[0]);L.new(dark.outputs[0],final.inputs[1]);final.inputs[2].default_value=(.100,.079,.062,1)
L.new(final.outputs[0],A.inputs['Base Color'])
grain=N.new('ShaderNodeMath');grain.operation='MULTIPLY_ADD';L.new(base,grain.inputs[0]);grain.inputs[1].default_value=.77;L.new(rough,grain.inputs[2])
bump=N.new('ShaderNodeBump');bump.label='Fine bark relief in normals only';bump.inputs['Strength'].default_value=.23;bump.inputs['Distance'].default_value=.00145
L.new(grain.outputs[0],bump.inputs['Height'])
if normal:L.new(normal,bump.inputs['Normal'])
L.new(bump.outputs['Normal'],A.inputs['Normal'])
assert geometry_stamp()==before
keys={'before_and_after_same_geometry_and_topology_sha256':before,'measured_actual_direct_trunk_shoulders':conn,'visible_surface_effect':'light grain + ~1.45mm bump-normal pitch, no displacement; per-contact shade only','scope':'Preserves every geometric proof and actual wooded root union. Material appearance is an artistic approximation, not field colorimetry.'}
out.with_suffix('.json').write_text(json.dumps(keys,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out.with_suffix('.blend')),compress=True)
