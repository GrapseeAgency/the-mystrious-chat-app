"""Source-only V245 chronological real floral bud.
Actual V244.1 f180 optical source shows 8 Rhododendron and 36 Camellia
future unattached resting buds: old b+27 zero anchor sometimes follows
the first nonzero swell anchor, so sorted FCurves interpolate early
from frame 1. Replace only the first zero-hold anchor with chronology
ensuring the existing real terminal flower support exists first.
Original flower / fruit / opening and actual second season untouched.
"""
from animation_plan import flower_rows as old_flower_rows,flower_schedule
def corrected_flower_rows(site,rho):
 bud,corolla,fruit,first_end=old_flower_rows(site,rho)
 start,peak,end,return_start,return_peak,shift=flower_schedule(site,rho)
 assert bud[0]==(1,.00001) and bud[1]==(site['birth']+27,.00001)and bud[2]==(start-25,.20)and first_end==end
 first_swell=start-25
 # After actual terminal shoot/site birth. Give early established plants
 # a gentle finite pre-swell period; late-borne buds still have at least
 # 13 compressed model frames to reach the existing first 20% swell.
 onset=max(site['birth']+2,start-70)
 assert site['birth']<onset<=first_swell-13
 new=[bud[0],(onset,.00001),*bud[2:]]
 # No reordered duplicate zero after a real initial positive bud anchor.
 assert new[1][0]<new[2][0] and new[2:]==bud[2:]
 return new,corolla,fruit,first_end
