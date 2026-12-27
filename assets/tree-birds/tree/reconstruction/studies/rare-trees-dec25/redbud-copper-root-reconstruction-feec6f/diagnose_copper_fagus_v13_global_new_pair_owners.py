#!/usr/bin/env python3
"""Actual held V10.2 global triangle-pair owner scope diagnosis, exact source topology."""
import argparse,hashlib,json,sys,collections
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();need(not a.out.exists(),'fresh exact held owner diagnosis')
 h=HERE/'COPPER-FAGUS-MATURE-DISTRIBUTED-PRIMARY-GLOBAL-STATIC-V13-1.json';need(H(h)=='a301dcbc1aad9ee3de40bc8425de55abf405dd946c87ac2d0db5ecf3fcdc5303','actual held global source scan');q=json.loads(h.read_text());need(q['held'] and len(q['actualGlobalMatureRest']['actualNewPairs'] )==74,'actual new pair roster')
 src=a.root/'copper-beech/revision-c2-9-persistent-spray-wood-node-leaves/src';sys.path.insert(0,str(src));import cambial_wood as cw
 sp,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree)
 sys.path.insert(0,str(a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src'));from root_collar_fairing import RootCollarGeometry
 G=RootCollarGeometry(tree,L,faces);T=G.T;need(len(meta)==221272 and len(faces)==205257,'actual exact Fagus stored mesh topology dimensions')
 def primary(k):
  if k=='stem' or tree[k]['root']:return k
  while tree[k]['host'] not in (None,'stem'):k=tree[k]['host']
  return k
 trans={v:k for k,r in L.sockets.items() for z in r['transitionRings'] for v in z}
 def tri(i):
  ids=T[i].tolist();names=[meta[j][0] for j in ids];p=sorted(set(primary(k) for k in names));labels=sorted(set(trans.get(j,'shaft') for j in ids));return {'triangle':i,'vertices':ids,'actualOwners':names,'actualPrimaryGroups':p,'actualTransitionScopes':labels}
 rows=[];c=collections.Counter();owners=collections.Counter()
 for i,j in q['actualGlobalMatureRest']['actualNewPairs']:
  A=tri(i);B=tri(j);merged=set(A['actualPrimaryGroups']+B['actualPrimaryGroups']);same=len(merged)==1;label='same-primary-distributed-deformation' if same and next(iter(merged)) in ('arm/01','arm/02','arm/03') and not set(A['actualTransitionScopes']+B['actualTransitionScopes'])&{'arm/01','arm/02','arm/03'} else 'inter-primary-or-anchor-transition'
  c[label]+=1;owners[' | '.join(sorted(merged))]+=1;rows.append({'actualSourceNewPair':[A,B],'scopeType':label})
 out={'kind':'Actual held mature V13.1 source newly contacting triangle owner roster classification, not contact tolerance change or geometric acceptance','actualGlobalHoldSHA256':H(h),'actualNewPairCount':len(rows),'actualScopeClassification':dict(c),'actualPrimaryGroupHistogram':dict(sorted(owners.items())),'actualNewPairOwnerRows':rows,'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),dict(c),dict(owners),flush=True)
if __name__=='__main__':main()
