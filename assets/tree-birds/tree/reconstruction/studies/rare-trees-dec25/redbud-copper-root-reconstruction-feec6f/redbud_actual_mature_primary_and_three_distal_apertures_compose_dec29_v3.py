"""V3 measured buried cap replacement and distinct derivative token namespaces: combine qualified mature primary root exterior with all three measured
distal aperture exterior cuts at the SAME source age, only when original
material triangle surgery is disjoint. Original stem and all distal
actor positions exact. Replaces old folded primary transition only in
this derivative, and removes old capped overlaps using actual measured
seams. Strict full local-source union and float32 contacts retained.
"""
import argparse,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
PINS=('84f6a09b45789ef4ac493919f15be403a92745e556ed1aa8f0efc1d2d244b4eb','faa8ceadec15a8696931dfdad574899b7b1bb8ddf95d4fa62d94cf7de78edfa5','a3a5a7e7fd55f956afc1c91dcf4b74c2620ad40b3e2c705a2af8b4868a00f426')
def main():
 p=argparse.ArgumentParser()
 for k in ('primary','distal','broader','receipt','bundle','new_distal01','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.primary,a.distal,a.broader))==PINS,'exact mature primary and all prior held distal material cut source')
 need(H(a.new_distal01)=='d9f05c43e5ec7a3e087d7ac3559089d11cb4d1eb5ac7e6506bbf7322bfc535f0','exact qualified new mature distal01 source');q=json.loads(a.primary.read_text());d=json.loads(a.distal.read_text());d['actualRows']=[x for x in d['actualRows'] if x['daughter']!='arm/03/00/00/01']+json.loads(a.new_distal01.read_text())['actualRows'];b=json.loads(a.broader.read_text());need(all(x['held'] for x in b['actualRows']),'prior broad-phase hold unchanged')
 need(H(a.receipt)=='cba7e210e58b5d741b5afcda0840ed8ecf9ba1849c63716b3a8abd8bb0b8275a' and H(a.bundle)=='f612bd858134e1571d3870831cc935b639ec53aad7e9a25dba01f7f0c3ca4259','exact original atlas material identities')
 original=json.loads(a.receipt.read_text())
 with np.load(a.bundle,allow_pickle=False) as z:source={k:z[k] for k in z.files}
 need(original['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in source.items()},'all literal original source arrays')
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same exact strict predicate');exact=onlyfn(sat,'exact_sat')
 rows=[]
 for r in q['actualRows']:
  f=r['frame']
  if r['held']:
   rows.append({'frame':f,'held':True,'reason':'prior early root hold unchanged'});continue
  fan=r['fan'];tok=r['actualOriginalLocalVertexTokens'];V0=np.asarray(r['actualWorldXYZDouble']);need(F(V0,'<f8')==r['actualWorldXYZSHA256'],'exact primary source geometry')
  V={k:p for k,p in zip(tok,V0)};orig={};keep=[]
  for t,l in zip(r['actualConstrainedSourceTriangles'],r['actualOriginalSourceTriangleLabels']):
   k=tuple(l);T=[tok[i] for i in t]
   if l[0]=='child' and l[1]>0:orig.setdefault(k[1:],[]).append(T)
   else:keep.append((T,l))
  labels=set(orig);O={};fi=source[f'face_ids_{f}'];off=source[f'polygon_offsets_{f}'];flat=source[f'polygon_vertices_{f}']
  for face,l0,h0 in zip(fi,off[:-1],off[1:]):
   v=flat[l0:h0].tolist();v=v[fan:]+v[:fan]
   for j in range(1,len(v)-1):
    k=(int(face),j-1)
    if k in labels:O[k]={f'v:{i}' for i in (v[0],v[j],v[j+1])}
  need(set(O)==labels,'every original source target triangle label exactly known')
  mods={};daughterfaces=[];h=[];summary=[]
  for x in d['actualRows']:
   if x['frame']!=f or x['fan']!=fan:continue
   need(x.get('actualConstrainedSourceTriangles') and (not x['held'] if x['daughter'].endswith('/01') else x['held']),'qualified replacement distal01 and old held distal00/02 retained')
   name=x['daughter'];suffix=name.rsplit('/',1)[-1];vt=x['actualOriginalLocalVertexTokens'];X=np.asarray(x['actualWorldXYZDouble']);need(F(X,'<f8')==x['actualWorldXYZSHA256'],'exact prior distal local geometry')
   def remap(t):return f'd:{suffix}:{t}' if t.startswith('s:') or t.startswith('v:-') else t
   dst={};own=[]
   for tt,l in zip(x['actualConstrainedSourceTriangles'],x['actualOriginalSourceTriangleLabels']):
    key=tuple(l[1:]);raw=[vt[i] for i in tt]
    if l[0]=='parent' and key not in labels:continue
    t=[remap(u) for u in raw]
    for i,j in zip(tt,t):
     if j in V:need(np.array_equal(V[j],X[i]),'shared literal original source positions exact')
     else:V[j]=X[i]
    if l[0]=='parent':dst.setdefault(key,[]).append(t)
    else:own.append((t,[f'distal:{suffix}',*l[1:]]))
   changed=[]
   for k,p in orig.items():
    w=dst.get(k,[])
    if len(w)==1 and set(w[0])==O[k]:continue
    # A primary seam-affected shaft triangle cannot also be modified
    # by distal cut without a new common exact partition.
    if any(any(t.startswith('s:') for t in z) for z in p):
     h.append(['primary root material triangle intersects proposed distal edit',suffix,k]);continue
    if k in mods:h.append(['distal cuts share original source triangle',suffix,k]);continue
    mods[k]=w;changed.append(k)
   daughterfaces+=own;summary.append({'daughter':name,'actualChangedTargetOriginalMaterialTriangles':changed,'actualExteriorDaughterTriangleCount':len(own)})
  if len(summary)!=3:h.append('actual three distal source cuts not all present')
  for k,p in orig.items():
   for t in mods.get(k,p):keep.append((t,['child',*k]))
  keep+=daughterfaces
  if h:
   rows.append({'frame':f,'fan':fan,'held':True,'actualCompositionHolds':h,'actualPriorSourceUnchanged':True});continue
  used=sorted({v for t,l in keep for v in t});lookup={x:i for i,x in enumerate(used)};W=np.asarray([V[i] for i in used],dtype='<f4');T=np.asarray([[lookup[v] for v in t] for t,l in keep]);L=[l for t,l in keep];A=W[T].astype(float)
  edge=defaultdict(list)
  for t in T:
   for u,v in zip(t,np.roll(t,-1)):edge[tuple(sorted((int(u),int(v))))].append((int(u),int(v)))
  bad=[(e,v) for e,v in edge.items() if len(v)>2 or (len(v)==2 and v[0]!=v[1][::-1])]
  seam_bad=[(e,v) for e,v in edge.items() if any(used[i].startswith(('d:','s:')) for i in e) and len(v)!=2]
  mn=A.min(1);mx=A.max(1);i,j=np.nonzero(((mn[:,None]<=mx[None]+1e-9)&(mx[:,None]>=mn[None]-1e-9)).all(2));sel=i<j;i=i[sel];j=j[sel];sel=~(T[i,:,None]==T[j,None,:]).any((1,2));i=i[sel];j=j[sel];hit=exact(A[i],A[j]);contacts=[[int(u),int(v),L[u],L[v]] for u,v in zip(i[hit],j[hit])]
  area=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)*.5
  rows.append({'frame':f,'fan':fan,'held':bool(bad or seam_bad or contacts or not (area>0).all()),'actualAllThreeDisjointMaterialCutComposition':summary,'actualNewLocalVertexTokens':used,'actualLocalXYZFloat32':W.tolist(),'actualLocalXYZFloat32SHA256':F(W,'<f4'),'actualLocalTriangles':T.tolist(),'actualLocalTrianglesSHA256':F(T,'<i4'),'actualOriginalSourceTriangleLabels':L,'actualBadOrientedEdges':bad,'actualUnpairedMeasuredSeamEdges':seam_bad,'actualStrictNonincidentCandidatePairs':len(i),'actualStrictNonincidentPairs':contacts,'actualMinimumTriangleAreaM2':float(area.min()),'actualOtherAncestorExternalAndWholeCrownStillHeld':True})
 result={'kind':'Actual mature primary and three disjoint distal source seam exterior compositions, exact source float32 geometry; local contact only, all old external and earlier source holds retained.','pins':PINS,'actualNewDistal01SourceSHA256':H(a.new_distal01),'actualOriginalReceiptSHA256':H(a.receipt),'actualOriginalBundleSHA256':H(a.bundle),'actualRows':rows,'nativeStarted':False};a.out.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(H(a.out),[(r['frame'],r.get('fan'),r['held'],r.get('actualCompositionHolds'),len(r.get('actualStrictNonincidentPairs',[]))) for r in rows])
if __name__=='__main__':main()
