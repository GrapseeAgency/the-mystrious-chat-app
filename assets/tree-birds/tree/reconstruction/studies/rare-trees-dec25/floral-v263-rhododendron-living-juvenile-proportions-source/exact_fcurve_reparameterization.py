"""Exact source native same-age clock math. Existing action LINEAR and
CONSTANT segments reparameterize exactly over piecewise affine old-age
warp. Actual ordinary monotone native Bezier segments are split by exact
De Casteljau knot construction at every clock boundary; affine x-axis
remapping keeps actual native y curve shape, no keyframe resampling or
hidden driver. Native root must validate actual old curve evaluation and
new float32 Blender action values; no worker execution of bpy.
"""
import math,bisect
from juvenile_establishment_clock import CLOCK,new_frame,old_age

def need(x,m):
 if not x:raise RuntimeError(m)
def lerp(a,b,t):return(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
def split(P,t):
 a=lerp(P[0],P[1],t);b=lerp(P[1],P[2],t);c=lerp(P[2],P[3],t);d=lerp(a,b,t);e=lerp(b,c,t);u=lerp(d,e,t);return (P[0],a,d,u),(u,e,c,P[3])
def point(P,t):return split(P,t)[0][-1]
def at_x(P,x):
 need(P[0][0]-1e-10<=x<=P[-1][0]+1e-10 and all(P[0][0]-1e-12<=q[0]<=P[-1][0]+1e-12 for q in P[1:3]),'actual native Bezier time handles leave segment')
 if x<=P[0][0]:return 0.
 if x>=P[-1][0]:return 1.
 lo=0.;hi=1.
 for _ in range(53):
  m=(lo+hi)*.5
  if point(P,m)[0]<x:lo=m
  else:hi=m
 return (lo+hi)*.5

def pure_segment_value(seg,x):
 mode,P=seg
 if mode=='CONSTANT':return P[0][1]
 if mode=='LINEAR':return lerp(P[0],P[-1],max(0.,min(1.,(x-P[0][0])/(P[-1][0]-P[0][0]))))[1]
 need(mode=='BEZIER','unknown native curve interpolation');return point(P,at_x(P,x))[1]

def old_segments(keys):
 """keys have exact existing native co, left/right handle tuples and
 interpolation. Unsupported handles outside the actual segment fail closed: no guessed
 Blender evaluation-time handle normalization. Actual native source old
 evaluation verified separately before any derivative save.
 """
 out=[]
 for a,b in zip(keys,keys[1:]):
  mode=a['interpolation'];P=(a['co'],a['right'],b['left'],b['co']) if mode=='BEZIER' else(a['co'],b['co']);need(mode in ('LINEAR','CONSTANT','BEZIER') and P[-1][0]>P[0][0],'actual old unsupported curve/path ordering')
  if mode=='BEZIER':need(all(P[0][0]-1e-10<=q[0]<=P[-1][0]+1e-10 for q in P[1:3]),'actual old native Bezier evaluation-time handle correction needed; do not assume source shape')
  out.append((mode,P))
 return out

def subdivisions(seg):
 mode,P=seg;from_x=P[0][0];to_x=P[-1][0]
 if mode=='CONSTANT' or all(q[1]==P[0][1]for q in P):return [seg]
 breaks=[old for _,old in CLOCK if from_x<old<to_x];result=[]
 if mode=='LINEAR':
  x=[from_x,*breaks,to_x];return [(mode,(a,b))for a,b in zip([(u,pure_segment_value(seg,u))for u in x],[(u,pure_segment_value(seg,u))for u in x[1:]])]
 remaining=P
 for x in breaks:
  t=at_x(remaining,x);a,remaining=split(remaining,t);need(abs(a[-1][0]-x)<1e-9,'exact native Bezier clock split failed');result.append((mode,a))
 result.append((mode,remaining));return result

def new_segments(keys):
 old=old_segments(keys);out=[]
 for mode,P in old:
  for md,q in subdivisions((mode,P)):
   # Each nonflat Bezier subsegment is wholly within one affine clock
   # interval, so preserving handles by that SAME affine time stretch is
   # exact. Flat/constant pieces need only remap both key boundaries.
   a,b=q[0][0],q[-1][0];na,nb=new_frame(a),new_frame(b);need(nb>na,'exact clock derivative not positive');p=[(na+(t-a)*(nb-na)/(b-a),v)for t,v in q]
   if md=='BEZIER' and all(v==q[0][1]for _,v in q):md='LINEAR';p=[p[0],p[-1]]
   if md=='BEZIER':need(all(p[0][0]-1e-10<=a[0]<=p[-1][0]+1e-10 for a in p[1:3]),'actual new Bezier handle time leaves segment')
   out.append((md,tuple(p)))
 return old,out

def segment_value_at(segs,keys,x):
 if not segs:return keys[0]['co'][1]
 if x<=segs[0][1][0][0]:return segs[0][1][0][1]
 if x>=segs[-1][1][-1][0]:return segs[-1][1][-1][1]
 for k,(m,P)in enumerate(segs):
  if P[0][0]<=x<P[-1][0]:return pure_segment_value((m,P),x)
 raise RuntimeError('exact coherent native source segment gap')

def key_rows(keys):
 old,new=new_segments(keys)
 if not new:
  a=dict(keys[0]);x,y=a['co'];a['co']=(new_frame(x),y);a['left']=a['right']=a['co'];return old,new,[a]
 rows=[]
 for i,(mode,P)in enumerate(new):
  r=dict(co=P[0],interpolation=mode,left=P[0],right=P[1]if mode=='BEZIER' else P[0]);
  if i and new[i-1][0]=='BEZIER':r['left']=new[i-1][1][-2]
  rows.append(r)
 rows.append(dict(co=new[-1][1][-1],interpolation=keys[-1]['interpolation'],left=new[-1][1][-2]if new[-1][0]=='BEZIER'else new[-1][1][-1],right=new[-1][1][-1]));return old,new,rows
