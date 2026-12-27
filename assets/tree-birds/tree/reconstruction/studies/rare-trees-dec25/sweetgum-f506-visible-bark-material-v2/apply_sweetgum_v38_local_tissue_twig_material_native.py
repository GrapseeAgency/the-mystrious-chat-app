"""Actual role2-only local tissue Sweetgum fine twig material candidate
on exact full-stocked V34 physical bark/soil, no other material or geometry
change. User species-specific tip correction. No native launch here."""
import argparse,json,sys,hashlib
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sweetgum_v38_local_tissue_red_brown_lenticelled_twig_material import build,AGE,BIRTH,REST,FLOW,NAME
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def digest(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def role_ids(m,role):
 off=np.empty(len(m.polygons),np.int32);ct=np.empty_like(off);rr=np.empty_like(off);m.polygons.foreach_get('loop_start',off);m.polygons.foreach_get('loop_total',ct);m.polygons.foreach_get('material_index',rr);flat=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',flat);ids=np.unique(flat[np.repeat(rr==role,ct)]);return ids
def keys(o):
 out=[]
 for k in o.data.shape_keys.key_blocks:
  v=np.empty(len(k.data)*3,np.float32);k.data.foreach_get('co',v);out.append(digest(v))
 return out
def eval_obj(o,attr,s):
 import bpy
 d=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(d);me=e.to_mesh()
 try:
  v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);g=np.empty(len(me.vertices),np.float32);me.attributes[attr].data.foreach_get('value',g);need(np.max(np.abs(g-float(s['Growth age'])))<.00002,'actual native scene-clock evaluated age')
  return digest(v),digest(g)
 finally:e.to_mesh_clear()
def fine_probe(wood,ids,s):
 import bpy
 d=bpy.context.evaluated_depsgraph_get();e=wood.evaluated_get(d);m=e.to_mesh()
 try:
  age=np.empty(len(m.vertices),np.float32);birth=np.empty_like(age);m.attributes[AGE].data.foreach_get('value',age);m.attributes[BIRTH].data.foreach_get('value',birth);need(np.max(np.abs(age-float(s['Growth age'])))<.00002 and np.isfinite(birth).all(),'actual original source age and individual birth fields');local=np.maximum(0.,age[ids]-birth[ids]);return {'actual_role2_local_tissue_age_min_max':[float(local.min()),float(local.max())],'actual_role2_local_tissue_age_quantiles':np.quantile(local,[.1,.5,.9]).tolist(),'actual_role2_local_tissue_age_below_035':int((local<.035).sum()),'actual_role2_local_tissue_age_above_29':int((local>.29).sum()),'actual_role2_local_tissue_age_sha256':digest(local),'actual_role2_actual_evaluated_growth_age_sha256':digest(age),'actual_role2_source_birth_age_sha256':digest(birth)}
 finally:e.to_mesh_clear()
