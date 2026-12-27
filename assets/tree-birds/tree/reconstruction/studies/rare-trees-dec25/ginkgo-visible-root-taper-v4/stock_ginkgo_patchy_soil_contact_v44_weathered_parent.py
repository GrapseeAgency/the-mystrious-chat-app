"""Independent actual native stock of Ginkgo V43 patchy age-dependent
soil contact material. Physical soil, mother repaired bark/age geometry,
optional physical cortex unchanged; all packed images/actual shader field.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
PROOF='95968404751d88af4127660c56db7c67fe1c8554f471d829c7500c706173a144'
ORIGINAL_SOIL='4c9ae827affb6054442a1b6626462917890a527244bbaa5467080ae95ce97fdd'
AGE='anuxeve_actual_ground_growth_age'
WOOD_AGE='anuxeve_actual_evaluated_wood_growth_age'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','parent-stock','source-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','parent-stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.parent_stock)==a.parent_stock_sha and sha(a.source_proof)==PROOF and not a.out.exists(),'exact actual candidate and full parent stock')
 ar=json.loads(a.author.read_text());parent=json.loads(a.parent_stock.read_text());proof=json.loads(a.source_proof.read_text());need(ar['schema']=='anuxeve.ginkgo.v44.patchy-root-soil-contact-evaluated-age-native-author'and ar['output_sha256']==a.master_sha and ar['source_parent_sha256']==parent['actual_master_sha256'] and ar['source_parent_stock_sha256']==a.parent_stock_sha and ar['source_unchanged'],'exact native soil authored lineage')
 cortex=parent['schema']=='anuxeve.ginkgo.physical-cortex-v52-independent-full-native-stock';need(cortex or (parent['schema'] in ('anuxeve.ginkgo.v42.evaluated-material-age-bark-independent-full-stock','anuxeve.ginkgo.v43.weathered-lamellar-bark-independent-full-stock') and parent['all_actual_evaluated_material_age_vertices_match_scene'] and parent['actual_failed_old_null_driver_replaced_with_verified_shader_field']),'actual previously full-stocked repaired material or cortex')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;soil=s.objects['Continuous textured near soil through far meadow'];wood=s.objects['Original seed topology | anatomical rings and rooted flares']
 need(len(soil.data.vertices)==13456 and len(soil.data.polygons)==13225 and len(soil.modifiers)==1,'same original physical soil and one pass-through modifier')
 v=np.empty(len(soil.data.vertices)*3,np.float32);soil.data.vertices.foreach_get('co',v);need(digest(v)==ORIGINAL_SOIL,'actual exact original physical soil coordinates')
 t=soil.modifiers[0].node_group;store=next(n for n in t.nodes if n.bl_idname=='GeometryNodeStoreNamedAttribute');need(store.data_type=='FLOAT'and store.domain=='POINT'and store.inputs['Name'].default_value==AGE,'actual named ground age field')
 val=next(x for x in store.inputs if x.name=='Value'and x.type=='VALUE'and x.enabled and not getattr(x,'is_unavailable',False));need(val.links[0].from_node.bl_idname=='NodeGroupInput'and val.links[0].from_socket.name=='Growth age'and store.inputs['Geometry'].links[0].from_node.bl_idname=='NodeGroupInput'and store.outputs['Geometry'].links[0].to_node.bl_idname=='NodeGroupOutput','actual geometry pass-through and age field')
 mat=soil.data.materials[0];nt=mat.node_tree;a0=next(n for n in nt.nodes if n.label=='Actual evaluated ground growth age field');need(a0.bl_idname=='ShaderNodeAttribute'and a0.attribute_type=='GEOMETRY'and a0.attribute_name==AGE,'actual shader reads evaluated ground age')
 maps=[n for n in nt.nodes if n.label in ('Smooth actual contact mask age interpolation','Early root contact remains natural soil')];need(len(maps)==5 and all(n.inputs['Value'].links[0].from_node==a0 for n in maps),'actual all age contact transitions use verified evaluated field, no material drivers')
 tex=[n for n in nt.nodes if n.label=='Actual age-specific irregular soil moisture/organic pigment'];need(len(tex)==5,'actual five packed age-specific soil contact textures')
 image_hashes=[]
 for n,r in zip(tex,proof['texture_key_dates']):
  im=n.image;need(im.packed_file and tuple(im.size)==(512,512)and im.colorspace_settings.name=='Non-Color','actual packed ground contact source')
  g=np.empty(512*512*4,np.float32);im.pixels.foreach_get(g);h=digest(np.rint(np.clip(g,0,1)*255).astype(np.uint8));need(h==r['rgba_sha256'],'actual exact root-contact raster source');image_hashes.append(h)
 frames=[];prior=parent['actual_native_evaluated_frames']if cortex else parent['actual_native_evaluated_geometry_and_age_frames']
 for r in prior:
  f=r['frame'];s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();e=soil.evaluated_get(d);w=wood.evaluated_get(d);m=e.to_mesh();wm=w.to_mesh()
  try:
   v=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',v);need(digest(v)==ORIGINAL_SOIL,'actual evaluated physical soil unchanged')
   g=np.empty(len(m.vertices),np.float32);m.attributes[AGE].data.foreach_get('value',g);age=float(s['Growth age']);need(len(g)==13456 and np.max(np.abs(g-age))<.00002,'every actual ground evaluated age equals scene')
   wv=np.empty(len(wm.vertices)*3,np.float32);wm.vertices.foreach_get('co',wv);need(digest(wv)==(r['actual_source_mother_geometry_sha256']if cortex else r['actual_evaluated_root_geometry_sha256']),'actual original native repaired mother geometry unchanged')
   wa=np.empty(len(wm.vertices),np.float32);wm.attributes[WOOD_AGE].data.foreach_get('value',wa);need(len(wa)==529990 and np.max(np.abs(wa-age))<.00002,'actual repaired mother shader age retained')
   row={'frame':f,'actual_ground_age_sha256':digest(g),'actual_ground_position_sha256':digest(v),'actual_mother_geometry_sha256':digest(wv),'actual_scene_age':age}
   if cortex:
    o=s.objects['Living outer cork | 264 mature trunk and root physical lamellae'];ev=o.evaluated_get(d);ome=ev.to_mesh()
    try:
     v=np.empty(len(ome.vertices)*3,np.float32);ome.vertices.foreach_get('co',v);need(digest(v)==r['actual_evaluated_cortex_positions_sha256'],'actual optional physical cortex geometry unchanged');x=np.empty(len(ome.vertices),np.float32);ome.attributes[WOOD_AGE].data.foreach_get('value',x);need(np.max(np.abs(x-age))<.00002,'actual optional cortex age retained');row['actual_cortex_geometry_sha256']=digest(v)
    finally:ev.to_mesh_clear()
   frames.append(row)
  finally:e.to_mesh_clear();w.to_mesh_clear()
 need(sha(a.master)==a.master_sha,'actual new source unchanged')
 a.out.write_text(json.dumps({'schema':'anuxeve.ginkgo.v44.patchy-root-soil-contact-independent-full-stock','actual_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_parent_stock_sha256':a.parent_stock_sha,'actual_original_physical_soil_unchanged':True,'actual_parent_mother_geometry_and_age_unchanged':True,'actual_ground_shader_age_attribute_verified':True,'actual_packed_contact_raster_sha256s':image_hashes,'actual_native_evaluated_frames':frames,'source_unchanged':True,'scope':'Actual independent native soil pigment/age field and original geometry readback. Same-ray optics and artistic acceptance separate.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
