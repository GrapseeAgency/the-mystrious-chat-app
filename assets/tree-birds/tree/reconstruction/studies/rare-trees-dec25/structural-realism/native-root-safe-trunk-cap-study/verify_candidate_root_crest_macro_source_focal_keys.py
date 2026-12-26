"""Independent source-only calculation of exact candidate focal trunk
payloads in both root-only and combined scopes. The actual candidate
native renderer's unchanged source calculation is replayed without
importing bpy, rendering, or requiring a future native result.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
assert len(sys.argv)==2
base=Path(sys.argv[1]);folder=base/'structural-realism/native-root-safe-trunk-cap-study'
def h(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
renderer=folder/'render_actual_candidate_root_crest_macro.py'
assert sha(renderer)=='1e8cd13b527c84d2537e6ffc59769d904e148ad6be907aa152f71cda44919681'
text=renderer.read_text()
a="folder=base/'structural-realism/native-root-safe-trunk-cap-study'"
b='for i,o in roots.items():'
assert text.count(a)==text.count(b)==1
s=text[text.index(a):text.index(b)]
res=[]
for slug in ('jac','silk'):
 plan=folder/'actual-root-crest-macro-plan-attempt1'/(slug+'-fixed-root-crest-macro-camera-plan.json')
 assert sha(plan)=={'jac':'71123066439ed7feff760e8b02e59beacee8ec1bbab924215f737836b805a56b','silk':'41d124ca8d379e390785a1af12c752af7b4e3ae5e4ed9cc26daedbdaeb6fb5f9'}[slug]
 q=read(plan);out={}
 for scope in ('root','combined'):
  f=q['source_frame'];ar={'exact_upper_source_plan_sha256':{'jac':'e1b5d46472bb0eb5ae9eeb163f8f9612e149805d98f3167252cac732653d9938','silk':'299d5a4913eca9223e22480e868fc11b27653cae2927aa5fb1cff83994cd5144'}[slug]}
  e=dict(base=base,slug=slug,q=q,scope=scope,f=f,ar=ar,np=np,sha=sha,h=h,read=read)
  exec(compile(s,'source-only-extracted-focal-calculation','exec'),e)
  w=e['trunk'];assert w.shape==(13,11,3)and w.dtype==np.float32
  out[scope]=dict(full_key_sha256=e['trunk_target_sha'],lowest_three_ring_float32_sha256=h(w[:3]))
 assert out['root']['full_key_sha256']==q['actual_candidate_root_key_geometry_sha256']['0']and out['combined']['full_key_sha256']!=out['root']['full_key_sha256']
 assert out['root']['lowest_three_ring_float32_sha256']==out['combined']['lowest_three_ring_float32_sha256']
 res.append(dict(species_slug=slug,source_native_frame=f,actual_fixed_macro_plan_sha256=sha(plan),actual_replayed_scope_source_trunk_payloads=out,actual_first_three_basal_rings_equal_by_scope=True))
receipt=dict(scope='Actual pure execution of pinned candidate native renderer focal source calculation against exact retained original archive and patch receipts. No Blender execution, native candidate, visual or full-age check claim.',candidate_native_renderer_sha256=sha(renderer),actual_species_source_focal_replays=res)
print(json.dumps(receipt,ensure_ascii=False,indent=2))
