"""Exact canonical native F-curve schedules; no Blender dependency, no fake render.
V1f reuses equal animation actions and preserves every V1e authored organ/axis.
"""
import math
from collections import Counter
from plant_graph import graph,length_fraction,depth_fraction,smooth
TAU=2*math.pi
WIND_BINS=48

def canonical(rows):
 # The V1e sorted-order write semantics: only final value at duplicate frames.
 result={}
 for f,v in sorted(rows):result[max(1,int(f))]=float(v)
 return tuple(sorted(result.items()))

def visibility_rows(rows):
 # Visible on the first frame rising from negligible scale; invisible only at zero.
 out={f:float(s<=.00001) for f,s in rows}
 for (f,s),(nf,ns) in zip(rows,rows[1:]):
  if s<=.00001 and ns>.00001 and nf>f+1:out[f+1]=0.
 return tuple(sorted(out.items()))

def smooth_rows(rows,step=4):
 # Preserve all original event anchors and sampled cubic growth between them.
 source=canonical(rows);out=[]
 for (f,a),(g,b) in zip(source,source[1:]):
  out.append((f,a))
  if abs(a-b)>1e-10:
   for k in range(f+step,g,step):out.append((k,a+(b-a)*smooth((k-f)/(g-f))))
 out.append(source[-1]);return tuple(out)
def scale_rows(rows):return smooth_rows([(f,max(.00001,float(s))) for f,s in rows])
def wind_bin(phase):return max(0,min(WIND_BINS-1,round(phase*(WIND_BINS-1))))

def wind_samples(bin_):
 phase=bin_/(WIND_BINS-1)
 return [(f,(.023*math.sin(f/32*3.8+phase*TAU)+.008*math.sin(f/32*8.8+phase*4),.034*math.sin(f/32*2.7+phase*TAU+1),.012*math.sin(f/32*3.1+phase*TAU))) for f in range(1,721,16)]

def branch_rows(a):
 # Native curve pre-taper radius multiplies each authored metre radius; use
 # exactly the independent developmental clock used by the connected skin.
 anchors={1,720,365,a.birth,max(1,a.birth-1),a.end,min(720,a.end+30)}
 if a.order<=0:anchors.update(range(1,366,6));anchors.update((36,85,140,205,263,258))
 else:anchors.update(range(a.birth,a.end+1,3));anchors.update(range(a.end,max(a.end+31,366),8))
 f=sorted(x for x in anchors if 1<=x<=720)
 return (canonical([(x,length_fraction(a,x)) for x in f]),canonical([(x,depth_fraction(a,x)) for x in f]))
def pioneer_rows(s):
 b=s['birth'];return [(1,.00001),(max(1,b-1),.00001),(b,.02),(b+15,.52),(b+30,1),(s['fade_start'],1),(s['fade_end'],.00001),(720,.00001)]
def upper_individual_leaf_rows(s):
 b=s['birth']
 # Photosynthetic leaf expands quickly after the real young shoot
 # reaches its physical station, not by sliding a full donor toward it.
 return [(1,.00001),(max(1,b-1),.00001),(b,.06),(b+4,.38),
  (b+10,.79),(b+17,1.),(s['fade_start'],1.),(s['fade_end'],.00001),(720,.00001)]
def foliage_rows(s):
 b=s['birth'];phase=s['phase'];rows=[(1,.00001),(max(1,b-1),.00001),(b,.015),(b+15,.40),(b+30,1.)]
 if s.get('juvenile'):
  fade=max(b+43,142+round(phase*29));rows+=[(fade,1),(fade+48,.00001),(720,.00001)]
 else:rows+=[(410,1),(720,1)]
 return rows
def renewal_rows(s,rho):
 # Local staggered evergreen spring flush. Not a whole-crown scale or leaf-off.
 st=int((433 if rho else 419)+s['phase']*54)
 return [(1,.00001),(st-1,.00001),(st,.015),(st+17,.48),(st+38,1),(720,1)]
