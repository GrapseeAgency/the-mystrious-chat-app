"""Species-specific existing Camellia oval leaf rest correction of left
young spreading axis2609. Physical upward dorsal display, alternate
phyllotaxis, original donor silhouette/petiole18/site/clock retained.
No Rhodo whorl, no camera-facing aim or added leaves.
"""
from juvenile_arrangement import flex_upper_blade
SITES={3771:(4,.34559999999999996),3772:(0,-.34559999999999996),3773:(4,.34559999999999996),3805:(2,.34559999999999996),3806:(6,-.34559999999999996)}
def apply(g,i,site,w,frame):
 if i not in SITES:return g
 v,p=SITES[i];assert site['axis']==2609 and site['variant']==v and site.get('individual_upper')
 if frame<site['birth']or w<=.06:return g
 t=max(0.,min(1.,(w-.06)/.55));dose=p*t*t*(3.-2.*t)
 before=list(g.v[:18]);faces=list(g.f);flex_upper_blade(g,dose,0.)
 assert g.v[:18]==before and g.f==faces
 return g
