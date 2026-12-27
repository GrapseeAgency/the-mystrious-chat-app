"""Material-only candidate on explicitly author-and-stock-bound Ginkgo V3.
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
CACHE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
BARK='392aaab5e268dcc068efab3384ef5916785edb138fff62f3fd72892baaec0756'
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
 for n in ('author','static'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','static-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.static)==a.static_sha and sha(a.source_proof)==a.source_proof_sha and not a.output.exists()and not a.receipt.exists(),'exact new candidate source/outputs')
 ar=json.loads(a.author.read_text());st=json.loads(a.static.read_text());need(ar['native_master_sha256']==st['master_sha256']==a.master_sha and ar['edition']=='native-source-reconstruction-basal-roots-v3-ginkgo' and ar['exact_new_source_cache_sha256']==CACHE and st['actual_source_cache_sha256']==CACHE and st['actual_source_bark_cache_sha256']==BARK and st['scope']=='static' and st['species']=='ginkgo' and st['source_unchanged'],'exact actual author and independent Ginkgo V3 native stock')
 rgba,proof=atlas('ginkgo');published=json.loads(a.source_proof.read_text());need(proof==published,'fresh identical exact authored physical atlas')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False)
 scene=bpy.context.scene;wood=scene.objects['Original seed topology | anatomical rings and rooted flares'];need(len(wood.data.vertices)==529990 and len(wood.data.shape_keys.key_blocks)==20 and len(wood.data.materials)==4,'exact original stocked wood')
 attrs=('cambial_bark_axis_flow','cambial_bark_birth_age','living_bark_radial_metres','living_bark_axial_metres')
 def hashes(obj):
  out={}
  for n in attrs:
   x=obj.data.attributes[n];v=np.empty(len(x.data)*(3 if x.data_type=='FLOAT_VECTOR'else 1),np.float32);x.data.foreach_get('vector'if x.data_type=='FLOAT_VECTOR'else 'value',v);out[n]=digest(v)
  return out
 static=hashes(wood);need(static=={'cambial_bark_axis_flow':'4846ca1623baab07b984cd0f6ae78b40ca9593883c92b603dafdb83ec7296fb7','cambial_bark_birth_age':'718e7bdf05181483677aa0ab36bd01e9c35f5272e94661afae39f1050bb463fc','living_bark_radial_metres':'5f1c5a63dbe7172c623f886b3ee444e4d4e03805134b4643d4ce023bbf408883','living_bark_axial_metres':'7c7e0aab323425bfc859605ff87751a271455de72907a7090dbc4b6b73161e80'},'actual original exact curvilinear fields')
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
 pre=probe();old=bpy.data.images['Living longitudinal bark | ginkgo'];old.use_fake_user=True
 name='Visible age-specific stratified physical bark | ginkgo V4';need(name not in bpy.data.images,'fresh material atlas only')
 im=bpy.data.images.new(name,width=RES[0],height=RES[1],alpha=True,float_buffer=False);im.colorspace_settings.name='Non-Color';im.alpha_mode='STRAIGHT';im.pixels.foreach_set(rgba.astype(np.float32).reshape(-1)/255.);im.update();im.pack();need(im.packed_file is not None,'actual new packed physical bark')
 cfg=SPEC['ginkgo'];records=[]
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
 a.receipt.write_text(json.dumps({'schema':'anuxeve.ginkgo.visible-bark-material-v4-native-author','source_master_sha256':a.master_sha,'source_proof_sha256':a.source_proof_sha,'source_rgba_sha256':proof['rgba_sha256'],'actual_original_metric_attributes_sha256':static,'actual_pre_post_evaluated_chart_age_probe':post,'roles':records,'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==a.master_sha,'scope':'Material-only candidate. Actual independent reopen and same lens f506 optics required; root silhouette unchanged, no photorealism claim.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