def seasonal_renewal_site(s,rho):
 # Rhodo short-lived evergreen leaves generally turn over in a little over
 # one annual cycle; Camellia leaves in Japanese field observations persisted
 # across approximately two growing years. Old cohort loss is therefore
 # more distributed in Rhodo, less frequent in Cam. This compressed scene
 # illustrates cohorts, not a literal month mapping of juvenile growth.
 return not s.get('juvenile') and not s.get('interim') and s['phase']<(.82 if rho else .60)

def foliage_turnover_rows(s,rho):
 # Native replacement flush grows first. Only actual basal old leaf units
 # wilt and then cross their individual tissue abscission thresholds.
 st=renewal_rows(s,rho)[2][0]
 lag=7 if rho else 16
 return smooth_rows([(1,0.),(st+lag,0.),(st+lag+14,.25),(st+lag+29,.65),
   (st+lag+43,1.),(720,1.)],step=3)

def flower_senescence_rows(s,rho):
 a,p,e,b,q,_=flower_schedule(s,rho)
 start=max(p+8,e-20)
 mid=min(e-5,start+9)
 return smooth_rows([(1,0.),(start,0.),(mid,.42),(e-2,1.),(e,1.),
   (e+3,0.),(b-1,0.),(720,0.)],step=2)

def fruit_maturity_rows(s,rho):
 _,_,e,_,_,shift=flower_schedule(s,rho)
 return smooth_rows([(1,0.),(e,0.),(max(e+30,517),.25),
  (max(e+55,558),.77),(585,1.),(720,1.)],step=3)

def capsule_dehiscence_rows(s,rho):
 # While the actual woody capsule dries, valves open from the apical tip
 # about their native basal attachment. Representative seeds leave before
 # the old dry shell is shed; the capsule retains full scale through both.
 release=596+round(s['phase']*42)+(7 if rho else 0)
 return smooth_rows([(1,0.),(release-17,0.),(release-10,.32),(release-5,.74),
  (release-2,1.),(720,1.)],step=2)

def flower_schedule(s,rho):
 b=s['birth'];phase=s['phase'];shift=round((phase-.5)*(34 if rho else 42))
 first_start=max((371 if rho else 351)+shift,b+40)
 first_peak=max((406 if rho else 390)+shift,first_start+25)
 first_end=max((451 if rho else 434)+shift,first_peak+23)
 return_start=(678 if rho else 656)+shift;return_peak=min(718,(714 if rho else 701)+shift)
 return first_start,first_peak,first_end,return_start,return_peak,shift

def flower_rows(s,rho):
 first_start,first_peak,first_end,return_start,return_peak,shift=flower_schedule(s,rho)
 phase=s['phase'];b=s['birth']
 # Closed protective bud swells first; actual petal tissue starts as a folded
 # native mesh at near natural size, then unfolds independently via shape-position
 # geometry. The flower is not displayed as an open corolla scaled from zero.
 # The previous clock linked a tiny zero at b+27 all the way to the
 # first swollen bud at first_start-25. Smooth interpolation generated
 # prematurely visible tiny adult reproductive actors at juvenile f115.
 # A reproductive bud emerges only after its host has established, not
 # gradually across the entire juvenile timeline. Keep original swell,
 # opening, senescence and second bloom events exactly.
 onset=max(b+1,first_start-55)
 bud=[(1,.00001),(onset,.00001),(min(onset+10,first_start-26),.025),(first_start-25,.20),(first_start-8,.76),(first_start-2,1),(first_start+9,.55),(first_peak-5,.00001),(first_end+7,.00001),(565+shift,.00001),(585+shift,.08),(629+shift,.62),(return_start-3,1),(return_start+9,.52),(return_peak-5,.00001),(720,.00001)]
 flower=[(1,.00001),(first_start-1,.00001),(first_start,.055 if rho else .065),(first_start+2,.19),(first_start+4,.36),(first_start+7,.62),(first_start+10,.80),(first_peak,1),(first_peak+12,1.),(first_end-1,1.),(first_end,.00001),(return_start-1,.00001),(return_start,.055 if rho else .065),(return_start+2,.19),(return_start+4,.36),(return_start+7,.61),(return_start+11,.79),(return_peak,1),(720,.97)]
 release=596+round(phase*42)+(7 if rho else 0)
 fruit=[(1,.00001),(first_end-1,.00001),(first_end,.045),(max(first_end+18,500),.68),(max(first_end+35,548),1.),(release+23,1.),(release+24,.00001),(720,.00001)] if phase<.32 else [(1,.00001),(720,.00001)]
 return bud,flower,fruit,first_end

