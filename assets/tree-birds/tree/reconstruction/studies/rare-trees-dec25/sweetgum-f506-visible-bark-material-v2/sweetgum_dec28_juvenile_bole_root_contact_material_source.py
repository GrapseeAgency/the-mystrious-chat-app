"""Fresh Sweetgum young bole/primary-collar material source, not lost V40.
The verified old V38 fine-twig material already uses red-brown locally
young tissue and sparse transverse lenticels. Extend species-consistent
fine-scale bark to roles 0 and 1 only during establishment. Preserve old
material graph, drivers, roles 2/3 and all original geometry. Damp root/soil
transition uses actual evaluated terrain raycast and exact original root
material tags, never guessed grade or blanket painted ground ring.
Native author, independent evaluated attribute/optics and lifecycle stock
remain required. No import of Blender outside explicit build().
"""
import hashlib,json
import numpy as np
CACHE='6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb'
AGE='anuxeve_actual_evaluated_wood_growth_age';BIRTH='cambial_bark_birth_age';REST='cambial_bark_rest_m';FLOW='cambial_bark_axis_flow'
ROOT='anuxeve_dec28_young_root_material_site';DIST='anuxeve_dec28_true_evaluated_grade_distance_m'
PALETTE={'new_bole':(137,88,60),'older_bole':(119,100,81),'subtle_deeper_cortex':(104,66,45),'pale_lenticel':(164,137,101),'damp_contact':(77,61,44)}
def need(v,m):
 if not v:raise RuntimeError(m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def srgb(rgb):
 def f(q):
  x=q/255.;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return tuple(map(f,rgb))+(1.,)
def source_root_mask(cache):
 cm=cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'actual original Sweetgum exact source cache');j=json.loads(cm.read_bytes());nv=j['expected_source_counts'][0]
 def member(n):
  p=cache/n;r=j['members'][n];need(p.is_file() and not p.is_symlink() and p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],'exact source cache '+n);return p
 meta=json.loads(member('Source-Geometry-Metadata.json').read_bytes());dense=np.fromfile(member('Dense-Vertex-Map.i32le'),dtype='<i4');mask=np.zeros(nv,np.float32);root=[]
 for r in meta['axes']:
  if r['order']!=-1:continue
  off=meta['offset'][r['id']];ids=dense[off:off+r['rings']*r['sides']];ids=ids[ids>=0]
  for o in meta['collar_offsets'][r['id']]:
   q=dense[o:o+r['sides']];ids=np.r_[ids,q[q>=0]]
  mask[ids]=1.;root.append(r['id'])
 need(len(root)==7,'exact seven original physical root axes and their collars')
 # A real lower parent bole contact fades by material ring index; grade
 # distance still decides whether any tagged surface actually meets soil.
 stem=meta['axes'][0];offset=meta['offset'][0]
 for k,w in enumerate((1.,.88,.58,.25)):
  v=dense[offset+k*stem['sides']:offset+(k+1)*stem['sides']];mask[v[v>=0]]=w
 return mask,member('Face-Offsets.i32le'),member('Face-Indices.i32le')
