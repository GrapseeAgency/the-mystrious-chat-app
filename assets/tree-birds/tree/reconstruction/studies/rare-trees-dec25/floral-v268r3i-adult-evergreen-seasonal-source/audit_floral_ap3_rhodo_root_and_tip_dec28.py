"""Run the exact ordinary grade audit once for Rhodo, then reuse the actual
in-memory original AP3 graph/skin to measure the real juvenile tip candidates.
No geometry donor or native acceptance is implied by a pose witness."""
import argparse,hashlib,json,sys,runpy,math
from pathlib import Path
from floral_ap3_rhodo_living_tip_primordia_dec28 import live_tip_poses
P=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
for k in ('engine','manifest','root-output','tip-output'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(P/'audit_floral_ap3_juvenile_root_transition_dec28.py')=='28ddba0803fc8eec27664d7d8c4f8fd72c440661aebd19c7ba08df785ce1a8b6'
assert not a.tip_output.exists()
sys.argv=[str(P/'audit_floral_ap3_juvenile_root_transition_dec28.py'),'--engine',str(a.engine),'--manifest',str(a.manifest),'--output',str(a.root_output),'--species','rhododendron-arboreum']
g=runpy.run_path(sys.argv[0],run_name='__main__')
skin=g['skin'];rows=[]
for f in (105,115,129):
 pts=skin.positions(f);poses=live_tip_poses(skin,pts,f)
 for x in poses:
  assert math.isclose(sum(q*q for q in x['tangent']),1.,abs_tol=1e-10)
  assert x['seat_inset_m']>0 and 0<x['scale']<=.88
 rows.append(dict(frame=f,actual_original_raw_sha256=g['poshash'](pts),poses=poses))
receipt=dict(kind='fresh actual original Rhodo AP3 terminal cap pose witness, source only',source_manifest_sha256=sha(a.manifest),root_audit_receipt_sha256=sha(a.root_output),tip_candidate_source_sha256=sha(P/'floral_ap3_rhodo_living_tip_primordia_dec28.py'),source_audit_sha256=sha(Path(__file__)),donor_native_or_contact_claim=False,rows=rows)
a.tip_output.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print('TIP_POSE',sha(a.tip_output),[(r['frame'],[(x['axis'],x['scale'])for x in r['poses']])for r in rows],flush=True)
