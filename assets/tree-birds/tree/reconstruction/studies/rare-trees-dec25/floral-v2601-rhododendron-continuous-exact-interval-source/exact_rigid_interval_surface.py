"""Exact continuous rigid interval proof for actual V260 neighbor capsules.
The earlier midpoint/rate whole mesh algorithm expired its pure bounded
CPU during source proof. This additive computationally distinct method
bounds exact individual rotating vertex trigonometric coordinates over
one entire interval, then recursively checks only actual potentially
colliding swept triangle pairs by conservative true projection extrema.
No cap/physical assertion weakening, no native or source geometry edit.
"""
import math,bisect,itertools
from species_capsule_dehiscence import add,sub,mul,dot,cross,norm
from physical_seed_corridor import segtri
from continuous_capsule_neighbors import pair_axes
EPS=1e-8;ROUND=3e-12
XYZ=((1.,0.,0.),(0.,1.,0.),(0.,0.,1.))
def need(x,m):
 if not x:raise RuntimeError(m)
def d(a,b):return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def coord_coeff(mesh):
 out=[]
 for p,i in zip(mesh.v,mesh.valve_id):
  if i<0:out.append((p,(0.,0.,0.),(0.,0.,0.),0.));continue
  h,z,w=mesh.valve_hinges[i];r=sub(p,h);parallel=mul(z,d(r,z));out.append((add(h,parallel),sub(r,parallel),cross(z,r),w))
 return out

def projected_range(coeff,axis,lo,hi):
 C,A,B,w=coeff;c=d(C,axis);a=d(A,axis);b=d(B,axis);ta=w*lo;tb=w*hi
 if ta>tb:ta,tb=tb,ta
 if w==0:return c-ROUND,c+ROUND
 p=c+a*math.cos(ta)+b*math.sin(ta);q=c+a*math.cos(tb)+b*math.sin(tb);low=min(p,q);high=max(p,q)
 # Exact all derivative zeroes of scalar sinusoid; current true valve
 # angle <=.5rad, but formula works arbitrary finite short interval.
 theta=math.atan2(b,a);m=math.ceil((ta-theta)/math.pi-1e-14);n=math.floor((tb-theta)/math.pi+1e-14)
 for k in range(m,n+1):
  v=c+(1 if k%2==0 else -1)*math.hypot(a,b);low=min(low,v);high=max(high,v)
 return low-ROUND,high+ROUND

def projected_vertex_list(coeffs,inds,axis,lo,hi):
 vals=[projected_range(coeffs[i],axis,lo,hi)for i in inds];return min(x[0]for x in vals),max(x[1]for x in vals)
def bbox(coeffs,inds,lo,hi):
 vals=[projected_vertex_list(coeffs,inds,axis,lo,hi)for axis in XYZ];return tuple(v[0]for v in vals),tuple(v[1]for v in vals)
def box_sep(a,b):return max(max(x-v,u-y)for x,y,u,v in zip(a[0],a[1],b[0],b[1]))
def interval_axis_gap(coeffs,a,b,axis,lo,hi):
 n=norm(axis)
 if n<1e-12:return -math.inf
 axis=mul(axis,1/n);aa=projected_vertex_list(coeffs,a,axis,lo,hi);bb=projected_vertex_list(coeffs,b,axis,lo,hi);return max(aa[0]-bb[1],bb[0]-aa[1])
def at(c,t):
 C,A,B,w=c;return add(C,add(mul(A,math.cos(w*t)),mul(B,math.sin(w*t))))
def tri_axes(A,B):
 def edge(X):return [sub(X[(i+1)%3],X[i])for i in range(3)]
 a=edge(A);b=edge(B);ca=tuple(sum(x[k]for x in A)/3 for k in range(3));cb=tuple(sum(x[k]for x in B)/3 for k in range(3));return (sub(ca,cb),cross(a[0],a[1]),cross(b[0],b[1]),*(cross(x,y)for x in a for y in b))
