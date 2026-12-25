"""V243 evidence-backed source-only native material candidate.
Actual Cam V241 f180 native pixel showed smooth pale young trunk from root to
advancing tip. V23 shader used a single uniform young base color and a single
whole-tree age channel. Botanical current-year vs older stem tissue therefore
could not vary along the persistent welded axis at any given age.

The same actual cambial mesh/shape keys and original root/branch geometry are
unchanged. Add one static real-source emergence-frame attribute per existing
control vertex plus a stem-only mask, native linearly animated age clock,
subtle metric body color at young stages, and distinctive newly reached
species tissue color that matures within the exact original clock. No new
geometry, unbounded noise, shader image, external script driver or ground
changes. This helper is not launched in native Blender.
"""
import hashlib,json,math
from array import array
from plant_graph import reach_frame,length_fraction
BIRTH='V243 actual cambial source reach frame';STEM='V243 actual nonroot living stem mask'
SPEC={
 'camellia-japonica':dict(active='cam_bark',young_lo='6f6358',young_hi='958478',recent_lo='684b48',recent_hi='846358',young_scale=14.,recent_scale=27.,young_aniso=(1.,1.,.61),recent_aniso=(1.15,1.15,.76),strength=.68,max_age=72.),
 'rhododendron-arboreum':dict(active='rho_bark',young_lo='665943',young_hi='8d7a65',recent_lo='786c5e',recent_hi='978776',young_scale=13.,recent_scale=23.,young_aniso=(1.,1.,.76),recent_aniso=(1.05,1.05,.85),strength=.64,max_age=76.)}

def pure_vertex_fields(skin,axes):
 # Same original descriptors; one chronological reach value per genuine
 # cambial ring, shared over its surface, not a random texture painted across
 # the trunk or separate fake branches. Roots are explicitly masked off.
 cache={};out=[]
 for i,k,j in skin.descriptors:
  q=(i,k);a=axes[i]
  if q not in cache:
   u=skin.plans[i]['us'][k];f=max(reach_frame(a,u),a.birth)
   assert 1<=f<=a.end and (a.kind=='root' or length_fraction(a,f)>=u-1e-9)
   cache[q]=(f,0. if a.kind=='root' else 1.)
  out.append(cache[q])
 return out

def source_weight(current,birth,stem,rho):
 # Shader SMOOTHSTEP maps elapsed illustrated growth frames into gradual
 # local color maturation. No real-world time/day claim.
 d=SPEC['rhododendron-arboreum' if rho else 'camellia-japonica'];t=max(0.,min(1.,(current-birth)/d['max_age']));return (1-t*t*(3.-2*t))*stem*d['strength']

