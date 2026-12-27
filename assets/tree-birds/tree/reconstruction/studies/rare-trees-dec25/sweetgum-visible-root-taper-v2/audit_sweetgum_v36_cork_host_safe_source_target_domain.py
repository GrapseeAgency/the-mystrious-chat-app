"""Exact metadata-only source domain for local tissue-age old physical cork
geometry: selected order2/3 existing cork-bearing whole-ring targets, no
organ host or source socket/neighbor ring touched. No full shape scan."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from root_taper_source import sha,digest,need,CACHE
AUDIT='1a53f4ba80a3752ff37dc4c5e0e89ee6ef6486c805ae96d6ac2f7d09fb5a8b68'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','audit','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.audit)==AUDIT,'exact original confirmed global-cork source chronology');c=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(c)==CACHE,'exact stock-bound original source');j=json.loads(c.read_text());m=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());nv=j['expected_source_counts'][0]
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le','Original-Organ-Rows.json'):need(sha(a.cache/n)==j['members'][n]['sha256'],'actual original source metadata '+n)
 dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');hosts={r['host']for rr in json.loads((a.cache/'Original-Organ-Rows.json').read_text())for r in rr};hm=np.zeros(nv,bool);hm[np.asarray(sorted(hosts),np.int32)]=True
 out=[];ids=[];held=[]
 for r in m['axes']:
  if r['order']not in (2,3)or not r['cork']:continue
  s=r['sides'];n=r['rings'];ring=dense[m['offset'][r['id']]:m['offset'][r['id']]+s*n].reshape(n,s);bad=np.any(ring<0,axis=1)|np.any(hm[np.maximum(ring,0)],axis=1);guard=bad.copy();guard[1:]|=bad[:-1];guard[:-1]|=bad[1:];guard[0]=guard[-1]=True;safe=np.flatnonzero(~guard)
  if len(safe):
   ix=ring[safe].ravel();need(np.all(ix>=0)and not hm[ix].any(),'exact selected source ring has no actual host');ids.extend(ix);out.append({'axis':r['id'],'order':r['order'],'source_safe_ring_stations':safe.tolist(),'actual_selected_target_vertices':len(ix)})
  else:held.append({'axis':r['id'],'order':r['order'],'actual_reason':'original socket/organ and neighboring ring protections cover all source rings'})
 ids=np.unique(np.asarray(ids,np.int32));need(len(ids)>0 and not hm[ids].any(),'actual nonempty source safe physical old cork target domain')
 j={'schema':'anuxeve.sweetgum.v36-actual-host-safe-existing-cork-local-tissue-source-target-domain','actual_original_chronology_audit_sha256':AUDIT,'actual_eligible_existing_cork_axes':out,'actual_fully_protected_existing_cork_axes':held,'actual_target_vertex_ids_sha256':digest(ids),'actual_target_count':len(ids),'actual_original_host_target_overlap':0,'scope':'Actual metadata-only exact original order2/3 selected older cork ring source target domain. Protected all true organ/socket chains and neighboring rings; source shape correction and strict geometry clearance not evaluated.'};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(out),len(held),len(ids),flush=True)
if __name__=='__main__':main()
