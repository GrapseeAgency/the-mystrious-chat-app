"""Read complete six independent bounded actual source partitions; deduplicate
identical cross-partition peer pairs, preserve every hold. All 59 real rosettes
and 242 exact actors checked against all 306 current actors; no native."""
import argparse,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh aggregate')
 source=D/'Ginkgo-Dec29-Actual-V7-0404-Dense-Rosette-Cambial-Seats-V2-Source.json';h=sha(source);need(h=='78dcf9ab778495f24f6a0d914614654dfe34ee619971037a03873ba124ea3dcf','exact source')
 q=json.loads(source.read_bytes());expected={x['source_id']for x in q['actual_source_rows']};need(len(expected)==242,'actual short source actors')
 wood={};peer={};groups=[];parts=[]
 for i in range(6):
  f=D/('Ginkgo-Dec29-Actual-V7-0404-All-Rosette-Contact-Partition%d.json'%i);j=json.loads(f.read_bytes());need(j['partition']==i and j['actual_all_source_actors']==306 and j['actual_current_full_rosette_source_sha256']==h,'exact complete partition');groups+=j['actual_complete_rosette_groups'];parts.append({'partition':i,'source_file':f.name,'sha256':sha(f),'actual_target_count':j['actual_target_count'],'wood_rows':len(j['actual_scoped_wood_rows']),'peer_rows':len(j['actual_scoped_peer_rows']),'held_wood_rows':len(j['actual_held_wood_rows']),'held_peer_rows':len(j['actual_held_peer_rows'])})
  for r in j['actual_scoped_wood_rows']:
   k=(r['source_id'],r['diag']);need(k not in wood,'all source actors exactly once per triangulation');wood[k]=r
  for r in j['actual_scoped_peer_rows']:
   k=(r['source_actor_a'],r['source_actor_b'],r['diag'])
   if k in peer:need(peer[k]==r,'exact duplicate actual cross-partition peer receipt')
   else:peer[k]=r
 need(groups==q['actual_distinct_rosette_groups'] and set(wood)=={(i,d)for i in expected for d in (0,1)},'all59 complete original distinct rosettes')
 need(all((b,c,1-d) in peer for (b,c,d)in peer),'both actual triangulations per conservatively overlapping source pair')
 # Exact prior six wood remains unchanged, independently compare strict result
 # and true seat contact count; changed neighbor peers rechecked.
 old=D/'Ginkgo-Dec29-Actual-V7-0404-Short-Fan-Cluster35-Separate-Cambial-Seats-Source.json';need(sha(old)=='03a80d5200ff515d62456cefb5957378da02a51766d870af5d4b81e32def4355','actual preserved previous exact six')
 for r in json.loads(old.read_bytes())['actual_scoped_source_check_rows']:
  n=wood[r['source_id'],r['diag']];need(r['actual_held_wood_pairs']==n['actual_held_wood_pairs']and r['actual_intentional_true_material_contact_count']==n['actual_intentional_true_material_contact_count'],'prior exact six source wood predicate independently reproduced')
 broad={tuple(sorted(x))for x in q['actual_broad_bounds_possible_peer_pairs']if set(x)&expected};covered={(a,b)for a,b,d in peer}
 # Original source broad used full float32 source vertices; actual triangle
 # bounds omit degenerate material faces. Any previously counted broad pair
 # absent in triangulated check is retained explicitly rather than ignored.
 absent=sorted(broad-covered);extra=sorted(covered-broad)
 holdwood=[r for r in wood.values()if r['actual_held_wood_pairs']];holdpeer=[r for r in peer.values()if r['actual_held_peer_pairs']]
 held=set(r['source_id']for r in holdwood)|{x for r in holdpeer for x in (r['source_actor_a'],r['source_actor_b']) if x in expected}
 for z in absent:held.update(set(z)&expected)
 qualified=sorted(expected-held)
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_0404_all_rosette_contact_aggregate','actual_current_full_rosette_source_sha256':h,'actual_previous_six_scope_source_sha256':sha(old),'actual_complete_partition_files':parts,'actual_original_distinct_rosette_count':len(groups),'actual_all_short_source_actor_count':len(expected),'actual_complete_wood_row_count':len(wood),'actual_unique_peer_row_count':len(peer),'actual_complete_wood_narrow_pair_count':sum(r['actual_narrow_wood_pair_count']for r in wood.values()),'actual_unique_peer_narrow_pair_count':sum(r['actual_narrow_pair_count']for r in peer.values()),'actual_true_source_host_contact_count':sum(r['actual_intentional_true_material_contact_count']for r in wood.values()),'actual_prior_six_exact_wood_rows_reproduced':12,'actual_full_source_float32_bounds_pair_count':len(broad),'actual_full_triangle_bounds_pair_count':len(covered),'actual_float32_only_broad_pairs_held_for_explanation':absent,'actual_triangle_only_extra_broad_pairs':extra,'actual_current_fully_scoped_short_source_ids':qualified,'actual_current_held_short_source_ids':sorted(held),'actual_held_wood_rows':holdwood,'actual_held_peer_rows':holdpeer,'scope':'Actual all242 short-shoot source leaf material contacts under both source triangulations, every conservatively overlapping current actor up to306. Scope local strict interior triangle contacts, intentional seat rule, static current. No lifetime/native/art guarantee, other source actors not globally qualified.'}
 a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(qualified),len(held),len(wood),len(peer),flush=True)
if __name__=='__main__':main()
