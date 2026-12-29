"""Bounded native building block for actual mature Sweetgum full canopy.
No launch or render. Four exact original refined donors, linked instances
without realization, real source actor IDs/host/rest. Two-sided species
material with real palmate vein geometry and original seasonal pigments.
"""
import hashlib,json
from pathlib import Path
import numpy as np
import bpy
from mathutils import Matrix
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def paletted(name,record,role):
 # Original upper source pigment is exact; paler underside is explicit
 # design response to OSU species description (not measured reflectance).
 m=bpy.data.materials.new(name);m.use_nodes=True;nt=m.node_tree;n=nt.nodes;L=nt.links;n.clear();output=n.new('ShaderNodeOutputMaterial')
 principled=n.new('ShaderNodeBsdfPrincipled');upper=tuple(record['actual_original_source_upper_pigment_linear_by_role'][role])+(1.,)
 principled.inputs['Base Color'].default_value=upper;principled.inputs['Roughness'].default_value=record['source_upper_roughness'];m.diffuse_color=upper
 if role!=0:
  # Actual source petiole and visible vein faces use original colors only.
  L.new(principled.outputs['BSDF'],output.inputs['Surface']);return m
 geo=n.new('ShaderNodeNewGeometry');geo.label='Actual leaf upper versus abaxial face'
 mix=n.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.label='Original upper pigment and paler abaxial tissue';mix.inputs[1].default_value=upper;mix.inputs[2].default_value=tuple(record['source_design_paler_abaxial_pigment_linear'])+(1.,);L.new(geo.outputs['Backfacing'],mix.inputs[0]);L.new(mix.outputs['Color'],principled.inputs['Base Color'])
 r=n.new('ShaderNodeMapRange');r.clamp=True;r.inputs['From Min'].default_value=0.;r.inputs['From Max'].default_value=1.;r.inputs['To Min'].default_value=record['source_upper_roughness'];r.inputs['To Max'].default_value=record['source_lower_roughness_design'];L.new(geo.outputs['Backfacing'],r.inputs['Value']);L.new(r.outputs['Result'],principled.inputs['Roughness'])
 trans=n.new('ShaderNodeBsdfTranslucent');trans.label='Thin non-emissive transmitted leaf light';L.new(mix.outputs['Color'],trans.inputs['Color'])
 sh=n.new('ShaderNodeMixShader');sh.inputs[0].default_value=record['source_design_translucent_bsdf_fraction'];L.new(principled.outputs['BSDF'],sh.inputs[1]);L.new(trans.outputs['BSDF'],sh.inputs[2]);L.new(sh.outputs['Shader'],output.inputs['Surface'])
 return m
def donor_mesh(var,donor,record):
 m=bpy.data.meshes.new('Actual refined adult Sweetgum donor %d'%var);m.from_pydata(donor['vertices'],[],donor['faces']);m.update()
 for role in (0,1,2):m.materials.append(paletted('Sweetgum actual mature role %d-%d'%(var,role),record,role))
 m.polygons.foreach_set('material_index',np.asarray(donor['roles'],np.int32));m.polygons.foreach_set('use_smooth',np.ones(len(m.polygons),bool));return m
def attribute(m,name,data,t):
 a=m.attributes.new(name=name,type=t,domain='POINT');a.data.foreach_set('vector'if t=='FLOAT_VECTOR' else 'value',np.ascontiguousarray(data,dtype=np.int32 if t=='INT'else np.float32).reshape(-1))
def instancer(obj,source):
 # Original source Object Info ORIGINAL/no-instance is reproduced to return
 # donor local geometry before InstanceOnPoints. Donor bank offset does
 # not leak into leaf positions. No realization or object explosion.
 g=bpy.data.node_groups.new('Actual Sweetgum mature leaf stable instance source','GeometryNodeTree');g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry');g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 n=g.nodes;L=g.links;gi=n.new('NodeGroupInput');go=n.new('NodeGroupOutput');ii=n.new('GeometryNodeObjectInfo');ii.transform_space='ORIGINAL';ii.inputs['Object'].default_value=source;ii.inputs['As Instance'].default_value=False
 weight=n.new('GeometryNodeInputNamedAttribute');weight.data_type='FLOAT';weight.inputs['Name'].default_value='actual_source_display_weight';ori=n.new('GeometryNodeInputNamedAttribute');ori.data_type='FLOAT_VECTOR';ori.inputs['Name'].default_value='actual_source_rest_euler';rot=n.new('FunctionNodeEulerToRotation');L.new(ori.outputs['Attribute'],rot.inputs['Euler']);inst=n.new('GeometryNodeInstanceOnPoints');L.new(gi.outputs['Geometry'],inst.inputs['Points']);L.new(ii.outputs['Geometry'],inst.inputs['Instance']);scale=n.new('ShaderNodeCombineXYZ');[L.new(weight.outputs['Attribute'],scale.inputs[q])for q in ('X','Y','Z')];L.new(scale.outputs['Vector'],inst.inputs['Scale']);L.new(rot.outputs['Rotation'],inst.inputs['Rotation']);L.new(inst.outputs['Instances'],go.inputs['Geometry'])
 md=obj.modifiers.new('Exact original source leaf instances','NODES');md.node_group=g
 need(not any(x.bl_idname=='GeometryNodeRealizeInstances'for x in g.nodes),'actual bounded linked source instances')
 return g