def attach_actual_terrain_distance(wood,terrain,cache):
 """Append a geometry-preserving named attribute modifier, after original
 growth/wind modifiers. Raycast from each tagged point in wood-local XY
 along -Z to the provided actual evaluated terrain mesh. Terrain must be
 independently verified exact grade source and no dependency on this wood.
 No node modifies vertex position, topology, clocks or previous modifiers."""
 import bpy
 mask,offsets,indices=source_root_mask(cache);mesh=wood.data
 need(wood.type=='MESH' and terrain.type=='MESH' and terrain!=wood and len(mesh.vertices)==len(mask),'exact source wood and explicitly separate terrain')
 # Existing V27/V34 original mother topology remains, not a proxy.
 total=np.empty(len(mesh.polygons),np.int32);mesh.polygons.foreach_get('loop_total',total);off=np.r_[0,np.cumsum(total,dtype=np.int32)];flat=np.empty(len(mesh.loops),np.int32);mesh.loops.foreach_get('vertex_index',flat)
 need(np.array_equal(off,np.fromfile(offsets,dtype='<i4')) and np.array_equal(flat,np.fromfile(indices,dtype='<i4')),'actual native welded original source topology')
 need(ROOT not in mesh.attributes and DIST not in mesh.attributes and not any(m.name.startswith('Dec28 | physical grade') for m in wood.modifiers),'fresh exact source grade attachment')
 tag=mesh.attributes.new(ROOT,'FLOAT','POINT');tag.data.foreach_set('value',mask)
 nt=bpy.data.node_groups.new('Dec28 | physical grade source named-distance only','GeometryNodeTree');nt.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');nt.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry');n=nt.nodes;L=nt.links
 gi=n.new('NodeGroupInput');go=n.new('NodeGroupOutput');pos=n.new('GeometryNodeInputPosition');info=n.new('GeometryNodeObjectInfo');info.transform_space='RELATIVE';info.inputs['Object'].default_value=terrain;info.inputs['As Instance'].default_value=False
 root=n.new('GeometryNodeInputNamedAttribute');root.data_type='FLOAT';root.inputs['Name'].default_value=ROOT
 select=n.new('ShaderNodeMath');select.operation='GREATER_THAN';L.new(root.outputs['Attribute'],select.inputs[0]);select.inputs[1].default_value=.0001
 # Wood local frame must match terrain vertical direction after relative
 # Object Info transform; caller independently proves common up/scale.
 up=n.new('ShaderNodeVectorMath');up.operation='ADD';L.new(pos.outputs['Position'],up.inputs[0]);up.inputs[1].default_value=(0.,0.,2.)
 ray=n.new('GeometryNodeRaycast');ray.data_type='FLOAT';L.new(info.outputs['Geometry'],ray.inputs['Target Geometry']);L.new(up.outputs['Vector'],ray.inputs['Source Position']);ray.inputs['Ray Direction'].default_value=(0.,0.,-1.);ray.inputs['Ray Length'].default_value=64.
 diff=n.new('ShaderNodeVectorMath');diff.operation='SUBTRACT';L.new(pos.outputs['Position'],diff.inputs[0]);L.new(ray.outputs['Hit Position'],diff.inputs[1]);xyz=n.new('ShaderNodeSeparateXYZ');L.new(diff.outputs['Vector'],xyz.inputs[0])
 sw=n.new('GeometryNodeSwitch');sw.input_type='FLOAT';L.new(ray.outputs['Is Hit'],sw.inputs['Switch']);sw.inputs['False'].default_value=64.;L.new(xyz.outputs['Z'],sw.inputs['True'])
 store=n.new('GeometryNodeStoreNamedAttribute');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value=DIST;L.new(gi.outputs['Geometry'],store.inputs['Geometry']);L.new(select.outputs[0],store.inputs['Selection']);L.new(sw.outputs['Output'],store.inputs['Value']);L.new(store.outputs['Geometry'],go.inputs['Geometry'])
 mod=wood.modifiers.new('Dec28 | physical grade distance source','NODES');mod.node_group=nt
 return mod,mask