def flower_open_rows(s,rho):
 a,p,e,b,q,_=flower_schedule(s,rho)
 return smooth_rows([(1,0),(a-1,0),(a,.06),(a+10,.27),(p,1),(e,1),(e+4,0),(b-1,0),(b,.05),(b+11,.30),(q,1),(720,1)],step=3)
def census(slug):
 cfg,axes,sites=graph(slug);rho=slug.startswith('rhodo')
 scales=[];bins=[]
 for s in sites:
  bins.append(wind_bin(s['phase']))
  if s.get('individual_upper'):scales.append(scale_rows(upper_individual_leaf_rows(s)));continue
  if s.get('interim'):scales.append(scale_rows(pioneer_rows(s)));continue
  scales.append(scale_rows(foliage_rows(s)))
  if seasonal_renewal_site(s,rho):scales.append(scale_rows(renewal_rows(s,rho)))
  if s['flower']:scales.extend(scale_rows(r) for r in flower_rows(s,rho)[:3])
 curves=[branch_rows(a) for a in axes if a.order>=1];uniq_scales=set(scales);uniq_curves=set(curves);uniq_bins=set(bins)
 # Count original V1e repeated authored key samples, then count samples in the
 # reused V1f templates; no measured wall time or pixel claim.
 v1e_wind_keys=len(sites)*len(wind_samples(0))*3
 v1f_wind_keys=len(uniq_bins)*len(wind_samples(0))*4
 return dict(species=slug,axes=len(axes),sites=len(sites),scale_owners=len(scales),scale_templates=len(uniq_scales),branch_owners=len(curves),branch_templates=len(uniq_curves),wind_owners=len(bins),wind_templates=len(uniq_bins),
   previous_wind_key_components=v1e_wind_keys,shared_quaternion_key_components=v1f_wind_keys,
   scale_components_without_sharing=sum(3*len(r)+len(visibility_rows(r)) for r in scales),scale_components_with_sharing=sum(3*len(r)+len(visibility_rows(r)) for r in uniq_scales),
   branch_components_without_sharing=sum(len(a)+len(b) for a,b in curves),branch_components_with_sharing=sum(len(a)+len(b) for a,b in uniq_curves),removed_redundant_wind_empty_objects=len(sites),phase_quantization_max_cycles=1/(2*(WIND_BINS-1)))
if __name__=='__main__':
 import json
 print(json.dumps([census(s) for s in ('rhododendron-arboreum','camellia-japonica')],indent=2))


def evaluated_scalar_rows(rows,f):
 # Exact same piecewise linear channel as ordinary native modifier keys.
 for (a,x),(b,y) in zip(rows,rows[1:]):
  if a<=f<=b:return x+(y-x)*(f-a)/(b-a)
 return rows[0][1] if f<rows[0][0] else rows[-1][1]

def member_detachment_date(rows,threshold):
 # Delete Geometry selected at a strictly greater native member threshold.
 # Choose the actual first integer frame beyond threshold; later native
 # author checks float32 evaluated modifier on both source dates.
 for (a,x),(b,y) in zip(rows,rows[1:]):
  if x>threshold:
   birth=max(2,a)
  elif y>threshold and y>x:
   crossing=a+(threshold-x)*(b-a)/(y-x)
   birth=max(2,int(math.floor(crossing))+1)
  else:continue
  # Exact original piecewise-linear predicate resolves floating boundary
  # values, including equality to the actual member threshold.
  while birth<=720 and evaluated_scalar_rows(rows,birth)<=threshold:birth+=1
  while birth>2 and evaluated_scalar_rows(rows,birth-1)>threshold:birth-=1
  assert evaluated_scalar_rows(rows,birth-1)<=threshold<evaluated_scalar_rows(rows,birth)
  return birth
 raise AssertionError('absent physical tissue release')

