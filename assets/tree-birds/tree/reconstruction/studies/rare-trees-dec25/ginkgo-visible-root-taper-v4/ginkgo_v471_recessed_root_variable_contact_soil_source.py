"""True age-specific variable soil grade for actual V47 recessed root
shoulders. Actual side/soil crossing points along each exposed root create
small broken organic banks, in addition to individual buried toe banks.
No generic surrounding ring, no painted shadow or replacement roots.
"""
import argparse,json,math
from pathlib import Path
import numpy as np
from ginkgo_root_taper_v41_monotone import setup,transform,ground,digest,sha,need
from ginkgo_v46_rounded_root_shoulder_source import domains,correct
from ginkgo_v47_gradual_root_grade_recession_source import recess
from ginkgo_v451_physical_root_soil_microterrain_source import makegrid,orig,gradegrid,basis,bounds
V41='0de9202069b7f86899fbea67449ff683c17341a73495bf0ca8dc5ae7718ba1c1'
V47='2dd6f05ac4e61fd26e6ffd3fcc4d89e7913cc16d88c358c42f94ab7e82df073f'
def actual_bank(u,roots,rings,V,age):
 X,Y,z=gradegrid(u);h,rows=basis(u,roots,rings,V,age);h*=1.32;marks=[];m=float(np.clip((age-.32)/.51,0,1));m=m*m*(3-2*m)
 for r in roots:
  q=V[rings[r['id']]].astype(float);center=q.mean(1);grade=q[:,:,2]-ground(q);ph=r['phase']
  for i in range(1,len(q)-1):
   if grade[i].max()<=.004 or grade[i].min()>=-.001:continue
   t=center[i+1,:2]-center[i-1,:2];t/=max(np.linalg.norm(t),1e-8);side=np.array([-t[1],t[0]])
   p=[]
   for j in range(len(q[i])):
    k=(j+1)%len(q[i]);h0=grade[i,j];h1=grade[i,k]
    if h0*h1<0:
     f=h0/(h0-h1);p.append(q[i,j,:2]*(1-f)+q[i,k,:2]*f)
   if len(p)<2:continue
   p=np.asarray(p)
   for j,pt in enumerate(p):
    sign=np.sign(np.dot(pt-center[i,:2],side));sign=1 if sign==0 else sign;v=pt+side*sign*(.009+.004*math.sin(ph+i));dx=X-v[0];dy=Y-v[1];U=dx*t[0]+dy*t[1];W=dx*side[0]+dy*side[1]
    # Local disjoint patch from actual exposed root-to-soil intersection,
    # broken by source axis/side phase. Soil remains low, never raised
    # to cover the whole root as a visual trick.
    width=.022+.008*(1+math.sin(ph+i*1.8+j*.7))*.5;length=.05+.015*math.cos(ph+i*.8)
    amp=m*(.0021+.0041*(.5+.5*math.sin(ph+i*1.9+j*2.1)))*float(np.clip(grade[i].max()/.04,.2,1))
    if (i+r['id']+j)%5==0:amp*=.22
    rr=(U/length)**2+(W/width)**2;blob=np.maximum(0,1.-rr/4.)**3;irregular=.81+.19*np.sin(112*U+57*W+ph)*np.sin(91*W-i)
    h=np.maximum(h,amp*blob*irregular);marks.append({'axis':r['id'],'source_ring':i,'actual_side_grade_contact_xy_m':pt.tolist(),'actual_soil_bank_amplitude_m':amp})
 return h,rows,marks
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','prior-root-proof','rounded-root-proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.prior_root_proof)==V41 and sha(a.rounded_root_proof)==V47,'exact old and new actual source root proofs');rp=json.loads(a.rounded_root_proof.read_text());roots,ages,keys,used,*_,rings=setup(a.cache);tr,trids,rootids=domains(a.cache,roots,used);u=makegrid();old=orig();need(np.array_equal(u[np.searchsorted(u,old)],old),'all original physical soil XY stations exact');X,Y,z=gradegrid(u);out=[];holds=[];samples=[];prior=None
 def check(age,V,H):
  near=np.flatnonzero((u>=-1.8)&(u<=1.8));dx=np.diff(u[near]);Z=H[np.ix_(near,near)];sx=np.max(np.abs(np.diff(Z,axis=1)/dx[None,:]));sy=np.max(np.abs(np.diff(Z,axis=0)/dx[:,None]));row={'age':age,'max_actual_near_slope_upper_bound':float(np.hypot(sx,sy)),'roots':[]}
  for rid,indx in rings.items():
   q=V[indx].astype(float);lo,hi=bounds(u,H,q);gg=q[:,:,2]-ground(q);h=q[:,:,2]-lo;d=2*np.max(np.linalg.norm(q-q.mean(1)[:,None,:],axis=2),axis=1);old=(gg.max(1)>.005)&(d>.001)&(gg.min(1)>.003);new=(h.max(1)>.005)&(d>.001)&(h.min(1)>.003);tip=float(h[-1].max());rec={'axis':rid,'original_analytic_floating_rings':int(old.sum()),'new_conservative_possible_floating_rings':int(new.sum()),'actual_terminal_burial_lower_bound_m':-tip}
   if np.any(new&~old)or(age>=.18 and tip>-.002):holds.append({'age':age,**rec})
   row['roots'].append(rec)
  samples.append(row)
 for i,(age,V)in enumerate(zip(ages,keys)):
  B=transform(V,age,roots);W=recess(correct(B,age,roots,tr,trids),age,roots);need(digest(W)==rp['source_key_rows'][i]['source_v47_full_sha256'],'exact actual new V47 recessed root source key');Q=W[used];h,toes,side=actual_bank(u,roots,rings,Q,age);Z=(z+h).astype(np.float32);xyz=np.stack((X,Y,Z),axis=-1).astype(np.float32);check(age,Q,Z.astype(float))
  if prior:
   pa,pv,pz=prior;check(.5*(pa+age),.5*(pv+Q),.5*(pz+Z))
  prior=(age,Q,Z);need(float(h.max())<.012,'plausible shallow physical crumb bank, not burying whole root');out.append({'age':age,'actual_new_rounded_wood_source_sha256':digest(W),'actual_new_soil_xyz_sha256':digest(xyz),'actual_toe_contacts':toes,'actual_side_contacts':side,'maximum_actual_added_soil_height_m':float(h.max()),'rows_physically_raised':int(np.count_nonzero(h>1e-6))})
  print(age,len(side),len(holds),flush=True)
 j={'schema':'anuxeve.ginkgo.v471-actual-recessed-root-variable-contact-soil-source','actual_source_v47_recessed_root_proof_sha256':V47,'actual_source_v41_root_proof_sha256':V41,'actual_all_original_soil_station_xy_retained':True,'actual_fine_new_station_count':len(u),'actual_new_soil_shape_keys':out,'actual_39_source_root_soil_triangle_bounds':samples,'held_new_possible_floating_or_unburied_tips':holds,'scope':'True age-specific physical soil with actual exposed root side and toe contour banks. Both terrain-diagonal source bounds at 20 actual keys and19 mids. Native/season donor seating/optics pending; no fake contact ring.'};a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(holds));need(not holds,'actual new recessed root soil contact hold')
if __name__=='__main__':main()