def parent_frame(s,wood,cork,soil,ids,frame,stock,rounded):
 import bpy
 s.frame_set(frame);bpy.context.view_layer.update();r=next(x for x in stock['actual_native_evaluated_frames']if x['frame']==frame);q=next(x for x in rounded['actual_native_evaluated_geometry_and_age_frames']if x['frame']==frame);g=next(x for x in stock['actual_integrated_soil_native_frames']if x['frame']==frame);w,wa=eval_obj(wood,AGE,s);c,ca=eval_obj(cork,AGE,s);z,za=eval_obj(soil,'anuxeve_actual_ground_growth_age',s)
 need(w==r['actual_source_mother_geometry_sha256']==q['actual_evaluated_root_geometry_sha256']and wa==q['actual_shader_age_attribute_sha256']and c==r['actual_evaluated_cortex_positions_sha256']and z==g['actual_soil_geometry_sha256']and za==g['actual_soil_age_sha256'],'actual full parent mother/cortex/soil native frame unchanged')
 return {'frame':frame,'actual_mother_geometry_sha256':w,'actual_mother_age_sha256':wa,'actual_physical_cork_geometry_sha256':c,'actual_physical_cork_age_sha256':ca,'actual_physical_soil_geometry_sha256':z,'actual_physical_soil_age_sha256':za,**fine_probe(wood,ids,s)}
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','stock','rounded-stock','diagnostic','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha','rounded-stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(not a.output.exists()and not a.receipt.exists(),'fresh exact fine twig material candidate')
 for f,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.stock,a.stock_sha),(a.rounded_stock,a.rounded_stock_sha),(a.diagnostic,'b40f132c9164a1670ec8725f4dfee111773dc7b3d6b20d7540c2630dfffa46de')):need(sha(f)==h,'exact actual parent and diagnosis')
 ar=json.loads(a.author.read_text());st=json.loads(a.stock.read_text());rs=json.loads(a.rounded_stock.read_text());di=json.loads(a.diagnostic.read_text());need(ar['schema']=='anuxeve.sweetgum.v34.integrated-cork-soil-native-author'and st['schema']=='anuxeve.sweetgum.v34.integrated-cork-soil-independent-full-native-stock'and ar['output_sha256']==st['actual_master_sha256']==a.master_sha==di['actual_native_master_sha256']and st['actual_author_sha256']==a.author_sha and st['actual_parent_v22_stock_sha256']==a.rounded_stock_sha and st['actual_parent_v22_master_sha256']==rs['actual_master_sha256']and st['source_unchanged']and st['actual_original_mother_bark_age_and_geometry_retained']and rs['all_actual_evaluated_material_age_vertices_match_scene'],'actual exact independent fully stocked physical V34 mother/cork/soil and prior role2 raw valid driver')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;o=s.objects['Original seed topology | anatomical rings and rooted flares'];c=s.objects['Living outer cork | 214 mature trunk and root physical lamellae'];g=s.objects['Continuous textured near soil through far meadow'];m=o.data;need(len(m.vertices)==290461 and len(m.polygons)==308409 and len(m.materials)==4,'actual exact original native mother role topology')
 ids=role_ids(m,2);need(len(ids)>1000,'actual real fine-twig source role2 vertices')
 wkeys=keys(o);ckeys=keys(c);gkeys=keys(g);need(wkeys==rs['actual_native_shape_key_sha256s'] and ckeys==[r['native_physical_plate_position_sha256']for r in st['actual_native_cortex_shape_keys']]and gkeys==st['actual_integrated_soil_keys_sha256s'],'actual exact original native parent shape keys')
 mats=[x.name for x in m.materials];before=[parent_frame(s,o,c,g,ids,r['frame'],st,rs)for r in st['actual_native_evaluated_frames']]
 new,old=build(o,s);need(new.name==NAME and old.use_fake_user and [m.materials[i].name for i in (0,1,3)]==[mats[i]for i in (0,1,3)],'actual role2-only new locally aged twig shader, original bole/other materials exact')
 after=[parent_frame(s,o,c,g,ids,r['frame'],st,rs)for r in st['actual_native_evaluated_frames']];need(before==after and keys(o)==wkeys and keys(c)==ckeys and keys(g)==gkeys,'actual exact original physical mother/cork/soil and all source fields before/after role2 material')
 s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.sweetgum.v38-local-tissue-fine-twig-material-native-author','actual_parent_master_sha256':a.master_sha,'actual_parent_author_sha256':a.author_sha,'actual_parent_full_stock_sha256':a.stock_sha,'actual_parent_rounded_root_stock_sha256':a.rounded_stock_sha,'actual_old_role2_material_archived':old.name,'actual_new_role2_material':new.name,'actual_other_mother_material_names_unchanged':[mats[i]for i in (0,1,3)],'actual_role2_source_vertices':len(ids),'actual_original_mother_shape_keys':wkeys,'actual_original_cork_shape_keys':ckeys,'actual_original_soil_shape_keys':gkeys,'actual_native_frame_fields_before_after_exact':before,'source_unchanged':sha(a.master)==a.master_sha,'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'scope':'Actual role2 local individual age red-brown smooth twig and transverse pale lenticel shader source only. All older mature physical bark, terrain, living original source geometry and exact previous actual material age untouched. Independent stock and visual separate.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
