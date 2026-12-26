"""Actual V24731 Rhodo f180 optics pale smooth trunk. Old V243 native
source truly stores chronological ring birth, root mask, two age-local
color ramps, but shallow flake/grain relief is driven ONLY by whole-tree
maturity, making older basal juvenile tissue look like the newest stem.
Additive source: use actual real bark age since local ring emergence for
older lower-wood irregular flake texture, fresh young shoots remain
finer gray/olive-brown and lightly tomentose. No universal color sample
or external image. The original f365+ material output exactly recovered
by a developmental age fade, roots original mask excluded, all old
geometry/age nodes preserved. Root-only future native helper, no run.
"""
import math
from juvenile_establishment_clock import old_age

BOTANY_URL='https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200016337'
BIRTH='V243 actual cambial source reach frame';STEM='V243 actual nonroot living stem mask'

def need(x,m):
 if not x:raise RuntimeError(m)
def sm(x):x=max(0.,min(1.,x));return x*x*(3-2*x)
def age_local_fields(source_age,birth,stem,old_global_age):
 newer=1-sm((source_age-birth)/76.);older=1-newer;gate=(1-sm((source_age-285)/80.))*stem
 # Earlier established woody lower stem acquires fine irregular bark,
 # still bounded by original full mature strength; recent actual growth
 # remains smoother and naturally subdued. All f365+ original exact.
 efficient=max(old_global_age,older*.74)*(.36+.64*older)
 relief=old_global_age+(efficient-old_global_age)*gate
 return dict(source_actual_newer_fraction=newer,source_actual_older_fraction=older,source_actual_early_nonroot_gate=gate,source_actual_original_global_bark_relief=old_global_age,source_actual_new_age_local_bark_relief=relief,source_early_tissue_color_blend=gate*.54)

