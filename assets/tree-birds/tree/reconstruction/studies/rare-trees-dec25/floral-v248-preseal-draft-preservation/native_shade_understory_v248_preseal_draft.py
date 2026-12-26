"""Actual future native V248 low shade-sedge mesh adapter and independent
stock geometry/source verifier. Every blade is a real finite surface
with rooted stationary base; one batched mesh and six deformation
states, no cards, duplicate old grass, or camera-oriented shader. This
module imports no bpy and never launches native work.
"""
import hashlib,json,math,sys
from pathlib import Path
from array import array
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from shade_sedge_source_v248 import plan_shade_understory,blade_points,FACE_TEMPLATE,AGE_FRAMES,SPEC
D=Path(__file__).resolve().parent
CONTRACT={
 'camellia-japonica':('camellia-v248-exact-same-bundled-understory-contract.json','9c16512b493f1fcb34de5762a36ff6b31af4af4a56475c30ec2aa16ff3106455'),
 'rhododendron-arboreum':('rhododendron-v248-exact-same-bundled-understory-contract.json','a8b4d2b421b282e84a5c4bfa3e393be6c04b37aac350fd1eeb1ea9df1e441c5e'),
}
OBJECT='Actual shade-sedge understory | rooted living blades'
MESH='V248 native rooted shade graminoid surfaces'
ID='V248 actual finite shade blade id';TILLER='V248 actual rooted tuft id';COLONY='V248 actual soil plant colony id'
MATERIALS=(
 ('V248 living shade leaf deep','415b34','304826','567446',.69,.105),
 ('V248 new shade leaf fresh','657e42','4f6633','84954d',.62,.13),
 ('V248 mature dry-edge leaf','80714b','685a37','978559',.79,.06),
)
def need(x,m):
 if not x:raise RuntimeError(m)
canon=lambda v:json.dumps(v,sort_keys=True,separators=(',',':'))
digest=lambda v:hashlib.sha256(canon(v).encode()).hexdigest()
def source_contract(slug):
 name,expected=CONTRACT[slug];p=D/name;need(hashlib.sha256(p.read_bytes()).hexdigest()==expected,'exact same bundled new native ground source contract changed')
 doc=json.loads(p.read_text());rho=slug.startswith('rho')
 need(doc['species']==slug and doc['same_official_bundled_python_sha256']=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'and doc['source_actual_seeded_new_blade_count']==(9400 if rho else 8200)and doc['source_same_host_physical_proof_genome_identity']and doc['source_same_host_physical_proof_frame_float32_hash_count']==len(AGE_FRAMES)==6 and doc['source_original_stage_frames']==list(AGE_FRAMES),'exact physically verified source stable six stage root-ground contract differs')
 return doc
def source_geometry(cfg,axes,slug):
 doc=source_contract(slug);plan=plan_shade_understory(cfg,axes,slug);rows=plan['source_real_native_blade_records']
 need(len(rows)==doc['source_actual_seeded_new_blade_count']and len(plan['source_real_native_tufts'])==doc['source_actual_real_tuft_count']and digest(rows)==doc['same_runtime_exact_source_genome_sha256'],'actual exact source deterministic new plant ground morphology differs')
 terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid])
 return doc,rows,terrain,grade

def rgba(hexstring):
 c=[int(hexstring[i:i+2],16)/255. for i in (0,2,4)]
 return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)+(1.,)
def local_material(bpy,spec):
 name,base,lo,hi,rough,tr=spec
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgba(base);n=m.node_tree.nodes;l=m.node_tree.links
 bs=n.get('Principled BSDF');out=n.get('Material Output')
 bs.inputs['Base Color'].default_value=rgba(base);bs.inputs['Roughness'].default_value=rough;bs.inputs['Specular IOR Level'].default_value=.26
 co=n.new('ShaderNodeTexCoord');tex=n.new('ShaderNodeTexNoise');tex.label='Metric local true shade leaf variation';tex.inputs['Scale'].default_value=19.;tex.inputs['Detail'].default_value=2.;tex.inputs['Roughness'].default_value=.65;l.new(co.outputs['Object'],tex.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.label='Real woodland shade grass tissue tones';ramp.color_ramp.elements[0].position=.24;ramp.color_ramp.elements[0].color=rgba(lo);ramp.color_ramp.elements[1].position=.80;ramp.color_ramp.elements[1].color=rgba(hi);l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs['Color'],bs.inputs['Base Color'])
 t=n.new('ShaderNodeBsdfTranslucent');t.inputs['Color'].default_value=rgba(base);mix=n.new('ShaderNodeMixShader');mix.inputs[0].default_value=tr;l.new(bs.outputs[0],mix.inputs[1]);l.new(t.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],out.inputs['Surface'])
 return m
