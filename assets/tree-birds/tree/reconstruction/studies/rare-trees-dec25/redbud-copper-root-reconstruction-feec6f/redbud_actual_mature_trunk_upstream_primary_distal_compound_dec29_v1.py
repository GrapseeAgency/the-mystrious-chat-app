"""Compose actual qualified trunk-root union and actual
qualified primary+three distal source compound on exact shared original
shaft material triangles. Independent edits must be disjoint; unique
measured seam/new derivative tokens. Strict float32 source union and
original external local-source contacts, no hidden prior negatives.
"""
import argparse,json
from pathlib import Path
from collections import defaultdict
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
PINS=('cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a','f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','126a9394866933677345a43f92300a46a3e56d2256e9efb9a1924b4d9de76678','1df728e521744d0a53ecee39f92a1912e2f935fb03145e5d63da52f81bf70b43','79b9cd16db6b0a258bd19f5b21f83037cb883aa25de68d2cfeb21eb34782c3df')
def main():
 p=argparse.ArgumentParser()
 for k in ('receipt','bundle','young','compound','upstream','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.compound,a.upstream))==PINS,'exact local original atlas and qualified compound sources')
 q=json.loads(a.receipt.read_text());young=json.loads(a.young.read_text());c=json.loads(a.compound.read_text());u=json.loads(a.upstream.read_text());rec={x['owner']:x for x in young['originalBranchesAndMaterialApertureRows']};p0=rec['arm/03/00'];p1=rec['arm/03/00/00'];anc=rec['arm/03'];S=set(range(anc['originalFirstShaftIDs'][0],anc['originalFirstShaftIDs'][0]+12*22));A0=set(range(p0['originalFirstShaftIDs'][0],p0['originalFirstShaftIDs'][0]+15*12));S1=set(range(p1['originalFirstShaftIDs'][0],p1['originalFirstShaftIDs'][0]+42));ST=set(range(39*60,48*60));tr=set(np.r_[np.asarray(anc['originalTransitionIDs']).ravel(),np.asarray(p0['originalTransitionIDs']).ravel(),np.asarray(p1['originalTransitionIDs']).ravel()])
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact original source arrays')
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict original predicate');exact=onlyfn(sat,'exact_sat')
 rows=[];cache={}
 for r in c['actualRows']:
  f=r['frame']
  if r['held'] and not r.get('actualLocalTriangles'):
   rows.append({'frame':f,'held':True,'reason':'prior younger mature source not qualified'});continue
  need(not r['actualStrictNonincidentSelfPairs'] and not r['actualBadOrientedEdges'] and not r['actualUnpairedMeasuredSeamEdges'],'prior compound internal local pass; broader hold retained')
  fan=r['fan'];rr=next(x for x in u['actualRows'] if x['frame']==f and x['fan']==fan);need(not rr['held'],'actual qualified same-age upstream local closure')
  P=d[f'raw_{f}'];fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces=[flat[l:h].tolist() for l,h in zip(off[:-1],off[1:])]
  O={};capsets=[]
  for k in q['actualOriginalDaughters']:
   cap=q['actualOriginalJunctionSchemaByAxis'][k]['actualOriginalBaseCapFaceID'];j=np.flatnonzero(fi==cap);need(len(j)==1,'actual mature original daughter cap identity');base=min(faces[j[0]]);capsets.append(set(range(base,base+30)))
  for v,j in zip(faces,fi):
   if not set(v)<=S:continue
   z=v[fan:]+v[:fan]
   for l in range(1,len(z)-1):O[int(j),l-1]={f'v:{i}' for i in (z[0],z[l],z[l+1])}
  # Shared original material labels must have same literal geometry.
  V={};groups=[defaultdict(list),defaultdict(list)];keep=[]
  for ns,x,role,xyz,tt,labels,tokbase in [('compound',r,'parent','actualLocalXYZFloat32','actualLocalTriangles','actualOriginalSourceTriangleLabels','actualSourceVertexTokens'),('upstream',rr,'child','actualWorldXYZDouble','actualConstrainedSourceTriangles','actualOriginalSourceTriangleLabels','actualOriginalLocalVertexTokens')]:
   tok=x[tokbase];W=np.asarray(x[xyz],dtype='<f4')
   def remap(k):return f'trunk:{k}' if ns=='upstream' and k.startswith(('s:','v:-')) else k
   for t,l in zip(x[tt],x[labels]):
    vv=[remap(tok[i]) for i in t]
    for i,k in zip(t,vv):
     if k in V:need(np.array_equal(V[k],W[i]),'literal shared original float32 vertex exact')
     else:V[k]=W[i]
    key=tuple(l[1:]) if ns=='upstream' else tuple(l[2:])
    if (l[0]==role if ns=='upstream' else l[:2]==['upstream','parent']) and key in O:groups[ns=='upstream'][key].append(vv)
    else:keep.append((vv,[ns,*l]))
  changes=[];h=[]
  for k,original in O.items():
   cur,up=groups[0].get(k,[]),groups[1].get(k,[]);x=len(cur)==1 and set(cur[0])==original;y=len(up)==1 and set(up[0])==original
   if not x and not y:h.append(['actual upstream and downstream edits share original triangle',k]);continue
   choose=up if x else cur
   if not x or not y:changes.append([k,'upstream' if x else 'downstream'])
   for t in choose:keep.append((t,['shared original source shaft',*k]))
  if h:
   rows.append({'frame':f,'fan':fan,'held':True,'actualCompositionHolds':h});continue
  tok=sorted({v for t,l in keep for v in t});lookup={k:i for i,k in enumerate(tok)};W=np.asarray([V[k] for k in tok],dtype='<f4');T=np.asarray([[lookup[k] for k in t] for t,l in keep]);L=[l for t,l in keep];A=W[T].astype(float)
  adj=defaultdict(list)
  for t in T:
   for i,j in zip(t,np.roll(t,-1)):adj[tuple(sorted((int(i),int(j))))].append((int(i),int(j)))
  bad=[(e,v) for e,v in adj.items() if len(v)>2 or (len(v)==2 and v[0]!=v[1][::-1])]
  # Only actual seam tokens must be joined two-sided, not all new
  # derivative ring tokens which are interior and also expect manifold.
  seam=[(e,v) for e,v in adj.items() if any(tok[i].startswith(('s:','d:','u:','trunk:')) for i in e) and len(v)!=2]
  mn=A.min(1);mx=A.max(1);self0=[]
  for start in range(0,len(A),128):
   i,j=np.nonzero(((mn[start:start+128,None]<=mx[None]+1e-9)&(mx[start:start+128,None]>=mn[None]-1e-9)).all(2));i+=start;sel=i<j;i=i[sel];j=j[sel];sel=~(T[i,:,None]==T[j,None,:]).any((1,2));i=i[sel];j=j[sel];hit=exact(A[i],A[j]);self0.extend([[int(i),int(j),L[i],L[j]] for i,j in zip(i[hit],j[hit])])
  X=[];XL=[];XV=[];retired=[]
  for v,j in zip(faces,fi):
   s=set(v)
   if s&tr or s<=A0 or s<=S or s<=S1 or s<=ST or any(s<=x for x in capsets):retired.append(int(j));continue
   z=v[fan:]+v[:fan]
   for l in range(1,len(z)-1):
    t=[z[0],z[l],z[l+1]];X.append(P[np.searchsorted(ids,t)]);XL.append([int(j),l-1]);XV.append(t)
  X=np.asarray(X,float);XV=np.asarray(XV);VI=np.asarray([int(x[2:]) if x.startswith('v:') and int(x[2:])>=0 else -1 for x in tok])[T]
  ext=[];count=0;xn=X.min(1);xx=X.max(1)
  for start in range(0,len(A),128):
   i,j=np.nonzero(((mn[start:start+128,None]<=xx[None]+1e-9)&(mx[start:start+128,None]>=xn[None]-1e-9)).all(2));i+=start;sel=~(VI[i,:,None]==XV[j,None,:]).any((1,2));i=i[sel];j=j[sel];count+=len(i);hit=exact(A[i],X[j]);ext.extend([[int(u),XL[v],L[u],XV[v].tolist()] for u,v in zip(i[hit],j[hit])])
  area=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)*.5
  rows.append({'frame':f,'fan':fan,'held':bool(bad or seam or self0 or ext or not (area>0).all()),'actualDisjointSharedMaterialEdits':changes,'actualSourceVertexTokens':tok,'actualLocalXYZFloat32':W.tolist(),'actualLocalXYZFloat32SHA256':F(W,'<f4'),'actualLocalTriangles':T.tolist(),'actualLocalTrianglesSHA256':F(T,'<i4'),'actualOriginalSourceTriangleLabels':L,'actualBadOrientedEdges':bad,'actualUnpairedMeasuredSeamEdges':seam,'actualStrictNonincidentSelfPairs':self0,'actualStrictExternalFinitePairs':count,'actualStrictExternalPairs':ext,'actualRetiredOriginalLocalFaceIDs':retired,'actualAllOtherOriginalSourceAndActorsUnchanged':True})
 result={'kind':'Actual mature Redbud upstream+primary+three distal source compound float32, exact shared original source triangle remapping, unchanged strict and prior source holds. Not native or whole lifecycle.','pins':PINS,'actualRows':rows};a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['frame'],r.get('fan'),r['held'],r.get('actualCompositionHolds'),len(r.get('actualStrictNonincidentSelfPairs',[])),len(r.get('actualStrictExternalPairs',[]))) for r in rows])
if __name__=='__main__':main()
