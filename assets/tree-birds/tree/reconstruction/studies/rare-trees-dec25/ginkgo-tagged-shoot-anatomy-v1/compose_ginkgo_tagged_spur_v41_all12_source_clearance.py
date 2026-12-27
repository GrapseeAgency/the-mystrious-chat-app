"""Exact source composition: unchanged nine original V4 donor poses were
already fully screened; actual V41 independently optimized three changed
poses over every attached integer source frame with original old controls
reproducing exact prior negative counts. No rescoring claim on unchanged
rows. Actual donor pair intersections and native optical still separate."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
PIN={'old_plan':'b3ce2c30bb891907eccbb20146a649d6a6a1563eeef1f29cacbf9d007f96d0cb','old_full':'f19178ecce8623f3b0d0f7e1727a1ff125e1414d3f35afa05bdfe5b2c1ad8069','new_plan':'9f097db469ac7b5a0c9d25c0522354b06d70d2c78028de0d0cc14cde01994895','new_proof':'b7297f78471605a4a6fe5886194f292fee426cd939468970c6e12b943f65f627'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser()
 for n in PIN:p.add_argument('--'+n.replace('_','-'),type=Path,required=True)
 p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists()and all(sha(getattr(a,n))==h for n,h in PIN.items()),'exact four actual source plan/proof artifacts')
 o=json.loads(a.old_plan.read_text());p0=json.loads(a.old_full.read_text());n=json.loads(a.new_plan.read_text());q=json.loads(a.new_proof.read_text());need(not q['actual_held'] and q['actual_original_negative_source_sha256']==PIN['old_full']and q['actual_new_plan_sha256']==PIN['new_plan'],'exact actual new targeted source positive proof')
 rows0={r['stable_id']:r for x in o['actual_tagged_persistent_spur_axes']for r in x['actual_new_unique_petiole_seats']};rows1={r['stable_id']:r for x in n['actual_tagged_persistent_spur_axes']for r in x['actual_new_unique_petiole_seats']};need(set(rows0)==set(rows1) and len(rows0)==12,'all original stable rows retained')
 target={21644,21645,21648};changed={i for i in rows0 if rows0[i]!=rows1[i]};need(changed==target,'only three held actual source leaf poses changed')
 for i in target:
  for k,v in rows0[i].items():
   if k!='new_actual_rest_angles':need(rows1[i][k]==v,'actual original stable identity, physical seat, scale/phase exactly retained')
 for r0,r1 in zip(o['actual_tagged_persistent_spur_axes'],n['actual_tagged_persistent_spur_axes']):
  need(r0['actual_source_20_tip_repair_keys']==r1['actual_source_20_tip_repair_keys'],'exact actual original repaired mother geometry held constant in both full screens')
 oldcounts={i:sum(x['actual_far_intersections']for x in p0['actual_far_contact_witnesses']if x['stable_id']==i)for i in rows0};need({i for i,x in oldcounts.items()if x}==target,'actual complete prior full negative three stable IDs only')
 newcounts={}
 for r in q['actual_three_targeted_pose_results']:
  i=r['stable_id'];need(i in target and r['old_far_contacts']==oldcounts[i] and r['new_far_contacts']==0 and r['new_min_live_outward_dot']>.25 and rows1[i]['new_actual_rest_angles']==r['new_pose_angles'],'actual original negative exact reproduced and new zero on every attached frame')
  newcounts[i]=r['actual_all_source_attached_frames']
 need(set(newcounts)==target,'actual all three targeted donor full source dates')
 j={'schema':'anuxeve.ginkgo.tagged-spur-v41-all12-composed-actual-donor-wood-source-clearance','actual_source_pins':PIN,'actual_original_old_full_donor_frame_witnesses':p0['actual_attached_donor_frame_witness_count'],'actual_prior_unchanged_nine_safe_donor_frames':p0['actual_attached_donor_frame_witness_count']-sum(newcounts.values()),'actual_three_changed_full_donor_frame_witnesses':sum(newcounts.values()),'actual_total_far_intersections_old':sum(oldcounts.values()),'actual_total_far_intersections_new_composed':0,'actual_changed_stable_ids':sorted(target),'actual_unchanged_stable_ids':sorted(set(rows0)-target),'actual_original_spur_mother_geometry_and_all12_stable_hosts_scale_phase_exact':True,'actual_old_negative_controls_reproduced_exactly_by_new_search':oldcounts,'scope':'Exact compositional evidence: each original stable actor same true wood source geometry; nine fully screened unchanged V4 rows plus three V41 targeted full source attached integer frames. Old controls reproduced exact prior counts. Independent end-to-end V41 rerun and pair donor-vs-donor/native/optical separate; no broad acceptance.'}
 a.out.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n');print(sha(a.out),j)
if __name__=='__main__':main()
