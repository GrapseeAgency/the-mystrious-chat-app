"""Future independent native V243-only material and actual ground geometry checks.
No render or save. All previous native topology/root/bark/flower/juvenile
gates are retained in the separate V243 read-only verifier. This verifies
actual stored native data, field and native material connection identities,
and exact physical source continuity and blade geometry (not a pixel claim).
"""
import collections,hashlib,json,math,struct
from mathutils import Vector
from local_cambial_tissue_codec_v2441 import pure_vertex_fields,source_weight,SPEC,BIRTH,STEM
from ground_blade_forward_v2441 import forward_ground_source
from floor_continuation import outer_floor_source
from surface_floor import MeshGrade,grass_vertices

def need(x,m):
 if not x:raise RuntimeError(m)
def color(h):
 c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
 return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)+(1.,)
def verify_v243_material_and_floor(bpy,scene,cfg,axes,slug,skin,core,soil,terrain,grid):
 rho=slug.startswith('rho');m=core.data;fields=pure_vertex_fields(skin,axes)
 b=m.attributes[BIRTH];z=m.attributes[STEM]
 need(b.domain==z.domain=='POINT' and b.data_type==z.data_type=='FLOAT' and len(b.data)==len(z.data)==len(m.vertices)==len(fields),'actual native cambial chronological attributes missing')
 vals=[(float(x.value),float(y.value))for x,y in zip(b.data,z.data)]
 need(all(x[0]==f and x[1]==mask for x,(f,mask)in zip(vals,fields)),'actual native cambial reach/mask vertices differ from independent exact graph rings')
 digest=hashlib.sha256(json.dumps(fields,separators=(',',':')).encode()).hexdigest()
 names=core['v243_local_cambial_source_attribute_names_json']
 need(type(names)is str and names==json.dumps([BIRTH,STEM],separators=(',',':')) and json.loads(names)==[BIRTH,STEM] and core['v243_local_cambial_source_field_sha256']==digest,'actual exact native source chronology attribute metadata codec/digest differs')
 roots=sum(axes[i].kind=='root'for i,k,j in skin.descriptors);need(sum(y==0. for x,y in fields)==roots,'actual root exclusion source attribute mismatch')
 spec=SPEC[slug];ma=m.materials[0];need(ma.name==spec['active'] and ma['v243_actual_local_cambial_birth_frame']==BIRTH and ma['v243_native_stem_mask']==STEM and ma['v243_keeps_previous_mature_mottling_and_bark_relief'],'actual active continuous bark material identity differs')
 nd=ma.node_tree.nodes
 def labeled(label):
  found=[n for n in nd if n.label==label];need(len(found)==1,'expected exact native tissue shader node '+label);return found[0]
 def source(node,socket):
  q=node.inputs[socket];need(q.is_linked and len(q.links)==1,'actual native material input connection absent');return q.links[0].from_node,q.links[0].from_socket
 old=labeled('Age-coherent bark surface');moisture=labeled('Groundward root bark tone');mix=labeled('V243 spatial tissue age blend')
 need(old.bl_idname==moisture.bl_idname==mix.bl_idname=='ShaderNodeMixRGB' and source(moisture,1)[0]==mix and source(mix,1)[0]==old,'actual prior bark/moisture chain modified beyond intended local tissue blend')
 # Native metric mottles at real scale, source color exact sRGB-derived
 # values in linear native nodes. Existing prior normal/age nodes still
 # verified separately and no body geometry has been reauthored.
 younglabel='V243 young cambial'
 recentlabel='V243 Rhodo current stem'if rho else 'V243 Cam current stem'
 colors={}
 for label,key,node,slot in ((younglabel,'young',old,1),(recentlabel,'recent',mix,2)):
  ramp=labeled(label+' warm biological tissue colors');tex=labeled(label+' metric tissue variation')
  need(source(node,slot)[0]==ramp and source(ramp,0)[0]==tex and ramp.bl_idname=='ShaderNodeValToRGB' and tex.bl_idname=='ShaderNodeTexNoise' and abs(float(tex.inputs['Scale'].default_value)-spec[key+'_scale'])<1e-6,'actual native real metric tissue mottle missing')
  coord=source(tex,'Vector')[0];need(coord.bl_idname=='ShaderNodeVectorMath' and coord.operation=='MULTIPLY' and max(abs(float(a)-b)for a,b in zip(coord.inputs[1].default_value,spec[key+'_aniso']))<2e-6 and source(coord,0)[0].bl_idname=='ShaderNodeTexCoord','actual native metric tissue coordinate identity mismatch')
  need(len(ramp.color_ramp.elements)==2 and max(abs(float(x)-y)for e,k in zip(ramp.color_ramp.elements,('lo','hi'))for x,y in zip(e.color,color(spec[key+'_'+k])))<3e-6,'actual native species tissue colors differ')
  colors[key]=dict(scale=float(tex.inputs['Scale'].default_value),exact_species_color_node_values=True)
 birth=labeled('Actual original ring tissue reach time');mask=labeled('Actual root exclusion; preexisting moisture retained')
 need(birth.bl_idname==mask.bl_idname=='ShaderNodeAttribute' and birth.attribute_name==BIRTH and mask.attribute_name==STEM and birth.attribute_type==mask.attribute_type=='GEOMETRY','actual shader attributes not bound to true native local fields')
 age=nd['V243 local developmental frame'];need(age.bl_idname=='ShaderNodeValue','native actual local animation frame channel absent')
 fc=[f for f in ma.node_tree.animation_data.action.fcurves if 'V243 local developmental frame' in f.data_path and 'default_value' in f.data_path];need(len(fc)==1 and len(fc[0].keyframe_points)==2 and all(p.interpolation=='LINEAR'for p in fc[0].keyframe_points),'actual local developmental frame curve not native linear')
 frames=(1,85,180,258,365,720);values={str(f):float(fc[0].evaluate(f))for f in frames};need(all(abs(values[str(f)]-f)<2e-5 for f in frames),'actual native chronological source frame differs')
 recent=labeled('Gradual local branch tissue maturation');sub=source(recent,'Value')[0]
 need(recent.bl_idname=='ShaderNodeMapRange' and recent.clamp and recent.interpolation_type=='SMOOTHSTEP' and abs(recent.inputs['From Min'].default_value)<1e-6 and abs(recent.inputs['From Max'].default_value-spec['max_age'])<1e-6 and abs(recent.inputs['To Min'].default_value-1.)<1e-6 and abs(recent.inputs['To Max'].default_value)<1e-6 and sub.bl_idname=='ShaderNodeMath' and sub.operation=='SUBTRACT' and source(sub,0)[0]==age and source(sub,1)[0]==birth,'actual native local age vs tissue birth shader mixing differs')
 wt=labeled('Measured subtle recent stem complexion');local=labeled('True nonroot living surface locality')
 need(source(mix,0)[0]==wt and source(wt,0)[0]==local and abs(wt.inputs[1].default_value-spec['strength'])<1e-6 and source(local,0)[0]==recent and source(local,1)[0]==mask and wt.operation==local.operation=='MULTIPLY','actual native root-masked local maturity color weighting differs')
 # Independent original root-contact floor mesh and exterior continuation.
 # Check actual per-vertex native positions and actual quad topology, and
 # every exact real original inner interface point by native float identity.
 outer=scene.objects['Continuous outer garden soil | beyond unchanged root plate'];v,f=outer_floor_source(terrain);om=outer.data
 need(not outer.hide_render and outer.type=='MESH' and len(om.vertices)==len(v)==outer['v243_outer_source_grid_vertices'] and len(om.polygons)==len(f)==outer['v243_outer_source_grid_faces'] and outer['v243_exact_inner_perimeter_vertices']==4*(len(grid)-1) and tuple(outer.location)==tuple(soil.location)==(0.,0.,0.),'actual native exterior continuous ground source identity missing')
 err=max(abs(float(x)-y)for p,q in zip(om.vertices,v)for x,y in zip(p.co,q));need(all(abs(float(x)-y)<=max(3e-6,abs(y)*1e-7)for p,q in zip(om.vertices,v)for x,y in zip(p.co,q)),'actual native exterior quad coordinate mismatch')
 need(all(tuple(p.vertices)==tuple(q)for p,q in zip(om.polygons,f)) and all(om.materials[p.material_index]==soil.data.materials[soil.data.polygons[0].material_index]for p in om.polygons),'actual native exterior shared soil quad/material identity differs')
 old={tuple(p.co)for p in soil.data.vertices};n=4*(len(grid)-1)
 need(all(tuple(om.vertices[i].co)in old for i in range(n)),'actual native terrain interface not coordinate-identical')
 # Confirm actual source near blade geometry and old field population
 # using each native vertex's source blade identity. Read every actual
 # native blade; compare its finite expected source geometry, not an
 # authored claimed count. No repeated native scene frame evaluation.
 grass=scene.objects['Sedge and grass • real blades'];gm=grass.data;tag=gm.attributes['V243 actual existing ground blade id']
 need(tag.domain=='POINT' and tag.data_type=='INT' and len(tag.data)==len(gm.vertices),'actual native original blade identity field absent')
 groups=collections.defaultdict(list)
 for i,a in enumerate(tag.data):groups[int(a.value)].append(i)
 expected_old=10702 if rho else 10663;expected_local=228 if rho else 255
 need(set(groups)==set(range(1,expected_old+1))|set(range(-expected_local,0)) and grass['v243_actual_existing_field_blade_count']==expected_old and grass['v23_curved_local_grass_blades']==expected_local and grass['v243_total_original_grass_blade_population']==expected_old+expected_local,'actual native unchanged grass source population mismatch')
 pc=collections.Counter()
 for poly in gm.polygons:
  names={int(tag.data[i].value)for i in poly.vertices};need(len(names)==1,'actual ground blade geometry faces share invalid unrelated IDs');pc[next(iter(names))]+=1
 # Exact deterministic forward source: no angle inversion from short
 # quantized base-width at distant field coordinates. Preserve every
 # original source count, face and material and strict geometry/grade gates.
 # Same stock native float32 mesh values are recognized exactly, not a
 # raised epsilon. Original source replay predicts native quantization loss
 # in the inverse direction alone (Rhodo 19 far blades above 8um).
 source,source_ids,source_rows,source_field,source_near,source_local=forward_ground_source(cfg,slug,terrain,grid,list(gm.materials))
 need(source_field==expected_old and source_local==expected_local and len(source.v)==len(gm.vertices) and len(source.f)==len(gm.polygons) and [int(a.value)for a in tag.data]==source_ids and set(source_rows)==set(groups),'actual native exact forward source blade identity/population differs')
 need(all(tuple(p.vertices)==q and p.material_index==mat and p.use_smooth for p,q,mat in zip(gm.polygons,source.f,source.mi)),'actual native forward source finite grass polygon/material topology differs')
 def f32(x):return struct.unpack('<f',struct.pack('<f',float(x)))[0]
 # All original native mesh coordinates must match the same underlying
 # source draw and real body dimensions at exact float32 storage precision.
 native_xyz=[tuple(v.co)for v in gm.vertices]
 expected_native_xyz=[tuple(f32(x)for x in v)for v in source.v]
 need(native_xyz==expected_native_xyz,'actual native grass finite forward source coordinates differ at float32 storage')
 grade=MeshGrade(grid,[tuple(v.co)for v in soil.data.vertices]);count=0;maximum_geometry_error=0.;max_base_error=0.
 for i,ids in sorted(groups.items()):
  row=source_rows[i]
  need(ids==list(range(row['first'],row['first']+row['count']))and len(ids)in(5,11)and pc[i]==(5 if len(ids)==11 else 2),'actual native grass blade genuine curved/old face range differs')
  pts=[gm.vertices[k].co.copy()for k in ids];p=(pts[0]+pts[1])*.5;radial=math.hypot(p.x,p.y)
  near=i>0 and len(ids)==11;count+=near
  if i>0:
   if near:need(radial<=terrain.H*.30+2e-6 and radial>=terrain.b*1.8-2e-6,'unexpected ground blade shape conversion away from exact prior near eligibility')
   else:need(radial>=terrain.H*.30-2e-6 or radial<=terrain.b*1.8+2e-6,'near prior field blade omitted from actual curved source')
  else:need(len(ids)==11,'actual original local curved grass lost')
  base=grade.low(p.x,p.y)-.00008 if len(ids)==11 else terrain.height(p.x,p.y)
  need(row['source_length']>0. and row['source_width']>0.,'actual grass invalid biological scale')
  d=max(math.dist(native_xyz[j],source.v[j])for j in ids);be=abs(p.z-base)
  need(d<8e-6 and be<5e-6,'actual native old/curved source blade finite geometry or true soil insertion differs')
  maximum_geometry_error=max(maximum_geometry_error,d);max_base_error=max(max_base_error,be)
 need(count==source_near,'exact independently reconstructed existing near source population differs')
 need(count==grass['v243_actual_same_existing_near_blades_curved'] and count>0 and len(gm.vertices)==5*(expected_old-count)+11*count+11*expected_local and len(gm.polygons)==2*(expected_old-count)+5*count+5*expected_local,'actual native same-population near grass geometry count differs')
 return dict(scope='Actual independent native source chronology metadata/fields/material nodes and exact forward source ground geometry plus real exact exterior soil interface. No render or photorealism claim.',native_chronological_attribute_metadata_json_scalar_exact=True,native_source_grass_float32_coordinates_exact=True,native_chronological_field_sha256=digest,native_control_vertices=len(vals),native_root_excluded_vertices=roots,native_actual_source_tissue_clock=values,native_exact_metric_tissue_material_nodes=colors,native_exact_outer_floor_vertices=len(om.vertices),native_exact_outer_floor_quads=len(om.polygons),native_exact_original_floor_perimeter_vertices=n,max_native_exterior_source_coordinate_error_m=err,actual_same_original_field_blade_count=expected_old,actual_same_old_local_curved_blades=expected_local,actual_same_existing_near_blades_converted=count,actual_total_source_population=len(groups),max_native_grass_finite_source_geometry_error_m=maximum_geometry_error,max_native_grass_source_ground_insertion_error_m=max_base_error)
