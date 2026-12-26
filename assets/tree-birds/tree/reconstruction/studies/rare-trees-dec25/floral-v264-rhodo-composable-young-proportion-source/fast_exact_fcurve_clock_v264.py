"""Faster mathematically identical evaluator for the exact original dense
V263 biological same-age FCurve clock. Precompute immutable knot arrays,
binary search segment intervals and visit only actual crossed knots.
No sparse approximation, key reduction, new physiology or unsupported
native interpolation. Original Bezier de Casteljau is retained exactly.
No bpy or native launch."""
import bisect
from juvenile_establishment_clock import CLOCK
from exact_fcurve_reparameterization import need,old_segments,lerp,pure_segment_value,at_x,split
F=tuple(f for f,o in CLOCK);A=tuple(o for f,o in CLOCK)
def old_age(x):
 if x>=365:return x
 if x<=F[0]:return A[0]
 i=max(0,min(len(F)-2,bisect.bisect_right(F,x)-1));a,b=F[i],F[i+1];v,w=A[i],A[i+1]
 return v+(w-v)*(x-a)/(b-a)
def new_frame(x):
 if x>=365:return x
 if x<=A[0]:return F[0]
 i=max(0,min(len(A)-2,bisect.bisect_right(A,x)-1));a,b=A[i],A[i+1];v,w=F[i],F[i+1]
 return v+(w-v)*(x-a)/(b-a)
def subdivisions_fast(seg):
 mode,P=seg;from_x=P[0][0];to_x=P[-1][0]
 if mode=='CONSTANT' or all(q[1]==P[0][1]for q in P):return [seg]
 breaks=A[bisect.bisect_right(A,from_x):bisect.bisect_left(A,to_x)]
 if mode=='LINEAR':
  x=(from_x,*breaks,to_x);p=[(u,pure_segment_value(seg,u))for u in x];return [(mode,(a,b))for a,b in zip(p,p[1:])]
 remaining=P;result=[]
 for x in breaks:
  t=at_x(remaining,x);a,remaining=split(remaining,t);need(abs(a[-1][0]-x)<1e-9,'original exact native Bezier clock split failed');result.append((mode,a))
 result.append((mode,remaining));return result
def new_segments_fast(keys):
 old=old_segments(keys);out=[]
 for mode,P in old:
  for md,q in subdivisions_fast((mode,P)):
   a,b=q[0][0],q[-1][0];na,nb=new_frame(a),new_frame(b);need(nb>na,'original exact clock derivative not positive');p=[(na+(t-a)*(nb-na)/(b-a),v)for t,v in q]
   if md=='BEZIER' and all(v==q[0][1]for _,v in q):md='LINEAR';p=[p[0],p[-1]]
   if md=='BEZIER':need(all(p[0][0]-1e-10<=a[0]<=p[-1][0]+1e-10 for a in p[1:3]),'original actual new Bezier handle time leaves segment')
   out.append((md,tuple(p)))
 return old,out
def key_rows_fast(keys):
 old,new=new_segments_fast(keys)
 if not new:
  a=dict(keys[0]);x,y=a['co'];a['co']=(new_frame(x),y);a['left']=a['right']=a['co'];return old,new,[a]
 rows=[]
 for i,(mode,P)in enumerate(new):
  r=dict(co=P[0],interpolation=mode,left=P[0],right=P[1]if mode=='BEZIER' else P[0])
  if i and new[i-1][0]=='BEZIER':r['left']=new[i-1][1][-2]
  rows.append(r)
 rows.append(dict(co=new[-1][1][-1],interpolation=keys[-1]['interpolation'],left=new[-1][1][-2]if new[-1][0]=='BEZIER'else new[-1][1][-1],right=new[-1][1][-1]));return old,new,rows
def evaluator(segs,keys):
 if not segs:return lambda x:keys[0]['co'][1]
 starts=tuple(z[1][0][0]for z in segs);first=segs[0][1][0];last=segs[-1][1][-1]
 def evaluate(x):
  if x<=first[0]:return first[1]
  if x>=last[0]:return last[1]
  j=bisect.bisect_right(starts,x)-1;mode,P=segs[j];need(P[0][0]<=x<P[-1][0],'original exact coherent source segment gap');return pure_segment_value((mode,P),x)
 return evaluate
