"""Material-only correction to exact independently stocked Sweetgum V1.
No wood/clock/organ/material-index/geometry modifier changes. This is a
native candidate author, not independent stock or acceptance.
"""
import sys
sys.dont_write_bytecode=True
import argparse,hashlib,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from age_specific_visible_bark_atlas import atlas,SPEC,RES
MASTER='d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def srgb(rgb):
 def f(x):x=x/255.;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return (*map(f,rgb),1.)
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','source-proof','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--source-proof-sha',required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==MASTER and sha(a.source_proof)==a.source_proof_sha and not a.output.exists()and not a.receipt.exists(),'exact new candidate source/outputs')
 rgba,proof=atlas('sweetgum');published=json.loads(a.source_proof.read_text());need(proof==published,'fresh identical exact authored physical atlas')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False)
 scene=bpy.context.scene;wood=scene.objects['Original seed topology | anatomical rings and rooted flares'];need(len(wood.data.vertices)==290461 and len(wood.data.shape_keys.key_blocks)==20 and len(wood.data.materials)==3,'exact original stocked wood')
 attrs=('cambial_bark_axis_flow','cambial_bark_birth_age','living_bark_radial_metres','living_bark_axial_metres')
 def hashes(obj):
  out={}
  for n in attrs:
   x=obj.data.attributes[n];v=np.empty(len(x.data)*(3 if x.data_type=='FLOAT_VECTOR'else 1),np.float32);x.data.foreach_get('vector'if x.data_type=='FLOAT_VECTOR'else 'value',v);out[n]=digest(v)
  return out
 static=hashes(wood);need(static=={'cambial_bark_axis_flow':'a756f1384eff42d509b0b5217fda9493e009ef2453a41ff8738216dcbd54b3bf','cambial_bark_birth_age':'9d866028775891b1a591f3ef24ff05b69713b6eda1452a332d6d3811a129cc42','living_bark_radial_metres':'3f8b6797465d620a2228e2360c535e3610a92f45c58ccd78c8ccd5b870a0d189','living_bark_axial_metres':'e73cd068f2dcfccc041270966080def9c958353747273fc6e23dbf89ea7d9e3f'},'actual original exact curvilinear fields')
 def label(t,n):
  q=[x for x in t.nodes if x.label==n];need(len(q)==1,'exact original node '+n);return q[0]
 def probe():
  r=[]
  for frame in (82,506):
   scene.frame_set(frame);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();ob=wood.evaluated_get(d);w=ob.to_mesh()
   try:
    fields={}
    for n in attrs:
     x=w.attributes[n];v=np.empty(len(x.data)*(3 if x.data_type=='FLOAT_VECTOR'else 1),np.float32);x.data.foreach_get('vector'if x.data_type=='FLOAT_VECTOR'else 'value',v);fields[n]=digest(v)
    need(fields==static,'actual evaluated wood retains all curvilinear bark fields')
   finally:ob.to_mesh_clear()
   age=float(scene['Growth age']);vals=[float(label(wood.data.materials[i].node_tree,'Actual original woody tissue age').outputs[0].default_value)for i in (0,1)]
   need(all(abs(q-age)<2e-5 for q in vals),'actual shader age driver evaluated to actual growth age')
   r.append({'frame':frame,'growth_age':age,'shader_driver_values':vals,'evaluated_retained_chart_hashes':fields})
  return r
 # First real graph/driver probe: a flat image could reflect lost named attributes;
 # fail closed on that cause rather than masking it with unrelated generic noise.
 pre=probe();old=bpy.data.images['Living longitudinal bark | sweetgum'];old.use_fake_user=True
 name='Visible age-specific stratified physical bark | sweetgum V2';need(name not in bpy.data.images,'fresh material atlas only')
 im=bpy.data.images.new(name,width=RES[0],height=RES[1],alpha=True,float_buffer=False);im.colorspace_settings.name='Non-Color';im.alpha_mode='STRAIGHT';im.pixels.foreach_set(rgba.astype(np.float32).reshape(-1)/255.);im.update();im.pack();need(im.packed_file is not None,'actual new packed physical bark')
 cfg=SPEC['sweetgum'];records=[]
 for i in (0,1):
  m=wood.data.materials[i];t=m.node_tree;tex=[n for n in t.nodes if n.bl_idname=='ShaderNodeTexImage'];need(len(tex)==3 and all(n.image==old for n in tex),'exact pre-existing physical chart nodes')
  for x in tex:x.image=im
  tint=label(t,'Real subtle longitudinal weathered cortex');base=label(t,'Natural age-dependent quiet wood colour');bump=label(t,'Physical longitudinal fissure and ridge height');strength=label(t,'Real age-dependent physical relief')
  # Raise macro pigment contrast without touching the young-vs-mature tissue map.
  c=tint.inputs[0].links[0].from_socket;t.links.remove(tint.inputs[0].links[0]);n=t.nodes.new('ShaderNodeMapRange');n.label='Broad physical 4mm-visible pigment contrast';n.clamp=True;n.interpolation_type='SMOOTHERSTEP';t.links.new(c,n.inputs['Value']);n.inputs['From Min'].default_value=.17;n.inputs['From Max'].default_value=.79;t.links.new(n.outputs['Result'],tint.inputs[0])
  tint.inputs[1].default_value=srgb(cfg['dark']);tint.inputs[2].default_value=srgb(cfg['light'])
  # Distinct cavities from the actual height channel, not an arbitrary painted stripe.
  H=bump.inputs['Height'].links[0].from_socket
  cavity=t.nodes.new('ShaderNodeMapRange');cavity.label='Low physical cork fissure cavity pigment';cavity.clamp=True;cavity.interpolation_type='SMOOTHERSTEP';cavity.inputs['From Min'].default_value=.18;cavity.inputs['From Max'].default_value=.43;cavity.inputs['To Min'].default_value=.74;cavity.inputs['To Max'].default_value=0.;t.links.new(H,cavity.inputs['Value'])
  mix=t.nodes.new('ShaderNodeMixRGB');mix.label='Dark mature mineralized fissures and raised cork';mix.blend_type='MIX';t.links.new(cavity.outputs['Result'],mix.inputs[0]);t.links.new(tint.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=srgb(cfg['dark'])
  oldlink=base.inputs[2].links[0];need(oldlink.from_node==tint,'exact prior age-tint relation');t.links.remove(oldlink);t.links.new(mix.outputs[0],base.inputs[2]);base.inputs[1].default_value=srgb(cfg['young'])
  # Macro relief now visibly resolves at original matched rays; younger
  # bark still attenuated by exact same tissue-age gate.
  bump.inputs['Distance'].default_value=cfg['bump']*(1. if i==0 else .68);strength.inputs[1].default_value=.92
  m.diffuse_color=srgb(cfg['base']);records.append({'role':i,'material':m.name,'new_bump_distance_m':float(bump.inputs['Distance'].default_value),'new_strength_max':float(strength.inputs[1].default_value),'image_nodes':len(tex)})
 need(hashes(wood)==static,'unchanged original bark chart and all physical geometry inputs')
 post=probe();need(pre==post,'actual graph age drivers and evaluated metric chart unchanged')
 scene.frame_set(1);bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.sweetgum.f506-visible-bark-material-v2-native-author','source_master_sha256':MASTER,'source_proof_sha256':a.source_proof_sha,'source_rgba_sha256':proof['rgba_sha256'],'actual_original_metric_attributes_sha256':static,'actual_pre_post_evaluated_chart_age_probe':post,'roles':records,'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==MASTER,'scope':'Material-only candidate. Actual independent reopen and same lens f506 optics required; root silhouette unchanged, no photorealism claim.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
