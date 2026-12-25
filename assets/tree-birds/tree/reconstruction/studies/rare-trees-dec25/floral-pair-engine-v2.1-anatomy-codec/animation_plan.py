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
 bud=[(1,.00001),(b+27,.00001),(first_start-25,.20),(first_start-8,.76),(first_start-2,1),(first_start+9,.55),(first_peak-5,.00001),(first_end+7,.00001),(585+shift,.08),(629+shift,.62),(return_start-3,1),(return_start+9,.52),(return_peak-5,.00001),(720,.00001)]
 flower=[(1,.00001),(first_start-1,.00001),(first_start,.42),(first_start+10,.80),(first_peak,1),(first_peak+12,.97),(first_end-10,.81),(first_end,.00001),(return_start-1,.00001),(return_start,.43),(return_start+11,.79),(return_peak,1),(720,.97)]
 fruit=[(1,.00001),(first_end-1,.00001),(first_end,.045),(max(first_end+18,500),.68),(max(first_end+35,548),1),(585,.90),(615,.00001),(720,.00001)] if phase<.32 else [(1,.00001),(720,.00001)]
 return bud,flower,fruit,first_end

def flower_open_rows(s,rho):
 a,p,e,b,q,_=flower_schedule(s,rho)
 return smooth_rows([(1,0),(a-1,0),(a,.06),(a+10,.27),(p,1),(e,1),(e+4,0),(b-1,0),(b,.05),(b+11,.30),(q,1),(720,1)],step=3)
def census(slug):
 cfg,axes,sites=graph(slug);rho=slug.startswith('rhodo')
 scales=[];bins=[]
 for s in sites:
  bins.append(wind_bin(s['phase']))
  if s.get('interim'):scales.append(scale_rows(pioneer_rows(s)));continue
  scales.append(scale_rows(foliage_rows(s)))
  if not s.get('juvenile') and s['phase']<.42:scales.append(scale_rows(renewal_rows(s,rho)))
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
