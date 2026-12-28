"""Constrained original bristle material assignment after V3's outward-
cone solution introduced 12 root-center proximities. Nearest actual edge
subject to full opening outward cone and no NEW root-radius conflict with
original V1 exact non-held bristles and other selected held bristles.
Only the seven original held stalks per valve are considered.
"""
import numpy as np
from fagus_cupule_material_bristle_attachment_dec29_v1 import attachment as v1,original_valve,original_bristle
from fagus_cupule_material_bristle_attachment_dec29_v2 import build,checks
def minimum_root_distance(a,b):
 p,q=np.asarray(a[0]),np.asarray(a[1]);r,s=np.asarray(b[0]),np.asarray(b[1]);u=p-r;v=q-s-u
 t=float(np.clip(-(u@v)/(v@v),0,1)) if v@v>0 else 0.
 return float(np.linalg.norm(u+t*v))
def candidates(idx):
 A,_=original_valve(0);p,*_=original_bristle(0,idx);out=[]
 for j in range(1,8):
  for k in range(7):
   d=A[j,k+1]-A[j,k];t=float(np.clip((p-A[j,k])@d/(d@d),0,1));a=A[j,k]+t*d
   C,O,r=build(0,idx,j,k,t);v=checks(0,C,O,r)
   if len(v)==4 and all(x>0 and y>0 for x,y in v):out.append((float(np.linalg.norm(a-p)),j,k,t,C[0],O[0]))
 return sorted(out,key=lambda q:q[:4])
def solve(held):
 orig={}
 for i in range(35):
  C,O,_=v1(0,i);orig[i]=(C[0],O[0])
 def valid(i,x,j,y):
  return minimum_root_distance(orig[i],orig[j])<.00148 or minimum_root_distance(x,y)>=.00148
 fixed=set(range(35))-held
 opts={i:[c for c in candidates(i) if all(valid(i,c[4:],j,orig[j]) for j in fixed)] for i in sorted(held)}
 # Exact combination search of finite actual edge candidates; most constrained
 # first and closest physical source point first. No threshold weakening.
 order=sorted(held,key=lambda i:len(opts[i]));seen=0;assign={}
 def dfs(n):
  nonlocal seen
  if n==len(order):return True
  i=order[n]
  for c in opts[i]:
   seen+=1
   if all(valid(i,c[4:],j,a[4:]) for j,a in assign.items()):
    assign[i]=c
    if dfs(n+1):return True
    del assign[i]
  return False
 ok=dfs(0)
 return ({i:(c[1],c[2],c[3]) for i,c in assign.items()} if ok else None),{'candidateCountsAfterFixedPeerFilter':{str(i):len(v) for i,v in opts.items()},'actualFiniteCombinationNodesVisited':seen}