def representative_seasonal_members(sites,rho,count=8):
 # Exactly the existing biological member release dates. Select spatially
 # spread source owners in natural early/middle/late release groups, rather
 # than forcing any tissue to detach at another frame. This reduces the
 # actual native evaluation batches from up to 16 dates to six.
 import collections
 def eligible(kind):
  ids=[i for i,s in enumerate(sites)if seasonal_renewal_site(s,rho)]if kind=='leaf' else [i for i,s in enumerate(sites)if s['flower']]
  buckets=collections.defaultdict(list)
  for i in ids:
   s=sites[i];rows=foliage_turnover_rows(s,rho) if kind=='leaf' else flower_senescence_rows(s,rho)
   d=member_detachment_date(rows,.68 if kind=='leaf' else .64);buckets[d].append(i)
  viable=sorted(k for k,v in buckets.items()if len(v)>=4);assert len(viable)>=3
  dates=[viable[round((len(viable)-1)*q)]for q in (.12,.50,.88)];assert len(set(dates))==3
  # Diverse true canopy source position, stable graph-ID tie break.
  out=[]
  for d,n in zip(dates,(3,3,2)):
   vals=sorted(buckets[d],key=lambda i:(math.atan2(sites[i]['point'][1],sites[i]['point'][0]),sites[i]['point'][2],i))
   out.extend(vals[round((len(vals)-1)*j/max(1,n-1))]for j in range(n))
  assert len(out)==count and len(set(out))==count
  return out
 return eligible('leaf'),eligible('flower')

def second_year_reproductive_plan(i,s,rho):
 """First original actors remain exact until completion, and a smaller
 second floral cohort grows on distinct actual new shoots. Fruiting sites
 are less likely to repeat flowering than nonfruiting ones."""
 start,peak,end,return_start,return_peak,shift=flower_schedule(s,rho)
 bud,flower,fruit,_=flower_rows(s,rho);opening=flower_open_rows(s,rho)
 old_bud=[x for x in bud if x[0]<=end+7]+[(720,.00001)]
 old_flower=[x for x in flower if x[0]<=end]+[(720,.00001)]
 old_opening=tuple([x for x in opening if x[0]<=end+4]+[(720,0.)])
 new_bud=[(1,.00001)]+[x for x in bud if x[0]>end+7]
 new_flower=[(1,.00001)]+[x for x in flower if x[0]>end]
 new_opening=tuple([(1,0.)]+[x for x in opening if x[0]>=return_start-1])
 has_fruit=s['phase']<.32
 # Distinct spring shoot grows after first flower; second bud forms after
 # its actual distal stem has reached full extent.
 stem_start=end+8+round(s['phase']*15);stem_end=min(stem_start+39,565+shift-4)
 assert stem_end>stem_start and stem_end<565+shift
 wood=[(1,.00001),(stem_start-1,.00001),(stem_start,.02),(stem_start+12,.36),(stem_end,1.),(720,1.)]
 leaf=[(1,.00001),(stem_end-1,.00001),(stem_end,.035),(stem_end+8,.48),(stem_end+21,1.),(720,1.)]
 # In this representative plant year, persistently fruiting prior sites
 # do not also make a crowded new reproductive shoot. Distinct nonfruiting
 # sites support the next bloom, preserving separate old woody capsules.
 selected=not has_fruit and ((i*0.6180339887498949)%1)<.88
 # A persistent mature dry capsule cohort: no old woody shell vanishes
 # or changes size while its separate younger branchlet flowers.
 if has_fruit:fruit=fruit[:-2]+[(720,1.)]
 return dict(selected=selected,old_bud=old_bud,old_flower=old_flower,old_opening=old_opening,
  fruit=fruit,new_bud=new_bud,new_flower=new_flower,new_opening=new_opening,
  wood=wood,leaf=leaf,actual_first_end=end,actual_new_stem_full=stem_end)
