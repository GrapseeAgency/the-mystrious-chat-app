"""Distinct actual Copper juvenile blade physical closure. Source-native
juvenile blade is a single oriented disk (not a paired physical lamina).
Retain every literal original upper blade vertex/face in both original
fold keys. Add thin real underside and connected rim with material
thickness from prior paired-lamina artist controls, not measured specimen.
Use actual intrinsic original surface edge distance rather than world
height; physical closed shell and strict same original self checks.
Petiole/midrib union separately still held, no native or full acceptance."""
import argparse,json,heapq
from collections import defaultdict
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_f166_new_leaf_source_pose_dec29_v1 import fan_triangles
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
from audit_cercis_original_pea_corolla_morph_projected_geometry_dec28_v2 import min_area
D=Path(__file__).resolve().parent
def main():
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('junction',type=Path);p.add_argument('out',type=Path);p.add_argument('--fan',type=int,choices=(0,1),required=True);a=p.parse_args()
 need(not a.out.exists() and H(a.source)=='777f8cdefe77e7d2d39a1d741cb30ec55a008261adfedbef771dce8075f06e86' and H(a.junction)=='5dd11157b217fad43e273bc774ac19a05de5719cfa7e255b8bcda1b4fea60525','literal actual open original blade and previous tube geometry source')
 with np.load(a.source,allow_pickle=False) as z:
  O=z['donor_open'].astype(float);C=z['donor_fold'].astype(float);faces=[list(map(int,z['donor_faces'][l:h])) for l,h in zip(z['donor_offsets'][:-1],z['donor_offsets'][1:])];tissue=z['donor_material_tissue'].tolist()
 B=[f for f,m in zip(faces,tissue) if m=='blade'];N=746;need(len(B)==1400 and set(sum(B,[]))==set(range(N)) and all(len(x)==3 for x in B),'literal actual original blade disk topology')
 edges=defaultdict(list);adj=defaultdict(dict)
 for f in B:
  for i,j in zip(f,f[1:]+f[:1]):
   edges[tuple(sorted((i,j)))].append((i,j));w=float(np.linalg.norm(O[i]-O[j]));adj[i][j]=w;adj[j][i]=w
 rim=[v[0] for v in edges.values() if len(v)==1];boundary=set(sum([list(v) for v in rim],[]));need(len(rim)==90 and N-len(edges)+len(B)==1 and all(len(x)==1 or len(x)==2 and x[0]==x[1][::-1] for x in edges.values()),'actual prior single oriented disk and literal original boundary')
 dist=np.full(N,np.inf);Q=[]
 for v in boundary:dist[v]=0;heapq.heappush(Q,(0.,v))
 while Q:
  d,i=heapq.heappop(Q)
  if d>dist[i]:continue
  for j,w in adj[i].items():
   if d+w<dist[j]:dist[j]=d+w;heapq.heappush(Q,(d+w,j))
 need(np.isfinite(dist).all(),'original blade connected actual intrinsic edge distance')
 u=np.clip(dist/.006,0,1);thickness=.000025+.000065*u*u*(3-2*u);T=np.asarray(B,int)
 def lower(X):
  Z=X[:N];normal=np.zeros_like(Z);tri=Z[T];A=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);
  for k in range(3):np.add.at(normal,T[:,k],A)
  n=np.linalg.norm(normal,axis=1);need(n.min()>1e-18,'positive actual original blade material surface normal')
  normal/=n[:,None];V=Z-normal*thickness[:,None];return V,normal
 L0,n0=lower(O);L1,n1=lower(C);P=np.r_[O[:N],L0];Q1=np.r_[C[:N],L1];new=B+[[f[0]+N,*[j+N for j in f[:0:-1]]] for f in B]+[[b,a,a+N,b+N] for a,b in rim]
 E=defaultdict(list)
 for f in new:
  for i,j in zip(f,f[1:]+f[:1]):E[tuple(sorted((i,j)))].append((i,j))
 need(len(P)-len(E)+len(new)==2 and all(len(v)==2 and v[0]==v[1][::-1] for v in E.values()),'physical finite closed oriented lamina shell, Euler2')
 need(np.array_equal(P[:N],O[:N]) and np.array_equal(Q1[:N],C[:N]),'every actual original upper surface point exact')
 off=np.r_[0,np.cumsum([len(f) for f in new])];TT,_=fan_triangles(off,np.concatenate(new),['blade']*len(new),a.fan);area=min_area(P[TT],Q1[TT]);sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','unchanged exact strict source predicate');exact=onlyfn(sat,'exact_sat')
 samples=[]
 for u in (0.,.5,1.):
  Z=((1-u)*P+u*Q1)[TT];i,j,broad=sweep(Z,Z,TT,TT,True);h=exact(Z[i],Z[j]);samples.append({'actualFold':u,'actualStrictPairs':len(i),'actualStrictSelfPairs':np.c_[i[h],j[h]].tolist()})
 out={'kind':'Actual literal juvenile source blade now finite paired closed source candidate: upper original points/faces unchanged, source physical underside/rim and original fold topology. Same local 1nm source strict self and continuous area, blade–midrib interface/full native/wind held.','fan':a.fan,'actualOriginalUpperOpenSHA256':F(O[:N],'<f8'),'actualOriginalUpperFoldSHA256':F(C[:N],'<f8'),'actualClosedLocalOpenXYZ':P.tolist(),'actualClosedLocalFoldXYZ':Q1.tolist(),'actualClosedLocalOpenSHA256':F(P,'<f8'),'actualClosedLocalFoldSHA256':F(Q1,'<f8'),'actualPhysicalFaces':new,'actualOriginalVertexCount':N,'actualClosedVertexCount':len(P),'actualClosedFaceCount':len(new),'actualOriginalBoundaryEdgeCount':len(rim),'actualThicknessMRange':[float(thickness.min()),float(thickness.max())],'actualContinuousTriangleAreaLowerBoundM2':float(area.min()),'actualSamples':samples,'held':bool(np.any(area<=1e-18) or any(x['actualStrictSelfPairs'] for x in samples)),'nativeStarted':False};a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),a.fan,out['held'],float(area.min()),[(x['actualFold'],len(x['actualStrictSelfPairs'])) for x in samples])
if __name__=='__main__':main()
