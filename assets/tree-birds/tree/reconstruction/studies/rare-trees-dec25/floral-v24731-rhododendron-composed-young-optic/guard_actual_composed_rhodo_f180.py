"""Actual V24731 Rhodo verified dual-dialect stock composition, one
actual genuine full current-fit young native view frame180. Reuses exact
old V24731 optical supervisor/worker unchanged, no source edit/hide/
crop, exact prior contextual view (not matched camera), no retry.
"""
import argparse,hashlib,json,re,shutil,struct,sys
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;OLD=ROOT/'floral-v24731-camellia-exact-young-optic';OG=OLD/'guard_v24731_camellia_exact_f180.py';V=D/'render_exact_composed_rhodo_f180.py'
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
G_SHA='e08ee1c4f250623f1e793b76e3e3c48216a005d85d16d95139d53bf261f33b2d';V_SHA='16852829f83d8064ed07505d8ec43bae883b5364a2912cd30c4c5aed06b8bb5e';ORI=ROOT/'floral-v24731-rhododendron-future-optical-prep/render_rhododendron_v24731_true_f180_current_fit.py';ORI_SHA='6efc583fe736a31f13e44ca9c39e567fd4ce7d10aa4cba2a0c553327581316be'
need(sha(OG)==G_SHA,'exact old V24731 native optical supervisor differs');sys.path.insert(0,str(OLD));import guard_v24731_camellia_exact_f180 as G0
G=G0.G;ENGINE=G0.ENGINE
from v24731_actual_custody import actual_neutral,independent_stream_compare
SPEC='rhododendron-arboreum';R=ROOT/SPEC;STEM='native-v24731-living-cambium-owner-clean';N='Rhododendron-Arboreum-Crimson-Corymb-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend';SRC=R/STEM/N;RP=R/(STEM+'-dual-dialect-composed-reopen')/'native-reopen-receipt.json';RG=RP.with_name('guard-receipt.json')
PINS={SRC:'8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d',R/('native-v24731-living-cambium-owner-author')/N:'b6dacba9a25cd56945a115bc4a823c04d455dea227c7a829451328d37663ded1',RP:'fd8f869db020a71587b3509417a2a2be0e89414e87fb650ff1e648bcb5cac716',RG:'357b8d5523d2417773dd07b08251b20facde8cd5a08bee7b288e0f9f572c9c15'}
O=PINS[R/('native-v24731-living-cambium-owner-author')/N];A='dd7b15dfc88ca0ca9bfa3af40bbddb713fef9ef4068ec2c2dc2e41755d18f891';AG='089e4c7801fbba6aae3c9ad82f2c57262679c2945f200ce9b834bf5b773b8b73';M='0da66c924be880f24d615cbce824a076b030fbc72ce644d19705cd4ff4426883'
CTX=R/'native-v2441-exact-local-whole-young-f0180/complete.json';CTXSHA='09ec96757d17242543097142fd095c01ddd17c78c37fb95535d321b5fa43ddad';CTXIM='ce03d4261bff4c1ccf8ce49e95db208a1d647cd6930977204ec3ef0cb7279642';CTXSIG='83e3352c8e0b88ee989a7a22de3071c4f31e31f948dff59e2e31b16e73c08e15'
SCOPE=[
 ('01-core-dialect-recovered','c21d5725bff671d7c31d5d09f0a28e93b076f4c0af437d2fbf86e62d13be663a','a86f8431acd343efcf51f51fc358f69e73027389bf6b00cdfad262f5ad5e1011'),
 ('02-juvenile-material','9703a0da99dd028efec2b2999bc3ab949df1818f38c59a230702c238501a4a31','7ea4cdba735fa0b6e2dc2ad5891d4844d9c8613a49da94b013b411afd0691169'),
 ('03-apical-support','fcee4d55e27791075a9bb988575f25f95277e8eeeeb2c7542d1dab2d65b9a79d','1a68299c438554d53509027f67ff0ca3d1d952c898f1438881163a59f54d0eb3'),
 ('04-branch-bud','5b156fd613db5a976e652a242cd2d23bbe1310bfbb9d2b2ab9f16406e715dab3','9e446c29952dc3c02dfa71d2a5e13ab5dd6323e0b5d43404bc2aae4ecd7d9fb5'),
 ('05-body-owner','7fd9459764f3eac5f3a9905977f93adef506f82a22a8e44796b4a5402a669e65','3cffb31498913cb5749606a44401e899422a2cd28abd26edbca14e5923a3143b')]
