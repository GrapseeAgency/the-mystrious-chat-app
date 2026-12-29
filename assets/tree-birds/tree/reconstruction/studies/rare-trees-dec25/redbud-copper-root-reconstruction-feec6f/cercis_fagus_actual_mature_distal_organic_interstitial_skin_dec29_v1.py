"""Distinct actual mature distal wood skin candidate. Preserve all actual
source ring vertices, root aperture and actor seats. Interstitial curved
material facets on source triangle patches explicitly outside each original
actor's conservative local socket neighborhood. Seam-boundary edges exact.
New shared mids use actual circumferential radius and restrained
centerline Hermite curvature through literal original station centers.
Closed patch topology + actual old strict SAT on complete local compound.
Full annual Copper twig, entire actor body and native controls remain held.
"""
import argparse,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from cercis_fagus_actual_bark_physical_section_material_dec29_v1 import PINS
from cercis_fagus_actual_mature_bark_seam_radius_transfer_dec29_v1 import P
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
D=Path(__file__).resolve().parent
def edges(T):
 e=defaultdict(list)
 for i,t in enumerate(T):
  for u,v in zip(t,np.roll(t,-1)):e[tuple(sorted((int(u),int(v))))].append((i,int(u),int(v)))
 return e
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=P)
 for n in ('atlas','bundle','young','out'):p.add_argument(n,type=Path)
 a=p.parse_args();sp=a.species;need(not a.out.exists() and tuple(H(x) for x in (a.atlas,a.bundle,a.young))==PINS[sp][:3],'exact original source atlas')
 q=json.loads(a.atlas.read_text());c=P[sp];need(H(D/c[2])==c[3] and H(D/c[4])==c[5],'actual qualified previous compound topology and strict source');top=json.loads((D/c[2]).read_text());strict=json.loads((D/c[4]).read_text());need(all(not r['held'] for r in strict['actualRows'] if r['frame'] in (282,506)),'all original earlier local strict source rows qualified')
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'literal source arrays')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict predicate');exact=onlyfn(sat,'exact_sat')
 f=506;ids=d['original_ids'];raw=d[f'raw_{f}'];fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];lookup={int(v):i for i,v in enumerate(fi)}
 # f282 and f506 original wood must be literally identical; actual actor
 # records differ by season so protect union of both original age rosters.
 need(np.array_equal(raw,d['raw_282']) and all(np.array_equal(d[f'{k}_282'],d[f'{k}_506']) for k in ('face_ids','polygon_offsets','polygon_vertices')),'actual identical mature original wood')
 owner0=q['target'];roster={};original={}
 for owner in q['actualOriginalDaughters']:
  if not owner.startswith(owner0+'/'):continue
  cap=q['actualOriginalJunctionSchemaByAxis'][owner]['actualOriginalBaseCapFaceID'];i=lookup[cap];base=min(flat[off[i]:off[i+1]]);J=np.arange(base,base+30).reshape(5,6);L=np.searchsorted(ids,J);need(np.array_equal(ids[L],J),'actual original daughter rings')
  X=raw[L].astype(float);C=X.mean(1);rho=np.linalg.norm(X-C[:,None],axis=2);r=np.mean(rho,1)
  s=next(x for x in q['actualAgeRows']['506']['actualBranchStationGeometry'] if x['owner']==owner);need(np.max(abs(C-np.asarray(s['actualMaterialStationCenters'])))<1e-9 and np.max(abs(r-np.asarray(s['actualMaterialStationRadii'])))<1e-9,'actual original station centers and radius exact')
  actors=[{'frame':frame,'group':x['group'],'index':x['index'],'actualOriginalSeat':x['physicalSeat'],'actualActorOwner':owner} for frame in (282,506) for x in q['actualAgeRows'][str(frame)]['actualAttachedOriginalActors'] if x['originalRow']['owner']==owner]
  # Conservative local seat radius protects full original attachment face
  # and its immediate material neighborhood; actual donor bodies separate.
  P0=np.asarray([x['actualOriginalSeat'] for x in actors],float).reshape(-1,3)
  roster[owner]={'base':base,'X':X,'C':C,'rho':rho,'r':r,'actors':actors,'P':P0}
  for row,i0 in enumerate(J):
   for col,v in enumerate(i0):original[int(v)]=(owner,row,col)
 result=[]
 for fan in (0,1):
  t=next(x for x in top['actualRows'] if x['frame']==506 and x['fan']==fan);b=next(x for x in top['actualRows'] if x['frame']==282 and x['fan']==fan);need(t['actualLocalXYZFloat32SHA256']==b['actualLocalXYZFloat32SHA256'] and t['actualLocalTrianglesSHA256']==b['actualLocalTrianglesSHA256'],'actual mature compound identical across source seasons')
  tok=t['actualSourceVertexTokens' if sp=='rising-sun-redbud' else 'actualLocalVertexTokens'];W=np.asarray(t['actualLocalXYZFloat32'],dtype='<f4');T=np.asarray(t['actualLocalTriangles'],dtype='<i4');need(F(W,'<f4')==t['actualLocalXYZFloat32SHA256'] and F(T,'<i4')==t['actualLocalTrianglesSHA256'],'exact prior local geometry')
  vi=np.asarray([int(x[2:]) if x.startswith('v:') and int(x[2:])>=0 else -1 for x in tok]);edges0=edges(T);select={};protected=[];A=W[T].astype(float)
  for i,tr in enumerate(T):
   v=vi[tr];data=[original.get(int(k)) for k in v]
   if any(x is None for x in data) or len({x[0] for x in data})!=1:continue
   owner=data[0][0];R=roster[owner];rows=[x[1] for x in data]
   if min(rows)<1 or max(rows)-min(rows)!=1:continue # actual original proximal root, terminal cap remain exact
   need(np.array_equal(W[tr],raw[np.searchsorted(ids,v)]),'unchanged actual original distal facet')
   # Distance lower bound between exact facet AABB and actual attached
   # original physical seat, protect radius 2*largest local section.
   pts=R['P'];delta=np.maximum(np.maximum(A[i].min(0)-pts,pts-A[i].max(0)),0);dist=float(np.min(np.linalg.norm(delta,axis=1),initial=np.inf));margin=max(.003,float(R['r'][min(rows)])*2)
   if dist<=margin:protected.append({'actualTriangle':i,'actualOwner':owner,'actualSeatAABBLowerDistanceM':dist,'actualProtectionRadiusM':margin});continue
   select[i]=(owner,data,dist,margin)
  need(select,'actual original free interstitial facets')
  newW=W.astype(float).tolist();newtok=list(tok);meta=[];split={};newtri=[];source_tri=[];dirchecks=[]
  def deform(i,weights,mode):
   owner,data,dist,margin=select[i];R=roster[owner];C=R['C'];w=np.asarray(weights);V=A[i];r0=sum(wj*R['rho'][r,c] for wj,(_,r,c) in zip(w,data))
   u=sum(wj*r for wj,(_,r,c) in zip(w,data));j=min(3,int(np.floor(u)));s=u-j
   # Hermite curvature from original local station vector differences.
   # Physical limit ensures small organic bridge curvature, not moving
   # original biological station or extending branch reach.
   x=(1-s)*C[j]+s*C[j+1]
   m0=(C[j+1]-C[max(0,j-1)])*.5;m1=(C[min(4,j+2)]-C[j])*.5
   curve=(2*s**3-3*s*s+1)*C[j]+(s**3-2*s*s+s)*m0+(-2*s**3+3*s*s)*C[j+1]+(s**3-s*s)*m1
   move=curve-x;ml=np.linalg.norm(move);move*=min(1.,.15*r0/max(ml,1e-30))
   actual=w@V;rel=actual-x;rad=np.linalg.norm(rel);need(rad>0,'actual nonzero interstitial radial direction');rounding=min(max(0.,r0-rad),.16*r0)*rel/rad
   # Use only half rounding amplitude to retain uneven source crossgrain.
   Z=actual+move+rounding*.5
   need(np.linalg.norm(Z-actual)<=.231*r0+1e-12,'bounded physical twig radial/curvature change')
   j0=len(newW);newW.append(Z.tolist());newtok.append(f'organic:{j0-len(W)}')
   meta.append({'actualNewToken':newtok[-1],'actualSourceTriangle':i,'actualOriginalSourceVertexIDs':vi[T[i]].tolist(),'actualSourceMaterialBarycentric':w.tolist(),'actualOriginalPointXYZ':actual.tolist(),'actualNewPointXYZ':np.asarray(Z,dtype='<f4').tolist(),'actualDisplacementM':float(np.linalg.norm(Z-actual)),'actualOwner':owner,'actualOriginalRingStation':u,'actualMeasuredSectionRadiusM':r0,'actualSourceActorProtectionMarginM':margin,'actualActorAABBLowerDistanceM':dist,'actualMode':mode})
   return j0
  for e,adj in edges0.items():
   if len(adj)==2 and all(x[0] in select for x in adj) and len({select[x[0]][0] for x in adj})==1:
    i=adj[0][0];w=np.asarray([.5 if v in e else 0. for v in T[i]])
    split[e]=deform(i,w,'shared original triangle edge midpoint, both adjacent material facets clear')
  for i,tr in enumerate(T):
   if i not in select:newtri.append(tr.tolist());source_tri.append(i);continue
   path=[]
   for u,v in zip(tr,np.roll(tr,-1)):
    path.append(int(u));j=split.get(tuple(sorted((int(u),int(v)))))
    if j is not None:path.append(j)
   cen=deform(i,[1/3]*3,'actual source triangle interior rounded material')
   for u,v in zip(path,np.roll(path,-1)):newtri.append([u,int(v),cen]);source_tri.append(i)
  Z=np.asarray(newW,dtype='<f4');U=np.asarray(newtri,dtype='<i4');need(np.array_equal(Z[:len(W)],W),'every literal source ring and all previous seam geometry preserved')
  N=np.cross(Z[U[:,1]].astype(float)-Z[U[:,0]],Z[U[:,2]].astype(float)-Z[U[:,0]])
  O=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);ss=np.asarray(source_tri);badnormal=np.flatnonzero(np.einsum('ij,ij->i',N,O[ss])<=0).tolist()
  E=edges(U);badedge=[[e,v] for e,v in E.items() if len(v)>2 or (len(v)==2 and v[0][1:]!=v[1][1:][::-1]) or (len(v)==1 and (e not in edges0 or len(edges0[e])!=1))]
  # No original open boundary topology altered. Every actor-protected
  # facet retained unchanged exact vertex coordinates.
  need(all(any(s0==x['actualTriangle'] and np.array_equal(ut,T[s0]) for ut,s0 in zip(U,ss)) for x in protected),'all original actor-protected source facets retained')
  oldret=set(t['actualRetiredOriginalLocalFaceIDs' if sp=='rising-sun-redbud' else 'actualRetiredOriginalFaceIDs']);B=[];BI=[];BL=[]
  for i,face in enumerate(fi):
   if int(face) in oldret:continue
   v=flat[off[i]:off[i+1]].tolist();v=v[fan:]+v[:fan]
   for j in range(1,len(v)-1):tt=[v[0],v[j],v[j+1]];B.append(raw[np.searchsorted(ids,tt)]);BI.append(tt);BL.append([int(face),j-1])
  B=np.asarray(B,dtype='<f4');BI=np.asarray(BI,dtype='<i4');need(F(B,'<f4')==t['actualExternalOriginalTrianglesSHA256'] and F(BI,'<i4')==t['actualExternalOriginalSourceVertexIDsSHA256'],'exact original full local external source')
  A2=Z[U].astype(float);i,j,broad=sweep(A2,A2,U,U,True);h=exact(A2[i],A2[j]);self0=[[int(u),int(v),int(ss[u]),int(ss[v])] for u,v in zip(i[h],j[h])]
  VI=np.r_[vi,np.full(len(Z)-len(W),-1,dtype=int)][U];ii,jj,br2=sweep(A2,B.astype(float),VI,BI);hh=exact(A2[ii],B[jj].astype(float));ext=[[int(u),BL[v]] for u,v in zip(ii[hh],jj[hh])]
  r={'fan':fan,'frame':506,'held':bool(badnormal or badedge or self0 or ext),'actualOriginalLocalGeometryAndActorSeatsPreserved':True,'actualOriginalPriorTokenCount':len(W),'actualSelectedSourceTriangles':sorted(select),'actualProtectedOriginalActorSeatTriangles':protected,'actualNewSourceVertexMaterialRows':meta,'actualLocalVertexTokens':newtok,'actualLocalXYZFloat32':Z.tolist(),'actualLocalTriangles':U.tolist(),'actualSourceTriangleIndexByNewTriangle':source_tri,'actualLocalXYZFloat32SHA256':F(Z,'<f4'),'actualLocalTrianglesSHA256':F(U,'<i4'),'actualBadOrientationTriangles':badnormal,'actualBadEdges':badedge,'actualSelfStrictPairs':self0,'actualExternalStrictPairs':ext,'actualLocalSelfStrictCandidateCount':len(i),'actualExternalStrictCandidateCount':len(ii),'actualBranchNewGeometryCounts':{k:sum(r0['actualOwner']==k for r0 in meta) for k in roster},'actualMaximumNewDisplacementM':max(x['actualDisplacementM'] for x in meta),'actualOriginalAllActorRowsRetained':{k:v['actors'] for k,v in roster.items()}}
  result.append(r)
 out={'kind':'Actual mature physical interstitial twig wood material growth candidate. Actual original branch rings, roots, local actor seats and protected source triangles preserved; actual f282/f506 original identical wood. Full annual woody supports and full actor body/native contacts remain held.','species':sp,'actualPriorSourcePins':P[sp],'actualOriginalAtlasHashTuple':PINS[sp][:3],'actualRows':result,'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),[(r['fan'],r['held'],len(r['actualSelectedSourceTriangles']),len(r['actualNewSourceVertexMaterialRows']),r['actualBranchNewGeometryCounts'],len(r['actualSelfStrictPairs']),len(r['actualExternalStrictPairs']),len(r['actualBadEdges']),len(r['actualBadOrientationTriangles'])) for r in result])
if __name__=='__main__':main()
