"""Source-only local aging of existing actual Sweetgum cork wings on
selected older order2/3 woody branchlets. No new wings on previously
noncork axes, and newest order4/5 tips stay completely unchanged.
Use exact raw original ring coordinates and the exact original radial
source formula to recover living radial frames; move only safe
non-organ-host, non-collar ring vertices inward from excessive global
tree-age cork to locally developing cork. Actual strict local/global
clearance and complete independent native chart/stock separate."""
import argparse,json,math,hashlib
from pathlib import Path
import numpy as np
from root_taper_source import sha,digest,need,CACHE
AUDIT='1a53f4ba80a3752ff37dc4c5e0e89ee6ef6486c805ae96d6ac2f7d09fb5a8b68'
def sm(a,b,x):q=float(np.clip((x-a)/(b-a),0,1));return q*q*(3-2*q)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','audit','out','proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and not a.proof.exists()and sha(a.audit)==AUDIT,'actual exact original cork chronology evidence and fresh source')
 cm=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(sha(cm)==CACHE,'exact actual source cache');j=json.loads(cm.read_text());m=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());nv=j['expected_source_counts'][0]
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le','Original-Organ-Rows.json'):need(sha(a.cache/n)==j['members'][n]['sha256'],'actual exact original living wood source '+n)
 sf=a.stage/'source-stage-manifest.json';need(sha(sf)=='90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb','exact original source stage');sj=json.loads(sf.read_text());sg=a.stage/'reconstructed_cambial_geometry.py';need(sha(sg)==sj['files'][sg.name]['sha256']==sj['candidate_source_sha256'],'exact actual original radial geometry formula')
 md=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');hosts={r['host']for rr in json.loads((a.cache/'Original-Organ-Rows.json').read_text())for r in rr};hostmask=np.zeros(nv,bool);hostmask[np.asarray(sorted(hosts),np.int32)]=True
 eligible=[];protected=[];ids=[]
 for r in m['axes']:
  if r['order']not in (2,3)or not r['cork']:continue
  s=r['sides'];n=r['rings'];ring=md[m['offset'][r['id']]:m['offset'][r['id']]+s*n].reshape(n,s);bad=np.any(ring<0,axis=1)|np.any(hostmask[np.maximum(ring,0)],axis=1)
  # Parent socket apertures and every real organ host have a protected
  # neighboring ring band. No new shape edit of any true host/collar.
  guard=bad.copy();guard[1:]|=bad[:-1];guard[:-1]|=bad[1:];guard[:1]=True;guard[-1:]=True;safe=np.flatnonzero(~guard)
  if not len(safe):protected.append({'axis':r['id'],'reason':'all source ring stations protected by actual socket/organ and neighboring overlap'});continue
  rows=[]
  for k in safe:
   if k==0 or k==n-1:continue
   target=ring[k];need(np.all(target>=0)and not hostmask[target].any(),'actual no original organ host or missing source ring edited')
   w=.47 if (guard[k-1]or guard[k+1])else .93;w=.55 if len(safe)==1 else w;u=k/(n-1);theta=np.arange(s)*math.tau/s;bare=r['cork']*(np.maximum(0,np.cos(2*theta+r['phase']))**8+.46*np.maximum(0,np.cos(3*theta+r['phase']+.7))**12)*math.sin(math.pi*u)**1.3
   other=(.033*np.cos(3*theta+r['phase']+1.3*u)+.014*np.sin(5*theta+2*u))*max(.40,1-.55*u)+.026*np.cos(7*theta+r['phase']+.8*math.sin(5*u));mod=np.asarray(other+bare,np.float32)
   rows.append({'actual_ring':int(k),'actual_orig_vertex_ids':target.tolist(),'axial_weight':w,'local_tissue_birth_age':float(r['start']+.32*(r['full']-r['start'])*u),'old_cork_bare_relative':bare.tolist(),'old_full_radial_modulation_f32':mod.tolist(),'actual_cos_f32':np.cos(theta).astype(np.float32).tolist(),'actual_sin_f32':np.sin(theta).astype(np.float32).tolist()});ids.extend(target)
  if rows:eligible.append({'axis':r['id'],'order':r['order'],'actual_original_cork_trait':r['cork'],'actual_selected_source_rings':rows})
 ids=np.unique(np.asarray(ids,np.int32));need(len(ids)>0 and not hostmask[ids].any(),'actual selective eligible physical cork-bearing old woody twig rows, true hosts untouched')
 mask=np.ones(nv,bool);mask[ids]=False;ages=j['keyages'];proof=[];delta_max=0.;fit_max=0.;changed=[]
 for age in ages:
  n='Wood-Age-'+format(age,'.3f').replace('.','p')+'.f32le';need(sha(a.cache/n)==j['members'][n]['sha256'],'actual exact original raw wood shape key');V=np.memmap(a.cache/n,dtype='<f4',mode='r',shape=(nv,3));W=V.copy();g=sm(.07,.82,age);total=0
  for a0 in eligible:
   for r in a0['actual_selected_source_rings']:
    ix=np.asarray(r['actual_orig_vertex_ids'],np.int32);Q=V[ix].astype(float);c=np.asarray(r['actual_cos_f32']);s=np.asarray(r['actual_sin_f32']);mod=np.asarray(r['old_full_radial_modulation_f32'],np.float32)
    # Actual source radius factor uses float32 original mod/cos/sin.
    radius=(1.+mod*np.float32(g)).astype(np.float32).astype(float);A=np.column_stack((np.ones(len(ix)),radius*c,radius*s));basis=np.linalg.lstsq(A,Q,rcond=None)[0];fit=float(np.linalg.norm(A@basis-Q,axis=1).max());fit_max=max(fit_max,fit);need(fit<2e-6,'actual raw source ring consistent with original exact geometry radial formula')
    t=age-r['local_tissue_birth_age'];local=min(g,sm(.07,.29,t));w=r['axial_weight'];bare=np.asarray(r['old_cork_bare_relative']);d=(local-g)*w*bare;move=(d*c)[:,None]*basis[1]+(d*s)[:,None]*basis[2];W[ix]=(Q+move).astype(np.float32);delta_max=max(delta_max,float(np.linalg.norm(W[ix]-V[ix],axis=1).max()));total+=int(np.count_nonzero(np.any(W[ix]!=V[ix],axis=1)))
  need(np.array_equal(W[mask],V[mask])and np.array_equal(W[hostmask],V[hostmask])and np.isfinite(W).all(),'actual all other original root, lower branch collar, young tips and organ hosts retained byte-exact')
  proof.append({'age':age,'actual_original_native_source_sha256':digest(V),'actual_corrected_source_sha256':digest(W),'actual_corrected_selected_rows_sha256':digest(W[ids]),'actual_changed_source_vertices':total});changed.append(total);print(age,total,flush=True)
 doc={'schema':'anuxeve.sweetgum.v36-existing-physical-cork-local-tissue-age-source-plan','actual_original_cork_chronology_audit_sha256':AUDIT,'actual_source_cache_sha256':CACHE,'actual_selected_existing_cork_axes':eligible,'actual_fully_protected_cork_axes':protected,'actual_target_ids':ids.tolist(),'actual_source_keys':proof,'scope':'Physical source removes only excessive existing globally gated cork component on host/collar-safe order2/3 branchlet ring rows; eventual locally mature selective wings remain, original youngest tips and real organ/collar/root rows unchanged. Actual radial source fits from exact original raw ring coordinates and stage formula. Full source triangle clearance, combined mother chart, evaluated native age/geometry, optical art separate.'};a.out.write_text(json.dumps(doc,sort_keys=True,separators=(',',':'))+'\n');p0={'schema':'anuxeve.sweetgum.v36-existing-physical-cork-local-tissue-age-source-proof','actual_plan_sha256':sha(a.out),'actual_selected_older_cork_axes':len(eligible),'actual_fully_protected_cork_axes':len(protected),'actual_source_target_vertices':len(ids),'actual_max_original_raw_ring_formula_fit_residual_m':fit_max,'actual_max_geometric_cork_radial_correction_m':delta_max,'actual_source_shape_key_count':len(proof),'actual_max_changed_source_rows_per_key':max(changed),'actual_all_original_organ_hosts_and_other_source_rows_exact':True,'actual_strict_source_clearance_checked':False,'scope':doc['scope']};a.proof.write_text(json.dumps(p0,indent=2,sort_keys=True)+'\n');print(sha(a.out),sha(a.proof),len(eligible),len(ids),fit_max,delta_max,flush=True)
if __name__=='__main__':main()
