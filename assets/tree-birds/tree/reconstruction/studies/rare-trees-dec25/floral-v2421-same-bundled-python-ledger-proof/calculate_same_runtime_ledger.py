"""Bounded pure calculation in standalone stock Blender's bundled Python
interpreter, NOT Blender and NOT bpy. First compare known actual Cam native
ledger to same-interpreter deterministic pure author plan; stop before Rhodo
if it differs. Then calculate the Rhodo expected pure source ledger in the
same interpreter and compare every field to old host-pure evidence. No writes
to native assets or previous source; only new readable proof.
"""
import ast,hashlib,json,math,os,resource,sys,platform
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent
PY=Path('/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/4.3/python/bin/python3.11')
PYSHA='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
GUARD=ROOT/'floral-v2421-apical-native-guard-ledger/guard_native_v2421.py'
OLD=ROOT/'floral-pair-engine-v2.3-root-ribs';SRC=ROOT/'floral-v2421-apical-runtime-source'
PROOF=ROOT/'floral-v242-apical-emergence/source-apical-proof-readable-compact.json'
ACTUAL_CAM=ROOT/'floral-v2421-camellia-native-ledger-readonly/actual-apical-native-ledger-comparison/actual-native-apical-ledger-canonical.json'
def need(x,m):
 if not x:raise RuntimeError(m)
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
need(Path(sys.executable).resolve()==PY.resolve() and sha(PY)==PYSHA and sys.version_info[:2]==(3,11),'exact standalone bundled Python interpreter mismatch')
need('bpy' not in sys.modules and len(os.sched_getaffinity(0))==1,'pure one CPU execution only, no bpy')
# Resource bounds apply only to this pure computation process.
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(35,35));resource.setrlimit(resource.RLIMIT_FSIZE,(8*1024**2,8*1024**2))
need(int(next(v.split()[1]for v in Path('/proc/meminfo').read_text().splitlines()if v.startswith('MemAvailable:')))>=6*1024**2,'pure standalone host memory floor')
need(sha(GUARD)=='aa925be1baa4b37fabf467052133d93131bb498866e80a567ea15905be8ea3e7','prior exact source guard changed')
tree=ast.parse(GUARD.read_text());pins=ast.literal_eval(next(x.value for x in tree.body if isinstance(x,ast.Assign)and any(isinstance(y,ast.Name)and y.id=='PINS' for y in x.targets)))
for p,v in pins.items():
 f=GUARD.parent/p;need(f.is_file()and not f.is_symlink()and sha(f)==v,'exact original pure/source closure changed '+p)
need(sha(PROOF)=='95d4348ba4ecb8be0ed5f9fd292f70ee395de3f5d7164f065555a5e8f4485a41','prior pure evidence changed')
need(sha(ACTUAL_CAM)=='1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644','actual extracted Cam native ledger changed')
sys.path.insert(0,str(OLD));sys.path.insert(0,str(SRC))
from plant_graph import graph
from vascular_skin_final import Skin
from apical_node_plan import plan_leader_nodes,surface_plan
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':'))
def difference(old,new):
 st=dict(float_count=0,float_values_with_nonzero_difference=0,maximum_absolute_float_difference=0.,exact_discrete_scalar_count=0,changed_discrete_values=0);changed=[]
 def rec(a,b,k):
  if isinstance(a,dict):
   need(type(b)is dict and set(a)==set(b),'source field mismatch '+k)
   for v in sorted(a):rec(a[v],b[v],k+'.'+v)
  elif isinstance(a,list):
   need(type(b)is list and len(a)==len(b),'source list length mismatch '+k)
   for i,(u,v)in enumerate(zip(a,b)):rec(u,v,k+'[%d]'%i)
  elif isinstance(a,float):
   need(type(b)is float and math.isfinite(a)and math.isfinite(b),'source float type drift '+k);d=abs(a-b);st['float_count']+=1;st['float_values_with_nonzero_difference']+=d>0;st['maximum_absolute_float_difference']=max(st['maximum_absolute_float_difference'],d)
   if d:changed.append((d,k))
   need(d<=1e-10,'meaningful numeric source drift '+k)
  else:
   st['exact_discrete_scalar_count']+=1;need(type(a)==type(b)and a==b,'discrete source drift '+k)
 rec(old,new,'ledger')
 return st,[dict(field=k,absolute_difference=d)for d,k in sorted(changed,reverse=True)[:8]]
