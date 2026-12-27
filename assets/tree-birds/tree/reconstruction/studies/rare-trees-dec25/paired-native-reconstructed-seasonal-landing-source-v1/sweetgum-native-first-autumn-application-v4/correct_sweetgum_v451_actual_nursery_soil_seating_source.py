"""Exact seven actual Sweetgum nursery-form donor footprints against same
V221 physical soil envelope. V45 used standard adult lamina for these seven,
all previously had zero bank overlap. Preserve 471 valid prior rows and
re-evaluate only actual nursery donor shapes; preserve negative/source lineage."""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from seat_sweetgum_v43_litter_on_v221_actual_rounded_soil_source import sha,need,rotation,triangles,cells,max_contact,makegrid,gradegrid,actual_bank,correct,domains,setup,transform,digest
PLAN='11eae38fbf975c1c9024e1a06ec4a98c1e6fc1a774f5e18cc6f041fbc4462227'
PROOF='b74868fdeb933183851c2465e84e488be5db1cdc707b004675d1e58185f961ae'
SOIL='034461b88c9283d28b9b46c02130cf58adc8631a97d876ca7025e6cecb7fd4ee'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','plan','prior-proof','soil-proof','out-plan','out-proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out_plan.exists()and not a.out_proof.exists()and sha(a.plan)==PLAN and sha(a.prior_proof)==PROOF and sha(a.soil_proof)==SOIL,'exact prior actual source/old nursery footprint hold')
 j=json.loads(a.plan.read_text());prior=json.loads(a.prior_proof.read_text());soil=json.loads(a.soil_proof.read_text());need(prior['new_plan_sha256']==PLAN and prior['actual_all_original_rows']==478,'exact V45 source')
 roots,ages,keys,used,_,_,_,rings=setup(a.cache);tr,trids,_=domains(a.cache,roots,used);u=makegrid();X,Y,z=gradegrid(u);banks=[]
 for t,V,row in zip(ages,keys,soil['actual_new_soil_shape_keys']):
  W=correct(transform(V,t,roots),t,roots,tr,trids);need(digest(W)==row['actual_new_rounded_wood_source_sha256'],'actual V22 mother key exact');h,_,_=actual_bank(u,roots,rings,W[used],t);terrain=(z+h).astype(np.float32);need(digest(np.stack((X,Y,terrain),axis=-1).astype(np.float32))==row['actual_new_soil_xyz_sha256'],'actual V221 true grade key exact');banks.append(terrain.astype(float))
 envelope=np.max(np.asarray(banks),axis=0);need(digest(envelope)==prior['actual_new_terrain_envelope_sha256'],'exact prior V45 actual physical grade bank envelope');delta=envelope-z.astype(np.float32).astype(float)
 sys.path.insert(0,str(a.stage));from botanical_geometry import lamina
 replacements={};checked=[]
 for actor in j['actors']:
  if actor['mode']!='nursery':continue
  v,f,_=lamina('sweetgum',actor['variant'],True);v=np.asarray(v,np.float32).astype(float);tris=[np.asarray([t for q in f for t in triangles(q,d)],np.int32)for d in (0,1)]
  for r in actor['rows']:
   g=np.asarray(r['ground'],np.float32);don=(v@rotation(*r['settled_euler']).T)*r['scale']+g;ix,jx,iy,jy=cells(u,don[:,:2].min(0),don[:,:2].max(0));hmax=float(delta[iy:jy+2,ix:jx+2].max());mx=-np.inf;cnt=0
   if hmax>1e-9:
    for tr0 in tris:
     for ids in tr0:
      T=don[ids];xx,jj,yy,kk=cells(u,T[:,:2].min(0),T[:,:2].max(0))
      for y in range(yy,kk+1):
       for x in range(xx,jj+1):
        A=np.array([u[x],u[y],envelope[y,x]]);B=np.array([u[x+1],u[y],envelope[y,x+1]]);C=np.array([u[x+1],u[y+1],envelope[y+1,x+1]]);D=np.array([u[x],u[y+1],envelope[y+1,x]])
        for tr1 in ((A,B,C),(A,C,D),(A,B,D),(B,C,D)):mx=max(mx,max_contact(T,np.asarray(tr1)));cnt+=1
   raise_by=max(0.,mx+.0002) if math.isfinite(mx)else 0.;old=g.copy()
   if raise_by>0:
    target=float(g[2])+raise_by;g[2]=np.float32(target)
    if float(g[2])<target:g[2]=np.nextafter(g[2],np.float32(np.inf))
   dz=float(g[2]-old[2]);need(np.array_equal(g[:2],old[:2])and dz>=0,'actual nursery ID/XY seed exact');r['ground']=g.astype(float).tolist()
   rec={'actor':actor['name'],'stable_id':r['stable_id'],'source_new_grade_bank_upper_bound_m':hmax,'actual_full_donor_vs_new_soil_envelope_max_penetration_m':mx if math.isfinite(mx)else None,'actual_source_ground_raise_m':dz,'actual_new_worst_clearance_m':dz-mx if math.isfinite(mx)else None,'actual_donor_terrain_triangle_clip_pairs':cnt,'actual_correct_native_nursery_donor':True,'actual_source_nursery_donor_vertex_count':len(v),'actual_source_nursery_donor_position_sha256':digest(v.astype(np.float32))}
   replacements[(actor['name'],r['stable_id'])]=rec;checked.append(rec)
 need(len(checked)==7,'exact seven source nursery rows rechecked');oldnur=[r for r in prior['rows']if r['actor'].startswith('Nursery')];need(len(oldnur)==7 and all(r['actual_source_ground_raise_m']==0 and r['source_new_grade_bank_upper_bound_m']==0 for r in oldnur),'exact old V45 adult-footprint negative')
 prior['rows']=[replacements.get((r['actor'],r['stable_id']),r)for r in prior['rows']];need(len(prior['rows'])==478,'all original eligible donors maintained')
 j['source_v451_actual_seven_nursery_donor_footprints_rechecked']=True;j['source_prior_v45_plan_sha256']=PLAN;j['source_prior_v45_adult_footprint_nursery_proof_sha256']=PROOF
 a.out_plan.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');prior.update(schema='anuxeve.sweetgum.v451.actual-donor-final-seat-v221-physical-soil-source',new_plan_sha256=sha(a.out_plan),actual_nursery_donor_rows_corrected=7,actual_regular_donor_rows_unchanged=471,source_prior_v45_proof_sha256=PROOF,source_prior_v45_plan_sha256=PLAN,actual_nursery_rows_raised=sum(r['actual_source_ground_raise_m']>0 for r in checked),actual_rows_raised=sum(r['actual_source_ground_raise_m']>0 for r in prior['rows']),actual_donors_near_new_physical_bank=sum(r['source_new_grade_bank_upper_bound_m']>1e-9 for r in prior['rows']),actual_donor_terrain_triangle_clip_pairs=sum(r['actual_donor_terrain_triangle_clip_pairs']for r in prior['rows']),actual_max_raise_m=max(r['actual_source_ground_raise_m']for r in prior['rows']))
 prior['scope']='Prior471 exact regular donor clips retained; seven actual nursery-form donor meshes explicitly rechecked against same V221 physical soil envelope, preserve all original stable IDs/XY/scales/clocks. Continuous early flight and native separate.'
 a.out_proof.write_text(json.dumps(prior,sort_keys=True,indent=2)+'\n');print(sha(a.out_plan),sha(a.out_proof),prior['actual_nursery_rows_raised'],[r['source_new_grade_bank_upper_bound_m']for r in checked])
if __name__=='__main__':main()
