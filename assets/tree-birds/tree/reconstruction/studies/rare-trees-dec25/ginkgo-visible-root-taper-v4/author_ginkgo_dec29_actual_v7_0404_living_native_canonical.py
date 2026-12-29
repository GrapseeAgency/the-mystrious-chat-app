"""Distinct editable Ginkgo biloba 'Autumn Gold' .236 static specimen.
Actual qualified recovered source root and 27 fan actors; real current
metric bark fields, original meadow and exact native grade. No full-life,
historical V46 recovery, artistic acceptance, or render. Native root-only."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
D=Path(__file__).resolve().parent;R=D.parent;S=R/'autumn-gold-ginkgo-v51-cambial-crown';LEAF=R/'ginkgo-tagged-shoot-anatomy-v1'
BASE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
OLD_KEY='b9c06678c79266de182119521f91cfb738feb783ce64b1cdae55eeb590d2e9d0'
V2_KEY='69282be666e1978d0d4c32a3fba516b07be902ec6f7f266aebcd468df970dde3'
KEY='0e9bfb6030ec4e283d5c54b03c2485c66700fd9365781bed650c19ad7697ac12'
WIDE='d91bc31b191f9d6bcc70b747eec6c9b747f6e387ab1f668d2323306108938a2a'
WIDE_CLEAR='c9dcd23a7769af7895b0e47ab238d87f69cf2757378f36cc0470f697791dc82d'
LEADER='b749f6e05d62d27a8d044f73f61bade22e53d053aa42c3736f7772d010de5a94'
DORMANT='bbcf019fc6a6844cb6d1d28e5710ebfb5e3ab0333dc82b1314d94d013ac4a35b'
FINAL_CLEAR='8fddc736a6376d248f6f7356cc39eea7f50f8e7b345e9e8097a0af8ecb7d5aca'
V2_BARK='20019810bec9915ffdf11f56b72103d31796eb95bd23f4e5ba47c758c3c94177'
TAPER='bca20ac3b003837eaf2fd92fe6ed6a86acbd72fa34a405cfe493a9968d3864cd'
TAPER_CLEAR='8d6cf6dc44d1568209c3e73e6a7a5660ac9f4c52dfad264bd3033f47f267a501'
LEAF_CLEAR='635dbf8e22ed2e13966ecb97336c99311a812ded278700a7464adca7c7639533'
PROJECTOR='893bc6f16361a2950f91fe9b13dc1a66b68ff1ec8b6a402a33a0b17207834fec'
OLD_BARK='63854b8faf9ce41390de53f6d30dbb008a463bd185d30ae0e46ed41e60d9d6d3'
ROOT_PROOF='ee3069a3fa070f136980c5de9ce1e952a9ea5ce605ddf080b02ecfcfb78c3370'
ROOT_CLEAR='8f996edfd190ca4344583b3df9678bbf79a34baa83e2796210f3827f53a9e539'
HELD='f1ba79c2de1e84b759e169e273d0d5c0a23ad99abdcd3c53c940c30c87dafdf3'
CROWN='39a688a6353b2ad2b45c09949ef6a283e4d36ac712bd8ab8bba7ed33febb0a72'
BARK='0f1614e9f707feff2dc90cb3e933fc3a09d8566ec4df6a91e13eeaf1cb844d0d'
GRASS='f21a3d1718446e7d577ee363ffa5a800ae0f069d5e64843393398df9b86ed497'
GC='61aa16ac136ccea839b638ec50f44d7e8df183f21eb5c8d2fb68d55c08653f3b'
AGE=.404;YEAR=.5
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(p.is_file() and not p.is_symlink() and sha(p)==h,'exact authorized source '+p.name);return p
def dig(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def srgb(k):
 def f(x):
  a=x/255.;return a/12.92 if a<=.04045 else ((a+.055)/1.055)**2.4
 return (*map(f,k),1.)
def material(n,c,rough=.6):
 m=bpy.data.materials.new(n);m.diffuse_color=srgb(c);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;return m,m.node_tree,p
def coll(s,n):
 c=bpy.data.collections.new(n);s.collection.children.link(c);return c
def mesh(c,n,V,F,mat=(),roles=None,smooth=True):
 m=bpy.data.meshes.new(n);m.from_pydata(V,[],F);m.update()
 for q in mat:m.materials.append(q)
 if roles is not None:m.polygons.foreach_set('material_index',np.asarray(roles,np.int32))
 if smooth:m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool))
 o=bpy.data.objects.new(n,m);c.objects.link(o);return o
def packed_mesh(c,n,V,off,flat,mat,roles):
 """Direct ordinary mesh buffers preserve 572844 actual source topology
 without a giant Python polygon-list copy; no mesh repair or validation."""
 m=bpy.data.meshes.new(n);m.vertices.add(len(V));m.loops.add(len(flat));m.polygons.add(len(off)-1)
 m.vertices.foreach_set('co',np.ascontiguousarray(V,np.float32).reshape(-1));m.loops.foreach_set('vertex_index',flat)
 m.polygons.foreach_set('loop_start',off[:-1]);m.polygons.foreach_set('loop_total',np.diff(off).astype(np.int32))
 for q in mat:m.materials.append(q)
 m.polygons.foreach_set('material_index',roles);m.polygons.foreach_set('use_smooth',np.ones(len(roles),bool));m.update(calc_edges=True)
 o=bpy.data.objects.new(n,m);c.objects.link(o);return o
def mesh_rows(o):
 m=o.data;v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);a=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('loop_total',a);off=np.r_[0,np.cumsum(a,dtype=np.int32)];f=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',f);r=np.empty(len(m.polygons),np.int32);m.polygons.foreach_get('material_index',r);return v.reshape(-1,3),off,f,r
def add_field(m,name,a,kind='FLOAT'):
 q=m.attributes.new(name,kind,'POINT');q.data.foreach_set('vector'if kind=='FLOAT_VECTOR'else 'value',a.reshape(-1))
def field(m,n,dt,shape,kind='FLOAT'):
 a=np.empty(shape,dtype=dt);m.attributes[n].data.foreach_get('vector'if kind=='FLOAT_VECTOR'else 'value',a.reshape(-1));return a
def euler(rx,ry,rz):
 cx,sx=math.cos(rx),math.sin(rx);cy,sy=math.cos(ry),math.sin(ry);cz,sz=math.cos(rz),math.sin(rz)
 return np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])
def land(x,y):return .008*math.cos(.71*x+.48*y)-.008+.026*math.sin(.14*x)*math.sin(.12*y)-.016*(1-math.exp(-.22*(x*x+y*y)))
# Explicit exact current material source module before import.
sys.path.insert(0,str(D))
expected_module=pin(D/'compose_ginkgo_dec29_actual_v7_0404_living_native_canonical_source.py','537801f3f9f4964dba8f2303021c9d4fa00b7cc3ce6b61c19eb8a77738a49dfb')
import compose_ginkgo_dec29_actual_v7_0404_living_native_canonical_source as current_module
need(Path(current_module.__file__).resolve()==expected_module,'exact current canonical V7 source module')
COMP='124714e4adf2c5488b1a69f4f24b7ec3b0ad43801f6fa95a046a874b25e75f44'
def source(cache,key,bark,projector):
 x,j,color=current_module.source(cache,key,bark);need(j==json.loads(pin(D/'Ginkgo-Dec29-Actual-V7-0404-Living-Native-Canonical-Source-Composition.json',COMP).read_bytes()),'actual exact V7 canonical 306-visible living source');return (*x,color)
def gradehit(tree,x,y):
 h=tree.ray_cast(Vector((float(x),float(y),2.)),Vector((0.,0.,-1.)),4.);need(h[0]is not None,'actual native mesh grade hit');return float(h[0].z)
def grass_geometry(tree,grass):
 v=[];f=[];r=[];site=[]
 for row in grass['source_grass_rows']:
  a=np.asarray(row['original_vertices'],float);z0=gradehit(tree,*a[0,:2])-.0005;z1=gradehit(tree,*a[1,:2])-.0005;dz=.5*((z0-a[0,2])+(z1-a[1,2]));a[:,2]+=dz;a[0,2]=z0;a[1,2]=z1;i=len(v);v.extend(a.tolist());f.extend(((i,i+1,i+2,i+3),(i+2,i+4,i+3)));r.extend((row['material_role'],)*2);site.extend([row['original_yard_tuft_id']]*5)
 return np.asarray(v,np.float32),f,np.asarray(r,np.int32),np.asarray(site,np.int32)
def bark_material(role,bm):
 # Existing source Ginkgo young palette and current metric field. Mild
 # elongated pigment and fine skin grain, not giant wrinkled cloth.
 cols=bm['native_young_bark_palette'][role];m,nt,bs=material('Larger Ginkgo actual living cortex '+str(role),cols,.72 if role<2 else .64);n=nt.nodes;L=nt.links
 tex=n.new('ShaderNodeTexCoord')
 from ginkgo_dec28_actual_primary_grain_projector_native_nodes import make_grain_projection
 along,cross=make_grain_projection(n,L,tex.outputs['Object'])
 x=n.new('ShaderNodeVectorMath');x.operation='SCALE';L.new(cross,x.inputs[0]);x.inputs['Scale'].default_value=bm['native_proposed_oriented_pigment_cross_scale_m_inv'][role]
 y=n.new('ShaderNodeVectorMath');y.operation='SCALE';L.new(along,y.inputs[0]);y.inputs['Scale'].default_value=bm['native_proposed_oriented_pigment_along_scale_m_inv'][role];z=n.new('ShaderNodeVectorMath');z.operation='ADD';L.new(x.outputs['Vector'],z.inputs[0]);L.new(y.outputs['Vector'],z.inputs[1])
 noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1.;noise.inputs['Detail'].default_value=2.;L.new(z.outputs['Vector'],noise.inputs['Vector'])
 cmap=n.new('ShaderNodeValToRGB');cmap.color_ramp.elements[0].position=.14;cmap.color_ramp.elements[0].color=srgb(tuple(round(k*.90)for k in cols));cmap.color_ramp.elements[1].position=.86;cmap.color_ramp.elements[1].color=srgb(tuple(round(k*1.06)for k in cols));L.new(noise.outputs['Fac'],cmap.inputs[0])
 # True source axis birth gives slight pigment ageing; young static cortex
 # stays naturally smooth, actual rooted soil contact only by native grade.
 birth=n.new('ShaderNodeAttribute');birth.attribute_name='source_axis_birth';age=n.new('ShaderNodeMath');age.operation='SUBTRACT';age.inputs[0].default_value=AGE;L.new(birth.outputs['Fac'],age.inputs[1]);range0=n.new('ShaderNodeMapRange');range0.clamp=True;range0.inputs['From Min'].default_value=0.;range0.inputs['From Max'].default_value=.404;range0.inputs['To Min'].default_value=.02;range0.inputs['To Max'].default_value=.19;L.new(age.outputs[0],range0.inputs['Value']);age_mix=n.new('ShaderNodeMixRGB');L.new(range0.outputs['Result'],age_mix.inputs[0]);L.new(cmap.outputs['Color'],age_mix.inputs[1]);age_mix.inputs[2].default_value=srgb(tuple(round(k*.87)for k in cols))
 root=n.new('ShaderNodeAttribute');root.attribute_name='physical_root_site';dist=n.new('ShaderNodeAttribute');dist.attribute_name='native_grade_distance_m';wet=n.new('ShaderNodeMapRange');wet.clamp=True;wet.inputs['From Min'].default_value=.001;wet.inputs['From Max'].default_value=.027;wet.inputs['To Min'].default_value=.65;wet.inputs['To Max'].default_value=0.;L.new(dist.outputs['Fac'],wet.inputs['Value']);mul=n.new('ShaderNodeMath');mul.operation='MULTIPLY';L.new(wet.outputs['Result'],mul.inputs[0]);L.new(root.outputs['Fac'],mul.inputs[1]);mix=n.new('ShaderNodeMixRGB');L.new(mul.outputs[0],mix.inputs[0]);L.new(age_mix.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=srgb((87,73,60));L.new(mix.outputs[0],bs.inputs['Base Color'])
 fine=n.new('ShaderNodeTexNoise');fine.inputs['Scale'].default_value=560.;fine.inputs['Detail'].default_value=2.;L.new(tex.outputs['Object'],fine.inputs['Vector']);bump=n.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.27;bump.inputs['Distance'].default_value=bm['native_proposed_millimetric_relief_m'][role];L.new(fine.outputs['Fac'],bump.inputs['Height']);L.new(bump.outputs['Normal'],bs.inputs['Normal']);return m
def soil_material(c):
 m,nt,bs=material('Original Ginkgo source loam',c['ground'],.93);n=nt.nodes;L=nt.links;t=n.new('ShaderNodeTexCoord');q=n.new('ShaderNodeTexNoise');q.inputs['Scale'].default_value=8.;q.inputs['Detail'].default_value=3.;L.new(t.outputs['Object'],q.inputs['Vector']);cm=n.new('ShaderNodeValToRGB');base=c['ground'];cm.color_ramp.elements[0].color=srgb((round(base[0]*.62),round(base[1]*.63),round(base[2]*.64)));cm.color_ramp.elements[1].color=srgb(base);L.new(q.outputs['Fac'],cm.inputs[0]);L.new(cm.outputs['Color'],bs.inputs['Base Color']);g=n.new('ShaderNodeTexNoise');g.inputs['Scale'].default_value=210.;g.inputs['Detail'].default_value=3.;L.new(t.outputs['Object'],g.inputs['Vector']);b=n.new('ShaderNodeBump');b.inputs['Distance'].default_value=.0007;b.inputs['Strength'].default_value=.4;L.new(g.outputs['Fac'],b.inputs['Height']);L.new(b.outputs['Normal'],bs.inputs['Normal']);return m
def proof(s,V,off,flat,roles,bfields,bm,grass,leaves,cache,lamina,prior,colors):
 wood=s.objects['Actual Ginkgo living V7 wood .404'];v,o,f,r=mesh_rows(wood);need(np.array_equal(V,v)and np.array_equal(off,o)and np.array_equal(flat,f)and np.array_equal(roles,r),'native exact wood key and source topology roles')
 for name,a in bfields.items():
  x=field(wood.data,name,a.dtype,a.shape,'FLOAT_VECTOR'if a.ndim==2 else 'FLOAT');need(np.array_equal(a,x),'native exact actual metric bark field '+name)
 # Read actual graph nodes from each new native material, including prior reopen.
 for mat in wood.data.materials:
  nt=mat.node_tree;attr={n.attribute_name for n in nt.nodes if n.bl_idname=='ShaderNodeAttribute'}
  need({'source_grain_projector_diag','source_grain_projector_offdiag','source_axis_birth','physical_root_site','native_grade_distance_m'}<=attr and 'source_axial_direction' not in attr,'actual native new projector material inputs and old biological fields')
  ns={n.label:n for n in nt.nodes if n.label}
  need(all(ns[k].operation=='DOT_PRODUCT' and all(s0.is_linked for s0 in ns[k].inputs[:2]) for k in ('Actual projected X','Actual projected Y','Actual projected Z')) and ns['Actual transverse skin coordinate'].operation=='SUBTRACT' and all(x.is_linked for x in ns['Actual sign-invariant grain projection'].inputs[:3]),'actual native sign-invariant projector graph connected')
 soil=s.objects['Actual native Ginkgo source loam'];grid=grass['true_source_ground_grid_axes_m'];N=len(grid);gv=np.asarray([(x,y,land(x,y))for y in grid for x in grid],np.float32);sv,so,sf,sr=mesh_rows(soil);need(np.array_equal(sv,gv) and len(sr)==grass['native_ground_faces'] and np.array_equal(sf,np.asarray([(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x)for y in range(N-1)for x in range(N-1)],np.int32).reshape(-1)),'actual exact source terrain geometry')
 tree=BVHTree.FromObject(soil,bpy.context.evaluated_depsgraph_get());root=bfields['physical_root_site'];near=np.flatnonzero(root>0);dist=field(wood.data,'native_grade_distance_m',np.float32,(len(V),))
 for i in near:need(abs(float(V[i,2])-gradehit(tree,*V[i,:2])-dist[i])<2e-6,'actual native independent root/basal grade ray')
 md=json.loads((cache/'Source-Geometry-Metadata.json').read_bytes());d=np.fromfile(cache/'Dense-Vertex-Map.i32le',dtype='<i4');rr=[]
 for q in md['axes'][1:8]:
  start=md['offset'][q['id']];ix=d[start:start+q['rings']*q['sides']].reshape(q['rings'],q['sides']);h=dist[ix];vis=h.max(1)>.005;fl=vis&(h.min(1)>.003);need(not fl.any()and h[-1].max()<0,'actual seated native source roots and tips')
  rr.append({'axis':q['id'],'actual_visible_grade_stations':int(vis.sum()),'actual_floating':int(fl.sum()),'actual_distal_tip_grade_m':float(h[-1].max())})
 meadow=s.objects['Actual original Ginkgo meadow'];mv,mo,mf,mr=mesh_rows(meadow);gv,gf,gr,site=grass_geometry(tree,grass);need(np.array_equal(mv,gv)and np.array_equal(mf,np.asarray([i for p in gf for i in p],np.int32))and np.array_equal(mr,gr),'native exact original source grass blade geometry');need(np.array_equal(field(meadow.data,'original_yard_tuft_id',np.int32,(len(gv),)),site),'exact original grass identity')
 maxerr=0.
 for i in range(0,len(mv),5):
  for k in (i,i+1):maxerr=max(maxerr,abs(float(mv[k,2])-gradehit(tree,*mv[k,:2])+.0005))
 need(maxerr<2e-6,'actual true native grass-base embedding')
 camproof=json.loads(pin(D/'Ginkgo-Dec29-Actual-V7-0404-Living-Native-Canonical-Source-Composition.json',COMP).read_bytes())['actual_current_camera'];camera=s.objects['Whole larger Ginkgo'];need(camera.data.sensor_fit=='VERTICAL' and camera.data.sensor_height==36. and camera.data.lens==52. and np.max(np.abs(np.asarray(camera.location)-camproof['actual_camera_location_m']))<2e-6,'actual full uncropped source camera preserved')
 leaf_rows=[]
 for r,w,M,dv,df,dm,qualified in leaves:
  ob=s.objects['Ginkgo original fan %05d'%r['index']];need(ob['source_host']==r['host'] and ob['source_branch']==r['branch']and abs(ob['source_birth']-r['age'])<1e-10 and abs(ob['source_phase']-r['phase'])<1e-10 and abs(ob['source_scale']-r['scale'])<1e-10 and abs(ob['source_display_scale']-w)<1e-10,'actual native original source fan seat and clocks')
  need(ob['source_scoped_physical_target']==qualified,'actual exact scoped source classification');nv,no,nf,nr=mesh_rows(ob)
  need(np.array_equal(nv,np.asarray(dv,np.float32))and np.array_equal(np.diff(no),np.asarray([len(x)for x in df],np.int32))and np.array_equal(nf,np.asarray([x for f0 in df for x in f0],np.int32))and np.array_equal(nr,np.asarray(dm,np.int32)),'actual exact original fan blade/petiole/vein topology')
  mat=np.asarray(ob.matrix_world,float);native=nv.astype(float)@mat[:3,:3].T+mat[:3,3];expected=np.asarray(dv,float)*w@M.T+V[r['host']];error=float(np.max(np.abs(native-expected)));need(error<2e-6 and np.max(np.abs(mat[:3,:3]-M*w))<2e-6,'actual native source-qualified world fan coordinates')
  if r['index'] in colors:
   for i,col in enumerate(colors[r['index']]):
    bs=ob.data.materials[i].node_tree.nodes.get('Principled BSDF');need(np.max(np.abs(np.asarray(bs.inputs['Base Color'].default_value[:3])-col))<2e-6,'actual exact full-size source senescence pigment')
  leaf_rows.append({'source_id':r['index'],'actual_world_vertices_sha256':dig(np.asarray(native,dtype='<f4')),'actual_max_world_error_m':error,'actual_scoped_physical_target':qualified})
 need(len(leaf_rows)==306 and sum(r['actual_scoped_physical_target']for r in leaf_rows)==41 and sum(o.name.startswith('Ginkgo original fan ')for o in s.objects)==306,'actual source-visible 306, scoped41 physical targets only')
 need(len(near)==1622 and len(mv)//5==2428,'actual stage root and original grass counts')
 return {'actual_native_grain_projector_graph_verified':True,'actual_native_full_portrait_camera_verified':True,'actual_wood_key_sha256':dig(v),'actual_face_offsets_sha256':dig(o),'actual_face_indices_sha256':dig(f),'actual_material_roles_sha256':dig(roles),'actual_native_bark_field_sha256s':{k:dig(a)for k,a in bfields.items()},'actual_native_bark_field_visible_rows':bm['actual_visible_material_rows'],'actual_native_root_grade_rays':len(near),'actual_native_root_rows':rr,'actual_native_source_leaf_count':len(leaf_rows),'actual_native_fullsize_retirement_target_count':len(colors),'actual_scoped_physical_target_count':41,'actual_other_source_peers_not_globally_certified':265,'actual_native_leaf_world_rows':leaf_rows,'actual_native_terrain_sha256':dig(sv),'actual_original_native_grass_blades':len(mv)//5,'actual_native_grass_base_rays':len(mv)//5*2,'actual_native_grass_base_max_error_m':maxerr,'actual_native_grass_geometry_sha256':dig(mv),'actual_native_grass_site_sha256':dig(site)}
def main():
 p=argparse.ArgumentParser();p.add_argument('--mode',choices=('author','reopen'),required=True)
 for n in ('cache','key','bark','projector','master','receipt','prior-custody'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--master-sha');p.add_argument('--prior-custody-sha',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(not a.receipt.exists(),'fresh receipt')
 sys.path.insert(0,str(D));pin(D/'ginkgo_dec28_actual_primary_grain_projector_native_nodes.py','4606c8cb7938a790dea652b9f0b38ed95faf90871e322608b12fd42b56ad079e');pin(D/'ginkgo_dec28_young236_initial_native_custody.py','b718d81e71b3c306181d38fefa5ea052d29595b71960a8c6f97d9bb5cfcc692d');from ginkgo_dec28_young236_initial_native_custody import verify
 custody=verify(a.cache.parent,a.prior_custody,a.prior_custody_sha);prior=json.loads((a.cache.parent/'ginkgo-dec28-young236-native-reopen'/'receipt.json').read_bytes())['proof']
 V,off,flat,roles,bfields,bm,grass,leaves,colors=source(a.cache,a.key,a.bark,a.projector);sys.path.insert(0,str(S));from botanical_geometry import lamina;from botanical_presets import SPEC;c=SPEC['ginkgo']
 if a.mode=='reopen':
  pin(a.master,a.master_sha);bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;need(s['source_static_age']==AGE and s['source_static_season']==YEAR and list(s['held_original_axillary_actor_ids'])==[83130,83131],'exact static source date')
 else:
  need(not a.master.exists()and not a.master_sha,'fresh distinct native only');bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.name="Autumn Gold Ginkgo | actual V7 .404 306-visible source subset";s['held_original_axillary_actor_ids']=[83130,83131];s['source_static_age']=AGE;s['source_static_season']=YEAR;s['source_cultivar']='Autumn Gold male clone; not a genetically true-from-seed cultivar';tree=coll(s,'Actual editable new source wood and fan canopy');ground=coll(s,'Actual rooted meadow');cam=coll(s,'Physical inspection cameras')
  wood=packed_mesh(tree,'Actual Ginkgo living V7 wood .404',V,off,flat,[bark_material(i,bm)for i in range(4)],roles)
  for k,x in bfields.items():add_field(wood.data,k,x,'FLOAT_VECTOR'if x.ndim==2 else ('INT'if x.dtype==np.int32 else 'FLOAT'))
  grid=grass['true_source_ground_grid_axes_m'];N=len(grid);vv=[(x,y,land(x,y))for y in grid for x in grid];ff=[(y*N+x,y*N+x+1,(y+1)*N+x+1,(y+1)*N+x)for y in range(N-1)for x in range(N-1)]
  soil=mesh(ground,'Actual native Ginkgo source loam',vv,ff,[soil_material(c)]);bpy.context.view_layer.update();bvh=BVHTree.FromObject(soil,bpy.context.evaluated_depsgraph_get());dist=np.full(len(V),64.,np.float32)
  for i in np.flatnonzero(bfields['physical_root_site']>0):dist[i]=V[i,2]-gradehit(bvh,*V[i,:2])
  add_field(wood.data,'native_grade_distance_m',dist)
  gv,gf,gr,site=grass_geometry(bvh,grass);cols=[(100,121,65),(122,136,74),(139,144,90),(152,145,93),(98,120,62)];gm=mesh(ground,'Actual original Ginkgo meadow',gv.tolist(),gf,[material('Original source Ginkgo meadow '+str(i),co,.78)[0]for i,co in enumerate(cols)],gr);add_field(gm.data,'original_yard_tuft_id',site,'INT')
  donors={}
  for r,w,M,dv,df,dm,qualified in leaves:
   variant=r['variant'];i=(variant,r['index'] if r['index']==59662 or r['index'] in colors else -1)
   if i not in donors:
    v,f,m=dv.tolist(),df,dm;d0=bpy.data.meshes.new('Original live Ginkgo fan donor '+str(i));d0.from_pydata(v,[],f);base=c['leaf_green'][variant];cols=[base,(107,126,58),tuple(round(x*.83+y*.17)for x,y in zip(base,(162,179,91)))]
    for j,col in enumerate(cols):
     mat,nt,bs=material('Original Ginkgo summer fan pigment '+str(i)+'-'+str(j),col,.49)
     if r['index'] in colors:
      val=tuple(colors[r['index']][j])+ (1.,);mat.diffuse_color=val;bs.inputs['Base Color'].default_value=val
     if j==0:bs.inputs['Subsurface Weight'].default_value=.075
     d0.materials.append(mat)
    d0.polygons.foreach_set('material_index',np.asarray(m,np.int32));d0.polygons.foreach_set('use_smooth',np.ones(len(d0.polygons),bool));donors[i]=d0
   o0=bpy.data.objects.new('Ginkgo original fan %05d'%r['index'],donors[i]);tree.objects.link(o0);o0.location=V[r['host']];o0.rotation_mode='QUATERNION';o0.rotation_quaternion=Matrix(M.tolist()).to_quaternion();o0.scale=(w,w,w)
   for k,v in (('source_host',r['host']),('source_branch',r['branch']),('source_birth',r['age']),('source_phase',r['phase']),('source_scale',r['scale']),('source_display_scale',w),('source_scoped_physical_target',qualified)):o0[k]=v
  world=bpy.data.worlds.new('Soft open Ginkgo afternoon');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.60,.72,.87,1.);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.48;s.world=world
  light=bpy.data.lights.new('Soft natural daylight','AREA');light.energy=230.;light.shape='DISK';light.size=3.;ob=bpy.data.objects.new(light.name,light);ground.objects.link(ob);ob.location=(-3.,-3.,5.);ob.rotation_euler=(Vector((0.,0.,1.3))-ob.location).to_track_quat('-Z','Y').to_euler()
  md=json.loads((a.cache/'Source-Geometry-Metadata.json').read_bytes());di=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');q=md['axes'][15];start=md['collar_offsets'][15][1];seat=V[di[start:start+q['sides']]].mean(0)
  camproof=json.loads(pin(D/'Ginkgo-Dec29-Actual-V7-0404-Living-Native-Canonical-Source-Composition.json',COMP).read_bytes())['actual_current_camera'];target=tuple(camproof['actual_camera_target_m']);pos=tuple(camproof['actual_camera_location_m'])
  for label,pos,target,lens in [('Whole larger Ginkgo',pos,target,52),('Larger Ginkgo root macro',(.62,-.72,.30),(0.,0.,.065),58),('Actual later primary15 collar',tuple(map(float,seat+np.array([.43,-.55,.12]))),tuple(map(float,seat)),65)]:
   data=bpy.data.cameras.new(label);data.lens=lens;data.clip_start=.01;data.clip_end=420.;o0=bpy.data.objects.new(label,data);cam.objects.link(o0);o0.location=pos;o0.rotation_euler=(Vector(target)-o0.location).to_track_quat('-Z','Y').to_euler()
   if label=='Whole larger Ginkgo':
    data.sensor_fit='VERTICAL';data.sensor_height=36.;s.camera=o0
  s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=540;s.render.resolution_y=810;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=2
  bpy.context.view_layer.update()
 pv=proof(s,V,off,flat,roles,bfields,bm,grass,leaves,a.cache,lamina,prior,colors)
 if a.mode=='author':bpy.ops.wm.save_as_mainfile(filepath=str(a.master),compress=True)
 need(a.master.is_file()and 1024<a.master.stat().st_size<80_000_000,'actual bounded static native scene')
 r={'schema':'anuxeve.ginkgo.dec29.actual_v7_0404.living_native_canonical_static_specimen','mode':a.mode,'master_sha256':sha(a.master),'master_bytes':a.master.stat().st_size,'actual_current_source_composition_sha256':COMP,'actual_held_original_axillary_actor_ids':[83130,83131],'actual_prior_native_custody_sha256':a.prior_custody_sha,'actual_prior_native_master_sha256':custody['actual_prior_native_master_sha256'],'proof':pv,'scope':'Distinct V7 .404 actual static 306-visible source subset, 12 full-size senescing actors and 41 physically source-scoped targets; two original unavailable axillary actor records retained separately, 265 other peers not globally certified. Actual current material bark, living cap, rooted meadow, full portrait camera; earlier branch balance, broader contact and artistry holds preserved. No full lifecycle or artistic acceptance.'}
 with a.receipt.open('x')as f:json.dump(r,f,indent=2,sort_keys=True);f.write('\n')
if __name__=='__main__':main()
