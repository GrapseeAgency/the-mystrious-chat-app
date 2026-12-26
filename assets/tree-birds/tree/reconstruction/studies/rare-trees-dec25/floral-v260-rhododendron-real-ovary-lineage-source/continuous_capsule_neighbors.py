"""True local Rhodo fruit pod neighbor valve surface contact/continuous
clearance, not lower hull overlap mistaken for actual collision. Actual
triangle-to-triangle separation and bounded continuous rigid rotation.
Local crowded true valve angles adjusted only when real contacts occur,
all original closed body metric shapes and basal hinge retained.
"""
import math,bisect,collections
from species_capsule_dehiscence import valve_points,sub,norm
from physical_seed_corridor import segtri,prepare_shell,choose_path
from rhododendron_true_fruit_lineage import separation_lower_bound,cross
def frame_data(mesh,by_pod,t):
 v=valve_points(mesh,t);pod={i:k for k,ids in by_pod.items()for i in ids};out={k:[]for k in by_pod};boxes={}
 for f in mesh.faces:
  k=pod[f[0]];assert all(pod[i]==k for i in f);val=mesh.valve_id[f[0]];assert all(mesh.valve_id[i]==val for i in f)
  for j in range(1,len(f)-1):
   a,b,c=(v[i]for i in(f[0],f[j],f[j+1]));lo=tuple(min(x[i]for x in(a,b,c))for i in range(3));hi=tuple(max(x[i]for x in(a,b,c))for i in range(3));out[k].append((a,b,c,lo,hi,val))
 for k,tri in out.items():
  tri.sort(key=lambda x:x[3][0]);boxes[k]=(tuple(min(q[3][i]for q in tri)for i in range(3)),tuple(max(q[4][i]for q in tri)for i in range(3)),[q[3][0]for q in tri])
 return v,out,boxes
