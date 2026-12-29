"""Combine independently qualified actual mature Copper upstream, primary
and three distal source normal-graph patches. All exact original station
vertices, prior measured cambial seams, protected material and actor seats
remain. Strict check every NEW cross-patch pair; independent same-patch
and original external contacts already passed. No native/full crown claim."""
import argparse,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
D=Path(__file__).resolve().parent
P={0:(('COPPER-ACTUAL-MATURE-ORGANIC-SKIN-UPSTREAM-V8-FAN0-DEC29.json','44e6fbf38e550d399583ef9d6edb734a7e790d2715ca080cbaeb83f255e14299'),('COPPER-ACTUAL-MATURE-ORGANIC-SKIN-PRIMARY-V8-FAN0-DEC29.json','110a335b5783ed5f6674d647167a324889d7f0a1545fcf8f8431d6d8a4dd7c69'),('COPPER-ACTUAL-MATURE-DISTAL-ORGANIC-INTERSTITIAL-SKIN-V6-FAN0-DEC29.json','95133b200b70b1a1f81e6a9702c61e002a06f19cb062bc5bb5f9f955d3ca2662')),
1:(('COPPER-ACTUAL-MATURE-ORGANIC-SKIN-UPSTREAM-V9-FAN1-STRICT-DEC29.json','4ba11b40467b57e07a96ce20e4c1c3bb2eb64dc2bb2634c5c97f8f3d18545896'),('COPPER-ACTUAL-MATURE-ORGANIC-SKIN-PRIMARY-V8-FAN1-DEC29.json','b23bd32153bf71d3dc956539e9231e5e51fcec549bd70f65f248eec43c68b71b'),('COPPER-ACTUAL-MATURE-DISTAL-ORGANIC-INTERSTITIAL-SKIN-V6-FAN1-DEC29.json','7472c9c4acfecd48449b7f3f17757fd1ef7d89e2e2bfd6198b28ab3f32c83562'))}
def edges(T):
 e=defaultdict(list)
 for i,t in enumerate(T):
  for u,v in zip(t,np.roll(t,-1)):e[tuple(sorted((int(u),int(v))))].append((i,int(u),int(v)))
 return e
