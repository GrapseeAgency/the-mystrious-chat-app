"""Mature original source lamina patches, with real continuous thin underside and
closed edge derivative. Existing upper source geometry, petiole/vein schedules,
original actor identity and clocks unchanged. CPU source-only, not native donor
readback or full host contacts. Thickness design parameter, not measured specimen."""
import argparse,ast,json,math,random
from math import sin,cos,pi
from pathlib import Path
from collections import defaultdict
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from audit_cercis_original_pea_corolla_morph_projected_geometry_dec28_v2 import min_area
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
D=Path(__file__).resolve().parent
PINS={'copper-beech':('revision-c2-9-persistent-spray-wood-node-leaves','94585e800745fd2baf2a07361d44dc8b1a7d68a6e8eef0475aad3045642c032f','3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4'),'rising-sun-redbud':('revision-c3-9-true-root-collar-continuity','a09ff08034c62ccfa022ec45d1b985fe483f9eb2aa96afecfd78054c418f2334','cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a')}
class Vec(np.ndarray):
 def __new__(cls,x):return np.asarray(x,float).view(cls)
 @property
 def length(self):return float(np.linalg.norm(self))
 def cross(self,v):return Vec(np.cross(self,v))
 def normalized(self):return Vec(self/self.length)
 def normalize(self):self[:]=self.normalized()
 def lerp(self,b,t):return Vec((1-t)*self+t*np.asarray(b))
def lin(s):
 x=np.array([int(s[i:i+2],16)/255 for i in (0,2,4)]);return tuple(np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4))
class Soup:
 def __init__(self):self.v=[];self.alt=[];self.cols=[];self.faces=[];self.grids=[];self.tubes=[]
 def pt(self,p,c=None,alt=None):self.v.append(tuple(p));self.alt.append(tuple(p if alt is None else alt));self.cols.append(c);return len(self.v)-1
 def patch(self,grid):
  self.grids.append(grid)
  for i in range(len(grid)-1):
   for j in range(len(grid[0])-1):self.faces.append([grid[i][j],grid[i][j+1],grid[i+1][j+1],grid[i+1][j]])
 def tube(self,points,radii,colors,m=0,sides=6,alt_points=None):
  self.tubes.append({'points':np.asarray(points,float).tolist(),'alternate':None if alt_points is None else np.asarray(alt_points,float).tolist(),'radii':radii,'colors':colors,'material':m,'sides':sides})
 def object(self,*a,**k):return self,None
