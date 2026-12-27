"""Root-contact pigment material-only candidate on exact actual Ginkgo
root V4.1. No soil height, root geometry or clock alteration. Native author.
"""
import sys
sys.dont_write_bytecode=True
import argparse,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from ginkgo_patchy_soil_contact_source import generate,RES,WIDTH,DATES,AUDIT,sha,digest,need
def srgb(c):
 def f(x):x=x/255.;return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
 return (*map(f,c),1.)
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','stock','cache','stage','audit','source-proof','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha','source-proof-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
 need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.stock)==a.stock_sha and sha(a.audit)==AUDIT and sha(a.source_proof)==a.source_proof_sha and not a.output.exists()and not a.receipt.exists(),'exact actual source and explicit new candidate')
 ar=json.loads(a.author.read_text());st=json.loads(a.stock.read_text());need(ar['output_sha256']==st['actual_master_sha256']==a.master_sha and st['actual_author_sha256']==a.author_sha and st['source_unchanged'] and ((ar['schema']=='anuxeve.ginkgo.v43.weathered-lamellar-bark-native-author'and st['schema']=='anuxeve.ginkgo.v43.weathered-lamellar-bark-independent-full-stock'and st['all_actual_evaluated_material_age_vertices_match_scene']and st['actual_failed_old_null_driver_replaced_with_verified_shader_field'])or(ar['schema']=='anuxeve.ginkgo.v42.evaluated-material-age-bark-native-author'and st['schema']=='anuxeve.ginkgo.v42.evaluated-material-age-bark-independent-full-stock'and st['all_actual_evaluated_material_age_vertices_match_scene'])or(ar['schema']=='anuxeve.ginkgo.physical-cortex-v52-native-author'and st['schema']=='anuxeve.ginkgo.physical-cortex-v52-independent-full-native-stock'and st['actual_original_mother_bark_age_and_geometry_retained'])),'exact actual independently stocked repaired material or physical cortex')
 need(sha(a.stage/'botanical_nodes.py')=='c96dc43a3639a5c87a79cb49212adb1eec776b8288ca36c549ee0d2e80e9d937','exact original native GN field builder');sys.path.insert(0,str(a.stage));from botanical_nodes import G,AGE
 images,source=generate(a.cache,a.audit);need(source==json.loads(a.source_proof.read_text()),'actual exact independently regenerated organic contact masks')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;w=s.objects['Original seed topology | anatomical rings and rooted flares']
 key=w.data.shape_keys.key_blocks[-1];v=np.empty(len(key.data)*3,np.float32);key.data.foreach_get('co',v);need(digest(v)==source['texture_key_dates'][-1]['actual_root_source_shape_sha256'],'exact actual mature tapered root shape')
 soil=s.objects['Continuous textured near soil through far meadow'];need(len(soil.data.vertices)==13456 and len(soil.data.polygons)==13225 and np.array_equal(np.asarray(soil.matrix_world,float),np.eye(4)),'exact original unchanged actual soil')
 xyz=np.empty(len(soil.data.vertices)*3,np.float32);soil.data.vertices.foreach_get('co',xyz);need(digest(xyz)=='4c9ae827affb6054442a1b6626462917890a527244bbaa5467080ae95ce97fdd','original exact physical soil positions')
 need(len(soil.modifiers)==0,'original ground has no geometry modifiers')
 gg=G('Actual evaluated growth age | soil contact',True);store=gg.node('GeometryNodeStoreNamedAttribute');store.data_type='FLOAT';store.domain='POINT';store.inputs['Name'].default_value='anuxeve_actual_ground_growth_age';gg.set(store.inputs['Geometry'],gg.a.outputs['Geometry']);val=next(x for x in store.inputs if x.name=='Value'and x.type=='VALUE'and x.enabled and not getattr(x,'is_unavailable',False));gg.set(val,gg.a.outputs[AGE]);gg.finish(soil,s,store.outputs['Geometry'])
 mat=soil.data.materials[0];nt=mat.node_tree;p0=next(n for n in nt.nodes if n.bl_idname=='ShaderNodeBsdfPrincipled');coord=next(n for n in nt.nodes if n.bl_idname=='ShaderNodeTexCoord')
 def node(t,label):n=nt.nodes.new(t);n.label=label;return n
 def bind(s,v):
  if isinstance(v,bpy.types.NodeSocket):nt.links.new(v,s)
  else:s.default_value=v
 def M(op,x,y,label):
  n=node('ShaderNodeMath',label);n.operation=op;bind(n.inputs[0],x);bind(n.inputs[1],y);return n.outputs[0]
 def mix(f,a,b,label):
  n=node('ShaderNodeMixRGB',label);n.blend_type='MIX';bind(n.inputs[0],f);bind(n.inputs[1],a);bind(n.inputs[2],b);return n.outputs[0]
 age=node('ShaderNodeAttribute','Actual evaluated ground growth age field');age.attribute_name='anuxeve_actual_ground_growth_age';age.attribute_type='GEOMETRY'
 def age_map(lo,hi,label):
  n=node('ShaderNodeMapRange',label);n.clamp=True;n.interpolation_type='SMOOTHERSTEP';n.inputs['From Min'].default_value=lo;n.inputs['From Max'].default_value=hi;nt.links.new(age.outputs['Fac'],n.inputs['Value']);return n.outputs['Result']
 scale=node('ShaderNodeVectorMath','Actual 3.4m original soil contact mapping');scale.operation='SCALE';bind(scale.inputs[0],coord.outputs['Object']);scale.inputs['Scale'].default_value=1./WIDTH
 pos=node('ShaderNodeVectorMath','Root source near-soil texture coordinates');pos.operation='ADD';bind(pos.inputs[0],scale.outputs[0]);pos.inputs[1].default_value=(.5,.5,0.)
 tex=[]
 for i,(age,im0)in enumerate(zip(DATES,images)):
  name=f'Ginkgo V4.1 actual root soil contact | {age:.3f}';need(name not in bpy.data.images,'fresh exact source contact texture')
  im=bpy.data.images.new(name,width=RES,height=RES,alpha=True,float_buffer=False);im.colorspace_settings.name='Non-Color';im.pixels.foreach_set(im0.astype(np.float32).reshape(-1)/255.);im.update();im.pack()
  n=node('ShaderNodeTexImage','Actual age-specific irregular soil moisture/organic pigment');n.image=im;n.extension='CLIP';n.interpolation='Linear';bind(n.inputs['Vector'],pos.outputs[0]);tex.append(n.outputs['Color'])
 # Smooth crossfade between exact source age masks, no temporal pop.
 # Every adjacent pair gets an explicit continuous scene age transition;
 # nested blending ensures only one adjacent pair is active at a time.
 color=tex[0]
 for k in range(1,len(DATES)):
  a0=DATES[k-1];b0=DATES[k];color=mix(age_map(a0,b0,'Smooth actual contact mask age interpolation'),color,tex[k],'Physical-root soil contact age blend')
 sep=node('ShaderNodeSeparateColor','Contact pigment, moss fleck, granular substrate');sep.mode='RGB';bind(sep.inputs['Color'],color)
 contact=M('MULTIPLY',sep.outputs['Red'],age_map(.26,.43,'Early root contact remains natural soil'),'Exact root-contact pigment opacity')
 # Contact regions are actual darker organic/damp soil, plus subdued moss
 # flecks. Not a pure dark shadow painted around the entire trunk circumference.
 wet=mix(sep.outputs['Green'],srgb((82,72,52)),srgb((98,113,66)),'Moist organic soil and discontinuous moss')
 old=p0.inputs['Base Color'].links[0];base=old.from_socket;nt.links.remove(old);bind(p0.inputs['Base Color'],mix(M('MULTIPLY',contact,.82,'Patch-only contact mix'),base,wet,'Actual irregular damp soil contact pigment'))
 # Fine physical normal variation in local organic soil, retaining pre-existing
 # whole-meadow material relief and distant haze.
 noise=node('ShaderNodeTexNoise','Fine granular organic contact soil');bind(noise.inputs['Vector'],coord.outputs['Object']);noise.inputs['Scale'].default_value=156.;noise.inputs['Detail'].default_value=2.;noise.inputs['Roughness'].default_value=.65
 old=p0.inputs['Normal'].links[0];normal=old.from_socket;nt.links.remove(old);b=node('ShaderNodeBump','Fine local patch grain above existing soil normal');b.inputs['Distance'].default_value=.003;bind(b.inputs['Strength'],M('MULTIPLY',contact,.28,'Organic patch micro-relief only'));bind(b.inputs['Height'],noise.outputs['Fac']);bind(b.inputs['Normal'],normal);bind(p0.inputs['Normal'],b.outputs['Normal'])
 out=np.empty_like(xyz);soil.data.vertices.foreach_get('co',out);need(np.array_equal(xyz,out),'actual physical terrain unchanged')
 ageprobe=[]
 for f in (1,82,506,615):
  s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();e=soil.evaluated_get(d);m=e.to_mesh()
  try:
   v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);need(digest(v)==digest(xyz),'actual evaluated original physical soil unchanged');at=m.attributes['anuxeve_actual_ground_growth_age'];g=np.empty(len(at.data),np.float32);at.data.foreach_get('value',g);need(len(g)==13456 and np.max(np.abs(g-float(s['Growth age'])))<.00002,'actual every soil evaluated material age value equals scene');ageprobe.append({'frame':f,'actual_age':float(s['Growth age']),'actual_ground_age_sha256':digest(g),'actual_unchanged_soil_positions_sha256':digest(v)})
  finally:e.to_mesh_clear()
 s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.ginkgo.v44.patchy-root-soil-contact-evaluated-age-native-author','source_parent_sha256':a.master_sha,'source_parent_author_sha256':a.author_sha,'source_parent_stock_sha256':a.stock_sha,'source_proof_sha256':a.source_proof_sha,'actual_original_soil_position_sha256':digest(out),'packed_contact_rasters':source['texture_key_dates'],'actual_ground_eval_age_and_positions':ageprobe,'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==a.master_sha,'scope':'Native material candidate only; original physical soil and roots/clock unchanged. Actual independent native/optics pending.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