def pins():
 G.pins(ENGINE)
 for p,h in {**PINS,OG:G_SHA,V:V_SHA,ORI:ORI_SHA,G0.PRIOR:G0.PRIOR_SHA,G0.OLD_RENDER:G0.OLD_RENDER_SHA,CTX:CTXSHA,CTX.with_name('frame-0180.png'):CTXIM,R/STEM/'metadata-neutralization-receipt.json':M,R/('native-v24731-living-cambium-owner-author')/'guard-receipt.json':AG,R/('native-v24731-living-cambium-owner-author')/'native-source-receipt.json':A}.items():need(p.is_file()and not p.is_symlink()and sha(p)==h,'exact composed native source/optical source/old context pin changed')
 orig,meta=actual_neutral(SPEC,O,A,AG,SRC,PINS[SRC],M);q=independent_stream_compare(SPEC,orig,SRC,meta);rr=json.loads(RP.read_text());rg=json.loads(RG.read_text())
 need(rr['actual_local_original_vs_neutral_independent_decoded_byte_identity']==q and rr['sha256']==PINS[SRC]and rr['editor_native']and rg['actual_full_original_physical_assertion_coverage']is True and rg['full_single_native_process_claim']is False and rg['actual_core_original_supervisor_exact_numeric_metrics_missing']is True and rg['actual_core_original_guard_predicates_observed_pass']is True and rg['actual_neutral_master_sha256']==PINS[SRC]and rg['actual_native_reopen_receipt_sha256']==PINS[RP]and rg['actual_native_binary_sha256']==G.NATIVE_SHA,'actual independently composed exact old physical source proof/custody differs')
 parts=rg['guard_scope_proofs'];need(len(parts)==len(SCOPE)==5 and rr['actual_v24731_distinct_independent_stock_scope_composition']['all_exact_original_postconditions_executed_on_composition']is True,'exact five actual complete physical scope proof missing')
 for i,(s,nh,gh)in enumerate(SCOPE):
  path=R/(STEM+'-scope-'+s);rp=path/'native-reopen-scope.json';gp=path/'guard-receipt.json';need(sha(rp)==nh and sha(gp)==gh and parts[i]['native_scope_sha256']==nh and parts[i]['guard_scope_sha256']==gh,'actual original complete scoped physical receipt hashes differ')
  g=json.loads(gp.read_text())
  if i==0:need(g['actual_original_guard_numeric_measurements_not_persisted']is True and g['actual_root_observed_old_run_completed_and_old_guard_proof_passed_before_validate_partial']is True,'recovered core original actual predicate semantics differ')
  else:
   w=g['guard_proof'];guard=w['guard'];need(w['rc']==0 and 0<w['seconds']<G.WALL['reopen'] and w['peak_rss_kib']<G.RSS and w['min_host_kib']>=G.FLOOR and len(set(guard['cpus']))==2 and guard['as_bytes']==G.AS and guard['file_bytes']==G.FILE and guard['blocked_syscalls']==21 and guard['socket_eperm_proofs']==3,'actual old source scope original cap proof differs')
 need(rr['axis_count']==3446 and rr['native_shoot_count']==4618 and rr['v24731_actual_native_independent_body_and_owner_motion']['actual_independent_native_all_body_float32_keys_verified']['actual_native_full_body_shape_frame_count']==56 and rr['v24731_actual_native_independent_body_and_owner_motion']['actual_native_unique_owner_track_count']==64 and rr['v245_actual_native_chronological_bud_proof']['actual_native_young_bud_census']['180']['actual_visible_buds']==0,'actual source current age/branch/false-bud physical verification differs')
 return q
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--permit',choices=['ROOT_COORDINATED_RHODO_V24731_COMPOSED_TRUE_F0180_CURRENT_FIT_ONLY'],required=True);p.add_argument('--species',choices=[SPEC],required=True);p.add_argument('--mode',choices=['scout'],required=True);p.add_argument('--frames',type=int,choices=[180],required=True);p.add_argument('--shot',choices=['whole-young'],required=True);p.add_argument('--input',required=True);p.add_argument('--reopen-receipt',required=True);p.add_argument('--reopen-sha256',required=True);p.add_argument('--output',required=True);p.add_argument('--state',required=True);a=p.parse_args()
 out=Path(a.output).absolute();state=Path(a.state).absolute();stem='native-v24731-composed-local-whole-young-f0180'
 need(Path(a.input)==SRC and Path(a.reopen_receipt)==RP and a.reopen_sha256==PINS[RP] and out==R/stem and state==R/(stem+'-state') and not out.exists()and not state.exists() and not out.is_symlink()and not state.is_symlink(),'exact one current actual master/stock/fresh distinct optical paths')
 need(G.host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=500*1024**2,'same prior optical host/disk safety floor')
 before=pins();state.mkdir(mode=0o700)
 cmd=[str(G.NATIVE),'-b','--factory-startup','--disable-autoexec','-t','2','--python-exit-code','17','--python',str(V),'--','--input',str(SRC),'--sha256',PINS[SRC],'--stock-receipt',str(RP),'--stock-sha256',PINS[RP],'--output',str(out),'--frames','180','--species',SPEC,'--shot','whole-young','--samples','24']
 # Direct reuse of exact old native optical guard run/worker, unchanged
 # 420s, 2 CPU, 6GiB AS, 2800MiB peak RSS, no network, no retry.
 try:proof,count=G0.run(cmd,state)
 finally:after=pins()
 need(before==after and count==1 and proof['rc']==0 and 0<proof['seconds']<420 and proof['peak_rss_kib']<G.RSS and proof['min_host_kib']>=G.FLOOR,'actual requested original optical guarded source custody/resources differ')
 rec=out/'complete.json';j=json.loads(rec.read_text());o=j['composition'];pr=o['projection'];need(j['scene_sha256']==PINS[SRC]and j['original_local_stock_receipt_sha256']==PINS[RP]and j['species']=='Rhododendron arboreum Sm.'and j['shot']=='whole-young'and j['source_frame']==180 and j['samples']==24 and j['denoiser']=='OPENIMAGEDENOISE'and (j['width'],j['height'])==(360,640)and j['original_visibility_unchanged']and j['no_scene_save'],'actual requested true current f180 optical source/quality differs')
 need(o['exact_historical_camera_matched']is False and o['old_contextual_actual_image_sha256']==CTXIM and o['old_source_receipt_sha256']==CTXSHA and o['old_expected_camera_signature']==CTXSIG and o['actual_old_v2441_visible_false_future_resting_buds']==8 and o['actual_f180_visible_resting_buds']==0,'honest current whole living young context/actual no-future buds differs')
 need(re.fullmatch('[a-f0-9]{64}',o['camera_signature'])and pr['actual_fit_point_count']>20 and all(.025<=x<=.975 for k in ('projected_x_range','projected_y_range')for x in pr[k])and pr['camera_lens_mm']==51. and o['actual_young_organ_instances_in_fit']>0 and o['actual_minor_wood_meshes_in_fit']>0 and o['actual_exposed_connected_body_points_in_projection']>1000,'actual total current body/organ projection coverage differs')
 need(o['actual_native_f180_individual_apical_count']==58 and o['actual_native_f180_substantial_apical_count']==53 and o['actual_native_f180_substantial_retimed_existing_branch_count']==272 and o['actual_native_v245_branch_visible']==25 and o['actual_native_v245_branch_substantial']==23,'actual previously independently verified true young leaf source census differs')
 need(o['actual_live_body_wood_bounds']['max_m'][2]>0 and 0<o['native_bark_age']<=1 and abs(o['actual_local_cambial_clock']-180)<2e-5,'actual true living early bark/source age differs')
 need(len(j['outputs'])==1 and j['outputs'][0]['frame']==180 and set(x.name for x in out.iterdir())=={'complete.json','frame-0180.png'},'actual requested one source image output differs');p0=out/'frame-0180.png';need(sha(p0)==j['outputs'][0]['sha256']and p0.stat().st_size==j['outputs'][0]['size_bytes']and p0.stat().st_size<=G0.MAX_OUTPUT_BYTES,'actual one source PNG hash/size differs')
 with p0.open('rb')as f:b=f.read(24)
 need(b[:8]==b'\x89PNG\r\n\x1a\n'and struct.unpack('>2I',b[16:24])==(360,640),'actual one native portrait raster differs')
 g=dict(species=SPEC,mode='scout',scope='Actual exact composed current native source local f180 honest current full fit, old context not matched scale, no production art claim.',source_sha256=PINS[SRC],reopen_receipt_sha256=PINS[RP],reopen_guard_receipt_sha256=PINS[RG],frame_receipt_sha256=sha(rec),frames=[180],guard_proof=proof,bytes=p0.stat().st_size,native_binary_sha256=G.NATIVE_SHA,local_only=True,remote_readback_verified=False)
 (state/'render-guard-receipt.json').write_text(json.dumps(g,indent=2)+'\n');print('SEALED_GUARDED_ACTUAL_COMPOSED_RHODO_CURRENT_F180 '+json.dumps(g),flush=True)
if __name__=='__main__':main()
