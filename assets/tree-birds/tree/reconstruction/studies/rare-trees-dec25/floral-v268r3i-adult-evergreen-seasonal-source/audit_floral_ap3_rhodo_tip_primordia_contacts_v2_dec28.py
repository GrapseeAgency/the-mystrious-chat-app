"""Independent light actual donor internal physical shell check, separate
from original wood/leaf support pass. Petiole/core seats intentional;
every complete lamina shell vs other lamina and core gets both diagonals.
No native float32 or continuous source acceptance."""
import ast,argparse,hashlib,json,math,sys,types
from pathlib import Path
import numpy as np
from floral_ap3_rhodo_supported_living_tip_v2_dec28 import build
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
p=argparse.ArgumentParser()
for k in ('engine','pose-proof','support-proof','output'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();assert not a.output.exists()
assert sha(a.pose_proof)=='95d1abb9feb44d4090980ae44bb46969da07241c9f789ffe435597bfd1e14a42'
assert sha(a.support_proof)=='8bd0834484bb8bf5d8e7392d8f9c10e457d09ff4e6c55c961bc64d3fe5241097'
assert sha(D/'floral-ap3-rhodo-tip-primordia-internal-contact-dec28-proof.json')=='43b944a862dd3b1af8dc20f3ebf94e33c35aedea84d587c453bda0c17e275f22'
prior=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py'
assert sha(prior)=='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
wanted={'tris','mesh_tri','bounded_gap','hits'}
module=ast.parse(prior.read_text());defs=[x for x in module.body if isinstance(x,ast.FunctionDef)and x.name in wanted]
assert {x.name for x in defs}==wanted;MARGIN=3e-6
exec(compile(ast.Module(body=defs,type_ignores=[]),str(prior)+' exact independent predicate functions','exec'))
sys.path.insert(0,str(a.engine))
source=(a.engine/'organs.py').read_text();assert sha(a.engine/'organs.py')=='44847b84c143e6d3a0ef01118e4a80dd732290ce6b9ed07475a9a7cd802cf847'
org=types.ModuleType('ordinary_rhodo_source_double')
exec(compile(source.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(a.engine/'organs.py')+' [independent double source]','exec'),org.__dict__)
class M(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
rows=[]
for pose in next(q['poses']for q in json.loads(a.pose_proof.read_text())['rows']if q['frame']==115):
 d=build(pose,org,M());pts=d['points'];f=d['faces'];checks=[]
 # Original leaf equation: 3×6 finite petiole vertices, 14 tube faces,
 # then (35×7×2)=490 complete shell vertices and488 shell faces.
 shells=[f[x['face_start']+14:x['face_start']+14+488]for x in d['leaves']]
 for x,leaf in zip(shells,d['leaves']):
  assert len(x)==488 and all(leaf['start']+18<=i<leaf['start']+508 for t in x for i in t)
 for diag in(0,1):
  core=mesh_tri(pts,f[:d['core_faces']],diag);s=[mesh_tri(pts,x,diag)for x in shells]
  lc=[];pair=[]
  for i,x in enumerate(s):
   c,n=hits(x,core);lc.append(dict(leaf=i,near_core_pairs=len(c),pair_tests=n,actual_shell_faces=sorted({v[0]for v in c})))
   for j,y in enumerate(s[:i]):
    c,n=hits(x,y);pair.append(dict(a=i,b=j,near_other_shell_pairs=len(c),pair_tests=n))
  checks.append(dict(diagonal=diag,leaf_core=lc,leaf_leaf=pair,pass_internal=all(x['near_core_pairs']==0 for x in lc)and all(x['near_other_shell_pairs']==0 for x in pair)))
 rows.append(dict(axis=pose['axis'],prior_core_support_receipt_pass_new_petiole_support_pending=True,checks=checks));print(pose['axis'],[(x['pass_internal'],[q['near_core_pairs']for q in x['leaf_core']],[q['near_other_shell_pairs']for q in x['leaf_leaf']])for x in checks],flush=True)
r=dict(kind='source double actual V2 tip primordial narrower petiole/thinner lamina internal contacts',actual_tip_pose_sha256=sha(a.pose_proof),actual_wood_petiole_existing_actor_support_sha256=sha(a.support_proof),exact_prior_predicate_source_sha256=sha(prior),new_candidate_source_sha256=sha(D/'floral_ap3_rhodo_supported_living_tip_v2_dec28.py'),audit_source_sha256=sha(Path(__file__)),conservative_margin_m=MARGIN,native_or_continuous_clearance=False,rows=rows,pass_internal=all(c['pass_internal']for a in rows for c in a['checks']))
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n');print('PASS'if r['pass_internal']else'HELD',sha(a.output),flush=True)
