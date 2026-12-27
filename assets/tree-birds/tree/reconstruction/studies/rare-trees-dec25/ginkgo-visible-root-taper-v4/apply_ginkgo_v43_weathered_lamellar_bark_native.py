"""Distinct weathered Ginkgo V43 art material on actual independently
full-stocked repaired V42 age-field source. Preserve material age path and all
root/geometry/clock; soften overstrong charcoal vertical ridges observed f506.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
MASTER='f9599aa118c9b3b1c010841bd5ed3116d3790e0ec5ecec9edce48c3a773201c7'
AUTHOR='2f7b5b1e2bd22d24b3d3fae8f60fdf4e1261546e4c9b1cc2827f97261b1a2c04'
STOCK='d5f554fd6cda72587d006bb944e00f50ee8831dfd857b84c85bbdc7a9537e316'
RAW='4c966dd58cc81ae8d4ab38b5e251a15d6b6fbb3c351b20e3ba8d94b2a37036f1'
OLD='5ece9a3d0d28f63987f32c7591b942cc08c8f61006527cac531060604ab32ece'
AGE='anuxeve_actual_evaluated_wood_growth_age'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def srgb(c):
 def f(x):x=x/255.;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return (*map(f,c),1.)
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','stock','atlas-proof','atlas-raw','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--atlas-proof-sha',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(sha(a.master)==MASTER and sha(a.author)==AUTHOR and sha(a.stock)==STOCK and sha(a.atlas_proof)==a.atlas_proof_sha and sha(a.atlas_raw)==RAW and not a.output.exists()and not a.receipt.exists(),'actual exact full-stocked repaired material parent and fresh candidate')
 st=json.loads(a.stock.read_bytes());ar=json.loads(a.author.read_bytes());ap=json.loads(a.atlas_proof.read_bytes());need(st['actual_master_sha256']==ar['output_sha256']==MASTER and st['actual_author_sha256']==AUTHOR and st['all_actual_evaluated_material_age_vertices_match_scene']and st['actual_failed_old_null_driver_replaced_with_verified_shader_field']and st['source_unchanged']and ap['rgba_sha256']==RAW,'actual full repaired material parent gate and weathered source texture')
 rgba=np.fromfile(a.atlas_raw,dtype=np.uint8).reshape(1152,640,4)
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;wood=s.objects['Original seed topology | anatomical rings and rooted flares']
 old=bpy.data.images['Visible real stratified cortex | Ginkgo V42 evaluated age'];v=np.empty(640*1152*4,np.float32);old.pixels.foreach_get(v);need(digest(np.rint(np.clip(v,0,1)*255).astype(np.uint8))==OLD,'exact actual prior material packed source');old.use_fake_user=True
 name='Ginkgo V43 weathered interrupted lamellar cortex';im=bpy.data.images.new(name,width=640,height=1152,alpha=True,float_buffer=False);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(rgba.astype(np.float32).reshape(-1)/255.);im.update();im.pack()
 roles=[]
 for role in (0,1):
  mat=wood.data.materials[role];nt=mat.node_tree
  def label(n):
   w=[x for x in nt.nodes if x.label==n];need(len(w)==1,'exact actual editable V42 material node '+n);return w[0]
  a0=label('Actual evaluated native material age field');sub=label('Individual actual living wood age');need(a0.attribute_name==AGE and sub.inputs[0].links[0].from_node==a0,'actual corrected age field unchanged')
  tex=[n for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage'];need(len(tex)==3 and all(n.image==old for n in tex),'actual original repaired atlas nodes')
  for n in tex:n.image=im
  tint=label('Real subtle longitudinal weathered cortex');base=label('Natural age-dependent quiet wood colour');bump=label('Physical longitudinal fissure and ridge height');strength=label('Real age-dependent physical relief');cm=label('Broad physical 4mm-visible pigment contrast');cavity=label('Low physical ginkgo cork fissure cavity pigment');mix=label('Weathered mature ginkgo relief pigment')
  tint.inputs[1].default_value=srgb((93,84,73));tint.inputs[2].default_value=srgb((145,133,115));cm.inputs['From Min'].default_value=.16;cm.inputs['From Max'].default_value=.84;cavity.inputs['From Min'].default_value=.19;cavity.inputs['From Max'].default_value=.40;cavity.inputs['To Min'].default_value=.28;mix.inputs[2].default_value=srgb((77,68,56));base.inputs[1].default_value=srgb((142,132,118));bump.inputs['Distance'].default_value=.0075*(1. if role==0 else .68);strength.inputs[1].default_value=.72;mat.diffuse_color=srgb((113,103,88))
  roles.append({'role':role,'actual_age_field':AGE,'bump_distance_m':float(bump.inputs['Distance'].default_value),'strength_max':float(strength.inputs[1].default_value),'atlas_rgba_sha256':RAW})
 probes=[]
 for r in st['actual_native_evaluated_geometry_and_age_frames']:
  f=r['frame'];s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();o=wood.evaluated_get(d);me=o.to_mesh()
  try:
   x=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',x);need(digest(x)==r['actual_evaluated_root_geometry_sha256'],'actual original root geometry unchanged')
   v=np.empty(len(me.vertices),np.float32);me.attributes[AGE].data.foreach_get('value',v);need(digest(v)==r['actual_shader_age_attribute_sha256']and np.max(np.abs(v-float(s['Growth age'])))<.00002,'actual repaired evaluated age unchanged');probes.append(r)
  finally:o.to_mesh_clear()
 s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.ginkgo.v43.weathered-lamellar-bark-native-author','source_parent_sha256':MASTER,'source_parent_author_sha256':AUTHOR,'source_parent_full_stock_sha256':STOCK,'source_atlas_proof_sha256':a.atlas_proof_sha,'source_rgba_sha256':RAW,'actual_preserved_v42_root_geometry_and_age_frames':probes,'actual_material_roles':roles,'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==MASTER,'scope':'Actual material-only artist correction after observed overstrong V42 grooves; same repaired root geometry and per-vertex age field. Independent full native stock and same-ray optics pending.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