def main():
 p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--fan',type=int,choices=(0,1),required=True);a=p.parse_args();need(not a.out.exists(),'fresh actual new source result');fan=a.fan;files=P[fan]
 prev=D/'COPPER-ACTUAL-STEM-UPSTREAM-PRIMARY-TRIPLE-DISTAL-COMPOUND-TOPOLOGY-V2-DEC29.json';need(H(prev)=='b5b409d27fca934c004af468981f7178f9736220fea55c6746658187bf9dcc12','literal earlier local compound')
 b=next(x for x in json.loads(prev.read_text())['actualRows'] if x['frame']==506 and x['fan']==fan);W=np.asarray(b['actualLocalXYZFloat32'],dtype='<f4');T=np.asarray(b['actualLocalTriangles'],dtype='<i4');tok=list(b['actualLocalVertexTokens']);need(F(W,'<f4')==b['actualLocalXYZFloat32SHA256'] and F(T,'<i4')==b['actualLocalTrianglesSHA256'],'literal source geometry')
 sat=D.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same original strict predicate');exact=onlyfn(sat,'exact_sat')
 X=[W];newtok=list(tok);meta=[];changes={};actors={};parts=[];total=len(W)
 for tag,(name,h) in zip(('upstream','primary','distal'),files):
  p0=D/name;need(H(p0)==h,'exact independently checked patch');r=json.loads(p0.read_text())['actualRows'][0];need(r['frame']==506 and r['fan']==fan and not r['held'] and not r['actualSelfStrictPairs'] and not r['actualExternalStrictPairs'] and not r['actualBadOrientationTriangles'] and not r['actualBadEdges'],'each independent physically qualified prior patch')
  Z=np.asarray(r['actualLocalXYZFloat32'],dtype='<f4');U=np.asarray(r['actualLocalTriangles'],dtype='<i4');vt=r['actualLocalVertexTokens'];ss=np.asarray(r['actualSourceTriangleIndexByNewTriangle']);n=r['actualOriginalPriorTokenCount'];need(n==len(W) and F(Z,'<f4')==r['actualLocalXYZFloat32SHA256'] and F(U,'<i4')==r['actualLocalTrianglesSHA256'] and np.array_equal(Z[:n],W) and vt[:n]==tok,'literal shared earlier local source prefix')
  changed=np.flatnonzero((U>=n).any(1));C=set(ss[changed].tolist());need(not C&set(changes),'all separate original material face sets disjoint');mp=np.r_[np.arange(n),np.arange(total,total+len(Z)-n)]
  for i in C:
   j=np.flatnonzero(ss==i);need((U[j]>=n).any(),'actual partition changed face');changes[i]=(tag,mp[U[j]].tolist())
  for i in range(len(T)):
   if i in C:continue
   ix=np.flatnonzero(ss==i);need(len(ix)==1 and np.array_equal(U[ix[0]],T[i]),'all other original local topology literally unchanged')
  X.append(Z[n:]);newtok.extend(f'organic:{tag}:{j}' for j in range(len(Z)-n))
  lookup={x['actualNewToken']:x for x in r['actualNewSourceVertexMaterialRows']};need(len(lookup)==len(Z)-n,'literal source material row count')
  for j,t in enumerate(vt[n:]):
   x=lookup[t];need(np.array_equal(np.asarray(x['actualNewPointXYZ'],dtype='<f4'),Z[n+j]),'literal physical material point');meta.append({**x,'actualNewToken':f'organic:{tag}:{j}'})
  total+=len(Z)-n;need(not set(actors)&set(r['actualOriginalAllActorRowsRetained']),'distinct actual changed axis authors')
  actors.update(r['actualOriginalAllActorRowsRetained']);parts.append({'actualPart':tag,'actualSourceSHA256':h,'actualChangedOriginalFaceCount':len(C),'actualNewVertexCount':len(Z)-n,'actualOwnStrictCandidates':r['actualLocalSelfStrictCandidateCount']})
 V=np.concatenate(X);U=[];ss=[];groups=[]
 for i,tr in enumerate(T):
  tag,t=changes.get(i,('original',[tr.tolist()]))
  U+=t;ss.extend([i]*len(t));groups.extend([tag]*len(t))
 U=np.asarray(U,dtype='<i4');ss=np.asarray(ss);groups=np.asarray(groups);need(np.array_equal(V[:len(W)],W),'all prior source vertices unchanged')
 E=edges(U);E0=edges(T);badedge=[[e,v] for e,v in E.items() if len(v)>2 or (len(v)==2 and v[0][1:]!=v[1][1:][::-1]) or (len(v)==1 and (e not in E0 or len(E0[e])!=1))]
 A=V[U].astype(float);N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]);need(np.min(np.linalg.norm(N,axis=1))>0,'all actual material triangles positive area')
 ext=[];checks=[]
 for g,h in (('upstream','primary'),('upstream','distal'),('primary','distal')):
  g0=np.flatnonzero(groups==g);h0=np.flatnonzero(groups==h);i,j,broad=sweep(A[g0],A[h0],U[g0],U[h0]);hit=exact(A[g0[i]],A[h0[j]])
  ext.extend([[g,h,int(g0[x]),int(h0[y])] for x,y in zip(i[hit],j[hit])]);checks.append({'actualParts':[g,h],'actualCrossStrictCandidatePairs':len(i),'actualCrossContacts':int(hit.sum())})
 r={'fan':fan,'frame':506,'held':bool(badedge or ext),'actualPreviousLocalCompoundSHA256':H(prev),'actualParts':parts,'actualLocalVertexTokens':newtok,'actualLocalXYZFloat32':V.tolist(),'actualLocalTriangles':U.tolist(),'actualLocalXYZFloat32SHA256':F(V,'<f4'),'actualLocalTrianglesSHA256':F(U,'<i4'),'actualSourceTriangleIndexByNewTriangle':ss.tolist(),'actualNewSourceVertexMaterialRows':meta,'actualOriginalAllActorRowsRetained':actors,'actualNewCrossPartStrictChecks':checks,'actualCrossPartStrictPairs':ext,'actualBadEdges':badedge,'actualPriorGeometryAndActorSeatsUnchanged':True,'actualFullAnnualWoodySupportsAndActorBodiesAndNativeHeld':True}
 out={'kind':'Actual mature Copper five-axis wood organic normal graph source compound, independently qualified patches and joint actual strict source. Full original wood/annual support/body/native still required.','actualRows':[r],'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),r['held'],len(V)-len(W),len(U),checks,len(badedge))
if __name__=='__main__':main()
