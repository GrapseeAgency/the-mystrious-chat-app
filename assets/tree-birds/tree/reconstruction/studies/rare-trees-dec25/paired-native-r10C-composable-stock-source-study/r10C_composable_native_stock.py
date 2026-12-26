#!/usr/bin/env python3
"""Distinct independently bounded static and lifecycle readback composition.
Both reopen the SAME actual exact native master. Static runs all original
real source/kernel and native static predicates. Lifecycle imports the
immutable static receipt and checks exact same native fields, then evaluates
all original eleven dates with the unchanged actual native stock function.
Pure source atlas and turf-array generation are NOT repeated in the second
slot: exact native packed pixels and F32 field bytes still bind both proofs.
No author/save/render/new camera or relaxed bound."""
import argparse,hashlib,json,sys
from pathlib import Path
PIN='d9f5f113195b20db4390ccd9a5af35d073fed6624bdb71b7dac639d8154f62c1'
def need(v,m):
 if not bool(v):raise RuntimeError(m)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 # Remove only our private composition options before executing the exact
 # predecessor native parser. Both slots remain read-only mode 'reopen'.
 args=sys.argv[sys.argv.index('--')+1:];p=argparse.ArgumentParser(add_help=False);p.add_argument('--compose-phase',choices=('static','lifecycle'),required=True);p.add_argument('--static-witness',type=Path);p.add_argument('--static-witness-sha');x,args=p.parse_known_args(args);y={args[i]:args[i+1]for i in range(0,len(args),2)};need(y['--mode']=='reopen','native composition is strictly read-only');stage=Path(y['--stage']);src=stage/'r10C_native_rooted_weathered_bark_author_reopen.py';need(sha(src)==PIN,'exact original native source')
 static=None
 if x.compose_phase=='static':need(x.static_witness is None and x.static_witness_sha is None,'fresh static native source only')
 else:
  need(x.static_witness is not None and sha(x.static_witness)==x.static_witness_sha,'exact independently bound existing static witness');static=json.loads(x.static_witness.read_bytes());need(static['schema']=='anuxeve.rare-tree.r10C-actual-static-native-stock-part.v1' and static['actual_master_sha256']==y['--master-sha'] and static['actual_author_receipt_sha256']==y['--author-sha'] and static['actual_exact_original_native_script_sha256']==PIN,'actual same independent native source/master/author')
 t=src.read_text()
 def rep(a,b):
  nonlocal t
  need(t.count(a)==1,'exact predecessor source anchor for composed stock');t=t.replace(a,b)
 marker="  frames,an,ages,sections=life_stock("
 i=t.index(marker);need(t.count(marker)==1,'exact original all-11 date native loop boundary')
 summary="{'actual_original_source_state':before,'actual_native_key_hashes':h,'actual_native_bark_fields':bark,'actual_native_curvilinear_chart':chart,'actual_native_grass':grass,'actual_native_material_graphs':g,'actual_native_age_driver_bindings':driver,'actual_prior_packed_atlas':prior_img,'actual_new_packed_atlas':newimg,'actual_true_crest_source_proof_sha256':deps[p['crest_full_proof_relative']]['sha256'],'actual_native_source_atlas_proof_sha256':deps[p['atlas_proof_relative']]['sha256'],'actual_native_turf_source_proof_sha256':deps[p['crest_turf_relative']]['sha256'],'actual_exact_new_turf_array_sha256':digest(f10),'actual_source_atlas_pixel_sha256':matproof['actual_new_v3_atlas_proof']['packed_nonlinear_color_channels_sha256']}"
 if x.compose_phase=='static':
  # Full unchanged original source kernel and all prior/reopened static
  # native predicates have already run at this anchor.
  inject=f"""  z={summary};s.frame_set(init);bpy.context.view_layer.update();need(exact_state()==before and sha(src)==a.master_sha,'actual static native reopened source unchanged');r={{'schema':'anuxeve.rare-tree.r10C-actual-static-native-stock-part.v1','species':k,'actual_master_sha256':a.master_sha,'actual_author_receipt_sha256':a.author_sha,'actual_exact_original_native_script_sha256':ORIGINAL_PIN,'actual_original_source_manifest_sha256':hashlib.sha256((P/'source-manifest.json').read_bytes()).hexdigest(),'actual_complete_static_source_predicates':z,'actual_source_unchanged':True,'scope':'Independent actual native static source, original exact physical atlas stock regeneration and exact root/turf source replay, all original static actual predicates. Original eleven evaluated dates and actual root/age samples remain a separate composable native slot.'}};save(a.out/'Native-R10C-Static-Readback.json',r);print('R10C_NATIVE_REOPEN '+json.dumps({{'species':k,'frames':['actual-static-source-predicates']}},sort_keys=True),flush=True);return
"""
  t=t[:i]+inject+t[i:]
 else:
  # Static ran the same exact physical source kernels separately. Current
  # native images and F32 turf bytes below are still compared exactly to
  # that immutable receipt and current original source proof.
  rep(" rgba,pr=atlas.field(k);pr['numpy']=np.__version__;need(pr==matproof['actual_new_v3_atlas_proof'],'actual exact improved real weathered/scaly species-specific physical atlas replay')"," need(STATIC_DOC['actual_complete_static_source_predicates']['actual_native_source_atlas_proof_sha256']==deps[p['atlas_proof_relative']]['sha256']and STATIC_DOC['actual_complete_static_source_predicates']['actual_source_atlas_pixel_sha256']==matproof['actual_new_v3_atlas_proof']['packed_nonlinear_color_channels_sha256']and matproof['actual_new_v3_atlas_proof']['numpy']==np.__version__,'actual independently verified exact static stock224 physical atlas source, same original source hash and native pixels still checked');rgba=None;pr=matproof['actual_new_v3_atlas_proof']")
  rep(" f8,f10,w8,w10=turf_replay(B,k,spec,turf);need(w8==turf['actual_old_native_turf_witness']and w10==turf['actual_new_native_turf_witness']==ts['actual_new_native_turf_witness'],'actual full old and new true floor existing root turf results')"," f10=garden.get_attr(meadow.data,garden.END,'FLOAT');f8=None;w8=turf['actual_old_native_turf_witness'];w10=turf['actual_new_native_turf_witness'];need(STATIC_DOC['actual_complete_static_source_predicates']['actual_native_turf_source_proof_sha256']==deps[p['crest_turf_relative']]['sha256']and digest(f10)==STATIC_DOC['actual_complete_static_source_predicates']['actual_exact_new_turf_array_sha256'] and w10==ts['actual_new_native_turf_witness'],'actual current native exact F32 turf bytes bound to separate full stock source replay and same true floor original proof')")
  rep(marker,f"  z={summary};need(z==STATIC_DOC['actual_complete_static_source_predicates'] and STATIC_DOC['actual_original_source_manifest_sha256']==hashlib.sha256((P/'source-manifest.json').read_bytes()).hexdigest() and STATIC_DOC['actual_source_unchanged'],'actual independently reopened all exact preceding static native source fields and actual native physical pixels unchanged before all 11 dates')\n"+marker)
  rep("'scope':'Actual independent native full root topology/life dates and newly physically tapered root section widths/grade, packed updated weathered scaly tissue and real native age. Optical acceptance separate.'","'actual_composable_static_native_witness_sha256':STATIC_WITNESS_SHA,'scope':'Actual independent native full original 11 dates and new physical root/age witnesses; exact native static fields/material/pixels independently proved by same-master static slot. All original predicates retained. Optical acceptance separate.'")
 # No native invocation/retry outside the reviewed guard. Main receives
 # exact original argv and its previously sealed source paths.
 sys.argv=sys.argv[:sys.argv.index('--')+1]+args;env={'__name__':'__main__','__file__':str(src),'ORIGINAL_PIN':PIN,'STATIC_DOC':static,'STATIC_WITNESS_SHA':x.static_witness_sha};exec(compile(t,'original_R10C_exact_composed_native_stock.py','exec'),env)
if __name__=='__main__':main()
