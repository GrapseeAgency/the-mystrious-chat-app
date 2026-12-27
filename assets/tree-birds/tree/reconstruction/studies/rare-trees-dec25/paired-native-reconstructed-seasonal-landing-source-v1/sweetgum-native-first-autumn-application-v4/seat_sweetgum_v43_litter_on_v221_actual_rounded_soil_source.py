"""Actual Ginkgo full donor triangle vs refined physical near-root V451
terrain, conservative maximum over every source soil key and either grid
triangulation. Preserve all original donor IDs/XY/scales/clocks; upward
seat only where real shallow bank contacts leaf blade, not arbitrary lift.
No native. Continuous flight against new terrain must follow.
"""
import argparse,json,math,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'ginkgo-visible-root-taper-v4'));sys.path.insert(0,str(P.parent/'sweetgum-visible-root-taper-v2'));sys.path.insert(0,str(P/'ginkgo-native-first-autumn-application-v4'))
from extract_reconstructed_saved_clock_and_donors import need,sha
from actual_saved_clock_first_autumn_landing import rotation
from audit_ginkgo_actual_nursery_bole_release_contact_points_v2 import triangles
from ginkgo_v451_physical_root_soil_microterrain_source import makegrid,gradegrid
from sweetgum_v221_rounded_root_variable_contact_soil_source import actual_bank
from sweetgum_v22_rounded_root_shoulder_source import correct,domains
from root_taper_source import setup,transform,digest
PLAN='b47290ce84034d7b82c7d5cffc79bcc882ce0b09b5084fefcf6ec0f230f0c0fe'
SOIL='034461b88c9283d28b9b46c02130cf58adc8631a97d876ca7025e6cecb7fd4ee'
AUDIT='a016ebb876939f687cdbac58fb98b14452425b4349c871b685a383b090d2af7b'
def cross2(a,b):return float(a[0]*b[1]-a[1]*b[0])
def clip(poly,A,B):
 if len(poly)==0:return poly
 e=B-A;out=[];p=poly[-1];v=cross2(e,p[:2]-A)
 for q in poly:
  w=cross2(e,q[:2]-A);pin=v>=-1e-13;qin=w>=-1e-13
  if pin!=qin:
   frac=v/(v-w);out.append(p+(q-p)*frac)
  if qin:out.append(q)
  p=q;v=w
 return np.asarray(out,float)
def max_contact(T,terrain):
 poly=T
 for k in range(3):
  poly=clip(poly,terrain[k,:2],terrain[(k+1)%3,:2])
  if not len(poly):return -np.inf
 A=np.c_[terrain[:,:2],np.ones(3)];c=np.linalg.solve(A,terrain[:,2]);return float(np.max(poly[:,:2]@c[:2]+c[2]-poly[:,2]))
