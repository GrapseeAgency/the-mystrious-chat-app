"""Distinct actual Sweetgum V231 recessed-root side and inter-root bole
contact terrain after actual V34 visual rejection. Exact old original V221
soil source independently reproduced, new actual root contact bank geometry
and small broken inter-root bole pockets derived on actual V231 source.
No generic ring. Native/physical earth/grass/optics separate."""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
from root_taper_source import setup,transform,ground,digest,sha,need
from sweetgum_v22_rounded_root_shoulder_source import correct,domains
from sweetgum_v231_gradual_root_grade_recession_source_after_v34 import recess
from sweetgum_v221_rounded_root_variable_contact_soil_source import actual_bank as prior_bank,V21,V22
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'ginkgo-visible-root-taper-v4'))
from ginkgo_v451_physical_root_soil_microterrain_source import makegrid,orig,gradegrid,bounds
from ginkgo_v471_recessed_root_variable_contact_soil_source import actual_bank
V231='3162a30af83b102a113c8f4ea65d1c71f197089bc03f9b8120491aa86b803f6f'
V221='034461b88c9283d28b9b46c02130cf58adc8631a97d876ca7025e6cecb7fd4ee'
def bole_contact_points(Q,tris):
 pts=[]
 for i,tri in enumerate(tris):
  v=Q[tri].astype(float);h=v[:,2]-ground(v)
  if h.max()<=1e-8 or h.min()>=-1e-8:continue
  P=[]
  for j in range(3):
   k=(j+1)%3
   if h[j]*h[k]>=0:continue
   lo=0.;hi=1.;a=v[j];b=v[k]
   for _ in range(21):
    f=.5*(lo+hi);q=a*(1-f)+b*f;g=q[2]-float(ground(q))
    if g*h[j]>0:lo=f
    else:hi=f
   P.append(a*(1-.5*(lo+hi))+b*.5*(lo+hi))
  if len(P)==2:
   p=.5*(P[0]+P[1]);pts.append((i,p))
 return pts
