"""Distinct Rhododendron early development clock for actual f180 young
optical failure. The old source stretched its central leader to 5.08m by
frame180 while only 10 original terminal evergreen cohorts had become
substantial. A true sapling should pass through a longer establishment/
leafy young phase before mature axial extension. Rather than squash old
wood, shrink the whole tree, resize leaves, change old adult paths or
invent a mature shrunken crown, remap the original physical developmental
clock monotonically before f365. All actual real woody points, root,
branch/leaf owner handoffs and dimensions are evaluated at the same old
development age. Existing full mature + bloom/fruit/season clock f365+
exact. Native author/independent visual still required.
"""
import math,bisect
from plant_graph import length_fraction,depth_fraction

DELAY=.177
END=365
KNOTS=tuple(sorted(set([1,36,85,140,180,205,220,263,300,335,365,720,*range(1,366,4)])))
def source_clock(t):
 if t>=END:return float(t)
 u=(t-1)/(END-1);return 1+(END-1)*(u-DELAY*16*u*u*(1-u)*(1-u))
CLOCK=tuple((f,source_clock(f))for f in KNOTS)

def interp(rows,x):
 if x<=rows[0][0]:return rows[0][1]
 i=max(0,min(len(rows)-2,bisect.bisect_right([r[0]for r in rows],x)-1));(a,v),(b,w)=rows[i:i+2]
 return v+(w-v)*(x-a)/(b-a)
def old_age(f):return interp(CLOCK,f)if f<END else f
def new_frame(old):return interp(tuple((b,a)for a,b in CLOCK),old)if old<END else old

def retime_linear_rows(rows,constant=False):
 """Reparameterize actual original sampled LINEAR or CONSTANT FCurve.
 Inverse exact piecewise time map plus every warp boundary crossing;
 mathematically identical continuous curve at the same real age. Old
 discrete hide/visibility owner handoff remains EXACT at transformed
 event, no interpolated fade. Native root must inventory/validate actual
 interpolation modes and all old drivers before applying.
 """
 src=list(rows);assert len(src)>=1 and all(b>a for(a,_),(b,_)in zip(src,src[1:]));target=[]
 def val(x):
  if len(src)==1:return src[0][1]
  if constant:
   j=max(0,min(len(src)-1,bisect.bisect_right([r[0]for r in src],x)-1));return src[j][1]
  return interp(src,x)
 points=sorted({x for x,_ in src}|({old for f,old in CLOCK if src[0][0]<old<src[-1][0]} if not constant else set()))
 for x in points:target.append((new_frame(x),val(x)))
 return target

def juvenile_census(cfg,axes,frames):
 from plant_graph import ArcPath
 p=ArcPath(axes[0].points,axes[0].radii)
 return [dict(frame=f,actual_old_source_age=old_age(f),source_actual_old_trunk_fraction=length_fraction(axes[0],f),source_new_same_age_trunk_fraction=length_fraction(axes[0],old_age(f)),source_actual_old_trunk_height_m=p.at(length_fraction(axes[0],f))[0][2],source_new_same_age_trunk_height_m=p.at(length_fraction(axes[0],old_age(f)))[0][2],source_actual_old_trunk_radial_age=depth_fraction(axes[0],f),source_new_same_age_trunk_radial_age=depth_fraction(axes[0],old_age(f)),source_existing_lengths_not_scaled=True,source_original_adult_and_season_clock_exact=f>=365)for f in frames]