def add_native_age_local_rho_juvenile_bark(bpy):
 ma=bpy.data.materials.get('rho_bark');need(ma is not None and ma.use_nodes and ma.get('v243_keeps_previous_mature_mottling_and_bark_relief'),'actual validated previous rho native bark material missing');nd=ma.node_tree.nodes;lk=ma.node_tree.links
 def one(label,typ=None):
  n=[q for q in nd if q.label==label];need(len(n)==1 and(typ is None or n[0].bl_idname==typ),'actual validated exact old bark node missing: '+label);return n[0]
 age=next(q for q in nd if q.name=='V243 local developmental frame');maturity=next(q for q in nd if q.name=='V22 cambial tissue maturity');older_mix=one('Gradual local branch tissue maturation','ShaderNodeMapRange');mix=one('V243 spatial tissue age blend','ShaderNodeMixRGB');moisture=one('Groundward root bark tone','ShaderNodeMixRGB');stem=one('Actual root exclusion; preexisting moisture retained','ShaderNodeAttribute')
 need(len(moisture.inputs[1].links)==1 and moisture.inputs[1].links[0].from_node==mix and stem.attribute_name==STEM and older_mix.inputs['From Max'].default_value==76.,'actual old local native bark age binding changed')
 fine=one('Age-coherent shallow physical bark relief','ShaderNodeBump');edge=one('Small flake edge','ShaderNodeBump');need(fine.inputs['Strength'].is_linked and edge.inputs['Strength'].is_linked,'actual old mature bark relief strength source missing')
 def op(mode,a,b,label):
  n=nd.new('ShaderNodeMath');n.operation=mode;n.label=label
  for i,q in enumerate((a,b)):
   if isinstance(q,(int,float)):n.inputs[i].default_value=float(q)
   else:lk.new(q,n.inputs[i])
  return n.outputs[0]
 def mult(a,b,label):return op('MULTIPLY',a,b,label)
 def mixrgb(a,b,fac,label):
  q=nd.new('ShaderNodeMixRGB');q.blend_type='MIX';q.label=label;lk.new(a,q.inputs[1]);lk.new(b,q.inputs[2]);lk.new(fac,q.inputs[0]);return q.outputs[0]
 pre=nd.new('ShaderNodeMapRange');pre.label='V263 native older-juvenile effect fades at maturity';pre.clamp=True;pre.interpolation_type='SMOOTHSTEP';pre.inputs['From Min'].default_value=285;pre.inputs['From Max'].default_value=365;pre.inputs['To Min'].default_value=1.;pre.inputs['To Max'].default_value=0.;lk.new(age.outputs[0],pre.inputs['Value']);gate=mult(pre.outputs['Result'],stem.outputs['Fac'],'V263 true nonroot early woody tissue');old=op('SUBTRACT',1.,older_mix.outputs['Result'],'V263 measured local bark elapsed age');g=maturity.outputs[0];eff=mult(op('MAXIMUM',g,mult(old,.74,'V263 older lower stem bark maturity'),'V263 retain genuine older bark relief'),op('ADD',.36,mult(old,.64,'V263 current shoots remain finer'),'V263 younger shoot fine relief fraction'),'V263 biological local roughness progression');w=op('ADD',g,mult(op('SUBTRACT',eff,g,'V263 existing local relief difference'),gate,'V263 no adult or root relief change'),'V263 actual early local bark relief')
 fine_old=fine.inputs['Strength'].links[0].from_socket;edge_old=edge.inputs['Strength'].links[0].from_socket;need(fine_old.node.bl_idname==edge_old.node.bl_idname=='ShaderNodeMath' and abs(fine_old.node.inputs[1].default_value-.41)<1e-6 and abs(edge_old.node.inputs[1].default_value-.32)<1e-6,'actual old bark scalar strengths mismatch');lk.new(mult(w,.41,'V263 local-age fine existing bark bump'),fine.inputs['Strength']);lk.new(mult(w,.32,'V263 local-age existing small flake bump'),edge.inputs['Strength'])
 # Existing root/mature age color stays exactly linked at zero gate.
 # Real-size shallow irregular bark microflake and tomentum complexion,
 # calibrated meter coordinate noise already supported by old source.
 def srgb(s):
  c=[int(s[i:i+2],16)/255 for i in (0,2,4)];return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)+(1.,)
 co=nd.new('ShaderNodeTexCoord');co.label='V263 metric real juvenile stem coordinate'
 def ramp(scale,aniso,lo,hi,name):
  q=nd.new('ShaderNodeVectorMath');q.operation='MULTIPLY';q.inputs[1].default_value=aniso;lk.new(co.outputs['Object'],q.inputs[0]);n=nd.new('ShaderNodeTexNoise');n.label=name;n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=2.5;lk.new(q.outputs[0],n.inputs['Vector']);r=nd.new('ShaderNodeValToRGB');r.label=name+' tone';r.color_ramp.elements[0].position=.23;r.color_ramp.elements[1].position=.77;r.color_ramp.elements[0].color=srgb(lo);r.color_ramp.elements[1].color=srgb(hi);lk.new(n.outputs['Fac'],r.inputs[0]);return r.outputs['Color']
 # Illustrated subtle tones from actual species description of older
 # gray-brown irregular flaky bark and grayish-tomentose young shoots;
 # no unsubstantiated field color measurements.
 mature=ramp(64.,(1.12,1.12,.81),'514539','7d6a59','V263 old lower irregular miniature bark flakes');recent=ramp(132.,(1.,1.,1.15),'5b604e','8a8873','V263 fresh gray-green-brown shoot fine grain');palette=mixrgb(recent,mature,old,'V263 actual local age palette');color=mixrgb(mix.outputs['Color'],palette,mult(gate,.54,'V263 subtle early bark tonal correction weight'),'V263 source-correct same old tissue tone');lk.new(color,moisture.inputs[1]);ma['v263_actual_young_rho_local_age_source']='Actual source-station age gate; native original f365+ and root bark output preserved, local young/basal tissue relief and tone corrected. Native visual still required.';ma['v263_species_primary_botanical_ref']=BOTANY_URL
 return dict(actual_old_source_rho_bark_material=ma.name,actual_previous_source_birth_attribute=BIRTH,actual_previous_source_nonroot_mask=STEM,actual_new_native_local_juvenile_bark_relief_tone=True,actual_original_mature_root_bark_recovered_by_zero_gate=True,source_botany_primary=BOTANY_URL)