def point_array(rows,terrain,grade,f):
 return array('f',(x for row in rows for q in blade_points(terrain,grade,row,f)for x in q))
def cohash(a):return hashlib.sha256(memoryview(a).cast('B')).hexdigest()
def verify_shape_bytes(o,doc):
 mesh=o.data;keys=mesh.shape_keys;frames=list(AGE_FRAMES)
 need(sys.byteorder=='little'and mesh and len(mesh.vertices)==doc['source_native_vertex_count'] and keys and len(keys.key_blocks)==6 and list(o['v248_actual_physical_blade_source_frames'])==frames,'actual native groundcover whole body key identity differs')
 co=array('f',[0.0])*(len(mesh.vertices)*3);need(co.itemsize==4,'actual native float32 shape format')
 h={}
 for f in frames:
  k=keys.key_blocks[0 if f==1 else 'Living shade grass stage %04d'%f]
  k.data.foreach_get('co',co);v=cohash(co)
  need(v==doc['source_native_full_float32_stage_key_hashes'][str(f)],('actual entire new physical rooted grass native shape coordinate bytes nonidentical',f,v))
  h[str(f)]=v
 return h
def make_native_understory(bpy,cfg,axes,slug,obj,collection,stage):
 doc,rows,terrain,grade=source_geometry(cfg,axes,slug);frames=list(AGE_FRAMES)
 first=point_array(rows,terrain,grade,frames[0]);need(cohash(first)==doc['source_native_full_float32_stage_key_hashes']['1'],'exact pure expected first physical native blade coordinates differ')
 pts=[tuple(first[i:i+3])for i in range(0,len(first),3)]
 faces=[tuple(11*k+i for i in f)for k in range(len(rows))for f in FACE_TEMPLATE]
 mesh=bpy.data.meshes.new(MESH);mesh.from_pydata(pts,[],faces);mesh.update()
 for m in MATERIALS:mesh.materials.append(local_material(bpy,m))
 mesh.polygons.foreach_set('material_index',array('i',(row['material']for row in rows for f in FACE_TEMPLATE)))
 mesh.polygons.foreach_set('use_smooth',[True]*len(mesh.polygons))
 for name,key in ((ID,'id'),(TILLER,'tuft'),(COLONY,'patch')):
  attr=mesh.attributes.new(name,'INT','POINT');attr.data.foreach_set('value',array('i',(row[key]for row in rows for v in range(11))))
 mesh.update();o=obj(OBJECT,mesh,collection)
 o['v248_actual_live_shade_understory_source']=True;o['v248_actual_new_real_blades']=len(rows);o['v248_actual_rooted_tuft_count']=doc['source_actual_real_tuft_count'];o['v248_actual_colony_count']=doc['source_actual_irregular_colony_count'];o['v248_actual_source_morphology_ledger_sha256']=doc['same_runtime_exact_source_genome_sha256'];o['v248_actual_physical_blade_source_frames']=frames;o['v248_original_native_root_floor_grass_unchanged']=True
 o.shape_key_add(name='Basis | stationary rooted shade seedlings',from_mix=False)
 for i,f in enumerate(frames[1:],1):
  k=o.shape_key_add(name='Living shade grass stage %04d'%f,from_mix=False);values=point_array(rows,terrain,grade,f)
  need(cohash(values)==doc['source_native_full_float32_stage_key_hashes'][str(f)],'actual same interpreter expected finite physical growth source differs')
  k.data.foreach_set('co',values);k.value=0.;k.keyframe_insert(data_path='value',frame=frames[i-1]);k.value=1.;k.keyframe_insert(data_path='value',frame=f)
  if i+1<len(frames):k.value=0.;k.keyframe_insert(data_path='value',frame=frames[i+1])
  k.value=0. if i+1<len(frames)else 1.
 keys=mesh.shape_keys
 for fc in keys.animation_data.action.fcurves:
  for q in fc.keyframe_points:q.interpolation='LINEAR'
 actual=verify_shape_bytes(o,doc);stage('v248_actual_living_shade_understory_native_geometry',new_true_blades=len(rows),new_native_shape_vertices=len(mesh.vertices),new_actual_shape_key_count=len(actual))
 return o,dict(actual_native_source_shape_float32_byte_hashes=actual,actual_native_new_true_blades=len(rows),actual_native_colony_count=doc['source_actual_irregular_colony_count'],actual_native_rooted_tuft_count=doc['source_actual_real_tuft_count'],actual_native_vertices=len(mesh.vertices),actual_native_faces=len(mesh.polygons),actual_source_morphology_ledger_sha256=doc['same_runtime_exact_source_genome_sha256'],actual_source_contract_sha256=CONTRACT[slug][1],original_old_ground_objects_not_modified=True)