def add_native_local_cambial_tissue(core,materials,index,skin,axes,slug,color):
 """Integrate into fresh separately approved author only. Retain all prior
 actual shader nodes, native original age channels and moisture overlay."""
 spec=SPEC[slug];rows=pure_vertex_fields(skin,axes);mesh=core.data
 assert len(rows)==len(mesh.vertices)==len(mesh.attributes['source_axis_id'].data)
 assert BIRTH not in mesh.attributes and STEM not in mesh.attributes
 b=mesh.attributes.new(BIRTH,'FLOAT','POINT');b.data.foreach_set('value',array('f',(r[0]for r in rows)))
 m=mesh.attributes.new(STEM,'FLOAT','POINT');m.data.foreach_set('value',array('f',(r[1]for r in rows)));mesh.update()
 # Stock Blender 4.3.2 IDProperty arrays cannot store string lists.
 # Preserve both exact native attribute names as canonical JSON scalar;
 # independent native verifier decodes and compares exact ordered names.
 core['v243_local_cambial_source_attribute_names_json']=json.dumps([BIRTH,STEM],separators=(',',':'))
 core['v243_local_cambial_source_field_sha256']=hashlib.sha256(json.dumps(rows,separators=(',',':')).encode()).hexdigest()
 ma=materials[index[spec['active']]];nd=ma.node_tree.nodes;lk=ma.node_tree.links
 assert core.data.materials[0]==ma
 old_age=next(n for n in nd if n.label=='Age-coherent bark surface')
 moisture=next(n for n in nd if n.label=='Groundward root bark tone')
 assert old_age.bl_idname==moisture.bl_idname=='ShaderNodeMixRGB' and moisture.inputs[1].is_linked and moisture.inputs[1].links[0].from_node==old_age
 co=nd.new('ShaderNodeTexCoord');co.label='V243 metric real cambial tissue'
 def mm(a,b,label):
  z=nd.new('ShaderNodeMath');z.operation='MULTIPLY';z.label=label
  for i,x in enumerate((a,b)):
   if isinstance(x,(int,float)):z.inputs[i].default_value=x
   else:lk.new(x,z.inputs[i])
  return z.outputs[0]
 def tone(scale,anis,lo,hi,label):
  a=nd.new('ShaderNodeVectorMath');a.operation='MULTIPLY';a.inputs[1].default_value=anis;lk.new(co.outputs['Object'],a.inputs[0])
  n=nd.new('ShaderNodeTexNoise');n.label=label+' metric tissue variation';n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=2.;n.inputs['Roughness'].default_value=.62;lk.new(a.outputs[0],n.inputs['Vector'])
  r=nd.new('ShaderNodeValToRGB');r.label=label+' warm biological tissue colors';r.color_ramp.elements[0].position=.22;r.color_ramp.elements[0].color=color(lo);r.color_ramp.elements[1].position=.79;r.color_ramp.elements[1].color=color(hi);lk.new(n.outputs['Fac'],r.inputs[0]);return r.outputs['Color']
 young=tone(spec['young_scale'],spec['young_aniso'],spec['young_lo'],spec['young_hi'],'V243 young cambial')
 # The original old constant Young source node remains intact but native
 # prior age mix receives this real metric mottle instead of constant gray.
 lk.new(young,old_age.inputs[1])
 age=nd.new('ShaderNodeValue');age.name='V243 local developmental frame';age.label='Native linear source developmental frame'
 for f in (1,720):
  age.outputs[0].default_value=float(f);age.outputs[0].keyframe_insert(data_path='default_value',frame=f)
 fc=next(f for f in ma.node_tree.animation_data.action.fcurves if 'V243 local developmental frame' in f.data_path)
 assert len(fc.keyframe_points)==2
 for k in fc.keyframe_points:k.interpolation='LINEAR'
 b=nd.new('ShaderNodeAttribute');b.attribute_name=BIRTH;b.attribute_type='GEOMETRY';b.label='Actual original ring tissue reach time'
 m=nd.new('ShaderNodeAttribute');m.attribute_name=STEM;m.attribute_type='GEOMETRY';m.label='Actual root exclusion; preexisting moisture retained'
 sub=nd.new('ShaderNodeMath');sub.operation='SUBTRACT';lk.new(age.outputs[0],sub.inputs[0]);lk.new(b.outputs['Fac'],sub.inputs[1])
 a=nd.new('ShaderNodeMapRange');a.label='Gradual local branch tissue maturation';a.clamp=True;a.interpolation_type='SMOOTHSTEP';a.inputs['From Min'].default_value=0.;a.inputs['From Max'].default_value=spec['max_age'];a.inputs['To Min'].default_value=1.;a.inputs['To Max'].default_value=0.;lk.new(sub.outputs[0],a.inputs['Value'])
 recent=tone(spec['recent_scale'],spec['recent_aniso'],spec['recent_lo'],spec['recent_hi'],'V243 Cam current stem' if slug.startswith('cam') else 'V243 Rhodo current stem')
 w=mm(mm(a.outputs['Result'],m.outputs['Fac'],'True nonroot living surface locality'),spec['strength'],'Measured subtle recent stem complexion')
 mix=nd.new('ShaderNodeMixRGB');mix.blend_type='MIX';mix.label='V243 spatial tissue age blend';lk.new(w,mix.inputs[0]);lk.new(old_age.outputs['Color'],mix.inputs[1]);lk.new(recent,mix.inputs[2]);lk.new(mix.outputs['Color'],moisture.inputs[1])
 assert all(len(n.label.encode('utf8'))<=63 for n in nd if n.label.startswith('V243'))
 ma['v243_actual_local_cambial_birth_frame']=BIRTH;ma['v243_native_stem_mask']=STEM;ma['v243_species_young_color_reference']='Flora of China species description; illustrative muted sRGB colors, not measured reflectance'
 ma['v243_keeps_previous_mature_mottling_and_bark_relief']=True
 return rows