def closed(A,C,shape):
 i,j=shape;N=i*j;grid=np.arange(N).reshape(shape);quads=[]
 for a in range(i-1):
  for b in range(j-1):quads.append([int(grid[a,b]),int(grid[a,b+1]),int(grid[a+1,b+1]),int(grid[a+1,b])])
 Q=np.asarray(quads);edge=defaultdict(list)
 for v in quads:
  for a,b in zip(v,v[1:]+v[:1]):edge[tuple(sorted((a,b)))].append((a,b))
 rim=[v[0] for v in edge.values() if len(v)==1];t=np.linspace(0,1,i)[:,None];q=np.linspace(-1,1,j)[None,:];thick=(.000025+.000095*np.sin(pi*t)*(1-q*q)).ravel()
 def offset(P):
  X=P.reshape(i,j,3);du=np.gradient(X,axis=0);dv=np.gradient(X,axis=1);norm=np.cross(dv,du);norm/=np.linalg.norm(norm,axis=2)[:,:,None];return P-thick[:,None]*norm.reshape(N,3)
 # Upper geometry exact; underside normal offset with finite narrow cuticle edge.
 P=np.r_[A,offset(A)];R=np.r_[C,offset(C)];faces=quads+[[x+N for x in (z[:1]+z[:0:-1])] for z in quads]+[[b,a,a+N,b+N] for a,b in rim]
 edges=defaultdict(list)
 for z in faces:
  for a,b in zip(z,z[1:]+z[:1]):edges[tuple(sorted((a,b)))].append((a,b))
 need(all(len(v)==2 and v[0]==v[1][::-1] for v in edges.values()) and len(P)-len(edges)+len(faces)==2,'closed paired thin lamina with exact upper source')
 return P,R,faces,thick
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS);p.add_argument('atlas',type=Path);p.add_argument('out',type=Path);a=p.parse_args();rev,sha,qsha=PINS[a.species];src=D.parent/a.species/rev/'src/species_anatomy.py';need(H(src)==sha and H(a.atlas)==qsha and not a.out.exists(),'exact actual original source and actor atlas')
 q=json.loads(a.atlas.read_text());bee=a.species=='copper-beech';ns={'Soup':Soup,'Vector':Vec,'random':random,'math':math,'sin':sin,'cos':cos,'pi':pi,'lin':lin,'assign_leaf_fold':lambda *a:None}
 nodes=[x for x in ast.parse(src.read_text()).body if isinstance(x,ast.FunctionDef) and x.name in ('slightly','blade_into','leaf')];need(len(nodes)==3,'actual original lamina geometry source functions')
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(src),'exec'),ns)
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same existing strict original predicate');exact=onlyfn(sat,'exact_sat')
 rows=[]
 for g in range(4):
  s=ns['leaf'](None,'source',bee,g,None,'spray' if bee else 'single')
  group=f'adult {"spray" if bee else "leaf"} {g}';actors=[{'frame':int(f),'actor':r} for f,k in q['actualAgeRows'].items() for r in k['actualAttachedOriginalActors'] if r['group']==group];V=np.asarray(s.v,dtype=float);A=np.asarray(s.alt,dtype=float)
  for k,grid in enumerate(s.grids):
   ix=np.asarray(grid);P=V[ix.ravel()];R=A[ix.ravel()];X,Y,faces,thick=closed(P,R,ix.shape)
   need(np.array_equal(X[:len(P)],P) and np.array_equal(Y[:len(R)],R),'original actual upper lamina source points immutable')
   checks=[]
   for fan in (0,1):
    T=[]
    for z in faces:
     z=z[fan:]+z[:fan];T.extend([z[0],z[i],z[i+1]] for i in range(1,len(z)-1))
    T=np.asarray(T);area=min_area(X[T],Y[T]);samples=[]
    for f in (0.,.5,1.):
     W=((1-f)*X+f*Y)[T];i,j,_=sweep(W,W,T,T,True);hit=exact(W[i],W[j]);samples.append({'fold':f,'strictPairs':len(i),'actualContactPairs':np.column_stack((i[hit],j[hit])).tolist()})
    checks.append({'fan':fan,'continuousAreaLowerBoundM2':float(area.min()),'samples':samples,'held':bool((area<=1e-18).any() or any(z['actualContactPairs'] for z in samples))})
   rows.append({'group':group,'bladeIndex':k,'originalSourceGridShape':ix.shape,'originalUpperOpenSHA256':F(P,'<f8'),'originalUpperFoldSHA256':F(R,'<f8'),'actualPairedOpenXYZ':X.tolist(),'actualPairedFoldXYZ':Y.tolist(),'actualPairedFaces':faces,'actualThicknessMRange':[float(thick.min()),float(thick.max())],'actualChecks':checks,'held':any(z['held'] for z in checks),'actualOriginalActorIdentityAndClockRows':actors})
  need(len(s.grids)==(10 if bee else 1),'original actual variant leaf count')
  rows[-1]['actualUnchangedOriginalTubeSourcePaths']=s.tubes
 out={'kind':'Actual mature source leaf patch AST replay, new paired actual lamina body preserves upper original source and tube paths; finite sampled self and continuous orientation/area only, no host/peer/wind/native or art proof.','species':a.species,'sourceSHA256':sha,'actualAtlasSHA256':qsha,'actualRows':rows,'nativeStarted':False,'allOriginalActorClockAndTubeSourcePreserved':True};a.out.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(H(a.out),len(rows),sum(r['held'] for r in rows))
if __name__=='__main__':main()
