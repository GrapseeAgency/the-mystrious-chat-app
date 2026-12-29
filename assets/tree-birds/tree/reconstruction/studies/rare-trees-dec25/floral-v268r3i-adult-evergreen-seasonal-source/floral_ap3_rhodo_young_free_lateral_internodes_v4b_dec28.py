"""Actual V4b two existing Rhodo lateral free-shaft co-growth with protected original proximal leaf seat.
Preserve the proximal welded collar and first two rings, all original sites,
donor shapes and birth/season clocks. Only shorten already grown current
internodes, the unborn microscopic rings translate rigidly with cap.
No change to Camellia or earlier V2/V3 source.
"""
import math,bisect
from collections import defaultdict
from plant_graph import length_fraction
from floral_ap3_rhodo_juvenile_distal_internode_cogrowth_v2_dec28 import source as v2_source
TARGETS={3447:.36,3452:.30}
def smooth(t):
 t=max(0.,min(1.,t));return t*t*(3-2*t)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,t):return tuple(x*t for x in a)
def mix(a,b,t):return add(mul(a,1-t),mul(b,t))
def source(skin,raw,frame):
 assert skin.slug=='rhododendron-arboreum'
 before,old_shift,meta=v2_source(skin,raw,frame)
 rings=defaultdict(list)
 for j,(i,k,c)in enumerate(skin.descriptors):
  if i in TARGETS:rings[i,k].append(j)
 shifts={};rows=[]
 for i,factor in TARGETS.items():
  axis=skin.axes[i];assert not skin.plans[i]['holes'] and axis.parent==0 and not any(a.parent==i and a.id in skin.plans for a in skin.axes)
  us=skin.plans[i]['us'];n=skin.plans[i]['n']
  centers=[tuple(sum(before[j][d]for j in rings[i,k])/n for d in range(3))for k in range(len(us))]
  assert all(len(rings[i,k])==n for k in range(len(us)))
  front=length_fraction(axis,frame)
  # 4684 (station .32) actual V4 clash is at original finite petiole,
  # not blade. Preserve that true seat by keeping its upper bracket
  # and all preceding live rings exactly fixed.
  protected=next(k for k,u in enumerate(us)if u>=.32) if i==3447 else 1
  start=us[protected]
  # A slow juvenile structural phase with original adolescent/adult
  # geometry recovered unchanged. No changing actor birth/fade.
  age=smooth((frame-axis.birth)/max(1.,115-axis.birth))*(1-smooth((frame-115)/72))
  d=[(0.,0.,0.)]*len(us)
  if front>start:
   anchor=centers[protected]
   cap=next(k for k,u in enumerate(us)if u>=front)
   for k,u in enumerate(us):
    if k<=protected:continue
    d[k]=mul(sub(centers[k],anchor),-factor*age*smooth((min(u,front)-start)/min(.065,front-start)))
   for k in range(cap+1,len(us)):d[k]=d[cap]
  shifts[i]=d;rows.append(dict(axis=i,protected_rings=list(range(protected+1)),actual_proximal_station=start,age_fraction=age,shortening_factor=factor))
 out=list(before)
 for j,(i,k,c)in enumerate(skin.descriptors):
  if i in shifts and any(shifts[i][k]):out[j]=add(before[j],shifts[i][k])
 def owner(i,u):
  d=old_shift(i,u)
  if i not in shifts:return d
  us=skin.plans[i]['us'];k=max(0,min(len(us)-2,bisect.bisect_right(us,u)-1));t=max(0.,min(1.,(u-us[k])/(us[k+1]-us[k])))
  return add(d,mix(shifts[i][k],shifts[i][k+1],t))
 return out,owner,dict(prior_v2_unchanged_outside_new_two_free_shafts=True,old_clocks_untouched=True,actual_target_rows=rows)
