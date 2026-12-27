"""Native author only for actual Ginkgo V4.1 root taper and recharted root
fields, either exact baseline or explicitly bound material-only V2 parent.
Never overwrite master, preserve all other actual source key coordinates.
"""
import sys
sys.dont_write_bytecode=True
import argparse,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import numpy as np
from ginkgo_root_taper_v41_monotone import transform,digest,sha,need
from ginkgo_root_taper_v41_recomputed_chart import regenerate,AUDIT
MASTER='62eddd00158eb2fa3e4e987d7add5980f21444dbacfaa23fa74d27f8921c150c'
def main():
 import bpy
 p=argparse.ArgumentParser()
 for n in ('master','cache','bark','stage','audit','chart-proof','output','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--master-sha',required=True);p.add_argument('--chart-proof-sha',required=True);p.add_argument('--material-author',type=Path);p.add_argument('--material-author-sha')
 a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);need(sha(a.master)==a.master_sha and sha(a.audit)==AUDIT and sha(a.chart_proof)==a.chart_proof_sha and not a.output.exists()and not a.receipt.exists(),'exact immutable input and fresh new native output')
 if a.master_sha!=MASTER:
  need(a.material_author and a.material_author_sha and sha(a.material_author)==a.material_author_sha,'exact explicit material parent receipt')
  m=json.loads(a.material_author.read_text());need(m['source_master_sha256']==MASTER and m['output_sha256']==a.master_sha and m['schema']=='anuxeve.ginkgo.visible-bark-material-v4-native-author','only actual material-only V2 parent')
 else:need(a.material_author is None,'no unrelated material parent')
 audit=json.loads(a.audit.read_text());need(not audit['held_samples'] and not any(x['diameter_increase_count']for x in audit['adult_new_visible_terminal_geometry']),'exact pure 39 scopes without crossing or float and monotone taper')
 charts,chart=regenerate(a.cache,a.bark,a.stage,a.audit);need(chart==json.loads(a.chart_proof.read_text()),'exact actual rederived root chart')
 roots=audit['root_plan'];bpy.ops.wm.open_mainfile(filepath=str(a.master),load_ui=False,use_scripts=False);scene=bpy.context.scene;wood=scene.objects['Original seed topology | anatomical rings and rooted flares'];need(len(wood.data.vertices)==529990,'exact source topology')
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
 a.receipt.write_text(json.dumps({'schema':'anuxeve.ginkgo.visible-root-taper-v41-native-author','source_parent_sha256':a.master_sha,'original_native_master_sha256':MASTER,'pure_geometry_audit_sha256':AUDIT,'pure_chart_proof_sha256':a.chart_proof_sha,'actual_native_shape_keys':stock,'actual_native_chart_source':chart,'output_sha256':sha(a.output),'output_bytes':a.output.stat().st_size,'source_unchanged':sha(a.master)==a.master_sha,'scope':'Actual candidate author, independent reopened native stock and matched optics pending; first autumn source root proof must be regenerated on new master.'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
