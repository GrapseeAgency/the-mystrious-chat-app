"""Distinct future young-lifecycle candidate. The f115-qualified compact V2
remains immutable. Avoid jumping from one last-live ring to the next:
interpolate real original pre-taper ring centre and calibre continuously at
a physical preceding material station, and let the tiny primordia appear and
withdraw on the original advancing front. No original graph/actor clock
changes; continuous collision/visual verification still required.
"""
import math
from collections import defaultdict
from bisect import bisect_right
from floral_ap3_rhodo_living_tip_primordia_dec28 import center,sub,mul,norm,unit,smooth
TARGETS=(3448,3449)
def activation_weight(axis,frame,front):
 # Source V3 measured .31 weight change between adjacent halfdates on the
 # short 19-frame branch. Keep the original physical front, but give
 # living terminal tissue a longer own-axis chronological ramp entirely
 # within its real source birth/end. No event clock is moved.
 span=axis.end-axis.birth;rise=max(5.,.34*span);fall=max(5.,.32*span)
 return smooth((frame-axis.birth)/rise)*(1-smooth((frame-(axis.end-fall))/fall))*smooth(front/.035)
def interpolate_ring_source(skin,points,axis,u):
 plans=skin.plans[axis];us=plans['us'];rows=defaultdict(list)
 for idx,(i,k,j) in enumerate(skin.descriptors):
  if i==axis:rows[k].append(idx)
 assert len(rows)==len(us)
 k=max(0,min(len(us)-2,bisect_right(us,u)-1))
 t=max(0.,min(1.,(u-us[k])/(us[k+1]-us[k])))
 a,b=rows[k],rows[k+1];assert len(a)==len(b)==plans['n']
 # Preserve exact circumferential source phase and genuine actual raw ring.
 q=[tuple((1-t)*points[x][j]+t*points[y][j]for j in range(3))for x,y in zip(a,b)]
 c=tuple(sum(x[j]for x in q)/len(q)for j in range(3))
 r=sum(norm(sub(x,c))for x in q)/len(q)
 return c,r,(k,k+1,t),center(points,rows[len(us)-1]),rows[len(us)-1]
def continuous_tip_poses(skin,points,frame):
 from plant_graph import length_fraction
 assert skin.slug=='rhododendron-arboreum'
 out=[]
 for i in TARGETS:
  a=skin.axes[i];assert a.kind=='wood' and a.parent==0 and hasattr(a,'_living_parent_support')
  front=length_fraction(a,frame);width=max(.008,min(.10,3*a.radii[0]/skin.paths[i].length))
  pre=max(skin.start[i],front-1.25*width)
  c,r,bracket,cap,cap_ids=interpolate_ring_source(skin,points,i,pre)
  gap=sub(cap,c)
  # In the dormant tiny collapsed state use the exact source curve tangent;
  # when physical extension exists, the actual raw-ring chord defines it.
  tangent=unit(gap)if norm(gap)>1e-8 else unit(skin.paths[i].at(front)[1])
  cr=sum(norm(sub(points[j],cap))for j in cap_ids)/len(cap_ids)
  window=activation_weight(a,frame,front)
  # The actual compact vegetative donor is not full-sized on birth. Both
  # bud body and finite neck grow from the real living cambial calibre.
  # A stable runtime actor can remain hidden at zero (topology preserved in
  # the separately planned full-lifecycle native implementation).
  effective=r*window;visible=window>1e-4 and effective>1e-7
  neck=cr*window;inset=min(.00006,cr*.55)*window
  seat=sub(cap,mul(tangent,inset))
  out.append(dict(axis=i,frame=frame,original_front=front,actual_pre_taper_material_station=pre,
      original_full_ring_bracket=bracket,original_interpolated_pre_taper_radius_m=r,
      original_terminal_cap_radius_m=cr,activation_window=window,visible=visible,
      stage_front=front,center=seat,cap_center=cap,tangent=tangent,
      scale=min(.88,effective/.0035),live_radius_m=effective,cap_radius_m=neck,
      seat_inset_m=inset,donor_seed=skin.cfg['seed']+i*12407))
 return out

QUALIFIED_COMPACT_LEAVES={4650:4,4671:7,4683:1}
def chronological_existing_leaf_flex(siteid,site,frame):
 """Use original actual scale and birth/fade lifetime, without retiming or
 moving any owner. Zero outside actual leaf growth/lifetime; local blade
 flex smoothly develops and withdraws before the old leaf turnover."""
 from animation_plan import upper_individual_leaf_rows,scale_rows,evaluated_scalar_rows
 if siteid not in QUALIFIED_COMPACT_LEAVES:return 0.
 assert site['variant']==QUALIFIED_COMPACT_LEAVES[siteid] and site['individual_upper']
 w=evaluated_scalar_rows(scale_rows(upper_individual_leaf_rows(site)),frame)
 age=frame-site['birth'];life=max(1.,site.get('fade_start',720)-site['birth'])
 activation=smooth((w-.10)/.78)*smooth((age-1)/9)
 withdraw=1-smooth((age-life*.55)/max(1.,life*.30))
 return (.32*.82)*activation*withdraw
