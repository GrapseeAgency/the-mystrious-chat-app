"""Distinct Rhodo actual f115 composition source. Qualified physical grade
transition, two living V2 terminal buds, and three original low-sky leaves.
Old AP3 graph and actors unchanged; no full-date or native acceptance.
"""
from floral_ap3_juvenile_root_transition_dec28 import transition
from floral_ap3_rhodo_living_tip_primordia_dec28 import live_tip_poses
from floral_ap3_rhodo_supported_living_tip_v2_dec28 import build
QUALIFIED_LEAVES={4650:(4,.32*.82,0.),4671:(7,.32*.82,0.),4683:(1,.32*.82,0.)}
def compose_grade_and_tips(skin,oldraw,frame,basal,organ_api,M):
 assert skin.slug=='rhododendron-arboreum' and frame==115
 root=transition(skin,oldraw,frame,basal)
 # Only original raw actual tips determine their seat; root grade change
 # is physically disjoint and does not alter any branch vertices.
 poses=live_tip_poses(skin,oldraw,frame)
 assert {p['axis']for p in poses}=={3448,3449}
 return root,{p['axis']:build(p,organ_api,M)for p in poses}
def apply_existing_leaf(g,site,variant,frame):
 from juvenile_arrangement import flex_upper_blade
 assert frame==115
 if site not in QUALIFIED_LEAVES:return g
 v,p,r=QUALIFIED_LEAVES[site];assert v==variant
 pivot=list(g.v[:18]);faces=list(g.f)
 flex_upper_blade(g,p,r)
 assert g.v[:18]==pivot and g.f==faces
 return g
