#!/usr/bin/env python3
"""Map actual held source triangle contact IDs to original indexed child
transition/shaft material faces. Exact original source topology only; no
raw read or new contact scan. Separates true local collar problem from
cross-subtree crown crowding, and preserves all exact new pair identities.
"""
import argparse,collections,hashlib,json,sys
from pathlib import Path
import numpy as np
def H(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--contact',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 assert not a.out.exists() and H(a.contact)=='863b9686b6089c33ecb334a30e7fbe27d5c7eafb6cb51b4017489466c29c2d7f'
 q=json.loads(a.contact.read_text());r=q['actualSelectedSourcePoseRecords'][0];pairs=np.asarray(r['actualNewContactPairIDs'],dtype='<i4').reshape(-1,2);assert q['held'] and r['frame']==82 and r['mode']=='rest' and len(pairs)==r['actualNewlyIntroducedContactCount']==622 and hashlib.sha256(pairs.tobytes()).hexdigest()==r['actualNewContactPairIDsSHA256']
 src=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src';assert H(src/'cambial_wood.py')=='78ee28a7f3f4419933693d9e919f396cf5277a9d5473ec297ee340f162684b38';sys.path.insert(0,str(src));import cambial_wood as cw
 _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);T=[];TF=[]
 for i,z in enumerate(faces):
  f=z[:-1]
  for j in range(1,len(f)-1):T.append((f[0],f[j],f[j+1]));TF.append(i)
 T=np.asarray(T,int);TF=np.asarray(TF,int);assert len(meta)==99506
 trans={i:(k,int(j)) for k,s in L.sockets.items() for j,r0 in enumerate(s['transitionRings']) for i in r0}
 def info(id):
  tri=T[id];v=[int(i) for i in tri];ts=sorted(set(trans[i] for i in v if i in trans));owners=sorted(set(meta[i][0] for i in v))
  if ts:
   assert len(set(k for k,j in ts))==1
   k=ts[0][0];return {'tag':'transition','owner':k,'transitionRings':sorted(set(j for k,j in ts)),'originalFaceID':int(TF[id]),'vertexIDs':v}
  assert len(owners)==1;k=owners[0];b,n,u=L[k];assert all(b<=i<b+n*len(u) for i in v)
  return {'tag':'shaft','owner':k,'ringIndices':sorted(set((i-b)//n for i in v)),'originalFaceID':int(TF[id]),'vertexIDs':v}
 result=[];counts=collections.Counter();by=collections.Counter();byshaft=collections.Counter()
 for i,j in pairs:
  a0=info(i);a1=info(j);tag='--'.join(sorted((a0['tag'],a1['tag'])));counts[tag]+=1
  if a0['tag']=='transition' or a1['tag']=='transition':
   tr=tuple(sorted(set(z['owner'] for z in (a0,a1) if z['tag']=='transition')));by[tr]+=1
  else:byshaft[tuple(sorted((a0['owner'],a1['owner'])))]+=1
  result.append({'triangleIDs':[int(i),int(j)],'a':a0,'b':a1})
 rec={'kind':'Actual f82 co-growth introduced source contact topology classification; exact original indexed triangle pairs, child transition vs original shaft and ring station categories. No new contact scan or geometry mutation.','actualOriginalNegativeContactProofSHA256':H(a.contact),'actualNewContactPairs':len(result),'actualOriginalIndexExactPairSHA256':r['actualNewContactPairIDsSHA256'],'actualSourceTriangleClassCounts':dict(counts),'actualTouchedTransitionOwnerCounts':[[list(k),v] for k,v in by.most_common()],'actualTrueShaftOnlyOwnerCounts':[[list(k),v] for k,v in byshaft.most_common()],'actualOriginalIntroducedPairExactTriangleRows':result,'nativeStarted':False,'held':True}
 a.out.write_text(json.dumps(rec,sort_keys=True,indent=2)+'\n');print(H(a.out),dict(counts),byshaft,flush=True)
if __name__=='__main__':main()