def actual_tri_dist(A,B):
 p,q,r=A;x,y,z=B;return math.sqrt(min(segtri(p,q,x,y,z),segtri(q,r,x,y,z),segtri(r,p,x,y,z),segtri(x,y,p,q,r),segtri(y,z,p,q,r),segtri(z,x,p,q,r)))
def triangles(mesh,by_pod):
 reverse={i:p for p,ids in by_pod.items()for i in ids};lst={k:[]for k in by_pod}
 for f in mesh.faces:
  h=reverse[f[0]];need(all(reverse[i]==h for i in f),'old actual same source pod triangle partition differs');lst[h].extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
 return lst

def continuous_proof_exact(mesh,by_pod,bells,mapping):
 c=coord_coeff(mesh);T=triangles(mesh,by_pod);boxes={k:sorted((bbox(c,tri,0.,1.),tri)for tri in rows)for k,rows in T.items()};global_boxes={k:bbox(c,inds,0.,1.)for k,inds in by_pod.items()};rows=[]
 for k,j in itertools.combinations(sorted(by_pod),2):
  if box_sep(global_boxes[k],global_boxes[j])>EPS:
   rows.append(dict(old_pod_pair=[k,j],source_proof='exact entire interval world-axis vertex projection separation',source_true_continuous_rigid_neighbor_nonintersection_proved=True));continue
  axes=pair_axes(bells[mapping[k]],bells[mapping[j]])
  g=max(interval_axis_gap(c,by_pod[k],by_pod[j],ax,0.,1.)for ax in axes)
  if g>EPS:
   rows.append(dict(old_pod_pair=[k,j],source_proof='exact entire interval true pair axis vertex projection separation',source_separation_m=g,source_true_continuous_rigid_neighbor_nonintersection_proved=True));continue
  A=boxes[k];B=boxes[j];BX=[box[0][0]for box,tr in B];screen=0;cert=exact=0;depthmax=0;min_actual=math.inf
  for ba,a in A:
   stop=bisect.bisect_right(BX,ba[1][0]+EPS)
   for bb,b in B[:stop]:
    if box_sep(ba,bb)>EPS:continue
    screen+=1;tasks=[(0.,1.,0)]
    while tasks:
     lo,hi,depth=tasks.pop()
     if box_sep(bbox(c,a,lo,hi),bbox(c,b,lo,hi))>EPS:cert+=1;continue
     m=(lo+hi)*.5;ta=[at(c[i],m)for i in a];tb=[at(c[i],m)for i in b];safe=False
     # Exact per-vertex scalar projection extrema over the WHOLE time
     # interval, unlike a single midpoint triangle overlap screen.
     for ax in tri_axes(ta,tb):
      if interval_axis_gap(c,a,b,ax,lo,hi)>EPS:safe=True;break
     if safe:cert+=1;continue
     dist=actual_tri_dist(ta,tb);exact+=1;min_actual=min(min_actual,dist)
     if dist<=EPS:raise RuntimeError(f'actual continuous rigid neighbor surface contact {k}/{j} at f{m:.9f}, {dist:.12g}m')
     if depth>=10:raise RuntimeError(f'actual continuous interval exact surface separation not certified {k}/{j} at f{m:.9f}, {dist:.12g}m')
     depthmax=max(depthmax,depth+1);tasks.extend(((lo,m,depth+1),(m,hi,depth+1)))
  rows.append(dict(old_pod_pair=[k,j],source_proof='actual swept triangle pair exact trigonometric projection intervals',source_initial_swept_triangle_pair_count=screen,source_all_interval_certifications=cert,source_actual_exact_triangle_distance_evaluations=exact,source_actual_min_exact_metric_distance_m=min_actual if exact else None,source_max_depth=depthmax,source_true_continuous_rigid_neighbor_nonintersection_proved=True))
 return rows
