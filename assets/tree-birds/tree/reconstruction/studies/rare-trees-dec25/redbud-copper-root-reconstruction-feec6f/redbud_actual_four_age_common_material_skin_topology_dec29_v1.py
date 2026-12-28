"""Exact same original active Redbud four-age source local skin co-growth.
Common-refine each fixed base skin triangle against original parent
material facet lines at actual f166/f183/f193/f282. Each resulting triangle
uses a single actual original parent facet at each of the four ages. Shared topology
and source material stations survive growth, not fixed tiny birth hole.
Intermediate original geometry contact/facet verification still pending.
"""
import numpy as np
from redbud_f166_new_distal_local_material_skin_topology_dec29_v1 import make,PARENT
from cercis_fagus_local_skin_exact_parent_facet_tessellation_dec29_v1 import clip,signed
TOTAL=99506
def stage(ids,raw,faces,records):
 Y,V,skin,rewire,rec=make(raw,ids,faces,records);ix=np.full(TOTAL,-1,int);ix[ids]=np.arange(len(ids));h=records[PARENT];base=h['originalFirstShaftIDs'][0];n=len(h['originalFirstShaftIDs'])
 grid=np.asarray(raw,dtype='<f4')[ix[np.arange(base,base+8*n)]].reshape(8,n,3).astype(float);C=grid.mean(1);arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
 old=np.asarray(rec['actualOriginalOuterMaterialParameter'],float);inner=np.asarray(rec['actualInnerMaterialParameter'],float);bd=rec['actualOldOuterBoundaryIDs'];coords={int(v):p for v,p in zip(bd,old)};coords.update({TOTAL+j:p for j,p in enumerate(np.concatenate(((old+inner)*.5,inner)))})
 return dict(ids=ids,raw=raw,Y=Y,V=V,skin=skin,rewire=rewire,rec=rec,ix=ix,base=base,n=n,arc=arc,coords=coords)
def facets(st,Q):
 arc=st['arc'];b=st['base'];n=st['n'];ilo=max(0,np.searchsorted(arc,Q[:,0].min(),side='right')-1);ihi=min(len(arc)-2,np.searchsorted(arc,Q[:,0].max(),side='left'));jlo=int(np.floor(Q[:,1].min()));jhi=int(np.ceil(Q[:,1].max()))
 for i in range(ilo,ihi+1):
  for j in range(jlo,jhi+1):
   A0=np.array((arc[i],j));B0=np.array((arc[i],j+1));D0=np.array((arc[i+1],j));E0=np.array((arc[i+1],j+1))
   A=b+i*n+j%n;B=b+i*n+(j+1)%n;D=b+(i+1)*n+j%n;E=b+(i+1)*n+(j+1)%n
   yield np.array((A0,B0,E0)),(A,B,E)
   yield np.array((A0,E0,D0)),(A,E,D)
