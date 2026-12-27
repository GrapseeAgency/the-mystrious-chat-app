"""Actual rooted seedling low-scale loam, weathered mineral grains and
small decaying leaf fragments, seated in exact existing dense soil mesh
triangles with conservative source wood swept triangle intersection bounds.
No camera selection; early natural litter burial supports later root growth."""
import argparse,json,hashlib,math
from pathlib import Path
import numpy as np
from maple_source_age_pose_and_organ_clock_v175 import pose,grade,smooth
from maple_source_live_closed_growth_front_v14 import visible,lookup
def H(b):return hashlib.sha256(b).hexdigest()
def J(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def actual_soil(xy):
 # V174 actual terrain original .035m spacing, 161² vertices, split
 # (i,i+1,i+N+1) and (i,i+N+1,i+N), not analytic height alone.
 a=np.asarray(xy,'f8');step=.035;xx=np.floor(a[:,0]/step)*step;yy=np.floor(a[:,1]/step)*step;u=(a[:,0]-xx)/step;v=(a[:,1]-yy)/step
 q=grade(np.column_stack((xx,yy)));b=grade(np.column_stack((xx+step,yy)));c=grade(np.column_stack((xx+step,yy+step)));d=grade(np.column_stack((xx,yy+step)));return np.where(u>=v,q*(1-u)+b*(u-v)+c*v,q*(1-v)+c*u+d*(v-u))
def make_grain(rng,x,y,z,rad,height,kind):
 n=int(rng.integers(6,10));theta=np.arange(n)*math.tau/n+rng.random()*math.tau;radii=rad*rng.uniform(.72,1.22,n);dx=np.cos(theta)*radii;dy=np.sin(theta)*radii
 if kind==1:dy*=.44;dx*=1.30
 v=[]
 for j,(f,h)in enumerate(((.78,-.00045),(1.,.12*height),(.55,.72*height))):
  for k in range(n):v.append((x+dx[k]*f,y+dy[k]*f,z+h+(.14*height*rng.uniform(-1,1)if j else 0.)))
 v.extend(((x,y,z+height),(x,y,z-.00055)));F=[]
 for j in range(3):
  for k in range(n):
   q=(k+1)%n
   if j<2:F.extend(((j*n+k,j*n+q,(j+1)*n+q),(j*n+k,(j+1)*n+q,(j+1)*n+k)))
   else:F.extend(((2*n+k,2*n+q,3*n),(3*n+1,q,k)))
 return np.asarray(v),F
def main(cache,rootproof,out):
 assert not out.exists();raw=(cache/'source-geometry-plan.json').read_bytes();D=json.loads(raw);p=json.loads(rootproof.read_bytes());assert p['actual_candidate_ready'];L=lookup(D);A=D['axis_records'];rng=np.random.default_rng(17561)
 ages=sorted(set([.55,.60,.65,.70,.75,.80,.85,.95,1.05,1.2,1.4,1.6,1.8,2.,2.2,2.4,2.6,2.8,3.1,3.5,4.0,4.7]+[r['birth'] for r in A if r['role']=='root'and .55<r['birth']<4.7]));states=[];near=.28
 for age in ages:
  V,_,_=pose(D,age);v0=visible(D,L,age);tri=np.asarray([(f[0],f[j],f[j+1])for f,o in zip(v0['source_faces'],v0['source_face_owners'])for j in range(1,len(f)-1)if A[o]['role']=='root' or o==0],'i4');T=V[tri];select=(T[:,:,0].min(1)<near)&(T[:,:,0].max(1)>-near)&(T[:,:,1].min(1)<near)&(T[:,:,1].max(1)>-near)&(T[:,:,2].min(1)<.04);states.append((V,tri[select]));print('actual microhabitat root sweep source age',age,int(select.sum()),flush=True)
 # Conservative union of actual face swept corner envelopes. Faces newly
 # born across an interval include their actual prior dormant vertex
 # coordinates, never blind interpolation through unseen root geometry.
 swept=[]
 for (V,a),(U,b) in zip(states[:-1],states[1:]):
  ids=np.unique(np.vstack((a,b)),axis=0);v0=V[ids];v1=U[ids];swept.append((np.minimum(v0.min(1),v1.min(1)),np.maximum(v0.max(1),v1.max(1))))
 rows=[];attempt=0;palette=[(.082,.055,.032),(.132,.091,.052),(.185,.132,.077),(.102,.084,.061),(.200,.180,.138),(.105,.133,.052),(.145,.112,.061)]
 while len(rows)<920 and attempt<7000:
  attempt+=1;r=.017+.205*rng.random()**1.25;theta=rng.uniform(0,math.tau);x=r*math.cos(theta);y=r*math.sin(theta);kind=int(rng.choice([0,1,2],p=[.72,.20,.08]));rad=rng.uniform(.00065,.0029)if kind==0 else rng.uniform(.0018,.0056);h=rng.uniform(.0003,.0017)if kind==0 else rng.uniform(.00025,.0011);z=float(actual_soil(np.array([[x,y]]))[0]);V,F=make_grain(rng,x,y,z,rad,h,kind);lo=V.min(0)-.0003;hi=V.max(0)+.0003;first=4.7;checks=0
  for j,(a,b) in enumerate(swept):
   # True conservative source wood collision box. Stop visibility before
   # entire interval begins, do not display hidden intersecting donor.
   checks+=len(a)
   if np.any(np.all(a<=hi,axis=1)&np.all(b>=lo,axis=1)):first=float(ages[j]);break
  if first<=1.12:continue
  if kind==1:first=min(first,float(rng.uniform(1.6,3.0)))
  if kind==2:first=min(first,float(rng.uniform(2.0,4.55)))
  end=min(first,4.7);start=max(.95,end-float(rng.uniform(.35,.68)))
  # Lower physical base below true local triangulated ground; all top
  # grains visibly protrude by their authentic metric size.
  rel=V[:,2]-actual_soil(V[:,:2]);assert rel.min()<0 and rel.max()>0
  rows.append(dict(id=len(rows),kind=kind,actual_local_ground_seat_m=[x,y,z],actual_vertices=V.tolist(),actual_faces=F,actual_material_rgb=palette[(int(rng.integers(0,5))if kind==0 else 6 if kind==1 else 5)],actual_burial_start_age=start,actual_burial_end_age=end,actual_burial_depth_m=float(rel.max()+.0006),actual_exact_visible_wood_swept_boxes=checks,actual_first_potential_source_wood_contact_age=first,actual_true_soil_min_height_m=float(rel.min()),actual_true_soil_max_height_m=float(rel.max())))
 out.mkdir(mode=0o700);b=J(rows);(out/'actual-seedling-microhabitat-source.json').write_bytes(b);q=dict(scope='Actual V175 shallow rooted seedling soil microhabitat on literal V174 triangle ground, per-actor conservative physical wood swept source bounds and staggered organic litter mineral burial. This is source only, not native optical acceptance.',actual_candidate_ready=len(rows)>=750,actual_actor_count=len(rows),actual_actual_source_wood_swept_interval_count=len(swept),actual_actor_candidate_attempts=attempt,actual_all_source_geometry_sha256=H(raw),actual_root_proof_sha256=H(rootproof.read_bytes()),actual_microhabitat_source_bytes=len(b),actual_microhabitat_source_sha256=H(b),actual_total_swept_source_bounding_checks=sum(x['actual_exact_visible_wood_swept_boxes']for x in rows),actual_min_true_soil_anchor_m=min(x['actual_true_soil_min_height_m']for x in rows),actual_max_true_soil_grain_relief_m=max(x['actual_true_soil_max_height_m']for x in rows));(out/'source-proof.json').write_bytes(J(q));print(q,flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser();[a.add_argument(x,type=Path)for x in ('cache','rootproof','out')];q=a.parse_args();main(q.cache,q.rootproof,q.out)