def cells(u,lo,hi):
 ix=max(0,int(np.searchsorted(u,lo[0],side='right')-1));jx=min(len(u)-2,int(np.searchsorted(u,hi[0],side='left')));iy=max(0,int(np.searchsorted(u,lo[1],side='right')-1));jy=min(len(u)-2,int(np.searchsorted(u,hi[1],side='left')))
 return ix,jx,iy,jy
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','stage','plan','soil-proof','root-audit','out-plan','out-proof'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out_plan.exists()and not a.out_proof.exists()and sha(a.plan)==PLAN and sha(a.soil_proof)==SOIL and sha(a.root_audit)==AUDIT,'exact original source plan and new physical soil evidence')
 s=json.loads(a.soil_proof.read_text());roots,ages,keys,used,_,_,_,rings=setup(a.cache);tr,trids,_=domains(a.cache,roots,used);u=makegrid();X,Y,z=gradegrid(u);banks=[]
 for age,V,r in zip(ages,keys,s['actual_new_soil_shape_keys']):
  W=correct(transform(V,age,roots),age,roots,tr,trids);need(digest(W)==r['actual_new_rounded_wood_source_sha256'],'actual new round root source key exact');h,_,_=actual_bank(u,roots,rings,W[used],age);terrain=(z+h).astype(np.float32);xyz=np.stack((X,Y,terrain),axis=-1).astype(np.float32);need(digest(xyz)==r['actual_new_soil_xyz_sha256'],'exact actual physical soil shape row');banks.append(terrain.astype(float))
 envelope=np.max(np.asarray(banks),axis=0);base=z.astype(np.float32).astype(float);delta=envelope-base
 doc=json.loads(a.plan.read_text());sys.path.insert(0,str(a.stage));from botanical_geometry import lamina
 results=[];changed=0;actual_polygons=0;actual_donors_near_bank=0
 for actor in doc['actors']:
  v,f,_=lamina('sweetgum',actor['variant']);v=np.asarray(v,np.float32).astype(float);tris=[np.asarray([t for q in f for t in triangles(q,d)],np.int32)for d in (0,1)]
  for r in actor['rows']:
   g=np.asarray(r['ground'],np.float32);don=(v@rotation(*r['settled_euler']).T)*r['scale']+g
   ix,jx,iy,jy=cells(u,don[:,:2].min(0),don[:,:2].max(0));hmax=float(delta[iy:jy+2,ix:jx+2].max());mx=-np.inf;cnt=0
   # If no new physical bank in donor bbox, prior original-gird analytic
   # height proof is conservative for the equal/finer new baseline grid.
   if hmax>1e-9:
    actual_donors_near_bank+=1
    for tr in tris:
     for ids in tr:
      T=don[ids];xx,jj,yy,kk=cells(u,T[:,:2].min(0),T[:,:2].max(0))
      for y in range(yy,kk+1):
       for x in range(xx,jj+1):
        A=np.asarray([u[x],u[y],envelope[y,x]]);B=np.asarray([u[x+1],u[y],envelope[y,x+1]]);C=np.asarray([u[x+1],u[y+1],envelope[y+1,x+1]]);D=np.asarray([u[x],u[y+1],envelope[y+1,x]])
        for ground in ((A,B,C),(A,C,D),(A,B,D),(B,C,D)):
         t=np.asarray(ground);mx=max(mx,max_contact(T,t));cnt+=1
    need(math.isfinite(mx),'actual full donor footprint overlaps actual physical grid')
   raise_by=max(0.,mx+.0002) if math.isfinite(mx)else 0.
   if raise_by>0:
    target=float(g[2])+raise_by;g[2]=np.float32(target)
    if float(g[2])<target:g[2]=np.nextafter(g[2],np.float32(np.inf))
   old=np.asarray(r['ground'],np.float32);dz=float(g[2]-old[2]);need(np.array_equal(g[:2],old[:2])and dz>=0,'actual stable donor XY and upward root-safe seating')
   changed+=dz>0;actual_polygons+=cnt
   if dz>0:r['ground']=g.astype(float).tolist()
   results.append({'actor':actor['name'],'stable_id':r['stable_id'],'source_new_grade_bank_upper_bound_m':hmax,'actual_full_donor_vs_new_soil_envelope_max_penetration_m':mx if math.isfinite(mx)else None,'actual_source_ground_raise_m':dz,'actual_new_worst_clearance_m':dz-mx if math.isfinite(mx)else None,'actual_donor_terrain_triangle_clip_pairs':cnt})
  print(actor['name'],changed,actual_donors_near_bank,flush=True)
 doc['source_prior_v43_plan_sha256']=PLAN;doc['source_v221_physical_terrain_proof_sha256']=SOIL;doc['source_v45_exact_seat_rows_raised']=changed
 a.out_plan.write_text(json.dumps(doc,indent=2,sort_keys=True)+'\n');proof={'schema':'anuxeve.sweetgum.v45.actual-donor-final-seat-v221-physical-soil-source','source_prior_v43_plan_sha256':PLAN,'source_physical_new_terrain_proof_sha256':SOIL,'new_plan_sha256':sha(a.out_plan),'actual_all_original_rows':len(results),'actual_new_terrain_envelope_sha256':digest(envelope),'actual_donors_near_new_physical_bank':actual_donors_near_bank,'actual_rows_raised':changed,'actual_max_raise_m':max(x['actual_source_ground_raise_m']for x in results),'actual_donor_terrain_triangle_clip_pairs':actual_polygons,'rows':results,'scope':'Actual full donor final triangles clipped against both alternate physical terrain triangle diagonals, conservative simultaneous maximum terrain vertex envelope over all20 source grade keys. Original XY/IDs/clock/scale maintained. Prior finer baseline bound retained outside local added banks. Full new continuous flight/native optics pending.'};a.out_proof.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n');print(sha(a.out_plan),sha(a.out_proof),changed)
if __name__=='__main__':main()