def build(stages):
 A=stages[0]
 if any(A['skin']!=B['skin'] or [p for _,p in A['rewire']]!=[p for _,p in B['rewire']] for B in stages[1:]):raise RuntimeError('actual same base skin topology')
 old=A['rec']['actualOldOuterBoundaryIDs'];m=len(old);inner=A['rec']['newMaterialInnerIDs'];baseverts=list(old)+list(range(TOTAL,TOTAL+len(A['V'])))
 # Canonical common material parameter station: sparse weights in the
 # fixed base skin triangle. Same source identity across neighboring
 # triangles and both active original source ages.
 index={((v,1.),):v for v in baseverts};weights={v:((v,1.),) for v in baseverts};positions=[{TOTAL+j:v for j,v in enumerate(s['V'])} for s in stages];rowmaps=[];tris=[];facerefs=[];coverage=[]
 unit=np.asarray(((0.,0.),(1.,0.),(0.,1.)))
 def sparse(t,p):
  w=np.array((1-p.sum(),p[0],p[1]));w[np.abs(w)<1e-10]=0.;w=np.clip(w,0,1);w/=w.sum();return tuple(sorted((int(i),round(float(v),11)) for i,v in zip(t,w) if v>1e-10))
 def get(t,p,Fs,Ps):
  k=sparse(t,p)
  if k in index:return index[k]
  i=TOTAL+len(positions[0]);index[k]=i;weights[i]=k;maps=[]
  for j,(s,F,P) in enumerate(zip(stages,Fs,Ps)):
   uv=sum(s['coords'][u]*w for u,w in k);a,b,c=F;z=np.linalg.solve(np.column_stack((b-a,c-a)),uv-a);w0=np.array([1-z.sum(),*z]);w0[np.abs(w0)<1e-9]=0.;w0/=w0.sum()
   if np.min(w0)<-1e-8:raise RuntimeError('common clipped source point outside actual facet')
   X=s['raw'][s['ix'][list(P)]].astype(float);positions[j][i]=(w0@X).astype('<f4');maps.append({'originalFacetIDs':list(P),'materialWeights':w0.tolist()})
  rowmaps.append({'newID':i,'baseMaterialStationWeights':k,'actualAgeMaterialMaps':maps})
  return i
 for f in A['skin']:
  basepieces=None
  for fan in (0,1):
   v=f if fan==0 else f[1:]+f[:1];ts=[(v[0],v[1],v[2]),(v[0],v[2],v[3])]
   ok=True
   for s in stages:
    sg=signed(np.asarray([s['coords'][k] for k in f]));r=[signed(np.asarray([s['coords'][k] for k in t])) for t in ts];ok &= all(x*sg>0 for x in r) and abs(sum(r)-sg)<1e-10
   if ok:basepieces=ts;break
  if basepieces is None:raise RuntimeError('no common orientation-preserving base quad triangulation')
  for t in basepieces:
   Q=[np.asarray([s['coords'][k] for k in t]) for s in stages];J=[np.column_stack((q[1]-q[0],q[2]-q[0])) for q in Q]
   fac=[[(F,P,np.linalg.solve(j,(F-q[0]).T).T) for F,P in facets(s,q)] for s,q,j in zip(stages,Q,J)]
   area=0.
   # Intersect each actual age's facet partition in the fixed common
   # barycentric patch triangle. Each leaf piece is inside one actual
   # original source facet at all four source age keys.
   pieces=[(unit,[],[])]
   for stage_facets in fac:
    tmp=[]
    for poly,Fs,Ps in pieces:
     for F0,P0,T0 in stage_facets:
      z=clip(poly,T0)
      if len(z)>=3 and abs(signed(z))>=1e-15:tmp.append((z,Fs+[F0],Ps+[P0]))
    pieces=tmp
    if not pieces:raise RuntimeError('four-age actual source chart empty')
   for p1,Fs,Ps in pieces:
    vv=[]
    for p in p1:
     i=get(t,p,Fs,Ps)
     if not vv or i!=vv[-1]:vv.append(i)
    if len(vv)>1 and vv[0]==vv[-1]:vv.pop()
    if len(set(vv))<3:continue
    def par(k):
     q=dict(weights[k]);return np.array((q.get(t[1],0.),q.get(t[2],0.)))
    for h in range(1,len(vv)-1):
     z=(vv[0],vv[h],vv[h+1]);ar=abs(signed(np.asarray([par(v) for v in z])))
     if ar<1e-15:continue
     tris.append(z);facerefs.append([list(P) for P in Ps]);area+=ar
   coverage.append(area)
 if max(abs(x-.5) for x in coverage)>1e-8:raise RuntimeError('actual common chart coverage mismatch')
 # Matching refined inner rim bridge edge points. Outer original vertices
 # stay original and no original parent faces are split.
 def along(u,v):
  out=[]
  for k,ww in weights.items():
   if k in (u,v) or set(x for x,_ in ww)!={u,v}:continue
   w=dict(ww)[v];out.append((w,k))
  return [k for _,k in sorted(out)]
 for j in range(m):
  if along(old[j],old[(j+1)%m]):raise RuntimeError('unexpected original outer perimeter split')
 innerset=set(inner);bridge=[]
 for i,p in A['rewire']:
  z=[]
  for u,v in zip(p,p[1:]+p[:1]):
   z.append(u)
   if u in innerset and v in innerset:z.extend(along(u,v))
  bridge.append((i,tuple(z)))
 V=[np.asarray([p[i] for i in range(TOTAL,TOTAL+len(p))],dtype='<f4') for p in positions]
 return V,tris,bridge,{'commonMaterialStationRows':rowmaps,'actualFourAgeFacetIDs':facerefs,'actualCommonBaseTriangleCount':len(coverage),'maxCoverageError':max(abs(x-.5) for x in coverage),'actualOuterBoundaryIDs':old}
