"""Age-aware young pigment for only actual second-growth source actors.
Existing nursery donor early swatches from original species_anatomy:
Cercis a99954; Fagus a37a62. During individual expansion softly blend
from that actual old early tissue color to evaluated original shared
phase; keep older actor material and full-open shared phase exact.
Fagus uses original age-linked dry response from distinct prior source.
No new colors/clocks/stations or native material bridge claim.
"""
from fagus_juvenile_actor_local_pigment_wax_dec29_v1 import lin,blend,LIVE,DRY,local_weights
from cercis_f166_second_flush_actual_leaf_age_source_dec29_v1 import local_fold
def evaluate(species,record,f,original_phase):
 r=record['originalRow']
 if r['birth']<152:return tuple(original_phase),None,0.,0.
 if species=='copper-beech':
  opening,drying=local_weights(r,record['openSpan'],record['exitSpan'],f)
  c=blend(blend(original_phase,lin('a37a62'),opening),lin('986e4c'),drying)
  return c,blend(LIVE,DRY,drying),opening,drying
 if species=='rising-sun-redbud':
  opening=local_fold(record,f)
  return blend(original_phase,lin('a99954'),opening),None,opening,0.
 raise ValueError('exact source species')
