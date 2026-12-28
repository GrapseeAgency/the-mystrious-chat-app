"""Existing later-growth leaf actor physical life: birth-specific fold
opens while original source scale expands, smoothly curls before its
actual original release. No birth/scale/release clock change or altered
existing first-growth source. Both actual species use same biological
timing semantics, distinct original donor and pigment. Detached motion,
ground landing and full native chronology must be restocked separately.
"""
from copper_juvenile_actor_local_open_senesce_clock_dec28_v1 import timing,fold_value,original_scene_scale,smooth
from fagus_juvenile_actor_local_pigment_wax_dec29_v1 import lin,blend,LIVE,DRY
def weights(record,f):
 r=record['originalRow']
 if r['birth']<152:raise ValueError('later-growth cohort only; preserve earlier stage')
 b,m,c,d=timing(r,record['openSpan'],record['exitSpan'])
 if not b<m<=c<d:raise ValueError('original actor age window cannot support distinct expansion and senescence')
 opening=1-smooth((f-b)/(m-b));drying=smooth((f-c)/(d-c));fold=fold_value(r,record['openSpan'],record['exitSpan'],f)
 if abs(fold-opening-drying)>1e-12:raise RuntimeError('local source fold is exact separated age weights')
 return opening,drying,fold
def physical(record,species,f,original_phase):
 o,d,u=weights(record,f);r=record['originalRow'];sc=original_scene_scale(r,record['openSpan'],record['exitSpan'],f)
 if species=='copper-beech':c=blend(blend(original_phase,lin('a37a62'),o),lin('986e4c'),d);s=blend(LIVE,DRY,d)
 elif species=='rising-sun-redbud':
  # Original nursery source late brown, no invented senescence color.
  c=blend(blend(original_phase,lin('a99954'),o),lin('986e4c'),d);s=None
 else:raise ValueError('actual species')
 return {'relativeFold':u,'openingTint':o,'dryingTint':d,'unchangedSourceScale':sc,'rgb':c,'surfaceSocketValues':s,'attached':r['birth']<=f<r['drop'] and f<r['end']}
