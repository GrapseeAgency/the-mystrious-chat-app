"""Compose exact current 306-actor source and reconcile static contact lineage.
Every changed actor independently checks its current wood and every actual
current peer before acceptance; later changed actor rechecks earlier changed
actors. Unchanged actor pairs and wood remain byte-identical. No new claims
for unrelated source actors, time/season/optics/native. Retain every held row.
"""
import argparse,json,hashlib,itertools
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def clear(q):return len(q)==2 and {x['diag']for x in q}=={0,1}and not any(x['actual_held_wood_pairs']or x['actual_held_peer_pairs']for x in q)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--twist312-sha');p.add_argument('--batch4-sha');a=p.parse_args();need(not a.out.exists(),'fresh source contact lineage')
 dense=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Material-Crown-Source.json','d5f79951665c51db53b279f96a3ffe705ab865dce6352366e3498ce4e37231ba');src=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Rosette-Cambial-Seats-V2-Source.json','78dcf9ab778495f24f6a0d914614654dfe34ee619971037a03873ba124ea3dcf');agg=pin(D/'Ginkgo-Dec29-Actual-V7-0404-All-Rosette-Contact-Aggregate.json','28d68d50ade4bf3f244becad8fb542150709f487c1d3d9112bc59c72b74901f4')
 donors=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json','a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');don={q['actual_source_variant']:q for q in donors['actual_material_donor_rows']};curves=pin(D/'Ginkgo-Dec29-Actual-Short-Fan-Petiolar-Curve-Donors-V2-Source.json','178272a864e5a9ef199f60761351c6d6a3746404e397c84a0f59b5fea41f03fc')
 W=a.workspace;key=W/'Ginkgo-Dec29-Actual-V7-0404-Root-Taper-Combined.f32le';need(sha(key)=='dc29963dd040a7ecc4b43fdeea7f70ba4082c6ad552a16f784a401571b961636','actual unchanged wood geometry');V=np.fromfile(key,'<f4').reshape(-1,3)
 paths=[('Ginkgo-Dec29-Actual-V7-0404-Rosette-Partition0-Material-Roll-Correction.json','0cbcf3feeba2e296d7815a51b308ab1103b4d5b3309d52b6016450779b12fe76'),('Ginkgo-Dec29-Actual-V7-0404-Rosette-Root-Twist-Batch0.json','c93a1a61959e4e333117980d01ba8924db8bf157d86770edac688f0944064aa2'),('Ginkgo-Dec29-Actual-V7-0404-Rosette-Root-Twist-Batch1.json','5c17dfa3c6dce049f59f76e472930e477c1be945cf63734a010d019da47514bd'),('Ginkgo-Dec29-Actual-V7-0404-Rosette-Material-Curve-Correction.json','409e85754f1a359a6a33801bf609cb9b9017a1a3e48d8e4bf45aeb37114ce826')]
 need(a.twist312_sha=='741c09793be01121528913f63637eaf283e536cf654848b59313e01c0fa4b111','actual fixed previous source twist312');paths.append(('Ginkgo-Dec29-Actual-V7-0404-Rosette-Material-Curve-Twist312.json',a.twist312_sha));paths.extend([('Ginkgo-Dec29-Actual-V7-0404-Rosette-Peer-Twist-Batch0-Fixed-Replay.json','01e6b0e2eb72fbadab9529d55d47f1659d2026db02d3e29940420e0f35ad5af1'),('Ginkgo-Dec29-Actual-V7-0404-Rosette-Peer-Material-Curve-Direct.json','4ecf6cf01fc068ced3461ead7211d7b2e7f16e69b65432330785dbf264dc167f')])
 paths.extend([('Ginkgo-Dec29-Actual-V7-0404-Rosette-Peer-Curve-Batch0.json','cc3b6ccc8c75ee71cf0ed67bcf3635998d8cab7044ff38cfda02c543e62137ca'),('Ginkgo-Dec29-Actual-V7-0404-Rosette-Peer-Curve-Batch1.json','094b5f6f08da0f328438899fc43686470c9d7c75271e8c4db1fd4ebbfe253386'),('Ginkgo-Dec29-Actual-V7-0404-Rosette-Peer-Curve-Batch2.json','cbefa2455b55517ad50fa0688754ab81978ec5813d02cb373f7ee1ed9ab2ac98')])
 need(a.batch4_sha=='a0bc66e56c85af0378512f511d0cd98550c13d93d11c4f2da27238d8826c5c71','actual exact previous final batch4');paths.append(('Ginkgo-Dec29-Actual-V7-0404-Rosette-Peer-Curve-Batch4.json',a.batch4_sha));paths.extend([('Ginkgo-Dec29-Actual-V7-0404-Rosette-Analytical-Pair0.json','1510c4d45831dfb516d56c45650ac106f998c77490044fe2b39787160da2ed6a'),('Ginkgo-Dec29-Actual-V7-0404-Rosette-Analytical-Pair1.json','fc3a04e4b2a9326dd7346ee11661726b2f09c56c220ff6c32e60fdbdf24be950')])
 current={q['source_id']:dict(q)for q in src['actual_source_rows']};prior={i:dict(q)for i,q in current.items()};changed={};steps=[]
 for n,h in paths:
  q=pin(D/n,h);final={r['source_id']:r['actual_final_wood_and_all_peer_rows']for r in q['actual_final_target_rows']}
  for x in q['actual_changed_source_rows']:
   i=x['source_id'];need(i in current and i not in changed and i not in range(40,46) and clear(x['actual_final_checks']) and clear(final[i]),'actual changed actor accepted exact final/current checks on both diagonals');old=current[i];r=old['actual_original_source_actor'];weight=old['actual_source_display_weight'];need(r==x['actual_original_source_actor'] and x['actual_source_weight']==weight,'original identity/clock/weight unchanged');M=np.asarray(x['actual_source_rest_matrix']);host=x['actual_current_source_host'];v=np.asarray(don[r['variant']]['actual_new_vertices_m']);donor=dig(v,'<f8')
   if 'actual_curve_source_file'in x:
    f=W/'ginkgo-dec29-actual-short-fan-petiolar-curve-donors-v2'/x['actual_curve_source_file'];need(sha(f)==x['actual_curve_donor_sha256']and donor==x['actual_original_donor_sha256'],'actual physical exact rooted petiole curve');v=np.fromfile(f,'<f8').reshape(-1,3);donor=dig(v,'<f8')
   P=np.asarray(v*weight@M.T+V[host],'<f4');need(dig(P)==x['actual_current_world_sha256'] and np.array_equal(np.asarray([P.min(0),P.max(0)]),np.asarray(x['actual_current_source_world_bounds_m'])),'actual exact current world and bounds')
   z=dict(old);z.update(actual_current_source_host=host,actual_current_source_rest_matrix=M.tolist(),actual_current_source_world_sha256=dig(P),actual_current_source_world_bounds_m=[P.min(0).tolist(),P.max(0).tolist()],actual_donor_source_sha256=donor,actual_current_curve_source_file=x.get('actual_curve_source_file'),actual_last_contact_source_sha256=h);current[i]=z;changed[i]=h
  steps.append({'exact_receipt_name':n,'sha256':h,'actual_changed_source_ids':[x['source_id']for x in q['actual_changed_source_rows']],'actual_held_target_ids':[r['source_id']for r in q['actual_held_rows']]})
 # Last changed endpoint's proof covers all prior state peers, later changes
 # independently compare against this exact state. Thus every pair with at
 # least one changed endpoint has a subsequently checked clear result.
 oldwood=agg['actual_held_wood_rows'];oldpeer=agg['actual_held_peer_rows'];wood=[r for r in oldwood if r['source_id']not in changed];peer=[r for r in oldpeer if r['source_actor_a']not in changed and r['source_actor_b']not in changed]
 need(not agg['actual_float32_only_broad_pairs_held_for_explanation'],'prior exact broad pair coverage complete')
 held={r['source_id']for r in wood}|{i for r in peer for i in (r['source_actor_a'],r['source_actor_b']) if i in current}
 # Actual current all actor bounds reconstructed; any new candidate pair
 # must touch a changed actor, otherwise exact previously screened pair.
 oldB={q['source_id']:q['actual_current_source_world_bounds_m']for q in dense['actual_source_actor_rows']};oldB.update({i:q['actual_current_source_world_bounds_m']for i,q in prior.items()});newB=dict(oldB);newB.update({i:q['actual_current_source_world_bounds_m']for i,q in current.items()})
 def pairs(B):
  return {tuple(sorted((i,j)))for i,j in itertools.combinations(B,2)if {i,j}&set(current) and np.all(np.asarray(B[i][0])<=B[j][1])and np.all(np.asarray(B[j][0])<=B[i][1])}
 oldpairs=pairs(oldB);newpairs=pairs(newB);newpairs0=newpairs-oldpairs;need(all(set(z)&set(changed)for z in newpairs0),'every new current broad pair touches actual independently examined changed source actor');need(len(oldpairs)==243,'actual previous exact 243 source bounds pairs')
 untouched=[i for i in current if i not in changed];need(all(current[i]==prior[i]for i in untouched),'actual untouched short source byte-identical, clocks and shape exact')
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_0404_rosette_current_source_contact_lineage','actual_prior_current_lineage_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0404-Rosette-Current-Lineage-V4.json'),'actual_analytical_pair2_held_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0404-Rosette-Analytical-Pair2-Held.json'),'actual_held_disjoint_batch3_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0404-Rosette-Peer-Curve-Batch3-Held.json'),'actual_prior_full_aggregate_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0404-All-Rosette-Contact-Aggregate.json'),'actual_source_current_short_actor_rows':list(current.values()),'actual_short_actor_count':len(current),'actual_total_source_actor_count':306,'actual_contact_lineage_steps':steps,'actual_current_changed_actor_ids':sorted(changed),'actual_unchanged_short_source_count':len(untouched),'actual_previous_broad_pair_count':len(oldpairs),'actual_current_broad_pair_count':len(newpairs),'actual_new_broad_pairs_with_later_clear_changed_endpoint':sorted(newpairs0),'actual_current_held_wood_rows':wood,'actual_current_held_peer_rows':peer,'actual_current_scoped_clear_short_actor_ids':sorted(set(current)-held),'actual_current_held_short_actor_ids':sorted(held),'scope':'Exact discrete current material source. Original immutable unchanged geometry pairs retain original full static contact receipt. Every changed actor independently accepted after wood and all actual current peer checks; any later changed endpoint rechecks again against prior accepted actor; thus all new broad pairs touch a later directly clear source endpoint. Current source lineage still has explicit remaining holds; no native/optic/lifecycle/full other-source acceptance.'}
 a.out.open('x').write(json.dumps(result,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(changed),len(current)-len(held),len(held),flush=True)
if __name__=='__main__':main()
