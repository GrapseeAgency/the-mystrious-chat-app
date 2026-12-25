"""Maple V9 independent native numeric-generation diagnostic after failed
source float32 digest. No native save, no render or author retry. Compare
ALL generated float32 coordinates to exact root-local pure cache, not spot
checking a few. Original parent/geometry/source pins remain strict.
"""
import sys,json,hashlib,importlib.util
from pathlib import Path
import numpy as np,bpy
sys.dont_write_bytecode=True
def H(v):return hashlib.sha256(v).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p):
    sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
base,cache,out=map(Path,sys.argv[sys.argv.index('--')+1:]);assert not out.exists()
here=base/'japanese-maple-structural-v9';source=here/'maple_v9_author.py';oldbase=base/'japanese-maple-structural-v8-1';proof=here/'forensic-source-expected.json'
assert disk(source)=='12fd6fee777f9c4f3a43d629352e634f3c28ee017b4ee2af8bfbec542ff2ffd4' and disk(proof)=='f391748e56e5357bc31c615b03068472a9f7cb387ff63b46dcba74538d32685b'
assert disk(bpy.data.filepath)=='022dd04b84542f162e585c230ed701800a3e3f1e890415ec563d4f8a83e35dce'
A=load('maple_v9_exact_failed_source',source);V8=load('maple_prior_exact_source',oldbase/'maple_v8_author.py')
old=base/'japanese-maple-structural-v7/author_structural_maple.py';oldproof=base/'japanese-maple/native-reopen-structural-v7-clean/reopen-proof.json';api,V7proof=V8.api(old,oldproof)
donor=api['donor'](base/'japanese-maple/maple-native-author-input.json');prior=json.loads((base/'japanese-maple/native-author-guarded-structural-v8-1/reopen-proof.json').read_bytes());expect=json.loads(proof.read_bytes())
w,leaf,t,root,L,K,V,P,G,prev,grass,Vg,Fg,source_ids,tone,Gproof=A.authority(bpy,donor,V8,api,V7proof,prior,expect)
assert H(json.dumps(P['faces'],separators=(',',':')).encode())==expect['new_skin_topology_sha256']
assert disk(base/'japanese-maple/native-author-guarded-structural-v9/author.log')=='718bbb3ea19fc3cb5ea7a362b889256bae1c8c78f02cef5e66844921e7529adf'
raw=cache.read_bytes();assert len(raw)==9607140 and H(raw)=='e0d3968b3ec330d69f193c4fca59f2841d8a7a28c06b32cfc79aad8f4103bcb8'
want=np.frombuffer(raw,'<f4').reshape(15,53373,3)
rows=[];overall=0.;any_mismatch=False
for j,(k,v,obs,expected)in enumerate(zip(K,V,expect['pose_observations'],want)):
    assert H(expected.tobytes())==obs['exact_new_float32_sha256']and k.name==obs['shape_key']
    native,rr=A.skin.pose(P,L,donor['stems'],v,V[-1],obs['frame'],G);a=native.astype('<f4')
    assert a.shape==expected.shape and np.isfinite(a).all()
    neq=a.view('<u4')!=expected.view('<u4');delta=np.abs(a.astype('f8')-expected.astype('f8'));flat=np.flatnonzero(neq.reshape(-1));maxerr=float(delta.max());overall=max(overall,maxerr);any_mismatch|=bool(len(flat))
    k0=int(np.argmax(delta));i,c=divmod(k0,3);first=[dict(vertex=int(q//3),axis=int(q%3),expected=float(expected.reshape(-1)[q]),actual=float(a.reshape(-1)[q]),absolute_error=float(delta.reshape(-1)[q]))for q in flat[:8]]
    seat_generated,_=V8.seat_check(P,L,v,a.astype('f8'),obs['frame']);seat_expected,_=V8.seat_check(P,L,v,expected.astype('f8'),obs['frame'])
    assert a[49412:51512].tobytes()==expected[49412:51512].tobytes()==v[49412:].astype('<f4').tobytes()
    rows.append(dict(frame=obs['frame'],shape_key=obs['shape_key'],expected_f32_sha256=obs['exact_new_float32_sha256'],actual_native_generated_f32_sha256=H(a.tobytes()),actual_mismatched_float32_components=int(neq.sum()),actual_max_absolute_difference_m=maxerr,actual_max_difference_vertex=i,actual_max_difference_coordinate=c,actual_max_expected_value=float(expected[i,c]),actual_max_generated_value=float(a[i,c]),first_mismatch_samples=first,actual_expected_original_support_seat_error_m=float(seat_expected),actual_generated_original_support_seat_error_m=float(seat_generated),untouched_60_appended_axes_exact=True))
assert any_mismatch and disk(bpy.data.filepath)==A.MASTER
result=dict(scope='Distinct exact read-only native float comparison, no saved scene or new authoring. Proven extent of old failure, not visual acceptance.',source_native_sha256=A.MASTER,source_expected_sha256=disk(proof),actual_source_topology_sha256=expect['new_skin_topology_sha256'],source_local_expected_pose_cache_sha256=H(raw),native_python=list(sys.version_info[:3]),native_numpy=np.__version__,old_assertion_mismatch_reproduced=any_mismatch,actual_max_coordinate_error_m=overall,all_generated_coordinates_within_previous_2e_minus_7_m_reconstruction_bound=bool(overall<2e-7),actual_full_pose_comparisons=rows)
with out.open('x')as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
