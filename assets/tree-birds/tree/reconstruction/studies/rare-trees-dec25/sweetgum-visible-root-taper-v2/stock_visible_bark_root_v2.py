"""Independent cold native reopen exact material-only and/or root-V2
candidate stock. No source modification or render."""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def need(ok,msg):
 if not ok:raise RuntimeError(msg)
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','baseline-static','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.baseline_static)=='db0bc2b52dd5ef64b04aeba7a34c4f7db55489a1d45c2fceb5537a138f4090b1'and not a.out.exists(),'exact native candidate, author and original source stock')
 o=json.loads(a.author.read_text());base=json.loads(a.baseline_static.read_text())['actual_static_source_stock'];need(o['output_sha256']==a.master_sha,'actual author-to-readback master')
 root=o['schema']=='anuxeve.sweetgum.visible-root-taper-v2-native-author';need(root or o['schema']=='anuxeve.sweetgum.f506-visible-bark-material-v2-native-author','only known V2 candidate')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;w=s.objects['Original seed topology | anatomical rings and rooted flares'];m=w.data;need(len(m.vertices)==290461 and len(m.shape_keys.key_blocks)==20,'original native topology and clock keys')
 keys=o['actual_native_shape_keys']if root else base['actual_20_native_shape_keys'];rows=[]
 for k,q in zip(m.shape_keys.key_blocks,keys):
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);h=digest(v);need(h==q['sha256'],'exact candidate actual 20 shape-key readback');rows.append(h)
 # Original actual indexed topology and material assignments independently re-read.
 off=np.empty(len(m.polygons),np.int32);cnt=np.empty_like(off);m.polygons.foreach_get('loop_start',off);m.polygons.foreach_get('loop_total',cnt);offset=np.r_[off,off[-1]+cnt[-1]].astype(np.int32)
 flat=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',flat);roles=np.empty_like(off);m.polygons.foreach_get('material_index',roles)
 for v,n in ((offset,'actual_native_face_offsets_sha256'),(flat,'actual_native_face_indices_sha256'),(roles,'actual_native_face_roles_sha256')):need(digest(v)==base[n],'unchanged actual original native topology '+n)
 names={'Flow.f32le':'cambial_bark_axis_flow','Birth.f32le':'cambial_bark_birth_age','Radial.f32le':'living_bark_radial_metres','Axial.f32le':'living_bark_axial_metres'};chart={}
 for n,k in names.items():
  at=m.attributes[k];prop='vector'if at.data_type=='FLOAT_VECTOR'else'value';v=np.empty(len(at.data)*(3 if prop=='vector'else 1),np.float32);at.data.foreach_get(prop,v);h=digest(v)
  expected=o['actual_native_chart_source']['actual_charts'][n]['new_sha256']if root else base['actual_native_metric_bark_fields'][k]['sha256'];need(h==expected,'exact candidate native retained chart '+k);chart[k]=h
 mats=[]
 for i in (0,1):
  nt=m.materials[i].node_tree;tex=[n for n in nt.nodes if n.bl_idname=='ShaderNodeTexImage'];need(len(tex)==3 and all(x.image==tex[0].image for x in tex),'actual curvilinear physical image nodes')
  im=tex[0].image;need(im.packed_file is not None and tuple(im.size)==(640,1152)and im.colorspace_settings.name=='Non-Color','actual packed material source')
  v=np.empty(640*1152*4,np.float32);im.pixels.foreach_get(v);h=digest(np.rint(np.clip(v,0,1)*255).astype(np.uint8))
  need(h in ('5a4bc67cb99898c2d8d957ba0a7ed257c023b8214d2e306410242b82766254bf','bfeb47eb23c665bbb4ed547e762d1fa649fe1b5b4fb96c984ff157cd7832617f'),'exact baseline or corrected V2 packed atlas')
  if not root:need(h==o['source_rgba_sha256'],'exact requested V2 material')
  bump=next(n for n in nt.nodes if n.label=='Physical longitudinal fissure and ridge height');mats.append({'role':i,'image_sha256':h,'image':im.name,'bump_distance':float(bump.inputs['Distance'].default_value)})
 need(mats[0]['image_sha256']==mats[1]['image_sha256'],'same actual native source texture')
 frames=[]
 for f in (82,506):
  s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();e=w.evaluated_get(d);mesh=e.to_mesh()
  try:
   need(len(mesh.vertices)==290461,'actual eval native key topology')
   for k,h in chart.items():
    at=mesh.attributes[k];prop='vector'if at.data_type=='FLOAT_VECTOR'else'value';v=np.empty(len(at.data)*(3 if prop=='vector'else 1),np.float32);at.data.foreach_get(prop,v);need(digest(v)==h,'actual evaluated chart retained')
  finally:e.to_mesh_clear()
  age=float(s['Growth age']);drivers=[float(next(n for n in m.materials[i].node_tree.nodes if n.label=='Actual original woody tissue age').outputs[0].default_value)for i in (0,1)]
  need(all(abs(q-age)<.00002 for q in drivers),'actual age driver matches scene')
  frames.append({'frame':f,'actual_growth_age':age,'actual_shader_driver_values':drivers})
 need(sha(a.master)==a.master_sha,'native stock source unchanged')
 a.out.write_text(json.dumps({'schema':'anuxeve.sweetgum.visible-bark-root-v2-independent-native-stock','actual_native_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_shape_key_sha256s':rows,'actual_native_metric_charts':chart,'actual_native_materials':mats,'actual_native_eval_frames':frames,'actual_original_topology_and_roles_unchanged':True,'source_unchanged':True,'scope':'Independent cold native source and material readback, no optical acceptance.'},indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
