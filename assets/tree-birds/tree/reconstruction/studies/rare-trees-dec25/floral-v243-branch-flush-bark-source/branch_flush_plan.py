"""V243 source candidate: existing nonleader juvenile pioneer leaves only.
No new leaves, axis, leaf size inflation, mature response, or clock edits.
Direct observation of prior native Cam V241 f180 showed bare elongating twigs
despite actual attached lower foliage. Existing source rows reach 0.52 leaf
scale 15 frames after insertion. Couple the *same real donor* emergence more
closely to actual branch extension; retain actual graph reach event, site,
donor mesh, physical pivot, prior fade, mature crown and bloom.
"""
from animation_plan import pioneer_rows,scale_rows
from plant_graph import reach_frame

def target(a,s):
 return bool(s.get('interim') and a.order in (1,2,3) and a.kind=='wood' and not s.get('flower'))
def candidate_rows(a,s,rho):
 if not target(a,s):return pioneer_rows(s)
 b=s['birth'];assert b==reach_frame(a,s['station'])+3
 # Existing single Cam blades open individually; existing Rhodo group donors
 # stay intact (the original dataset uses three real blade shells per cohort).
 # These relative frames are modelled time compression, not field-day claims.
 # Retain physical arrival at original station and old eventual clock.
 lift=[(b,.09),(b+4,.36),(b+9,.71),(b+18,1.)] if not rho else [(b,.07),(b+5,.30),(b+10,.66),(b+20,1.)]
 assert lift[-1][0]<b+30<s['fade_start']
 return [(1,.00001),(max(1,b-1),.00001),*lift,(b+30,1.),(s['fade_start'],1.),(s['fade_end'],.00001),(720,.00001)]