def _d(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def _s(a,b):return(a[0]-b[0],a[1]-b[1],a[2]-b[2])
def _x(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def _projection_gap(A,B,axis):
 # Unnormalized but rigorously equivalent unit-axis separation proof.
 # Conservative downward epsilon avoids tiny contact being excluded.
 n2=_d(axis,axis)
 if n2<1e-30:return -math.inf
 av=[_d(p,axis)for p in A];bv=[_d(p,axis)for p in B]
 return max(min(av)-max(bv),min(bv)-max(av))/math.sqrt(n2)-1e-12
def _axis_lower(A,B,axislist):
 return max(_projection_gap(A,B,z)for z in axislist)
def _triangle_gap(A,B,cut):
 # Triangle separating axes are only conservative distance lower
 # bounds here. The six exact segment-to-triangle distances remain
 # the fallback for all pairs not positively separated by this gate.
 a=(_s(A[1],A[0]),_s(A[2],A[1]),_s(A[0],A[2]));b=(_s(B[1],B[0]),_s(B[2],B[1]),_s(B[0],B[2]));axes=(_x(a[0],a[1]),_x(b[0],b[1]),*(_x(x,y)for x in a for y in b))
 for z in axes:
  d=_projection_gap(A,B,z)
  if d>cut:return d
 return -math.inf
def tri_query(a,b,ab,bb,threshold):
 al,ah,_=ab;bl,bh,bx=bb
 if any(ah[i]+threshold<bl[i]or bh[i]+threshold<al[i]for i in range(3)):return 0,math.inf,set(),0
 eps=threshold*threshold;count=0;near=math.inf;ac=set();n=0
 for p,q,r,lo,hi,v in a:
  end=bisect.bisect_right(bx,hi[0]+threshold)
  for x,y,z,l2,h2,w in b[:end]:
   if any(hi[i]+threshold<l2[i]or h2[i]+threshold<lo[i]for i in range(3)):continue
   count+=1;lower=_triangle_gap((p,q,r),(x,y,z),threshold)
   if lower>threshold:near=min(near,lower);continue
   d=min(segtri(p,q,x,y,z),segtri(q,r,x,y,z),segtri(r,p,x,y,z),segtri(x,y,p,q,r),segtri(y,z,p,q,r),segtri(z,x,p,q,r));near=min(near,math.sqrt(d))
   if d<=eps:n+=1
   if d<=1e-16:ac.update(i for i in(v,w)if i>=0)
 return n,near,ac,count
def pair_axes(A,B):
 d=sub(A['true_ovary_base'],B['true_ovary_base'])
 return [d,*A['frame'],*B['frame'],*[cross(x,y)for x in A['frame']for y in B['frame']]]
def source_pod_rates(mesh,by_pod):
 return{k:max(norm(sub(mesh.v[i],mesh.valve_hinges[mesh.valve_id[i]][0]))*abs(mesh.valve_hinges[mesh.valve_id[i]][2])for i in ids if mesh.valve_id[i]>=0)for k,ids in by_pod.items()}
def scan_frame(mesh,by_pod,bells,mapping,t):
 v,out,boxes=frame_data(mesh,by_pod,t);near=[];hits=set();comparisons=0
 for k,ids in by_pod.items():
  for j,jx in by_pod.items():
   if j<=k:continue
   axes=pair_axes(bells[mapping[k]],bells[mapping[j]]);g=_axis_lower([v[i]for i in ids],[v[i]for i in jx],axes)
   if g>1e-8:continue
   n,c,ac,ch=tri_query(out[k],out[j],boxes[k],boxes[j],1e-8);comparisons+=ch
   if n:near.append((k,j,n));hits.update(ac)
 return hits,near,comparisons
def local_adjust_real_crowded_valves(mesh,by_pod,bells,mapping):
 initial={k:a for k,(_,_,a)in mesh.valve_hinges.items()};events=[]
 for i in range(5):
  hits=set();pairs=[];checks=0
  for t in (0.,.25,.5,.75,1.):
   hit,p,ch=scan_frame(mesh,by_pod,bells,mapping,t);checks+=ch;hits.update(hit);pairs.extend(dict(open_fraction=t,actual_neighbor_contact_pairs=p0)for p0 in p)
  events.append(dict(round=i,actual_real_neighbor_contact_pairs=pairs,actual_moving_valves_contact_source_ids=sorted(hits),source_triangle_comparisons=checks))
  if not pairs:break
  if not hits:raise RuntimeError('actual old static overlapping ripe capsule pedicel/style; correct geometry separately')
  for k in sorted(hits):
   h,z,a=mesh.valve_hinges[k];next_angle=a*.81
   if next_angle<initial[k]*.50:raise RuntimeError('genuine local valve reduction would exceed intended modest source range; hold')
   mesh.valve_hinges[k]=(h,z,next_angle)
  mesh.open=valve_points(mesh,1.)
 else:raise RuntimeError('actual local capsule neighbor clearance failed after bounded corrections')
 return dict(source_true_local_old_original_angle_rad=initial,source_actual_adjusted_true_crowded_valve_angle_rad={k:a for k,(_,_,a)in mesh.valve_hinges.items()},source_actual_local_crowded_valve_correction_events=events,source_original_closed_geometry_unchanged=True)

def continuous_neighbor_proof(mesh,by_pod,bells,mapping):
 rates=source_pod_rates(mesh,by_pod);cache={};passes=[]
 def state(t):
  if t not in cache:cache[t]=frame_data(mesh,by_pod,t)
  return cache[t]
 for k,ids in by_pod.items():
  for j,jx in by_pod.items():
   if j<=k:continue
   axes=pair_axes(bells[mapping[k]],bells[mapping[j]]);tasks=[(0.,1.,0)];nbox=nsurf=checked=0;minproof=math.inf;maxdepth=0
   while tasks:
    a,b,d=tasks.pop();t=(a+b)*.5;v,out,boxes=state(t);bound=(rates[k]+rates[j])*(b-a)*.5+1e-8;g=_axis_lower([v[i]for i in ids],[v[i]for i in jx],axes)
    if g>bound:nbox+=1;minproof=min(minproof,g-bound);continue
    n,near,hits,ch=tri_query(out[k],out[j],boxes[k],boxes[j],bound);checked+=ch
    if near<1e-8:raise RuntimeError(f'actual continuous source neighboring valve collision {k} {j} at {t}')
    if n==0:nsurf+=1;minproof=min(minproof,max(0.,near-bound)if near<math.inf else 0.);continue
    need_depth=7
    if d>=need_depth:raise RuntimeError(f'actual continuous source neighbor clearance not certified {k} {j} at {t}, bound {bound}, distance {near}')
    maxdepth=max(maxdepth,d+1);tasks.extend(((a,t,d+1),(t,b,d+1)))
   passes.append(dict(old_pod_pair=[k,j],source_true_original_flower_member_pair=[mapping[k],mapping[j]],source_continuous_interval_convex_direction_checks=nbox,source_continuous_interval_actual_triangle_surface_checks=nsurf,source_actual_triangle_comparisons=checked,source_actual_max_adaptive_subdivision_depth=maxdepth,source_true_continuous_rigid_neighbor_nonintersection_proved=True))
 return passes

def true_persistent_flower_support_triangles(flower,seats):
 tri=[]
 for s in seats:
  for fid in s['source_actual_true_retained_original_pedicel_face_ids']+s['source_actual_true_retained_original_calyx_face_ids']:
   f=flower.f[fid]
   for j in range(1,len(f)-1):
    a,b,c=(flower.v[i]for i in(f[0],f[j],f[j+1]));lo=tuple(min(x[i]for x in(a,b,c))for i in range(3));hi=tuple(max(x[i]for x in(a,b,c))for i in range(3));tri.append((a,b,c,lo,hi))
 return tri
