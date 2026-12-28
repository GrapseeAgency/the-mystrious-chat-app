"""Static review only. Verify actual source/contract pins and shared installed
runtime supervisor; compile but never execute native author/reopen. Actual
Cam author/reopen prerequisite is deliberately not invented or waived."""
import hashlib,json,ast,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
P=D/'guard_floral_dec28_rhodo_composed_cold_native.py'
assert sha(P)=='a77d738c432cad3f329ed80127d7754d97313b5ea3d437939104dda8c0350ea7'
spec=importlib.util.spec_from_file_location('ordinary_review_rhodo_candidate',P);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
q=m.check();g=m.load(m.S,'ordinary_review_shared_native_security')
assert g.NATIVE==Path('/usr/bin/blender')and g.NATIVE_SHA==m.N_SHA and g.AS==6*1024**3 and g.FILE==96*1024**2 and g.RSS==2800*1024 and g.FLOOR==4608*1024 and g.WALL=={'author':240,'reopen':150}and g.RAW==8*1024**2
old=D.parent/'floral-pair-engine-v2.3-root-ribs'/'guard_native_author.py'
def f(p):return{name.name:ast.dump(name,include_attributes=False)for name in ast.parse(p.read_text()).body if isinstance(name,ast.FunctionDef)}
a,b=f(old),f(m.S);assert all(a[n]==b[n]for n in a if n!='main')
au=m.A.read_text();re=m.V.read_text()
compile(au,str(m.A),'exec');compile(re,str(m.V),'exec')
assert "fitpoints=visible_core_points(basepoints,mesh_grade)" in au and "baseline_coords[i]" in au and "new native" not in au
assert "portrait_fit(fitpoints)" in re and "extra==ar['actual_qualified_new_actor_native_source_readback']" in re
assert "verify_actual_obj(o,'tip-'" in au and "verify_actual_obj(o,'tip-'" in re and "exact_expected(" in au and "exact_expected(" in re
assert 'cam_proof(a,g)'in P.read_text()
r=dict(kind='distinct installed-runtime Rhodo compact actual composed source author/reopen static review, no native run',actual_source_manifest_sha256=m.M_SHA,candidate_contract_sha256=m.C_SHA,actual_composed_source_proof_sha256=m.Q_SHA,actual_author_source_sha256=sha(m.A),actual_reopen_source_sha256=sha(m.V),outer_guard_sha256=sha(P),shared_original_security_core_sha256=sha(m.S),installed_runtime_sha256=m.N_SHA,original_security_resource_functions_ast_identical=True,actual_Cam_runtime_author_and_independent_reopen_prerequisite=True,cam_prerequisite_not_run_or_assumed=True,source_qualified_changed_actor_count=5,expected_candidate_raw_wood=q['new_root_raw_sha256'],expected_candidate_faces=q['new_root_faces_sha256'],independent_source_double_margin_m=3e-6,actual_native_world_error_max_m=1e-6,original_camera_reconstruction_not_candidate_reframing=True,source_compile_pass=True,all_source_pins_verified=True,native_execution=False)
out=D/'floral-dec28-rhodo-composed-cold-native-static-source-audit.json';assert not out.exists();out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(out),out.stat().st_size)
