"""Actual f115 Camellia compact root6 plus qualified root4 crest.
Original skin remains authoritative for all actor identities, clocks and
source tracks. Added genuine bole points affect root geometry only."""
from floral_ap3_camellia_root6_compact_aperture_dec28 import compact_skin
from floral_ap3_camellia_shallow_root_crest_v2_dec28 import shallow_crest
def compose_root(original,raw,frame,basal):
 assert original.slug=='camellia-japonica'
 assert frame==115 # native-ready only at the specifically qualified source date
 c,restored,bridge,oldbridge=compact_skin(original)
 full=c.positions(frame);assert full[:len(raw)]==raw
 new,metrics=shallow_crest(c,full,frame,basal)
 return c,new,full,restored,bridge,metrics
