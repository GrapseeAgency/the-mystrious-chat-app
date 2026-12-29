"""Root-only actual 16 newly physically qualified complete compound shoots,
2600 additional rooted tufts/14255 grass blades and real stock physical
cortex. Existing2850 historic canopy remains untouched; no inherited
historical growth clock or visual/production claim."""
from pathlib import Path
import sys,json,hashlib,importlib.util
import numpy as np
import bpy
D=Path(__file__).resolve().parent;R=D.parent.parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(p,h):assert p.is_file()and not p.is_symlink()and sha(p)==h,(str(p),h);return p
def module(p,h,name):s=importlib.util.spec_from_file_location(name,need(p,h));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
BASE=D/'dec29-silk-mature-moving-ray-physical-cortex-native-v1';BM=BASE/'Persian-Silk-Mature-Moving-Ray-Physical-Cortex-v1.blend';BA=BASE/'fresh-native-author-receipt.json';BS=BASE/'fresh-native-stock-receipt.json';BMS='a438d0557ecb81a67586053678cd8cabd3ca4532cae2f1c6e5ef8f9c1e03fec2';BAS='488a6d32751b0f79a069bbc2becaf6aa736a2d848a85816f7528a1012b1c586d';BSS='edc9ecd892d7bfc42f184a83827bdb9446720d2a0d17e639a9bb4a8c0d13aafd'
N=module(D/'native_dec29_silk_mature_moving_ray_physical_cortex_author_stock_v1.py','f20d4faee75d1492737f064c2adc685a23ceb5896bf3c9f21fbfa9bfff308ff3','actual_stocked_physical_albizia_cortex');H=module(D/'native_dec29_silk_jac_qualified_whole_crown_child_geometry_v2.py','59d0d6c30501fbe4008304fea020c8443b49aae6d2c406bcd88fe06fb2b7153a','actual_new_complete_qualified_crown_and_dense_grass');COL='Additional physical Albizia crown and continuous grade habitat';
def inputs():
 for p,h in((BM,BMS),(BA,BAS),(BS,BSS)):need(p,h)
 a=json.loads(BA.read_bytes());b=json.loads(BS.read_bytes());assert a['actual_fresh_native_author_pass']and b['actual_fresh_native_stock_pass']and a['actual_master_sha256']==BMS==b['actual_master_sha256']and b['actual_author_receipt_sha256']==BAS and a['actual_source_physical_cortex_sha256']==b['actual_source_physical_cortex_sha256']==N.PS and a['actual_source_contact_scope_sha256']==b['actual_source_contact_scope_sha256']==N.CS
 j,z=H.source(*H.PINS['silk'][:4]);g,w=H.source(*H.G);assert j['actual_complete_new_shoot_leaf_actors']==16 and j['actual_old_original_adult_actor_count']==2850 and g['actual_blade_count']==14255 and g['actual_additional_tuft_count']==2600
 old=N.inputs();c=old[2];physical=c['vertices'][c['actual_changed_relief_points']];minimum=min(float(v.reshape(-1,3)[:,2].min())for k,v in z.items()if k.endswith('new_branch_vertices')or k.endswith('world_shapes'));assert minimum>float(physical[:,2].max())+1.;return a,b,j,z,g,w,old,minimum-float(physical[:,2].max())
def mats():
 wood=bpy.data.materials[N.N.N.N.MAT];leaf=list(bpy.data.meshes[N.N.oldname(2)].materials);grass=bpy.data.materials[N.N.GM];assert len(leaf)==6 and H.ATTR==N.N.N.N.ATTR;return wood,leaf,grass

def add(j,z,g,w):
 col=bpy.data.collections.new(COL);bpy.context.scene.collection.children.link(col);wood,leaf,grass=mats();H.add_crown('silk',col,wood,leaf);H.add_silk_dense_grass(col,grass,N.N.GREEN);bpy.context.view_layer.update();assert len(col.objects)==33

def verify(a,b,j,z,g,w,old,gap):
 S=bpy.context.scene;col=bpy.data.collections[COL];assert len(col.objects)==33;S.collection.children.unlink(col);bpy.context.view_layer.update()
 try:proof=N.verify(*old);assert proof==a['actual_stock_observations']==b['actual_stock_observations']
 finally:S.collection.children.link(col);bpy.context.view_layer.update()
 wood,leaf,grass=mats();cp=H.verify_crown('silk',col,j,z,wood,leaf);gp=H.verify_silk_dense_grass(col,g,w,grass,N.N.GREEN);return dict(actual_previous_stock_exact=proof,actual_crown_new_source=cp,actual_habitat_new_source=gp,actual_cortex_new_crown_vertical_disjoint_gap_m=float(gap),actual_all_old2850_preserved=True,actual_current_stock_native_lifecycle_art_held=True)
def main(mode,out,ms,ars,permit):
 assert mode in('author','stock')and permit=='ROOT_COORDINATED_DEC29_SILK_MATURE_PHYSICAL_CORTEX_CROWN_HABITAT_V1_'+mode.upper()+'_ONLY'and out==D/'dec29-silk-mature-physical-cortex-crown-habitat-native-v1'and bpy.app.version[:3]==(4,3,2)
 a,b,j,z,g,w,old,gap=inputs();master=out/'Persian-Silk-Mature-Physical-Cortex-Crown-Habitat-v1.blend';ar=out/'fresh-native-author-receipt.json';sr=out/'fresh-native-stock-receipt.json'
 if mode=='author':
  assert ms==ars=='0'*64 and not any(out.iterdir())and Path(bpy.data.filepath).resolve()==BM;assert N.verify(*old)==a['actual_stock_observations'];add(j,z,g,w);proof=verify(a,b,j,z,g,w,old,gap);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True,relative_remap=False);need(BM,BMS);ar.write_text(json.dumps(dict(scope='Actual stock physical cortex parent and unchanged2850 mature old compound actors, additional16 true physical new complete canopy shoots and 14255 real grass blades. No complete lifecycle or art acceptance.',actual_fresh_native_author_pass=True,actual_master_sha256=sha(master),actual_master_bytes=master.stat().st_size,actual_source_new_crown_sha256=H.PINS['silk'][3],actual_source_new_grass_sha256=H.G[3],actual_prior_stocked_physical_cortex_sha256=BMS,actual_stock_observations=proof),indent=2)+'\n')
 else:
  need(master,ms);need(ar,ars);A=json.loads(ar.read_bytes());assert Path(bpy.data.filepath).resolve()==master and not sr.exists()and A['actual_fresh_native_author_pass']and A['actual_master_sha256']==ms;proof=verify(a,b,j,z,g,w,old,gap);assert proof==A['actual_stock_observations'];need(master,ms);need(BM,BMS);sr.write_text(json.dumps(dict(scope='Independent exact child stock; no save/render/art acceptance.',actual_fresh_native_stock_pass=True,actual_master_sha256=ms,actual_author_receipt_sha256=ars,actual_source_new_crown_sha256=H.PINS['silk'][3],actual_source_new_grass_sha256=H.G[3],actual_prior_stocked_physical_cortex_sha256=BMS,actual_stock_observations=proof),indent=2)+'\n')
if __name__=='__main__':
 mode,out,ms,ars,permit=sys.argv[sys.argv.index('--')+1:];main(mode,Path(out).resolve(),ms,ars,permit)