pures=json.loads(PROOF.read_text())['species'];result=[];documents={}
for slug in ('camellia-japonica','rhododendron-arboreum'):
 cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);planned,old=plan_leader_nodes(cfg,axes,sites,slug);nodes,omitted=surface_plan(skin,planned)
 doc=dict(species=slug,old_main_leader_pioneer_sites=sorted(i for i,q in old),active_nodes=nodes,omitted_collar_nodes=omitted)
 actual=canon(doc);actual_hash=hashlib.sha256(actual.encode()).hexdigest()
 oldr=next(x for x in pures if x['species']==slug);oldpure=dict(species=slug,old_main_leader_pioneer_sites=sorted(oldr['old_main_leader_pioneer_source_sites']),active_nodes=[{k:v for k,v in n.items()if k!='pure_source_surface_seats'}for n in oldr['source_nodes']],omitted_collar_nodes=oldr['omitted_phyllotactic_collar_nodes'])
 pure_hash=hashlib.sha256(canon(oldpure).encode()).hexdigest();need(pure_hash==('2bd4857a528eb30819c54c6033de387b42cb5a2078d6bd1a089dfd4cca6ca978'if slug.startswith('cam')else'4a80502716d449badd14b978066c05e37d306b5ae98926f2a2098533d5ad69b8'),'prior host source canonical SHA differs')
 diff,largest=difference(oldpure,json.loads(actual))
 if slug.startswith('cam'):
  need(actual_hash==sha(ACTUAL_CAM)and actual.encode()==ACTUAL_CAM.read_bytes(),'same bundled Python Cam exact native ledger differs; Rhodo NOT attempted')
  need(diff==dict(float_count=1650,float_values_with_nonzero_difference=43,maximum_absolute_float_difference=2.220446049250313e-16,exact_discrete_scalar_count=1599,changed_discrete_values=0),'known actual Cam native-vs-host proof differs')
 actual_known=slug.startswith('cam')
 result.append(dict(species=slug,expected_author_native_runtime_pure_canonical_sha256=actual_hash,old_host_pure_canonical_sha256=pure_hash,actual_native_canonical_exactly_compared=actual_known,actual_native_author_not_claimed_for_rhododendron=not actual_known,active_nodes=len(nodes),planned_nodes=len(planned),omitted_nodes=len(omitted),legacy_sites=len(old),every_nested_field_comparison_to_prior_host_pure=diff,largest_float_drift_fields=largest))
 documents[slug]=actual
 del skin,axes,sites
 print(slug,'pure same interpreter ledger',actual_hash,'max float drift',diff['maximum_absolute_float_difference'],flush=True)
need('bpy' not in sys.modules,'unexpected bpy import forbidden')
out=D/'same-runtime-readable-proof';need(not out.exists(),'distinct fresh readable proof required')
out.mkdir(mode=0o700)
# Cam actual data already saved independently; store only future Rhodo
# expected source bytes (clearly NOT actual authored native source).
(out/'rhododendron-expected-same-runtime-pure-ledger-canonical.json').write_text(documents['rhododendron-arboreum'])
p=dict(scope='Bounded standalone bundled Python3.11 pure exact source calculations. Known actual Cam native ledger reproduced byte-for-byte before computing Rhodo future expected ledger. No bpy, Blender process, native Rhodo authored/reopened asset, native claim or binary transfer.',source_runtime_python_sha256=PYSHA,source_runtime_python_version=platform.python_version(),one_cpu_affinity=sorted(os.sched_getaffinity(0)),as_limit_bytes=512*1024**2,cpu_limit_seconds=35,source_guard_sha256=sha(GUARD),actual_cam_native_ledger_sha256=sha(ACTUAL_CAM),prior_pure_evidence_sha256=sha(PROOF),species=result)
(out/'same-runtime-cam-calibrated-rhodo-ledger-proof.json').write_text(json.dumps(p,indent=2)+'\n')
