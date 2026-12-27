"""Actual native V47 physically recessed root shoulders and inherited basal bole
cambial flare on exact fully-stocked V46 rounded-root material. Seed/source
keys verified against V46 full SHA before transform; all original other
geometry exact. Recharted actual root/low bole fields supplied as exact
derived source cache. No native launch here.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ginkgo_root_taper_v41_monotone import sha,digest,need
from ginkgo_v47_gradual_root_grade_recession_source import recess
ROOT41='0de9202069b7f86899fbea67449ff683c17341a73495bf0ca8dc5ae7718ba1c1'
ROOT46='e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416'
ROOT47='2dd6f05ac4e61fd26e6ffd3fcc4d89e7913cc16d88c358c42f94ab7e82df073f'
CHART47='9c01abf390c1b4a6f2a7d4223dba879673bde8a72c0755e240652050f35fbd73'
ATTRS={'Flow.f32le':'cambial_bark_axis_flow','Birth.f32le':'cambial_bark_birth_age','Radial.f32le':'living_bark_radial_metres','Axial.f32le':'living_bark_axial_metres'}
AGE='anuxeve_actual_evaluated_wood_growth_age'
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','author','stock','cache','root-layout','old-root','new-root','chart-proof','chart-cache','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha','stock-sha','chart-proof-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.author)==a.author_sha and sha(a.stock)==a.stock_sha and sha(a.root_layout)==ROOT41 and sha(a.old_root)==ROOT46 and sha(a.new_root)==ROOT47 and sha(a.chart_proof)==a.chart_proof_sha==CHART47 and not a.output.exists()and not a.receipt.exists(),'exact actual full-stocked material and new physical root source')
 ar=json.loads(a.author.read_text());st=json.loads(a.stock.read_text());old=json.loads(a.root_layout.read_text());previous=json.loads(a.old_root.read_text());new=json.loads(a.new_root.read_text());chart=json.loads(a.chart_proof.read_text());need(ar['schema']=='anuxeve.ginkgo.v46.rounded-root-shoulder-native-author'and st['schema']=='anuxeve.ginkgo.v46.rounded-root-shoulder-independent-full-stock'and ar['output_sha256']==st['actual_master_sha256']==a.master_sha and st['actual_author_sha256']==a.author_sha and st['source_unchanged']and st['all_actual_evaluated_material_age_vertices_match_scene']and not new['held_new_root_crossings_or_floating']and chart['source_actual_v47_root_geometry_proof_sha256']==ROOT47 and st['actual_source_root_proof_sha256']==ROOT46,'actual V46 full stock and recessed shoulder source proof')
 cm=json.loads((a.cache/'Reconstructed-Cambial-Source-Cache.json').read_text());need(sha(a.cache/'Reconstructed-Cambial-Source-Cache.json')=='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a','exact actual original source cache')
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le','Original-Organ-Rows.json'):need(sha(a.cache/n)==cm['members'][n]['sha256'],'exact original source '+n)
 roots=old['root_plan'];meta=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());d=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');r=meta['axes'][0];tr=d[:r['rings']*r['sides']].reshape(r['rings'],r['sides'])[:8];trids=np.unique(tr[tr>=0]);ri=np.unique(np.concatenate([np.asarray(r['ring']).ravel()for r in roots]+[np.asarray(r['collars']).ravel()for r in roots]));host={x['host']for rows in json.loads((a.cache/'Original-Organ-Rows.json').read_text())for x in rows};need(not host.intersection(np.r_[trids,ri]),'actual all original organ hosts untouched')
 mask=np.ones(529990,bool);mask[ri]=False;need(int(mask.sum())==new['actual_original_nonroot_vertices_unchanged'],'exact source true basal target domain')
 need({q.name for q in a.chart_cache.iterdir()}==set(ATTRS),'exact derived V46 physical chart cache roster')
 bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);s=bpy.context.scene;w=s.objects['Original seed topology | anatomical rings and rooted flares'];m=w.data;need(len(m.vertices)==529990 and len(m.polygons)==572844 and len(m.shape_keys.key_blocks)==20,'exact original trunk/root topology')
 hashes=[]
 for i,(q,r0)in enumerate(zip(m.shape_keys.key_blocks,new['source_key_rows'])):
  v=np.empty(len(q.data)*3,np.float32);q.data.foreach_get('co',v);v=v.reshape(-1,3);need(digest(v)==st['actual_native_shape_key_sha256s'][i]==r0['source_v46_full_sha256']==previous['source_key_rows'][i]['source_v46_full_sha256'],'actual original V46 rooted native geometry exact');W=recess(v,r0['age'],roots);need(digest(W)==r0['source_v47_full_sha256']and np.array_equal(W[mask],v[mask]),'actual new rounded shoulder shape exact and untouched other hosts');q.data.foreach_set('co',W.reshape(-1));hashes.append(digest(W))
 hchart={}
 for n,key in ATTRS.items():
  at=m.attributes[key];dim=3 if at.data_type=='FLOAT_VECTOR'else 1;oldv=np.empty((len(at.data),dim),np.float32);prop='vector'if dim==3 else'value';at.data.foreach_get(prop,oldv.reshape(-1));row=chart['actual_charts'][n];need(digest(oldv)==row['old_v46_sha256']==st['actual_native_physical_charts'][key],'actual original V43 physical chart pinned');p=a.chart_cache/n;need(p.is_file()and not p.is_symlink()and sha(p)==row['new_v47_sha256'],'exact new physically recalculated chart cache');newv=np.fromfile(p,dtype='<f4').reshape(-1,dim);need(newv.shape==oldv.shape and np.array_equal(newv[mask],oldv[mask]),'actual all original nonbasal chart coordinates exact');at.data.foreach_set(prop,newv.reshape(-1));hchart[key]=digest(newv)
 m.update();checks=[]
 for f in (1,82,506,615):
  s.frame_set(f);bpy.context.view_layer.update();d=bpy.context.evaluated_depsgraph_get();e=w.evaluated_get(d);me=e.to_mesh()
  try:
   v=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',v);g=np.empty(len(me.vertices),np.float32);me.attributes[AGE].data.foreach_get('value',g);need(len(g)==529990 and np.max(np.abs(g-float(s['Growth age'])))<.00002,'actual new physical root with corrected evaluated shader age');checks.append({'frame':f,'actual_scene_age':float(s['Growth age']),'actual_evaluated_root_geometry_sha256':digest(v),'actual_shader_age_attribute_sha256':digest(g)})
  finally:e.to_mesh_clear()
 s.frame_set(1);bpy.context.view_layer.update();bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.ginkgo.v47.recessed-root-shoulder-native-author','source_parent_sha256':a.master_sha,'source_parent_author_sha256':a.author_sha,'source_parent_full_stock_sha256':a.stock_sha,'source_actual_v47_root_proof_sha256':ROOT47,'source_actual_v47_physical_chart_proof_sha256':a.chart_proof_sha,'actual_new_native_shape_key_sha256s':hashes,'actual_new_native_physical_charts':hchart,'actual_native_evaluated_geometry_and_age_frames':checks,'actual_nonroot_original_vertices_unchanged':int(mask.sum()),'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==a.master_sha,'scope':'Actual physically recessed shallow grade-reaching root shoulders after rejected V46 optic. Root source/physical charts and actual age material verified in author. Independent full stock and actual optic separate.'},indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
