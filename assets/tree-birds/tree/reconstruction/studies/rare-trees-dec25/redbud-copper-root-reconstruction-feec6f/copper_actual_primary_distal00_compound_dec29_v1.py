"""Compose physically measured daughter00 aperture with corrected actual primary second-station root.
Retire folded original primary transition only, preserve unchanged daughter anatomy and material positions.
Actual full local compound + remaining atlas strict float32 checks, both source triangulations.
"""
import argparse,json
from pathlib import Path
from collections import defaultdict
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need,onlyfn
from redbud_actual_mature_trunk_compound_strict_spatial_dec29_v2 import sweep
PINS=('3224d32795d06ef82a45500621425238fc723fa496f5bf01d09ff23fcfef22c4','02726d94e98e140bc16da3f2796095cb0bfcc0c22bd6fbf92d3b0505ee0f50f5','7696402d17c21102c7935773d510ec01b0aafd604646c07583b97891c855a943','d5e88dbd0b5a30c52e6493cea10397b5f5a379f044d83f3898476d650624e101','2264455d4e1fd32d69581688ff73365b36ae51de3267069ca7690bf8bd1e6bff','b5b712dd7b257583575ab5346bb1ee77815fe3d9d7ceeaec240a142edb3cbebe')
def main():
 p=argparse.ArgumentParser()
 for k in ('receipt','bundle','young','primary','daughter','broader','out'):p.add_argument(k,type=Path)
 a=p.parse_args();need(not a.out.exists() and tuple(H(x) for x in (a.receipt,a.bundle,a.young,a.primary,a.daughter,a.broader))==PINS,'exact inputs')
 q=json.loads(a.receipt.read_text()); y=json.loads(a.young.read_text()); pr=json.loads(a.primary.read_text());dr=json.loads(a.daughter.read_text());br=json.loads(a.broader.read_text())
 rec={r['owner']:r for r in y['originalBranchesAndMaterialApertureRows']};target=q['target'];r=rec[target];oldtr=set(np.asarray(r['originalTransitionIDs']).ravel())|set(r['originalFirstShaftIDs'])
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 ids=d['original_ids'];need(q['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'exact actual source arrays')
 sat=Path(__file__).resolve().parent.parent/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/root_collar_fairing.py';need(H(sat)=='5a83283ed4c33c00ad571ebce74eb401318195d2d3d0c3091cd1a0e1b80568c4','same strict original predicate');exact=onlyfn(sat,'exact_sat')
 rows=[]
 for p0 in pr['actualRows']:
  f=p0['frame'];fan=p0['fan'];s0=next(x for x in dr['actualRows'] if x['frame']==f and x['fan']==fan and x['daughter']==target+'/00');b0=next(x for x in br['actualRows'] if x['frame']==f and x.get('fan')==fan)
  need(not p0['held'] and s0['held'] and not s0['actualBadOrientedEdges'],'qualified primary local, held daughter maintained')
  P=d[f'raw_{f}'];fi=d[f'face_ids_{f}'];off=d[f'polygon_offsets_{f}'];flat=d[f'polygon_vertices_{f}'];faces={int(j):flat[l:h].tolist() for j,l,h in zip(fi,off[:-1],off[1:])}
  oldfold={j for j,v in faces.items() if set(v)&oldtr}
  V={};G=[defaultdict(list),defaultdict(list)];keep=[];ret=[]
  for n,x,role in [(0,p0,'child'),(1,s0,'parent')]:
   W=np.asarray(x['actualWorldXYZDouble'],float);need(F(W,'<f8')==x['actualWorldXYZSHA256'],'exact original candidate')
   tok=x['actualOriginalLocalVertexTokens']
   for t,L in zip(x['actualConstrainedSourceTriangles'],x['actualOriginalSourceTriangleLabels']):
    vv=[(f'distal:{tok[i]}' if n and tok[i].startswith(('s:','v:-')) else tok[i]) for i in t]
    for i,k in zip(t,vv):
     z=W[i].astype('<f4')
     if k in V:need(np.array_equal(V[k],z),'exact shared original float32 vertex')
     else:V[k]=z
    key=tuple(L[1:]);j=key[0]
    if L[0]==role and j>=0:
     if n and j in oldfold:
      v=faces[j];v=v[fan:]+v[:fan];original={f'v:{i}' for i in (v[0],v[key[1]+1],v[key[1]+2])};need(set(vv)==original,'daughter material edit overlaps retired fold');ret.append(key);continue
     G[n][key].append(vv)
    else:keep.append((vv,['primary' if n==0 else 'distal',*L]))
  changed=[]
  for k in sorted(G[0].keys()|G[1].keys()):
   j,i=k;v=faces[j];v=v[fan:]+v[:fan];O={f'v:{j}' for j in (v[0],v[i+1],v[i+2])}
   a0,b1=G[0].get(k),G[1].get(k);a1=a0 is not None and len(a0)==1 and set(a0[0])==O;b2=b1 is not None and len(b1)==1 and set(b1[0])==O
   if a0 and b1:need(a1 or b2,'disjoint actual material edits');choose=b1 if a1 else a0
   else:choose=a0 if a0 is not None else b1
   if not (len(choose)==1 and set(choose[0])==O):changed.append([k,'daughter' if choose is b1 else 'primary'])
   keep.extend((t,['shared original shaft',*k]) for t in choose)
  tok=sorted({v for t,l in keep for v in t});lookup={k:i for i,k in enumerate(tok)};W=np.asarray([V[k] for k in tok],dtype='<f4');T=np.asarray([[lookup[k] for k in t] for t,l in keep]);L=[l for t,l in keep];A=W[T].astype(float)
  adj=defaultdict(list)
  for t in T:
   for i,j in zip(t,np.roll(t,-1)):adj[tuple(sorted((int(i),int(j))))].append((int(i),int(j)))
  bad=[(e,v) for e,v in adj.items() if len(v)>2 or len(v)==2 and v[0]!=v[1][::-1]]
  seam=[(e,v) for e,v in adj.items() if any(tok[i].startswith(('s:','v:-','distal:')) for i in e) and len(v)!=2]
  removed=set(b0['actualRetiredOriginalFaceIDs'])|{l[2] for t,l in keep if l[0]=='distal' and l[2]>=0}|{k[0] for k in G[1]}
  X=[];XV=[];XL=[]
  for j,v in faces.items():
   if j in removed:continue
   v=v[fan:]+v[:fan]
   for i in range(1,len(v)-1):
    t=[v[0],v[i],v[i+1]];X.append(P[np.searchsorted(ids,t)]);XV.append(t);XL.append([j,i-1])
  X=np.asarray(X,float);XV=np.asarray(XV);VI=np.asarray([int(k[2:]) if k.startswith('v:') and int(k[2:])>=0 else -1 for k in tok])[T]
  u,v,_=sweep(A,A,T,T,True);hit=exact(A[u],A[v]);self0=[[int(i),int(j),L[i],L[j]] for i,j in zip(u[hit],v[hit])]
  u,v,_=sweep(A,X,VI,XV);hit=exact(A[u],X[v]);ext=[[int(i),XL[j],L[i],XV[j].tolist()] for i,j in zip(u[hit],v[hit])]
  area=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)*.5
  rows.append({'frame':f,'fan':fan,'held':bool(bad or seam or self0 or ext or not (area>0).all()),'actualRetiredFoldOriginalTriangles':ret,'actualOriginalShaftEdits':changed,'actualBadOrientedEdges':bad,'actualUnpairedSeamEdges':seam,'actualStrictSelfPairs':self0,'actualStrictExternalPairs':ext,'actualLocalVertexTokens':tok,'actualLocalXYZFloat32':W.tolist(),'actualLocalXYZFloat32SHA256':F(W,'<f4'),'actualLocalTriangles':T.tolist(),'actualLocalTrianglesSHA256':F(T,'<i4'),'actualLocalOriginalSourceLabels':L,'actualRetiredOriginalFaceIDs':sorted(removed),'actualMinimumAreaM2':float(area.min()),'actualOriginalActorsUnchanged':True})
 out={'kind':'Actual Copper primary corrected developmental root and measured daughter00 material aperture compound; all prior holds unchanged outside evaluated scope','pins':PINS,'actualRows':rows};a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),[(x['frame'],x['fan'],x['held'],len(x['actualStrictSelfPairs']),len(x['actualStrictExternalPairs']),len(x['actualUnpairedSeamEdges'])) for x in rows])
if __name__=='__main__':main()
