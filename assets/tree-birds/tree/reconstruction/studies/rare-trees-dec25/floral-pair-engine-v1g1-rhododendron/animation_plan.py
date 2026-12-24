"""Exact canonical native F-curve schedules; no Blender dependency, no fake render.
V1f reuses equal animation actions and preserves every V1e authored organ/axis.
"""
import math
from collections import Counter
from plant_graph import graph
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

def scale_rows(rows):return canonical([(f,max(.00001,float(s))) for f,s in rows])

def wind_bin(phase):return max(0,min(WIND_BINS-1,round(phase*(WIND_BINS-1))))

def wind_samples(bin_):
 phase=bin_/(WIND_BINS-1)
 return [(f,(.023*math.sin(f/32*3.8+phase*TAU)+.008*math.sin(f/32*8.8+phase*4),.034*math.sin(f/32*2.7+phase*TAU+1),.012*math.sin(f/32*3.1+phase*TAU))) for f in range(1,721,16)]

def branch_rows(a):
 # Metric radii move to spline points; normalized Bevel Depth multiplies the same radii.
 # Source geometry and timings are equal to V1e, including start/end fractions.
 return (canonical([(1,0.),(max(1,a.birth-1),0.),(a.birth,.0001),(a.end,1.),(720,1.)]),
         canonical([(1,.05),(max(1,a.birth-1),.05),(a.birth,.08),(a.end,.68),(365,1.),(720,1.)]))

def pioneer_rows(s):
 b=s['birth'];return [(1,.00001),(max(1,b-1),.00001),(b,.02),(b+13,.6),(b+25,1),(s['fade_start'],1),(s['fade_end'],.00001),(720,.00001)]

def foliage_rows(s):
 b=s['birth'];rows=[(1,.00001),(max(1,b-1),.00001),(b,.015),(b+15,.48),(b+30,1.)]
 if s.get('juvenile'):rows+=[(max(b+33,150),1),(max(b+63,205),.00001),(720,.00001)]
 else:rows+=[(410,1),(720,1)]
 return rows

def renewal_rows(s,rho):
 st=int((429 if rho else 419)+s['phase']*42)
 return [(1,.00001),(st,.02),(st+28,1),(720,1)]

def flower_rows(s,rho):
 b=s['birth'];phase=s['phase'];shift=round((phase-.5)*22)
 first_start=max((374 if rho else 358)+shift,b+40)
 first_peak=max((407 if rho else 390)+shift,first_start+20)
 first_end=max((447 if rho else 429)+shift,first_peak+22)
 return_start=(683 if rho else 665)+shift
 return_peak=min(718,(714 if rho else 699)+shift)
 bud=[(1,.00001),(b+30,.00001),(first_start-7,.40),(first_start-3,1),(first_peak,.00001),(first_end+6,.00001),(590+shift,.08),(638+shift,.72),(return_start-1,1),(return_peak,.00001),(720,.00001)]
 flower=[(1,.00001),(first_start-1,.00001),(first_start,.12),(first_peak,1),(first_peak+15,.95),(first_end,.00001),(return_start-1,.00001),(return_start,.1),(return_peak,1),(720,.97)]
 fruit=[(1,.00001),(first_end-1,.00001),(first_end,.06),(500,.80),(548,1),(585,.90),(610,.00001),(720,.00001)] if phase<.32 else [(1,.00001),(720,.00001)]
 return bud,flower,fruit,first_end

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
