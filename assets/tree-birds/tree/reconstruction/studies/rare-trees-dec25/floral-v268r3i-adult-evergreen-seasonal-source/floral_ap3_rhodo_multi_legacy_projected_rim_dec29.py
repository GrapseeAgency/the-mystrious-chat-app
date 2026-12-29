"""Distinct actual Rhodo axis12 source junction: project each preserved
physical child neck ring vertex onto the exact parent triangle chart, then
retain parent tissue as a conforming annulus. The old broad rectangular
zipper's 24/18 self-contact hold remains unchanged. The new inner boundary
matches the actual material footprint and corresponding child ring sector.
No native, temporal, peer or foliage acceptance implied."""
import numpy as np, math
from floral_ap3_rhodo_multi_legacy_material_source_dec29 import source as previous,ray_hits,unit
from plant_graph import graph,ArcPath

def signed_area(X):
 return float(np.sum(X[:,0]*np.roll(X[:,1],-1)-X[:,1]*np.roll(X[:,0],-1))*.5)
def cross2(a,b):return float(a[0]*b[1]-a[1]*b[0])
def source(axisid):
 W,F,V,G,removed,meta=previous(axisid);A=len(W);R=V[A:A+16];T=unit(meta['actual_material_first_free_tangent']);chart={};tri=[];uv=[]
 for row in meta['actual_material_face_chart']:
  f=row['vertices'];coords=row['chart'];assert tuple(f)==F[row['face']]
  for v,q in zip(f,coords):
   if v in chart:assert chart[v]==q
   chart[v]=q
  for t in ((0,1,2),(0,2,3)):
   tri.append(W[[f[j]for j in t]]);uv.append(np.asarray([coords[j]for j in t],float))
 tri=np.asarray(tri);rim=[];chart_rim=[];raymeta=[]
 for i,r in enumerate(R):
  h,d=ray_hits(r,-T,tri);assert len(h);j=min(h,key=lambda q:d[q]);p=r-d[j]*T;a,b,c=tri[j];M=np.column_stack((b-a,c-a));s,t=np.linalg.lstsq(M,p-a,rcond=None)[0];q=uv[j][0]+s*(uv[j][1]-uv[j][0])+t*(uv[j][2]-uv[j][0]);assert np.linalg.norm(a+M@np.array((s,t))-p)<1e-12 and min(s,t,1-s-t)>=-1e-8
  rim.append(p);chart_rim.append(q);raymeta.append(dict(original_child_sector=i,actual_parent_chart=q.tolist(),actual_distance_m=float(d[j]),actual_triangle=int(j)))
 I=np.asarray(chart_rim);assert signed_area(I)>0,'source sector footprint reverses material orientation'
 outer=meta['actual_material_boundary'];O=np.asarray([chart[i]for i in outer],float);assert abs(signed_area(O)-len(removed))<1e-12
 # Conforming annulus via positive chart triangulation. This is a
 # distinct topology from the failed angular event zipper: a material
 # bridge must be visible in the chart (not pass through the footprint),
 # and each emitted triangle has positive actual chart orientation.
 def orient(a,b,c):return cross2(b-a,c-a)
 def inside(q,P):
  x,y=q;return bool(sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in zip(P,np.roll(P,-1,axis=0)))%2)
 def visible(a,b,idx):
  if inside((a+b)*.5,I):return False
  for h in range(16):
   k=(h+1)%16
   if idx in (h,k):continue
   c,d=I[h],I[k]
   if orient(a,b,c)*orient(a,b,d)<-1e-22 and orient(c,d,a)*orient(c,d,b)<-1e-22:return False
  return True
 rimids=[len(V)+q for q in range(16)];x=list(V)+list(rim);M=len(O);N=16;possible=[]
 for start in range(N):
  order=[(start+k)%N for k in range(N)];memo={(0,0):(0.,[])}
  for j in range(M+1):
   for k in range(N+1):
    if (j,k) not in memo:continue
    cost,done=memo[j,k];u=j%M;v=order[k%N];a,b=O[u],I[v]
    if not visible(a,b,v):continue
    if j<M:
     w=(j+1)%M;c=O[w];ar=.5*orient(a,c,b)
     if ar>1e-14 and visible(c,b,v) and not inside((a+c+b)/3,I):
      key=j+1,k;z=cost+float(np.linalg.norm(c-b)**2)
      if key not in memo or z<memo[key][0]:memo[key]=(z,done+[((outer[u],outer[w],rimids[v]),ar)])
    if k<N:
     w=order[(k+1)%N];c=I[w];ar=.5*orient(a,c,b)
     if ar>1e-14 and visible(a,c,w) and not inside((a+c+b)/3,I):
      key=j,k+1;z=cost+float(np.linalg.norm(a-c)**2)
      if key not in memo or z<memo[key][0]:memo[key]=(z,done+[((outer[u],rimids[w],rimids[v]),ar)])
  if (M,N)in memo:possible.append((memo[M,N][0],start,memo[M,N][1]))
 assert possible,'no nonfolding visible chart annulus exists'
 _,chosen,triangulation=min(possible,key=lambda z:(z[0],z[1]));new=[item[0]for item in triangulation];chart_ann=[item[1]for item in triangulation]
 assert len(new)==M+N and abs(sum(chart_ann)-(signed_area(O)-signed_area(I)))<1e-10
 annulus_count=len(new)
 for j in range(16):k=(j+1)%16;new.append((rimids[j],rimids[k],A+k,A+j))
 # Restore the full exact distal surface and original terminal cap. Drop
 # only the previous failed broad material-to-ring zipper.
 distal=[f for f in G if min(f)>=A];new+=distal
 meta.update(actual_projected_rim=raymeta,actual_chart_footprint_area=signed_area(I),actual_chart_annulus_area=sum(chart_ann),actual_chart_min_positive_triangle_area=min(chart_ann),actual_positive_chart_start=chosen,actual_new_annulus_count=annulus_count,actual_old_distal_faces_unchanged=len(distal))
 return W,F,np.asarray(x),new,removed,meta
