"""Source-only exact guard creation; never runs native app. Reviewed original
supervisor body remains byte-identical. One fresh species permit required.
"""
import ast,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent;root=D.parent
base=root/'floral-v2421-rhododendron-calibrated-author-guard/guard_rhododendron_calibrated_author_only.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(base)=='53280e263129b379a89d5cfed1466a7a8a525aad515043c015a3da5f12e9d59d';s=base.read_text()
tree=ast.parse(s);pins=ast.literal_eval(next(x.value for x in tree.body if isinstance(x,ast.Assign)and any(isinstance(y,ast.Name)and y.id=='PINS' for y in x.targets)))
assert all(sha(base.parent/p)==v for p,v in pins.items())
for d,fs in {
 'floral-v243-branch-flush-bark-source':('source-branch-flush-proof.json','local-tissue-floor-source-proof.json','branch_flush_plan.py','floor_continuation.py'),
 'floral-v243-integrated-candidate':('v243-integrated-source-candidate-manifest.json','actual-original-understory-counts.json','local_cambial_tissue_bounded.py','verify_material_floor_v243.py'),
 'floral-v244-apical-evaluated-skin-source':('v244-local-physical-source-diagnostic-manifest.json','subdivided_apical_seats.py','limit_apical_seats.py','actual-cage-vs-stock-limit-local-physical-proof.json'),
 'floral-v244-integrated-physical-candidate':('v244-integrated-physical-source-candidate-manifest.json','apical_native_organs_v244.py','author_v244_candidate.py','limit_support_track.py','verify_apical_native_v244.py','verify_native_v244_candidate.py','actual-source-complete-corrected-track-proof.json','real-organ-exterior-source-bound.json','previous-camellia-physical-insertion-failure-evidence.json')}.items():
 for n in fs:pins['../'+d+'/'+n]=sha(root/d/n)
# Compare exact integrated/diagnostic manifests to all files for source hash
# identity, including no run of either verification. Guard runtime entry pins
# only needed native closure/evidence, not an attempt to execute audits.
for d,n,expected in (('floral-v244-apical-evaluated-skin-source','v244-local-physical-source-diagnostic-manifest.json','cb22589e023cc95210e436dad6c54754312bb2ba2e751bd1d553b3c53179420a'),('floral-v244-integrated-physical-candidate','v244-integrated-physical-source-candidate-manifest.json','238bf106b233637be2ec167db721bd09f45f7736d60c39fa1dfab901c1f4f153')):
 p=root/d/n;assert sha(p)==expected and all(sha(root/d/v)==h['sha256']for v,h in json.loads(p.read_text())['files'].items())
