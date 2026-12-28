from pathlib import Path
import hashlib,json,math
import numpy as np
from native_age_specific_strata_from_exact_fields_v50 import helpers,E
def H(x):return hashlib.sha256(x).hexdigest()
def install(bpy,S,D):
 old=D.materials['V66 actual aged living cortex mineral grain'];old.use_fake_user=True;m=old.copy();m.name='V707 coherent adherent weathered cortex remnant optical material';g=m.node_tree;P=next(n for n in g.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled');assert len([n for n in g.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'])==1
 im0,im1,grain=[D.images[n]for n in (E.ATLAS_NAME,E.ATLAS_2,'V66 actual old source mineral grain texture')]
 for im,h in [(im0,'34e7a24df9dcea06f5cd0b06d3796ba956dfd66f08a467de453b73468fad69ef'),(im1,'9e84c378a64885e67ce93522f3b644759ebae15e165df3489739b6dcabae64ae'),(grain,'400decb19151060125750387d0ba5361beca26d19af5bf4f63435e1b6c0277dc')]:
  assert im.packed_file and im.colorspace_settings.name=='Non-Color';v=np.empty(len(im.pixels),'f4');im.pixels.foreach_get(v);assert H(np.rint(np.clip(v,0.,1.)*255).astype('u1').tobytes())==h
 color=P.inputs['Base Color'].links[0].from_node;assert color.bl_idname=='ShaderNodeMixRGB'and color.blend_type=='MIX';ramp=color.inputs[2].links[0].from_node;assert ramp.bl_idname=='ShaderNodeValToRGB'and ramp.label=='Actual older source mineral oxide, no fresh green override'
 oldcov=color.inputs[0].links[0].from_socket;rough=P.inputs['Roughness'].links[0].from_node;assert rough.bl_idname=='ShaderNodeMath'and rough.operation=='MINIMUM';add=rough.inputs[1].links[0].from_node;assert add.operation=='ADD';rm=add.inputs[1].links[0].from_node;assert rm.operation=='MULTIPLY'and abs(rm.inputs[1].default_value-.20)<1e-6
 b=P.inputs['Normal'].links[0].from_node;assert b.bl_idname=='ShaderNodeBump'and b.label=='V66 true source metric older grain local optical relief'and abs(b.inputs['Distance'].default_value-.0018)<1e-6;bm=b.inputs['Strength'].links[0].from_node;assert bm.operation=='MULTIPLY'and abs(bm.inputs[1].default_value-.82)<1e-6
 fine=b.inputs['Normal'].links[0].from_node;coarse=fine.inputs['Normal'].links[0].from_node;assert fine.bl_idname==coarse.bl_idname=='ShaderNodeBump'and abs(fine.inputs['Distance'].default_value-.0018)<1e-6 and abs(coarse.inputs['Distance'].default_value-.0058)<1e-6
 receivers=[l.to_socket for l in oldcov.links];assert len(receivers)==3 and {s.as_pointer()for s in receivers}=={s.as_pointer()for s in (color.inputs[0],rm.inputs[0],bm.inputs[0])};assert all(s.links[0].from_socket==oldcov for s in receivers)
 driver_paths={f.data_path:f for f in g.animation_data.drivers};vals=[n for n in g.nodes if n.bl_idname=='ShaderNodeValue']
 def val(expr):
  z=[n for n in vals if n.outputs[0].path_from_id('default_value')in driver_paths and driver_paths[n.outputs[0].path_from_id('default_value')].driver.expression==expr];assert len(z)==1 and driver_paths[z[0].outputs[0].path_from_id('default_value')].driver.is_simple_expression;return z[0].outputs[0]
 day=val('d/365+1');age=val('min(1,max(0,(a-7.5)/4.5))');mn,mix,sm,stretch,noise,tex,attr=helpers(g);uv=next(n for n in g.nodes if n.bl_idname=='ShaderNodeUVMap'and n.uv_map==E.UV_NAME).outputs['UV']
 cohorts=[]
 for im in (im0,im1):
  a,b0,_,_=tex(im,uv,'Closest');phase=mn('DIVIDE',mn('ARCTAN2',mn('SUBTRACT',mn('MULTIPLY',b0,2.),1.),mn('SUBTRACT',mn('MULTIPLY',a,2.),1.)),math.tau);cohorts.append(sm(mn('FRACT',mn('ADD',phase,day)),.34,.75))
 _,_,w,_=tex(im0,uv,'Linear');f=mn('ADD',mn('MULTIPLY',.94,sm(w,.43,.57)),mn('MULTIPLY',.06,w));oldmask=mn('ADD',mn('MULTIPLY',cohorts[0],mn('SUBTRACT',1.,f)),mn('MULTIPLY',cohorts[1],f));dry,_,_,patch=tex(grain,uv,'Linear')
 retention=mn('MULTIPLY',mn('ADD',.12,mn('MULTIPLY',.80,sm(patch,.16,.72))),mn('ADD',.70,mn('MULTIPLY',.30,sm(dry,.30,.76))))
 h=attr('Replayed source actual local grade height');gate=mn('MULTIPLY',sm(h,.12,.35),sm(age,0.,1.));cov=mn('MINIMUM',.92,mn('MULTIPLY',gate,mn('MULTIPLY',oldmask,retention)));cov.node.label='V707 coherent old remnant area coverage, original cohort clocks'
 for s in receivers:g.links.new(cov,s)
 coarse.inputs['Distance'].default_value=.00085;fine.inputs['Distance'].default_value=.00035;b.inputs['Distance'].default_value=.00060;bm.inputs[1].default_value=.65
 seen=set();changed=[]
 for o in S.objects:
  if o.type!='MESH'or o.data.name in seen:continue
  seen.add(o.data.name)
  for j,s in enumerate(o.data.materials):
   if s==old:
    assert o.data.attributes.get('Replayed source actual local grade height')is not None;o.data.materials[j]=m;changed.append((o.data.name,j))
 assert changed and D.objects['Wood continuous bole · shared annual rings'].data.materials[0]==m and old.use_fake_user
 return {'scope':'Source-only coherent dry cortex optical coverage and reduced shader microrelief; no measured reflectance, geometry, native stock, or artistic claim','original_material_archived':old.name,'new_material':m.name,'old_coverage_consumers_replaced':3,'actual_literal_texture_hashes_unchanged':True,'actual_old_source_palette_unchanged':True,'actual_age_phase_drivers_unchanged':True,'new_coarse_fine_old_optical_bump_m':[.00085,.00035,.00060],'new_remnant_max_coverage':.92,'changed_living_material_slots':changed,'native_or_art_accepted':False}
