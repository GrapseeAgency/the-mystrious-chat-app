"""Exact real original raw saved native species calyx pure source. No
native author, geometry edits or external binary. Botanical scale and
actual exact previous native donor geometry custody."""
import sys,os,resource,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;R=D.parent;PRE=R/'floral-v266-actual-petal-pigment-microanatomy-source';sys.path.insert(0,str(PRE))
from audit_actual_raw_native_petal_tissue import raw_mesh_data,STOCK,PY,sha,need
from true_scale_calyx_geometry import patch,REFERENCES
PROOF={'camellia-japonica':'e530a93c26c95d3480e6ee9a20fd893507388ecac28881627fdbcf086dad0600','rhododendron-arboreum':'4b06c4d53cc1692e24b43f1881a95433f4e90d8687033053ebf801ba737559b1'}
def main():
 need(len(sys.argv)==2 and sys.argv[1] in STOCK and len(os.sched_getaffinity(0))==1 and sha(Path(sys.executable))==PY and 'bpy'not in sys.modules,'exact single species pure source original native data only')
 slug=sys.argv[1];sub,bn,master=STOCK[slug];src=R/slug/sub/bn;proof=PRE/f'v266-actual-native-{slug}-petal-tissue-source-proof.json';need(sha(src)==master and sha(proof)==PROOF[slug],'actual original raw native flower/donor proof differs')
 resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(95,95));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,16*1024**2))
 doc=json.loads(proof.read_text());pins={d['actual_native_mesh_name']:d for d in doc['actual_raw_named_flower_donor_and_field_ledger']};need(len(pins)==8,'actual eight native flower donor source scope differs');raw,sdna,bytes0=raw_mesh_data(src,pins);rows=[]
 for name in sorted(raw):
  identity,pos,fold,faces,mi=raw[name];v=pins[name];need(identity==v['actual_original_raw_geometry'],'actual exact old native geometry topology and fold source differs');M={k:i for i,k in enumerate(identity['actual_native_mesh_material_slots'])};q=patch(slug,v['original_variant'],pos,fold,faces,mi,M);need(q['actual_orig_native_open_position_sha256']==identity['actual_native_raw_position_sha256']and q['actual_orig_native_fold_position_sha256']==identity['actual_native_raw_closed_bud_position_sha256'],'actual prior raw original source geometry hash differs');rows.append(dict(actual_native_original_flower_donor_name=name,actual_exact_original_geometry_topology_and_material_identity=identity,actual_corrected_species_calyx_patch=q,actual_protected_original_finite_petal_surface_source_field_sha256=v['actual_metric_tissue_fields_sha256']));print(name,q['actual_exact_changed_calyx_only_point_count'],flush=True)
 out=D/f'v267-actual-native-{slug}-calyx-source-proof.json';need(not out.exists()and sha(src)==master and sha(proof)==PROOF[slug],'actual exact immutable old source/donor proof changed')
 q=dict(species=slug,scope='Actual source botanical anatomical size correction; root future native material donor patch only existing original calyx source points. All original corolla open/fold, reproductive geometry, pedicels, original face/material topology and biological calendar unchanged. No native write/reopen/optical yet.',actual_old_native_master_sha256=master,actual_old_native_exact_raw_flower_geometry_proof_sha256=PROOF[slug],actual_species_primary_botanical_basis=REFERENCES[slug],actual_exact_original_native_flower_donor_count=len(rows),actual_exact_changed_calibrated_calyx_only_point_count=sum(r['actual_corrected_species_calyx_patch']['actual_exact_changed_calyx_only_point_count']for r in rows),actual_corrected_existing_calyx_raw_source_mesh_ledger=rows,actual_all_noncalyx_original_native_open_and_fold_points_exact=True,actual_original_material_and_polygon_source_retained=True,actual_no_native_author_or_visual_claim=True)
 out.write_text(json.dumps(q,indent=2,sort_keys=True)+'\n');print('SEALED_TRUE_SCALE_ACTUAL_CALYX_SOURCE '+sha(out)+' '+str(out.stat().st_size))
if __name__=='__main__':main()
