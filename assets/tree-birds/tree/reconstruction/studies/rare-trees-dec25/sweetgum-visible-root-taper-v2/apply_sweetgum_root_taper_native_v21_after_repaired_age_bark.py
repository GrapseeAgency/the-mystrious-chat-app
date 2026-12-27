"""Native author only for actual Sweetgum V2 root taper and recharted root
fields, either exact baseline or explicitly bound material-only V2 parent.
Never overwrite master, preserve all other actual source key coordinates.
"""
import sys
sys.dont_write_bytecode=True
import argparse,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from root_taper_source import transform,digest,sha,need
from root_taper_recomputed_chart import regenerate,AUDIT
MASTER='d5620b39e9edb18a38e6f8a5e02ae9a69ff00ac8d9a576a139ceff90c89fb7b8'
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','cache','bark','stage','audit','chart-proof','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--master-sha',required=True);p.add_argument('--chart-proof-sha',required=True);p.add_argument('--material-author',type=Path,required=True);p.add_argument('--material-author-sha',required=True);p.add_argument('--material-full-stock',type=Path,required=True);p.add_argument('--material-full-stock-sha',required=True)
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.audit)==AUDIT and sha(a.chart_proof)==a.chart_proof_sha and not a.output.exists()and not a.receipt.exists(),'exact immutable input and fresh new native output')
 need(a.master_sha!=MASTER and sha(a.material_author)==a.material_author_sha and sha(a.material_full_stock)==a.material_full_stock_sha,'exact actual repaired material parent and full independent stock')
 m=json.loads(a.material_author.read_text());ms=json.loads(a.material_full_stock.read_text());need(m['source_parent_sha256']==MASTER and m['output_sha256']==ms['actual_master_sha256']==a.master_sha and m['schema']=='anuxeve.sweetgum.v2.evaluated-material-age-bark-native-author' and ms['schema']=='anuxeve.sweetgum.v2.evaluated-material-age-bark-independent-full-stock' and ms['actual_author_sha256']==a.material_author_sha and ms['all_actual_evaluated_material_age_vertices_match_scene'],'only actual fully stocked repaired evaluated-age material parent')
 audit=json.loads(a.audit.read_text());need(not audit['held_samples'],'exact pure 39 scopes without new crossing or float')
 charts,chart=regenerate(a.cache,a.bark,a.stage,a.audit);need(chart==json.loads(a.chart_proof.read_text()),'exact actual rederived root chart')
 roots=audit['root_plan'];bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);scene=bpy.context.scene;wood=scene.objects['Original seed topology | anatomical rings and rooted flares'];need(len(wood.data.vertices)==290461,'exact source topology')
 keys=wood.data.shape_keys.key_blocks;need(len(keys)==len(audit['changed_rows'])==20,'exact native source 20 shape keys')
 stock=[]
 for i,(k,q)in enumerate(zip(keys,audit['changed_rows'])):
  old=np.empty((len(k.data),3),np.float32);k.data.foreach_get('co',old.reshape(-1));need(digest(old)==q['old_full_sha256'],'exact old actual native authored shape '+str(i))
  new=transform(old,q['age'],roots);need(digest(new)==q['new_full_sha256'],'exact actual root transformed shape '+str(i))
  k.data.foreach_set('co',new.reshape(-1));out=np.empty_like(new);k.data.foreach_get('co',out.reshape(-1));need(np.array_equal(out,new),'actual native key assignment exact')
  stock.append({'index':i,'age':q['age'],'sha256':digest(out),'changed_vertices':q['changed_vertices']})
 attrs={'Flow.f32le':'cambial_bark_axis_flow','Birth.f32le':'cambial_bark_birth_age','Radial.f32le':'living_bark_radial_metres','Axial.f32le':'living_bark_axial_metres'}
 for n,k in attrs.items():
  v=charts[n];x=wood.data.attributes[k];prop='vector'if x.data_type=='FLOAT_VECTOR'else 'value';old=np.empty(v.size,np.float32);x.data.foreach_get(prop,old);need(digest(old)==chart['actual_charts'][n]['old_sha256'],'exact native prior rooted chart')
  x.data.foreach_set(prop,v.reshape(-1));new=np.empty_like(old);x.data.foreach_get(prop,new);need(digest(new)==chart['actual_charts'][n]['new_sha256'],'exact native recharted root')
 wood.data.update();scene.frame_set(1);bpy.context.view_layer.update()
 bpy.ops.wm.save_as_mainfile(filepath=str(a.output),compress=True)
 a.receipt.write_text(json.dumps({'schema':'anuxeve.sweetgum.visible-root-taper-v21-after-repaired-age-bark-native-author','source_parent_sha256':a.master_sha,'source_repaired_material_author_sha256':a.material_author_sha,'source_repaired_material_full_stock_sha256':a.material_full_stock_sha,'original_native_master_sha256':MASTER,'pure_geometry_audit_sha256':AUDIT,'pure_chart_proof_sha256':a.chart_proof_sha,'actual_native_shape_keys':stock,'actual_native_chart_source':chart,'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==a.master_sha,'scope':'Actual candidate author, independent reopened native stock and matched optics pending; first autumn source root proof must be regenerated on new master.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