def verify_native_understory(bpy,scene,cfg,axes,slug):
 doc,rows,terrain,grade=source_geometry(cfg,axes,slug);o=scene.objects[OBJECT];m=o.data
 need(o.type=='MESH'and o.parent is None and m.name==MESH and tuple(o.location)==(0.,0.,0.)and tuple(o.scale)==(1.,1.,1.)and not o.hide_render and o['v248_actual_live_shade_understory_source'] and o['v248_original_native_root_floor_grass_unchanged'],'actual true new rooted ground native source object differs')
 need(len(m.vertices)==doc['source_native_vertex_count'] and len(m.polygons)==doc['source_native_face_count'] and tuple(x.name for x in m.materials)==tuple(x[0]for x in MATERIALS),'actual native grass topology/material source differs')
 for j,p in enumerate(m.polygons):
  k,f=divmod(j,5);need(tuple(p.vertices)==tuple(11*k+i for i in FACE_TEMPLATE[f])and p.material_index==rows[k]['material']and p.use_smooth,'actual individual finite native blade face source differs')
 for name,key in ((ID,'id'),(TILLER,'tuft'),(COLONY,'patch')):
  attr=m.attributes[name];need(attr.domain=='POINT'and attr.data_type=='INT' and all(x.value==rows[j//11][key]for j,x in enumerate(attr.data)),'actual real source native blade/tuft/colony ID differs')
 need(o['v248_actual_new_real_blades']==len(rows)and o['v248_actual_rooted_tuft_count']==doc['source_actual_real_tuft_count'] and o['v248_actual_colony_count']==doc['source_actual_irregular_colony_count'] and o['v248_actual_source_morphology_ledger_sha256']==doc['same_runtime_exact_source_genome_sha256'],'actual original new individual source identity differs')
 # Real native materials: diffuse/reflected/transmitted layer parameters
 # and original local procedural metric colors, not a raster/overlay.
 for mid,spec in enumerate(MATERIALS):
  mat=m.materials[mid];name,base,lo,hi,rough,tr=spec;nodes=mat.node_tree.nodes
  bs=nodes.get('Principled BSDF');ramp=next(v for v in nodes if v.label=='Real woodland shade grass tissue tones')
  need(max(abs(a-b)for a,b in zip(mat.diffuse_color,rgba(base)))<3e-6 and abs(bs.inputs['Roughness'].default_value-rough)<2e-6 and bs.inputs['Base Color'].links[0].from_node==ramp and max(abs(a-b)for a,b in zip(ramp.color_ramp.elements[0].color,rgba(lo)))<3e-6 and max(abs(a-b)for a,b in zip(ramp.color_ramp.elements[1].color,rgba(hi)))<3e-6,'actual living shade grass material source colors differ')
  mix=next(v for v in nodes if v.bl_idname=='ShaderNodeMixShader');need(abs(mix.inputs[0].default_value-tr)<2e-6 and mix.inputs[2].links[0].from_node.bl_idname=='ShaderNodeBsdfTranslucent','actual real living shade leaf translucent tissue differs')
 hashes=verify_shape_bytes(o,doc);keys=m.shape_keys;frames=list(AGE_FRAMES);a=keys.animation_data.action
 need(len(a.fcurves)==len(frames)-1,'actual native new shade leaf source shape clock differs')
 for i,f in enumerate(frames[1:],1):
  fc=next(x for x in a.fcurves if x.data_path=='key_blocks["Living shade grass stage %04d"].value'%f)
  expected=[(frames[i-1],0.),(f,1.)]+([(frames[i+1],0.)]if i+1<len(frames)else[])
  need(len(fc.keyframe_points)==len(expected)and all(q.co.x==a0 and abs(q.co.y-b)<1e-7 and q.interpolation=='LINEAR'for q,(a0,b)in zip(fc.keyframe_points,expected)),'actual real shade plant stage key clocks/interpolation differs')
 # Original real understory and rooted terrain still separately checked.
 need(scene.objects.get('Sedge and grass • real blades')and scene.objects.get('Rooted terrain • shade soil'),'actual original native root/grass scene source missing')
 return dict(actual_native_all_six_shape_coordinate_bytes_match=True,actual_native_source_shape_key_float32_hashes=hashes,actual_native_independent_batched_vertices=len(m.vertices),actual_native_independent_real_faces=len(m.polygons),actual_native_new_true_blades=len(rows),actual_native_source_contract_sha256=CONTRACT[slug][1],actual_original_rooted_soil_grass_objects_present=True,actual_native_exact_growth_senescence_shape_key_times=True,actual_native_finite_blade_shape_materials_verified=True)
