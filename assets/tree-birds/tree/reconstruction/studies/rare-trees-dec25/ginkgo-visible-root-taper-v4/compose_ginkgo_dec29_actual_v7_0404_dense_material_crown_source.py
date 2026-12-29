"""All actual material-available V7 .404 crown source fan identities with
distinct measured long/short shoot physical donor classes, not added density.
Prior long28 local proof preserved; candidate short242 worlds/neighbor bounds
assembled without claiming complete contact or native appearance.
"""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual original source '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual dense crown donor source')
 base=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Combined-Crown-Source.json','38c1606bb0bf8510784d7dae89f777581b8966112906387322a3f86bb0ede710');lon=pin(D/'Ginkgo-Dec29-Actual-Long-Fan-Conforming-Vein-Relief-V2-Source.json','cfea77b52672486d026da3e98d8a162683241548b7e17b45534f071f38917b2c');qualified=pin(D/'Ginkgo-Dec29-Actual-V7-0404-Material-Leaf-Relief-V2-Source.json','d47ef5819801658cbd7d4632cd978baf03e74d8cef4934277eb92933242fa694')
 srpath=D/'Ginkgo-Dec29-Actual-Short-Fan-Conforming-Vein-Relief-Source.json';short=pin(srpath,'a11c65784f7d9b1607d6dcab9fd08bb52dc7433bc7bda15ded0749860150ec90');need(not qualified['actual_held_rows'],'actual current long-shoot donor source scope passed')
 L={x['actual_source_variant']:x for x in lon['actual_material_donor_rows']};S={x['actual_source_variant']:x for x in short['actual_material_donor_rows']};ld={x['source_id']:x for x in qualified['actual_candidate_source_actor_rows']};need(len(ld)==28 and set(S)=={0,1,2},'exact current long/short material classifications')
 key=W/'Ginkgo-Dec29-Actual-V7-0404-Root-Taper-Combined.f32le';need(sha(key)==base['actual_combined_geometry_sha256'],'actual V7 current source key');V=np.fromfile(key,'<f4').reshape(-1,3);rows=[];allbounds=[]
 for q in base['actual_original_source_actor_rows']:
  r=q['actual_original_source_actor'];i=r['index'];w=q['actual_source_display_weight'];M=np.asarray(q['actual_source_rest_matrix']);origin='original_other_held_donor';actual_old=q['actual_world_sha256'];B=q['actual_world_bounds_m'];new=None
  if i in ld:
   z=L[r['variant']];origin='actual_previous_qualified_long_shoot_material';new=np.asarray(z['actual_new_vertices_m']);need(dig(new,'<f8')==ld[i]['actual_new_donor_sha256'],'actual previous long body and veins')
  elif r['spur']>0:
   z=S[r['variant']];new=np.asarray(z['actual_new_vertices_m']);origin='actual_new_short_shoot_material_candidate'
  if new is not None:
   P=np.asarray(new*w@M.T+V[r['host']],'<f4');B=[P.min(0).tolist(),P.max(0).tolist()];actual=dig(P)
   if i in ld:need(actual==ld[i]['actual_new_world_sha256'],'actual qualified prior donor world exact')
  else:actual=actual_old
  row={'source_id':i,'actual_original_source_actor':r,'actual_original_source_weight':w,'actual_original_source_rest_matrix':M.tolist(),'actual_previous_source_world_sha256':actual_old,'actual_current_source_world_sha256':actual,'actual_current_source_world_bounds_m':B,'actual_donor_classification':origin}
  if new is not None:row['actual_source_material_donor_sha256']=dig(new,'<f8')
  rows.append(row);allbounds.append(B)
 B=np.asarray(allbounds);lo=B[:,0];hi=B[:,1];pair=np.all((lo[:,None,:]<=hi[None,:,:]+1e-9)&(hi[:,None,:]>=lo[None,:,:]-1e-9),axis=2);ix,jx=np.where(np.triu(pair,1));pairs=[(rows[i]['source_id'],rows[j]['source_id'])for i,j in zip(ix,jx)]
 cnt={k:sum(q['actual_donor_classification']==k for q in rows)for k in {q['actual_donor_classification']for q in rows}};need(cnt=={'actual_previous_qualified_long_shoot_material':28,'actual_new_short_shoot_material_candidate':242,'original_other_held_donor':36},'same exact original crown actor partition')
 result={'schema':'anuxeve.ginkgo.dec29.actual_v7_0404_dense_material_crown_source','actual_combined_source_geometry_sha256':sha(key),'actual_material_donor_classification_counts':cnt,'actual_source_actor_rows':rows,'actual_all_candidate_source_peer_aabb_overlap_pairs':pairs,'actual_whole_source_bounds_m':[lo.min(0).tolist(),hi.max(0).tolist()],'scope':'All actual material-available 306 source fan actors. Previous qualified 28 long-shoot material donor worlds exact; 242 new short-shoot physical donor+vein source world candidate; 36 old held donor rows retained. Broad actor AABB overlap is not strict peer qualification, no new IDs, no native or full realism acceptance.'};a.out.open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out),cnt,len(pairs),flush=True)
if __name__=='__main__':main()