def pockets(u,roots,Q,tris,center,side,age,base):
 X,Y,z=gradegrid(u);h=base.copy();rows=[];m=float(np.clip((age-.32)/.59,0,1));m=m*m*(3-2*m);sp=np.asarray([x['actual_side_grade_contact_xy_m']for x in side],float).reshape(-1,2);points=bole_contact_points(Q,tris);chosen=[]
 for idx,p in points:
  if not m or np.linalg.norm(p[:2]-center[:2])<.035:continue
  v=p[:2]-center[:2];r=float(np.linalg.norm(v));d=v/r;per=np.array([-d[1],d[0]]);theta=math.atan2(d[1],d[0]);noise=.51+.28*math.sin(7*theta+.5)+.21*math.sin(13*theta+1.8)
  if noise<.48 or (len(sp)and np.linalg.norm(sp-p[:2],axis=1).min()<.022):continue
  if any(np.linalg.norm(p[:2]-x)<.031 for x in chosen):continue
  chosen.append(p[:2].copy());shift=.010+.010*noise;target=p[:2]+d*shift;dx=X-target[0];dy=Y-target[1];s=dx*d[0]+dy*d[1];w=dx*per[0]+dy*per[1];rad=.018+.014*noise;long=.026+.032*noise;rr=(s/rad)**2+(w/long)**2;blob=np.maximum(0,1-rr/4.)**3;crumb=(.72+.28*math.sin(123*s+43*w+theta)*math.sin(97*w-29*s));amp=m*(.0032+.0082*noise);h=np.maximum(h,amp*blob*crumb)
  rows.append({'actual_original_low_bole_face_local_triangle':idx,'actual_source_bole_analytic_grade_crossing_world_m':p.tolist(),'actual_pocket_xy_m':target.tolist(),'actual_raised_pocket_amplitude_m':amp,'actual_local_root_side_independent_patch':True})
 return h,points,rows
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','oldroot','root','old-rounded-root','soil','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.oldroot)==V21 and sha(a.old_rounded_root)==V22 and sha(a.root)==V231 and sha(a.soil)==V221,'actual exact positive previous root/soil source and fresh contact pocket candidate')
 old=json.loads(a.oldroot.read_text());orr=json.loads(a.old_rounded_root.read_text());rp=json.loads(a.root.read_text());sp=json.loads(a.soil.read_text());need(not rp['held_new_root_crossings_or_floating']and not sp['held_new_possible_floating_or_unburied_tips']and sp['actual_source_v22_rounded_root_proof_sha256']==V22,'actual strict previous source root and variable terrain pass')
 roots,ages,keys,used,tri,role,fids,rings=setup(a.cache);need(roots==old['root_plan'],'exact original root plan');tr,trids,_=domains(a.cache,roots,used);bt=tri[np.all(np.isin(used[tri],trids),axis=1)];need(len(bt)>50,'actual original low bole source triangles distinct from root/collar');u=makegrid();X,Y,z=gradegrid(u);origxy=orig();need(np.array_equal(u[np.searchsorted(u,origxy)],origxy),'actual every original terrain XY station retained');out=[];samples=[];hold=[];prior=None
 def check(age,Q,Z):
  row={'age':age,'roots':[]}
  for rid,indx in rings.items():
   q=Q[indx].astype(float);lo,hi=bounds(u,Z,q);old=q[:,:,2]-ground(q);h=q[:,:,2]-lo;d=2*np.max(np.linalg.norm(q-q.mean(1)[:,None,:],axis=2),axis=1);o=(old.max(1)>.005)&(d>.001)&(old.min(1)>.003);n=(h.max(1)>.005)&(d>.001)&(h.min(1)>.003);tip=float(h[-1].max());r={'axis':rid,'old_possible_floating':int(o.sum()),'new_possible_floating':int(n.sum()),'actual_terminal_burial_lower_bound_m':-tip}
   if np.any(n&~o)or(age>=.18 and tip>-.002):hold.append({'age':age,**r})
   row['roots'].append(r)
  samples.append(row)
 for i,(age,V) in enumerate(zip(ages,keys)):
  B=correct(transform(V,age,roots),age,roots,tr,trids);need(digest(B)==orr['source_key_rows'][i]['source_v22_full_sha256'],'actual exact old V22 source mother');h0,_,_=prior_bank(u,roots,rings,B[used],age);oldZ=(z+h0).astype(np.float32);need(digest(np.stack((X,Y,oldZ),-1).astype(np.float32))==sp['actual_new_soil_shape_keys'][i]['actual_new_soil_xyz_sha256'],'actual exact earlier positive V221 physical terrain baseline')
  W=recess(B,age,roots);need(digest(W)==rp['source_key_rows'][i]['source_v23_full_sha256'],'actual exact V231 root source key');Q=W[used];base,toes,side=actual_bank(u,roots,rings,Q,age);Z0=(z+base).astype(np.float32)
  # Stable source center from the lowest complete original bole ring.
  rr=tr[0];center=W[rr[rr>=0]].astype(float).mean(0);h,intersections,marks=pockets(u,roots,Q,bt,center,side,age,base);need(float(h.max())<.016 and np.all(h>=base),'broken small physical soil deposits only, no generic skirt or terrain cut')
  Z=(z+h).astype(np.float32);xyz=np.stack((X,Y,Z),-1).astype(np.float32);check(age,Q,Z.astype(float))
  if prior:
   pa,pq,pz=prior;check(.5*(pa+age),.5*(pq+Q),.5*(pz+Z))
  prior=(age,Q,Z);bp=[]
  for idx,p0 in intersections:
   lo0,hi0=bounds(u,Z0,p0);lo1,hi1=bounds(u,Z,p0);bp.append({'actual_bole_triangle_local_id':idx,'actual_grade_intersection_world_m':p0.tolist(),'prior_contact_lower_ground_delta_m':float(lo0-p0[2]),'new_contact_lower_ground_delta_m':float(lo1-p0[2]),'actual_physical_lower_terrain_raise_m':float(lo1-lo0)})
  out.append({'age':age,'actual_new_rounded_wood_source_sha256':digest(W),'actual_new_soil_xyz_sha256':digest(xyz),'actual_toe_contacts':toes,'actual_side_contacts':side,'actual_bole_grade_intersections':bp,'actual_interroot_bole_contact_pockets':marks,'actual_max_added_soil_height_m':float(h.max()),'actual_source_terrain_stations_further_raised':int(np.count_nonzero(h>base+1e-6))});print(age,len(marks),len(hold),flush=True)
 doc={'schema':'anuxeve.sweetgum.v232-actual-recessed-root-and-interroot-bole-contact-physical-soil-source','actual_previous_v221_physical_soil_proof_sha256':V221,'actual_source_v231_recessed_root_proof_sha256':V231,'actual_source_low_bole_triangle_count':len(bt),'actual_new_soil_shape_keys':out,'actual_39_source_root_terrain_bounds':samples,'held_new_possible_floating_or_unburied_tips':hold,'scope':'Distinct real small broken true low-bole/soil intersection pockets between actual roots plus preserved previously positive new V231 source root banks. All original XY terrain stations exact, exact V231 root shape proof, actual 39 both terrain diagonal root grade bounds. Native ground proximity material and fine physical loam/grass separately pending.'};a.out.write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n');print(sha(a.out),len(hold));need(not hold,'actual strict root/soil hold')
if __name__=='__main__':main()
