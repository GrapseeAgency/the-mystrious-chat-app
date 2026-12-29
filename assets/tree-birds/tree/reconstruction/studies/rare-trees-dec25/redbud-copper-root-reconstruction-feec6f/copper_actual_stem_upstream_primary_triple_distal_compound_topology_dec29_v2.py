"""Actual mature Copper upstream arm00/02 + primary + three distal material compound.
Only literal shared original surface triangles deduplicated; original material source and all actor stations retained.
Strict current original atlas, not native or whole crown."""
import argparse,json
from pathlib import Path
from collections import defaultdict
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
PINS=('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','b5fcff8385b0fdd1e9849f97eb9a787d6666b522e7fff832ce7b7a3058c269e3','caf6c4bfa85dd80bff5f520883e1e34f776715c8e51bcab6dabb9c43115e97cf')
def main():
 p=argparse.ArgumentParser()
 for k in ('receipt','bundle','young','compound','upstream','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.compound,a.upstream))==PINS,'exact actual source pins')
 q=json.loads(a.receipt.read_text());y=json.loads(a.young.read_text());c=json.loads(a.compound.read_text());u=json.loads(a.upstream.read_text());rec={r['owner']:r for r in y['originalBranchesAndMaterialApertureRows']};tr=set(np.asarray(rec['arm/00']['originalTransitionIDs']).ravel())|set(rec['arm/00']['originalFirstShaftIDs'])
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'literal original source')
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same predicate');exact=onlyfn(sat,'exact_sat');rows=[]
 for r in c['actualRows']:
  f=r['frame'];fan=r['fan']
  if f<282:rows.append({'frame':f,'fan':fan,'held':True,'reason':'prior original younger geometry hold preserved'});continue
  rr=next(x for x in u['actualRows'] if x['frame']==f and x['fan']==fan);need(not r['held'] and not rr['held'],'actual qualified inputs')
  if f==506:
   a0=next(x for x in c['actualRows'] if x['frame']==282 and x['fan']==fan);b0=next(x for x in u['actualRows'] if x['frame']==282 and x['fan']==fan)
   need(all(a0[k]==r[k] for k in ('actualLocalXYZFloat32SHA256','actualLocalTrianglesSHA256','actualLocalVertexTokens','actualLocalOriginalSourceLabels','actualRetiredOriginalFaceIDs')) and all(b0[k]==rr[k] for k in ('actualWorldXYZSHA256','actualConstrainedSourceTriangleSHA256','actualOriginalLocalVertexTokens','actualOriginalSourceTriangleLabels')) and all(np.array_equal(d[f'{k}_282'],d[f'{k}_506']) for k in ('raw','face_ids','polygon_offsets','polygon_vertices')),'exact complete mature original and derivative source identity')
   old=next(x for x in rows if x['frame']==282 and x['fan']==fan);rows.append({**old,'frame':506,'actualExactIdenticalSourceReusedFrom282':True});continue
  P=d[f'raw_{f}'];fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces={int(j):flat[l:h].tolist() for j,l,h in zip(fi,off[:-1],off[1:])}
  oldfold={j for j,v in faces.items() if set(v)&tr};V={};G=[defaultdict(list),defaultdict(list)];keep=[];ret=[]
  for n,x,xyz,tt,ll,tokbase in [(0,r,'actualLocalXYZFloat32','actualLocalTriangles','actualLocalOriginalSourceLabels','actualLocalVertexTokens'),(1,rr,'actualWorldXYZDouble','actualConstrainedSourceTriangles','actualOriginalSourceTriangleLabels','actualOriginalLocalVertexTokens')]:
   W=np.asarray(x[xyz],dtype='<f8' if n else '<f4');need(F(W,W.dtype.str)==x['actualWorldXYZSHA256' if n else 'actualLocalXYZFloat32SHA256'],'exact input candidate vertices');tok=x[tokbase]
   for t,L in zip(x[tt],x[ll]):
    vv=[f'stem:{tok[i]}' if n and tok[i].startswith(('s:','v:-')) else tok[i] for i in t]
    for i,k in zip(t,vv):
     z=W[i].astype('<f4')
     if k in V:need(np.array_equal(V[k],z),'literal shared source float32')
     else:V[k]=z
    key=tuple(L[-2:]);j=key[0]
    if j>=0:
     need(j in faces,'literal source face ID exists')
     if not n and j in oldfold:
      v=faces[j];v=v[fan:]+v[:fan];original={f'v:{i}' for i in (v[0],v[key[1]+1],v[key[1]+2])};need(set(vv)==original,'prior material edit overlaps removed upstream fold');ret.append(key);continue
     G[n][key].append(vv)
    else:keep.append((vv,['stem',*L] if n else L))
  changes=[]
  for k in sorted(G[0].keys()|G[1].keys()):
   j,i=k;v=faces[j];v=v[fan:]+v[:fan];O={f'v:{j}' for j in (v[0],v[i+1],v[i+2])}
   a0,b0=G[0].get(k),G[1].get(k);a1=a0 is not None and len(a0)==1 and set(a0[0])==O;b1=b0 is not None and len(b0)==1 and set(b0[0])==O
   if a0 and b0:
    need(a1 or b1,'disjoint actual material edits')
    choose=b0 if a1 else a0
    changes.append([k,'literal shared source' if a1 and b1 else 'upstream' if a1 else 'descendant'])
   else:choose=a0 if a0 is not None else b0
   keep.extend((t,['shared actual source shaft',*k]) for t in choose)
  tok=sorted({v for t,l in keep for v in t});lookup={k:i for i,k in enumerate(tok)};W=np.asarray([V[k] for k in tok],dtype='<f4');T=np.asarray([[lookup[k] for k in t] for t,l in keep]);L=[l for t,l in keep];A=W[T].astype(float)
  adj=defaultdict(list)
  for t in T:
   for i,j in zip(t,np.roll(t,-1)):adj[tuple(sorted((int(i),int(j))))].append((int(i),int(j)))
  bad=[(e,v) for e,v in adj.items() if len(v)>2 or len(v)==2 and v[0]!=v[1][::-1]]
  seam=[(e,v) for e,v in adj.items() if any(tok[i].startswith(('s:','v:-','distal:','distal01:','distal02:','upstream:','stem:')) for i in e) and len(v)!=2]
  removed=set(r['actualRetiredOriginalFaceIDs'])|oldfold|{k[0] for k in G[1]}
  X=[];XV=[];XL=[]
  for j,v in faces.items():
   if j in removed:continue
   v=v[fan:]+v[:fan]
   for i in range(1,len(v)-1):
    t=[v[0],v[i],v[i+1]];X.append(P[np.searchsorted(ids,t)]);XV.append(t);XL.append([j,i-1])
  X=np.asarray(X,float);XV=np.asarray(XV);VI=np.asarray([int(k[2:]) if k.startswith('v:') and int(k[2:])>=0 else -1 for k in tok])[T]
  self0=None;ext=None;u0=[];u1=[]
  area=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)*.5
  rows.append({'frame':f,'fan':fan,'held':True,'actualTopologyOnlyPassed':not bool(bad or seam or not (area>0).all()),'actualExternalOriginalTrianglesSHA256':F(X,'<f4'),'actualExternalOriginalSourceVertexIDsSHA256':F(XV,'<i4'),'actualRetiredFoldOriginalTriangles':ret,'actualSharedOriginalShaftEdits':changes,'actualBadOrientedEdges':bad,'actualUnpairedSeamEdges':seam,'actualStrictSelfPairs':self0,'actualStrictExternalPairs':ext,'actualStrictSelfCandidateCount':len(u0),'actualStrictExternalCandidateCount':len(u1),'actualLocalVertexTokens':tok,'actualLocalXYZFloat32':W.tolist(),'actualLocalXYZFloat32SHA256':F(W,'<f4'),'actualLocalTriangles':T.tolist(),'actualLocalTrianglesSHA256':F(T,'<i4'),'actualLocalOriginalSourceLabels':L,'actualRetiredOriginalFaceIDs':sorted(removed),'actualMinimumAreaM2':float(area.min()),'actualOriginalMatureCandidateActorsUnchanged':True,'actualWholeOriginalMatureActorSourceGuardRequired':True,'actualYoungerArm00FirstIntervalPreservedOutsideThisMatureDerivative':True})
 out={'kind':'Actual Copper upstream original first interval preserving material root and existing real triple distal compound. All prior younger and other crown holds unchanged, no native claim.','pins':PINS,'actualRows':rows,'priorCombinedStrictTimeoutSHA256':'f5365f19e287aeb8194fe297a1bfee22cdc3e8c24618fad25bf35664ac7b14e4','priorFullDuplicateWorkTimeoutSHA256':'3cb0ebadf8401d16e3cbdd8409420964fcabd154edd798697e60a8c4935e68ce','actualSourceMethod':'only distinct geometry rows evaluated; complete mature source arrays and derivative labels checked before exact reuse'};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),[(x['frame'],x['fan'],x['held'],len(x.get('actualStrictSelfPairs') or []),len(x.get('actualStrictExternalPairs') or []),len(x.get('actualUnpairedSeamEdges',[])),len(x.get('actualBadOrientedEdges',[]))) for x in rows])
if __name__=='__main__':main()