def author_leaf_instances(W,collection,bank,season=.5):
 W=Path(W);need(season in (.5,.685),'actual source fixed optical season')
 full=pin(D/'Sweetgum-Dec29-Actual-Mature-Whole-Source.json','79e7357c65b561a42aea93bc873ebe58c2685aa1b76fd0ab390bb9a86ed8cea9');inst=pin(D/'Sweetgum-Dec29-Actual-Mature-Anatomical-Canopy-Instances-Source.json','3edd02f7ddc8c13e40464ca84728c57beb3d58f3962df7ddab092835d441520f');dm=pin(D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9')
 source_dir=W/'sweetgum-dec29-actual-mature-anatomical-canopy-instances';current=W/'sweetgum-dec29-actual-mature-whole-source'
 def data(n,t):
  q=source_dir/n;need(sha(q)==inst['members'][n]['sha256'],'actual original source instance table');return np.fromfile(q,t)
 ids=data('SourceActorId.i32le','<i4');host=data('SourceHostId.i32le','<i4');branch=data('BranchId.i32le','<i4');var=data('DonorVariant.i32le','<i4');phase=data('SourceAnnualPhase.f64le','<f8');birth=data('SourceBirth.f64le','<f8');weight=data('SourceMatureSummerWeight.f64le','<f8');seat=data('HostPosition.f32le','<f4').reshape(-1,3);p=current/'MatureLeafRest.f64le';need(sha(p)==full['members'][p.name]['sha256'],'actual current four corrected rest table');rest=np.fromfile(p,'<f8').reshape(-1,3,3);need(len(ids)==49035,'actual all mature source leaf actors')
 result=[]
 for var0 in range(4):
  dr=next(x for x in dm['actual_all8_original_source_donors']if not x['nursery']and x['source_variant']==var0);donor=pin(W/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3'/dr['actual_output_file'],dr['actual_output_sha256']);rec=next(x for x in full['actual_source_two_sided_species_material_recipe']if x['source_season']==season and x['source_donor_variant']==var0)
  d0=donor_mesh(var0,donor,rec);src=bpy.data.objects.new('Actual mature Sweetgum donor %d'%var0,d0);bank.objects.link(src);src.location=(0.,0.,-180.)
  pick=np.flatnonzero(var==var0);mp=bpy.data.meshes.new('Actual mature Sweetgum source seats %d'%var0);mp.vertices.add(len(pick));mp.vertices.foreach_set('co',seat[pick].reshape(-1));mp.update()
  rest_euler=np.asarray([list(Matrix(M.tolist()).to_euler('XYZ'))for M in rest[pick]],np.float32)
  # Original exact rest rigid rotation recovered within native float32.
  error=0.
  from mathutils import Euler
  for rr,R in zip(rest_euler,rest[pick]):error=max(error,float(np.max(np.abs(np.asarray(Euler(rr.tolist(),'XYZ').to_matrix())-R))))
  need(error<2e-6,'native point-instance rotation matches actual source')
  for name,arr,t in [('stable_organ_id',ids,'INT'),('original_host',host,'INT'),('branch_id',branch,'INT'),('born_age',birth,'FLOAT'),('leaf_phase',phase,'FLOAT'),('actual_source_display_weight',weight,'FLOAT')]:attribute(mp,name,arr[pick],t)
  attribute(mp,'actual_source_rest_euler',rest_euler,'FLOAT_VECTOR');ob=bpy.data.objects.new('Actual mature Sweetgum variant %d source seats'%var0,mp);collection.objects.link(ob);instancer(ob,src);result.append({'source_variant':var0,'source_leaf_actor_count':len(pick),'source_donor_vertices':len(donor['vertices']),'source_donor_faces':len(donor['faces']),'native_rest_max_error':error})
 need(sum(r['source_leaf_actor_count']for r in result)==49035,'actual source whole crown actor count')
 return result
