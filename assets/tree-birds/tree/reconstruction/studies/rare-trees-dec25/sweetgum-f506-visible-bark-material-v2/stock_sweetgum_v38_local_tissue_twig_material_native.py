"""Independent reopened role2 fine twig local-tissue material native stock.
Original actual V34 mother/cork/soil source geometry and other materials
remain byte-exact, actual role2 shader graph uses evaluated scene-age minus
individual original vertex birth, stable rest/tangent metric, sub-mm
lenticeled relief. Actual independent stock, not visual acceptance."""
import argparse,json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from apply_sweetgum_v38_local_tissue_twig_material_native import sha,digest,need,role_ids,keys,parent_frame
from sweetgum_v38_local_tissue_red_brown_lenticelled_twig_material import NAME,AGE,BIRTH,REST,FLOW,PALETTE,srgb
BASE='db0bc2b52dd5ef64b04aeba7a34c4f7db55489a1d45c2fceb5537a138f4090b1'
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','parent-stock','rounded-stock','baseline-static','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','parent-stock-sha','rounded-stock-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(not a.out.exists(),'fresh actual fine-twig independent readback')
 for f,h in ((a.master,a.master_sha),(a.author,a.author_sha),(a.parent_stock,a.parent_stock_sha),(a.rounded_stock,a.rounded_stock_sha),(a.baseline_static,BASE)):need(sha(f)==h,'actual exact native/source input')
 ar=json.loads(a.author.read_text());st=json.loads(a.parent_stock.read_text());rs=json.loads(a.rounded_stock.read_text());base=json.loads(a.baseline_static.read_text())['actual_static_source_stock'];need(ar['schema']=='anuxeve.sweetgum.v38-local-tissue-fine-twig-material-native-author'and st['schema']=='anuxeve.sweetgum.v34.integrated-cork-soil-independent-full-native-stock'and ar['output_sha256']==a.master_sha and ar['actual_parent_full_stock_sha256']==a.parent_stock_sha and ar['actual_parent_master_sha256']==st['actual_master_sha256']and st['actual_parent_v22_stock_sha256']==a.rounded_stock_sha and rs['actual_master_sha256']==st['actual_parent_v22_master_sha256']and ar['source_unchanged']and st['source_unchanged'],'actual exact full independent V34 and actual new material-only author')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;o=s.objects['Original seed topology | anatomical rings and rooted flares'];c=s.objects['Living outer cork | 214 mature trunk and root physical lamellae'];g=s.objects['Continuous textured near soil through far meadow'];m=o.data;need(len(m.vertices)==290461 and len(m.polygons)==308409 and len(m.materials)==4,'actual exact original native mother topology')
 off=np.empty(len(m.polygons),np.int32);ct=np.empty_like(off);role=np.empty_like(off);m.polygons.foreach_get('loop_start',off);m.polygons.foreach_get('loop_total',ct);m.polygons.foreach_get('material_index',role);off=np.r_[off,off[-1]+ct[-1]].astype(np.int32);flat=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',flat)
 for v,n in ((off,'actual_native_face_offsets_sha256'),(flat,'actual_native_face_indices_sha256'),(role,'actual_native_face_roles_sha256')):need(digest(v)==base[n],'actual original source role topology')
 wk=keys(o);ck=keys(c);gk=keys(g);need(wk==ar['actual_original_mother_shape_keys']==rs['actual_native_shape_key_sha256s']and ck==ar['actual_original_cork_shape_keys']==[r['native_physical_plate_position_sha256']for r in st['actual_native_cortex_shape_keys']]and gk==ar['actual_original_soil_shape_keys']==st['actual_integrated_soil_keys_sha256s'],'actual exact original native mother, physical cork and soil shape keys')
 for k,h in rs['actual_native_physical_charts'].items():
  at=m.attributes[k];v=np.empty(len(at.data)*(3 if at.data_type=='FLOAT_VECTOR'else 1),np.float32);at.data.foreach_get('vector'if at.data_type=='FLOAT_VECTOR'else'value',v);need(digest(v)==h,'actual unchanged source native physical material chart '+k)
 mats=[x.name for x in m.materials];need([mats[i]for i in (0,1,3)]==ar['actual_other_mother_material_names_unchanged']and mats[2]==ar['actual_new_role2_material']==NAME,'actual exact other native role material names retained')
 old=bpy.data.materials.get(ar['actual_old_role2_material_archived']);need(old is not None and old.use_fake_user and old.node_tree.animation_data is not None and any(d.driver.expression=='max(0,min(1,(v-.12)/.52))'and d.driver.variables[0].targets[0].id==s for d in old.node_tree.animation_data.drivers),'actual old valid global-age twig material archived, not overwritten')
 nt=m.materials[2].node_tree;need(nt!=old.node_tree and (nt.animation_data is None or not len(nt.animation_data.drivers)),'actual new distinct local field shader no legacy whole-age material driver')
 def label(n):
  q=[x for x in nt.nodes if x.label==n];need(len(q)==1,'actual exact role2 local material node '+n);return q[0]
 a0=label('Actual evaluated living scene growth age');b0=label('Actual individual fine twig tissue birth');r0=label('Exact original living bark rest coordinates metres');f0=label('Exact original local living wood tangent');need(a0.attribute_name==AGE and b0.attribute_name==BIRTH and r0.attribute_name==REST and f0.attribute_name==FLOW,'actual exact original full native tissue source fields')
 elapsed=label('Actual own twig tissue elapsed age');clamp=label('No negative tissue age');oldness=label('Gradual locally aged red-brown to gray-brown twig');need(elapsed.operation=='SUBTRACT'and elapsed.inputs[0].links[0].from_node==a0 and elapsed.inputs[1].links[0].from_node==b0 and clamp.operation=='MAXIMUM'and clamp.inputs[0].links[0].from_node==elapsed and oldness.inputs['Value'].links[0].from_node==clamp,'actual fine twig shader uses own tissue age not whole tree maturity')
 pore=label('Irregular transverse Sweetgum lenticels');across=label('Small across-stem lenticel spacing');along=label('Short axial spacing of transverse lenticels');bump=label('Submillimetre fine twig relief');bs=label('Smooth fine Sweetgum twig only');need(pore.feature=='F1'and pore.voronoi_dimensions=='3D'and abs(across.inputs['Scale'].default_value-245.)<1e-6 and abs(along.inputs['Scale'].default_value-840.)<1e-6 and abs(bump.inputs['Distance'].default_value-.00022)<1e-8 and abs(bump.inputs['Strength'].default_value-.25)<1e-6 and bs.inputs['Normal'].links[0].from_node==bump,'actual sub-mm locally oriented lenticels and smooth fine twig surface')
 dye=label('Local fine tissue species red-brown to naturally gray-brown');need(dye.inputs[0].links[0].from_node==oldness and max(abs(x-y)for x,y in zip(dye.inputs[1].default_value,srgb(PALETTE['fresh_red_brown'])))<1e-6 and max(abs(x-y)for x,y in zip(dye.inputs[2].default_value,srgb(PALETTE['older_gray_brown'])))<1e-6,'actual local tissue red-brown to older gray-brown species palette')
 ids=role_ids(m,2);need(len(ids)==ar['actual_role2_source_vertices'],'actual exact original source fine twig vertex role count')
 frames=[parent_frame(s,o,c,g,ids,r['frame'],st,rs)for r in st['actual_native_evaluated_frames']];need(frames==ar['actual_native_frame_fields_before_after_exact'],'actual exact independent native original geometry/soil/cork and role2 local tissue fields across previous lifecycle frames')
 # Mature tree still has real newborn/younger and older source twig
 # tissues; do not turn all fine twig material to mature furrows.
 q=next(x for x in frames if x['frame']==506);need(q['actual_role2_local_tissue_age_below_035']>0 and q['actual_role2_local_tissue_age_above_29']>0,'actual adult saved native frame contains different individual fine twig tissue ages')
 need(sha(a.master)==a.master_sha,'actual native source unchanged')
 j={'schema':'anuxeve.sweetgum.v38-local-tissue-fine-twig-material-independent-full-native-stock','actual_master_sha256':a.master_sha,'actual_author_sha256':a.author_sha,'actual_parent_v34_full_stock_sha256':a.parent_stock_sha,'actual_parent_v22_full_stock_sha256':a.rounded_stock_sha,'actual_new_fine_twig_material':NAME,'actual_role2_source_vertices':len(ids),'actual_other_material_roles_unchanged':True,'actual_original_root_cork_and_soil_shape_keys_exact':True,'actual_role2_shader_real_local_tissue_age_field_exact':True,'actual_native_evaluated_frames':frames,'source_unchanged':True,'scope':'Actual independent reopened new local fine twig material graph/source fields, original physical mother/cork/soil exact; visual red-brown smooth twig/lenticeled quality remains distinct.'};a.out.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
