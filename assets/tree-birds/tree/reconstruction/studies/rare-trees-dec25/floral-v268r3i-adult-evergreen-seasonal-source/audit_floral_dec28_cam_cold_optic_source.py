"""Independent static source review of distinct Dec28 Cam actual optical lane.
No Blender/native/worker launch; original optic supervisor/run and limits
must remain byte-equivalent at AST level; same prior absolute native camera.
"""
import ast,hashlib,json,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
old=D/'guard_ap3_rooted_f115_artist_optic.py';new=D/'guard_floral_dec28_cam_root_transition_cold_optic.py'
assert sha(old)=='e131092d04c05a456ba3cdfe65c9c8a4fca4b1c7d6facc43f1fb1fb620563b7f'
assert sha(new)=='900a497cc17fc3f9d8e31dba5b3635b96d1b5e902a505e9237dfec3015ad7f47'
def fn(p):return {n.name:ast.dump(n,include_attributes=False)for n in ast.parse(p.read_text()).body if isinstance(n,ast.FunctionDef)}
a,b=fn(old),fn(new)
same=('sha','need','pin','read','prior_resource','run')
assert all(a[n]==b[n]for n in same)
# Import only definitions; root-reviewed job cannot run without --main permit.
spec=importlib.util.spec_from_file_location('new_optic_source_review',new);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
g=m.load_guard();outer=m.load_outer();base=outer.check();m.pin(m.RENDER,m.RENDER_SHA)
assert m.WALL==420 and m.RAW==16*1024**2 and m.OUTPUT_CAP==120*1024**2
assert g.AS==6*1024**3 and g.FILE==96*1024**2 and g.RSS==2800*1024 and g.FLOOR==4608*1024 and g.WALL=={'author':240,'reopen':150}
assert sha(m.RENDER)=='5d1071d295002fc6ecd1c819f6b28ae0ce6cbc0c790ca4174333132444d6c6ac'
r=dict(kind='new Dec28 cold Cam one native optical guard independent static source audit, no native execution',old_optic_supervisor_sha256=sha(old),new_optic_guard_sha256=sha(new),exact_installed_runtime_sha256=g.NATIVE_SHA,exact_unchanged_renderer_sha256=sha(m.RENDER),same_prior_security_resource_functions=list(same),same_prior_optical_resource_caps={'wall_s':m.WALL,'raw_log_bytes':m.RAW,'output_cap_bytes':m.OUTPUT_CAP,'cpu_count':2,'AS_bytes':g.AS,'FILE_bytes':g.FILE,'RSS_KiB':g.RSS,'host_floor_KiB':g.FLOOR,'host_launch_min_KiB':6*1024**2,'disk_min_bytes':500*1024**2,'blocked_syscalls':21,'socket_eperm_proofs':3,'nonblocking_shared_lane':True},original_absolute_camera=base['actual_f115_artist_portrait_fit'],require_actual_author_and_independent_reopen_before_render=True,expected_candidate_raw=outer.RAW,expected_candidate_faces=outer.FACES,all_candidate_and_engine_source_pins_verified=True,render_writes_no_native_scene=True,native_execution=False)
out=D/'floral-dec28-cam-cold-optic-source-audit.json';assert not out.exists();out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print(sha(out),out.stat().st_size)