def build_materials(wood):
 """Touch only role0/1 copies; old surface graph remains connected exactly
 through new mix and completely restored when global age reaches .43."""
 import bpy
 mesh=wood.data;need(len(mesh.materials)==4 and all(mesh.materials[i].name.startswith(f'Historical wood {i} | Liquidambar styraciflua') for i in (0,1)),'actual original Sweetgum wood material slots')
 for k,ty in ((AGE,'FLOAT'),(BIRTH,'FLOAT'),(REST,'FLOAT_VECTOR'),(FLOW,'FLOAT_VECTOR'),(ROOT,'FLOAT')):
  at=mesh.attributes.get(k)
  # AGE is the existing evaluated Geometry Nodes field, not necessarily
  # a stored input point attribute. Native stock must independently verify.
  if k==AGE and at is None:continue
  need(at and at.domain=='POINT' and at.data_type==ty and len(at.data)==len(mesh.vertices),'actual complete native field '+k)
 out=[]
 for i in (0,1):
  original=mesh.materials[i];need(original.use_nodes,'actual original shader network')
  original.use_fake_user=True;mat=original.copy();mat.name=original.name+' | Dec28 juvenile living cortex';nt=mat.node_tree;need(nt!=original.node_tree,'distinct material copy');nodes=nt.nodes;links=nt.links
  output=[n for n in nodes if n.bl_idname=='ShaderNodeOutputMaterial' and n.is_active_output];need(len(output)==1 and len(output[0].inputs['Surface'].links)==1,'exact existing material surface output')
  output=output[0];old_socket=output.inputs['Surface'].links[0].from_socket
  def node(k,label):
   n=nodes.new(k);n.label=label;n.location=(output.location.x-700+(len(nodes)%4)*185,output.location.y-650-(len(nodes)//4)*135);return n
  def set_(i,v):
   if isinstance(v,bpy.types.NodeSocket):links.new(v,i)
   else:i.default_value=v
  def attr(k,typ):
   n=node('ShaderNodeAttribute',k);n.attribute_type='GEOMETRY';n.attribute_name=k;return n.outputs[typ]
  def matop(op,a,b,label):
   n=node('ShaderNodeMath',label);n.operation=op;set_(n.inputs[0],a);set_(n.inputs[1],b);return n.outputs[0]
  def vec(op,a,b,label):
   n=node('ShaderNodeVectorMath',label);n.operation=op;set_(n.inputs[0],a)
   if op=='SCALE':set_(n.inputs['Scale'],b)
   elif op!='NORMALIZE':set_(n.inputs[1],b)
   return n.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
  def smooth(v,a,b,label,l=0.,h=1.):
   n=node('ShaderNodeMapRange',label);n.clamp=True;n.interpolation_type='SMOOTHERSTEP';set_(n.inputs['Value'],v);n.inputs['From Min'].default_value=a;n.inputs['From Max'].default_value=b;n.inputs['To Min'].default_value=l;n.inputs['To Max'].default_value=h;return n.outputs['Result']
  def mix(f,a,b,label):
   n=node('ShaderNodeMixRGB',label);n.blend_type='MIX';set_(n.inputs[0],f);set_(n.inputs[1],a);set_(n.inputs[2],b);return n.outputs[0]
  def noise(p,s,label):
   n=node('ShaderNodeTexNoise',label);n.noise_dimensions='3D';set_(n.inputs['Vector'],p);n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=2.;n.inputs['Roughness'].default_value=.62;return n.outputs['Fac']
  age=attr(AGE,'Fac');birth=attr(BIRTH,'Fac');local=matop('MAXIMUM',matop('SUBTRACT',age,birth,'Individual living tissue age'),0.,'No negative age');early=smooth(age,.28,.43,'Exact native adult material restoration',1.,0.);oldness=smooth(local,.04,.26,'Young red brown to older gray brown')
  rest=attr(REST,'Vector');tangent=vec('NORMALIZE',attr(FLOW,'Vector'),None,'Living source axis tangent')
  axial=vec('DOT_PRODUCT',rest,tangent,'Actual axial distance');along=vec('SCALE',tangent,axial,'Axial metres');across=vec('SUBTRACT',rest,along,'Circumferential metres')
  p=vec('ADD',vec('SCALE',across,165.,'Millimetric transverse spacing'),vec('SCALE',along,640.,'Short lenticel axial length'),'Oriented individual lenticel metric')
  pore=node('ShaderNodeTexVoronoi','Sparse microscopic juvenile cortex lenticels');pore.voronoi_dimensions='3D';pore.feature='F1';pore.distance='EUCLIDEAN';set_(pore.inputs['Vector'],p);pore.inputs['Scale'].default_value=1.;pore.inputs['Randomness'].default_value=.97
  lent=matop('MULTIPLY',smooth(pore.outputs['Distance'],.07,.23,'Individual very shallow lenticel',1.,0.),smooth(noise(rest,91.,'Irregular lenticel density'),.47,.72,'Natural patch density'),'Sparse not repetitive spots')
  grade=matop('MULTIPLY',attr(ROOT,'Fac'),smooth(attr(DIST,'Fac'),.001,.031,'Actual damp soil contact fade',1.,0.),'Only true low root/base material near measured soil')
  base=mix(oldness,srgb(PALETTE['new_bole']),srgb(PALETTE['older_bole']),'Smooth young cambial tissue natural pigment')
  base=mix(matop('MULTIPLY',noise(rest,52.,'Subtle pigment mottling'),.18,'Restrained pigment variation'),base,srgb(PALETTE['subtle_deeper_cortex']),'Subtle material weather')
  contrast=matop('MULTIPLY',lent,matop('SUBTRACT',.48,matop('MULTIPLY',grade,.30,'Reduce pores near actual wet soil'),'pore colour contrast'),'Pale juvenile lenticels')
  base=mix(contrast,base,srgb(PALETTE['pale_lenticel']),'Fine transverse lenticel pigment');base=mix(matop('MULTIPLY',grade,.67,'Soft damp soil contact'),base,srgb(PALETTE['damp_contact']),'Root darkening into actual soil')
  bs=node('ShaderNodeBsdfPrincipled','Juvenile bark only');set_(bs.inputs['Base Color'],base);set_(bs.inputs['Roughness'],smooth(local,.02,.29,'Tender to older cortex roughness',.64,.82));bs.inputs['Metallic'].default_value=0.;bs.inputs['Specular IOR Level'].default_value=.27
  fine=noise(rest,640.,'Fine living cambial grain');h=matop('ADD',matop('MULTIPLY',fine,.46,'Fine skin'),matop('MULTIPLY',lent,.54,'Restrained shallow pores'),'Microscopic relief');bump=node('ShaderNodeBump','Shallow 0.16 mm maximum distance');bump.inputs['Strength'].default_value=.24;bump.inputs['Distance'].default_value=.00016;set_(bump.inputs['Height'],h);set_(bs.inputs['Normal'],bump.outputs['Normal'])
  combine=node('ShaderNodeMixShader','Preserve actual exact old mature material surface');set_(combine.inputs[0],early);links.new(old_socket,combine.inputs[1]);links.new(bs.outputs['BSDF'],combine.inputs[2]);links.new(combine.outputs['Shader'],output.inputs['Surface']);mesh.materials[i]=mat;out.append((mat,original))
 return out
