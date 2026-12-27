"""V57 actual same-host quad triangular crossing correction. The original
source point sat above whichever triangle contains its UV, yet an interior
ribbon triangle spanned the alternate original warped wood triangle plane.
Exact held-face forensics proved all16 hits on actual primary host faces
80/176, no neighboring anatomy. Preserve original connected width, crest,
longitudinal fractures, faces and source host identities. Add the minimum
outward support only when a real source triangle half-space demands it.
All four actual possible triangle planes of each true native quad, and both
true adjacent host quads at shared anatomical rings. Full independent strict
source interior proof still mandatory. No native launch."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from ginkgo_v57_connected_longitudinal_physical_cortex_ribbons_source import point as prior_point,V47,CACHE,sha,digest,need,normal
R=Path(__file__).resolve().parent.parent;sys.path.insert(0,str(R/'ginkgo-visible-root-taper-v4'))
from ginkgo_root_taper_v41_monotone import setup,transform
from ginkgo_v46_rounded_root_shoulder_source import correct,domains
from ginkgo_v47_gradual_root_grade_recession_source import recess
PLAN='06a6bc0eb15a29236f14189348c1e448ce7ad0cbea86ef043b8ef3f4e49d0fce';POINT='8b17f0aaec8e5e3edb31b3c789ff94bdeb8a747e3aca517e8434648add659e1c';FORENSIC='e9440090a7a629f77268570e5bff24fd8a2e6603fa49f581df2c5776533f47e5';PARTIAL='4813ffb8209890f3474b44cf8624c94c0c365e3f98ad52941af5e2663ade49d9';MARGIN=.000105;MAX_ADD=.0018
TRI=((0,1,2),(0,2,3),(0,1,3),(1,2,3))
def supported(V,row,age):
 base,prior_clear,hidden=prior_point(V,row,age)
 if age<=.30:return base,prior_clear,hidden,0.,0.
 qs=[V[np.asarray(row['primary_host'])].astype(float)]
 if row['secondary_host']is not None:qs.append(V[np.asarray(row['secondary_host'])].astype(float))
 norms=[normal(q)for q in qs];N=np.sum(norms,axis=0);N/=max(float(np.linalg.norm(N)),1e-12);need(np.linalg.norm(N)>.99,'actual pre-existing visible source quad exterior orientation');P=base.astype(float);planes=[];add=0.;prior_min=float('inf')
 for q,nq in zip(qs,norms):
  for k in TRI:
   a,b,c=q[list(k)];n=np.cross(b-a,c-a);ln=float(np.linalg.norm(n));need(ln>1e-12,'actual visible source native supporting triangle is nondegenerate');n/=ln
   if np.dot(n,nq)<0:n=-n
   dn=float(np.dot(n,N));need(dn>.60,'actual visible source true triangle plane outward support');h=float(np.dot(P-a,n));prior_min=min(prior_min,h);add=max(add,(MARGIN-h)/dn);planes.append((a,n))
 need(add<=MAX_ADD,'actual source need for continuous support exceeds restrained 1.8mm physical allowance; local geometry revision required')
 Q=(P+N*add).astype(np.float32) if add>0 else base;clear=min(float(np.dot(Q.astype(float)-a,n))for a,n in planes);need(clear>=MARGIN-2e-7,'actual all four source supporting triangle halfspace exterior clearances')
 return Q,clear,False,add,prior_min
def point(V,row,age):
 q,c,h,_,_=supported(V,row,age);return q,c,h
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','root-proof','old-plan','old-point-proof','negative','forensic','out','proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and not a.proof.exists(),'fresh actual geometry correction distinct V571 outputs');cm=a.cache/'Reconstructed-Cambial-Source-Cache.json'
 for f,h in ((cm,CACHE),(a.root_proof,V47),(a.old_plan,PLAN),(a.old_point_proof,POINT),(a.negative,PARTIAL),(a.forensic,FORENSIC)):need(sha(f)==h,'actual exact source and negative witness '+f.name)
 old=json.loads(a.old_plan.read_text());rp=json.loads(a.root_proof.read_text());fo=json.loads(a.forensic.read_text());neg=json.loads(a.negative.read_text());need(fo['actual_partial_negative_strict_receipt_sha256']==PARTIAL and fo['actual_source_plan_sha256']==PLAN and fo['actual_original_root_source_sha256']==V47 and len(fo['actual_wood_hit_rows'])==4,'actual source negative forensic exact lineage');hit=[w for r in fo['actual_wood_hit_rows']for w in r['actual_intersecting_wood_and_ribbon_triangle_witnesses']];need(len(hit)==16 and all(w['actual_wood_is_ribbon_primary_host']and w['actual_wood_material_role']==0 for w in hit)and {w['actual_wood_source_face_id']for w in hit}=={80,176},'actual exact same-host quad plane geometry cause only, no foreign branch collision')
 roots,ages,keys,used,*_=setup(a.cache);tr,trids,_=domains(a.cache,roots,used);hosts=np.asarray(old['actual_host_vertex_ids'],np.int32);vertices=old['actual_source_vertices'];samples=[];stats=[]
 for i,(age,V) in enumerate(zip(ages,keys)):
  W=recess(correct(transform(V,age,roots),age,roots,tr,trids),age,roots);need(digest(W)==rp['source_key_rows'][i]['source_v47_full_sha256'] and digest(W[hosts])==old['actual_source_key_rows'][i]['source_host_vertices_sha256'],'exact actual unchanged source mother geometry and identical cortical host vertices');P=[];he=[];cl=[];pd=[];pre=0
  for row in vertices:
   q,c,x,h,oldmin=supported(W,row,age);P.append(q);he.append(h);cl.append(c);pre+=int(x);pd.append(oldmin)
  P=np.asarray(P,np.float32);need(np.isfinite(P).all(),'actual continuous exact corrected source ribbon geometry');he=np.asarray(he);stats.append({'age':age,'actual_support_adjusted_vertex_count':int(np.count_nonzero(he>0)),'actual_max_extra_true_plane_support_m':float(he.max()),'actual_mean_positive_extra_true_plane_support_m':float(he[he>0].mean())if np.any(he>0) else 0.,'actual_min_old_true_plane_signed_clearance_m':float(min(pd)),'actual_min_new_true_plane_clearance_m':float(min(cl))});samples.append({'age':age,'source_host_vertices_sha256':digest(W[hosts]),'actual_physical_ribbon_source_positions_sha256':digest(P),'actual_minimum_source_both_diagonal_vertex_clearance_m':min(cl),'actual_prebirth_collapsed_invisible_vertices':pre});print(age,stats[-1],flush=True)
 d=dict(old);d['schema']='anuxeve.ginkgo.v571-connected-mature-longitudinal-cortex-ribbons-true-triangle-halfspace-source-plan';d['actual_prior_v57_plan_sha256']=PLAN;d['actual_prior_v57_actual_negative_forensics_sha256']=FORENSIC;d['actual_source_key_rows']=samples;d['scope']='Exact original V57 connected ridge width, local birth, relief, hosts and faces unchanged. Minimal physical outward support on all four exact host triangle planes, same original mother. Real strict source interiors and actual native stock/optic separately mandatory.';a.out.write_text(json.dumps(d,sort_keys=True,separators=(',',':'))+'\n');proof={'schema':'anuxeve.ginkgo.v571-actual-true-triangle-halfspace-connected-cortex-point-proof','actual_plan_sha256':sha(a.out),'actual_root_source_proof_sha256':V47,'actual_previous_negative_forensics_sha256':FORENSIC,'actual_previous_source_plan_sha256':PLAN,'actual_all_original_source_ribbon_rows_hosts_widths_relief_and_faces_unchanged':True,'actual_visible_source_key_minimum_halfspace_clearance_m':min(x['actual_min_new_true_plane_clearance_m']for x in stats if x['age']>.30),'actual_max_extra_true_plane_support_m':max(x['actual_max_extra_true_plane_support_m']for x in stats),'actual_support_key_rows':stats,'actual_full_strict_interiors_checked':False,'scope':d['scope']};a.proof.write_text(json.dumps(proof,sort_keys=True,indent=2)+'\n');print(sha(a.out),sha(a.proof),flush=True)
if __name__=='__main__':main()
