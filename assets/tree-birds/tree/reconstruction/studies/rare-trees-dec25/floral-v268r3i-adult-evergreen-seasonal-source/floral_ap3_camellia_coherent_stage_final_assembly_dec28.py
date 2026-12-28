"""Coherent larger Cam source stage assembly. Prior f115 V4 passes.
At f85/f145 apply actual qualified original blade rests; f188 only two
real pre-first-ring collar nodes using actual welded radial source.
No continuous/native acceptance."""
import hashlib,json
from pathlib import Path
from floral_ap3_camellia_coherent_young_stage_source_v4_dec28 import stage as v4
from floral_ap3_camellia_coherent_young_stage_source_v6_dec28 import stage as v6
from floral_ap3_camellia_coherent_stage_petiole_rest_dec28 import blade_pose
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def stage(f):
 assert f in(85,115,145,188);prior=D/f'floral-ap3-camellia-coherent-young-stage-f{f}-v4-dec28-proof.json';q=json.load(open(prior));old_by={x['name']:x for x in q['actual_actor_world_rows']};skin,O,W,F,old,rows,affected=(v6(f)if f==188 else v4(f));assert phash(O)==q['actual_old_wood_sha256']and phash(W)==q['actual_new_wood_sha256']and fhash(F)==q['actual_faces_sha256']and set(rows)==set(old_by)
 target={85:(3802,),115:(),145:(3773,),188:(3739,3743)}[f];assert set(target)=={r['site']for r in q['checks']if not r['pass_local']}
 if f in(85,145):
  i=target[0];n='leaf-'+str(i);p=D/f'floral-ap3-camellia-coherent-stage-f{f}-site{i}-rest-dec28-proof.json';receipt=json.load(open(p));assert receipt['pass_local']and receipt['actual_selected']['mode']=='blade'and receipt['actual_selected']['value']==-.12;Z,m=blade_pose(rows[n]['points'],-.12);assert phash(Z)==receipt['actual_new_world_sha256'];rows[n]['points']=Z
 for n,x in rows.items():
  assert fhash(x['faces'])==old_by[n]['faces_sha256']and phash(old[n]['points'])==old_by[n]['original']
  if n not in {'leaf-'+str(i)for i in target}:assert phash(x['points'])==old_by[n]['candidate'],n
 return skin,O,W,F,old,rows,affected,target,q