model={'camellia-japonica':dict(planned=47,nodes=44,omitted=3,legacy=18,ledger='1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644',support_keys=7255,juvenile=56,axes=2608,sites=3739,flowers=559,branch_flush=1555,vertices=32184,field=10663,local=255,grass=10918),
'rhododendron-arboreum':dict(planned=112,nodes=100,omitted=12,legacy=18,ledger='c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda',support_keys=16730,juvenile=135,axes=3446,sites=4618,flowers=524,branch_flush=1623,vertices=34265,field=10702,local=228,grass=10930)}
names={k:('Camellia-Japonica-Winter-Rose'if k.startswith('cam')else'Rhododendron-Arboreum-Crimson-Corymb')+'-v2.4.4-Limit-Surface-Branch-Tissue-Floor.blend'for k in model}
permits={k:'ROOT_COORDINATED_FLORAL_V244_'+('CAMELLIA'if k.startswith('cam')else'RHODODENDRON')+'_AUTHOR_ONLY'for k in model}
old=s;s=s[:s.index('PINS=')]+f'PINS={pins!r}\nNAME={names!r}\nPERMITS={permits!r}\nMODEL={model!r}'+s[s.index('\nAS='):s.index('def main():')]
s=s.replace('Distinct V2421 Rhododendron AUTHOR ONLY, exact same-interpreter calibrated prior pure ledger pin. Actual Cam native ledger reproduced byte-for-byte before this separate Rhododendron expected pure digest. No previous Cam retry, no reopen/render here and no native output claim.','Distinct V244 corrected native AUTHOR ONLY, exact one-species permit, same-interpreter calibrated node ledger and actual old native shape-key source physical diagnosis. No previous author/reopen retry, no native success claim.')
s+=r'''
def main():
 if len(sys.argv)>2 and sys.argv[1]=="--_worker":
  worker([int(x) for x in sys.argv[2].split(',')],sys.argv[3:]);return
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--permit",choices=sorted(PERMITS.values()),required=True);p.add_argument("--mode",choices=["author"],required=True);p.add_argument("--species",choices=sorted(NAME),required=True)
 for n in ("output","state"):p.add_argument("--"+n,required=True)
 a=p.parse_args();base=Path(__file__).resolve().parent;engine=base.parent/"floral-v244-integrated-physical-candidate";out=Path(a.output).absolute();state=Path(a.state).absolute();root=base.parent/a.species;stem="native-v244-limit-surface-author"
 need(a.permit==PERMITS[a.species],"exact root-only one species native author scope required")
 need(out.resolve()==(root/stem).resolve() and state.resolve()==(root/(stem+"-state")).resolve() and not out.is_symlink() and not state.is_symlink(),"fresh exact separate V244 author paths")
 need(not out.exists() and not state.exists() and out.parent.is_dir() and state.parent.is_dir(),"output and state must be fresh, no retries")
 need(base not in out.parents and base not in state.parents and out not in state.parents and state not in out.parents and state!=out,"disjoint source, output and state")
 need(host()>=6*1024**2 and shutil.disk_usage(out.parent).free>=400*1024**2,"host or output floor")
 pins(base);m=MODEL[a.species]
 diag=next(x for x in json.loads((base.parent/"floral-v244-apical-evaluated-skin-source/actual-cage-vs-stock-limit-local-physical-proof.json").read_text())["species"]if x["species"]==a.species)
 track=next(x for x in json.loads((engine/"actual-source-complete-corrected-track-proof.json").read_text())["species"]if x["species"]==a.species)
 exterior=next(x for x in json.loads((engine/"real-organ-exterior-source-bound.json").read_text())["species"]if x["species"]==a.species)
 need(diag["original_exact_ledger_sha256"]==track["exact_prior_node_ledger_sha256"]==exterior["source_apical_ledger_sha256"]==m["ledger"] and diag["new_candidate_local_depth_failure_count"]==track["predicted_source_local_insertion_failure_count"]==0 and track["complete_candidate_source_support_count"]==m["support_keys"] and exterior["lowest_guard_exterior_projection_lower_bound_m"]>.0025,"exact local source physical prior proof differs")
 state.mkdir(mode=0o700)
 cmd=[str(NATIVE),"-b","--factory-startup","--disable-autoexec","-t","2","--python-exit-code","17","--python",str(engine/"author_v244_candidate.py"),"--","--species",a.species,"--output",str(out)]
 try:receipt,proof=run(cmd,"author",state)
 finally:pins(base)
 q=out/NAME[a.species];r=out/"native-source-receipt.json"
 need(set(x.name for x in out.iterdir())=={q.name,r.name} and q.is_file() and r.is_file(),"unexpected native output set")
 need(q.stat().st_size<FILE and receipt["sha256"]==sha(q) and receipt["size_bytes"]==q.stat().st_size,"source byte seal mismatch")
 need(json.loads(r.read_text())==receipt,"source receipt mismatch")
 need(receipt["v24_native_juvenile_wood_count"]==6 and receipt["v24_native_individual_attached_leaf_count"]==receipt["v24_native_individual_fallen_leaf_count"]==m["juvenile"] and receipt["v24_same_adult_crown_and_root_source"] and receipt["v241_actual_surface_seat_source"] and receipt["v241_native_surface_support_count"]==6,"actual existing V241 juvenile additions absent")
 need(receipt["v242_apical_node_ledger_sha256"]==m["ledger"] and receipt["v242_legacy_main_leader_display_count"]==m["legacy"] and receipt["v242_apical_plan_count"]==m["planned"] and receipt["v242_source_actual_control_face_plan_count"]==m["nodes"] and receipt["v242_omitted_collar_plan_count"]==m["omitted"] and receipt["v242_native_support_object_count"]==receipt["v242_native_attached_leaf_object_count"]==receipt["v242_native_fallen_leaf_object_count"]==m["nodes"],"actual existing V2421 juvenile apical author ledger differs")
 need(receipt["v244_native_corrected_physical_supports"]==m["nodes"] and receipt["v244_native_corrected_source_support_samples"]==m["support_keys"] and .0002999999<=receipt["v244_minimum_native_support_tissue_inset_m"]<=receipt["v244_maximum_native_support_tissue_inset_m"]<=.0007500001,"actual corrected physical track count/inset differs")
 need(receipt["editable_axes"]==m["axes"] and receipt["sites"]==m["sites"] and receipt["open_flower_instances"]==m["flowers"] and receipt["nonroot_axes_site_and_clock_exact"] and receipt["connected_cambial_skin"]["connected_components"]==1 and receipt["connected_cambial_skin"]["boundary_edges"]==0,"existing actual adult/root/phenology topology changed")
 need(receipt["v243_existing_branch_flush_site_count"]==m["branch_flush"] and receipt["v243_added_leaf_instances"]==0 and receipt["v243_actual_local_cambial_field_vertices"]==m["vertices"] and receipt["v243_exact_outer_floor_vertices"]==2560 and receipt["v243_exact_outer_floor_faces"]==2048 and receipt["v243_exact_outer_perimeter_vertices"]==512 and receipt["v243_actual_existing_field_blade_count"]==m["field"] and receipt["curved_local_grass_blades"]==m["local"] and receipt["v243_actual_existing_grass_population"]==m["grass"] and receipt["v243_actual_existing_near_blades_converted"]>0,"actual V243 improvements not retained")
 for key,d in (("apical_node_plan.py","floral-v2421-apical-runtime-source"),("apical_native_organs.py","floral-v2421-apical-runtime-source"),("author_v244_candidate.py","floral-v244-integrated-physical-candidate"),("apical_native_organs_v244.py","floral-v244-integrated-physical-candidate"),("limit_support_track.py","floral-v244-integrated-physical-candidate"),("subdivided_apical_seats.py","floral-v244-apical-evaluated-skin-source"),("limit_apical_seats.py","floral-v244-apical-evaluated-skin-source"),("branch_flush_plan.py","floral-v243-branch-flush-bark-source"),("floor_continuation.py","floral-v243-branch-flush-bark-source"),("local_cambial_tissue_bounded.py","floral-v243-integrated-candidate")):
  need(receipt["source_sha256"][key]==PINS["../"+d+"/"+key],"actual V244 exact source closure mismatch "+key)
 result=dict(species=a.species,mode="author",guard_proof=proof,native_binary_sha256=NATIVE_SHA,source_pins=PINS,output_files={f.name:dict(bytes=f.stat().st_size,sha256=sha(f))for f in out.iterdir()if f.is_file()},model_expected_same_bundled_interpreter_ledger_sha256=m["ledger"],corrected_source_support_sample_count=m["support_keys"],author_only_not_independent_native_physical_reopen=True,local_only=True,remote_readback_verified=False)
 (out/"guard-receipt.json").write_text(json.dumps(result,indent=2)+"\n")
 print("SEALED_GUARDED_NEW_SOURCE "+json.dumps(result),flush=True)
if __name__=="__main__":main()
'''
s=s[:s.index('AS=')]+old[old.index('AS='):old.index('def main():')]+s[s.index('def main():'):]
assert s[s.index('AS='):s.index('def main():')]==old[old.index('AS='):old.index('def main():')]
ast.parse(s);assert all(sha(D/p)==h for p,h in pins.items())
out=D/'guard_v244_author_only.py';assert not out.exists();out.write_text(s)
print(len(pins),out.stat().st_size,sha(out))
