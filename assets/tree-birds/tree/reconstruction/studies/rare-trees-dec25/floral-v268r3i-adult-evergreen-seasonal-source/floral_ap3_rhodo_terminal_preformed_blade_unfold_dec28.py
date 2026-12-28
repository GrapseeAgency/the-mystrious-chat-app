"""Species-grounded source change to existing juvenile terminal leaves only.
Rhododendron vegetative buds contain preformed leaves before extension
(Ticknor, JARS 22(2), https://scholar.lib.vt.edu/ejournals/JARS/v22n2/v22n2-ticknor1.html);
R. arboreum has clustered terminal leathery foliage (Flora of China/WFO).
The source actor birth/scale/fade/owner and 18 finite petiole vertices stay
exact. During the original expanding phase only, the preformed lamina
unfolds longitudinally before full breadth, never beyond adult donor size.
No actor, clock, visibility, camera or mature leaf change.
"""
import math
from floral_ap3_source_vector_double_dec28 import Vector as V
TARGETS={4637,4638,4639,4640,4653,4656,4657,4675,4676,4678,4679,4680}
def smooth(x):
 x=max(0.,min(1.,x));return x*x*(3-2*x)
def amount(site,w,frame):
 if frame<site['birth']or frame>site['birth']+17 or not(.06<w<1):return 1.,1.
 dose=math.sin(math.pi*w)*smooth((w-.06)/.22)
 return min(1.,w+.22*dose)/w,min(1.,w+.10*dose)/w
def apply(g,site_id,site,w,frame):
 if site_id not in TARGETS:return g
 assert site.get('individual_upper') and site['axis']in(0,3448,3449,3452)
 length,width=amount(site,w,frame)
 if length==1 and width==1:return g
 original=list(g.v[:18]);faces=list(g.f)
 a=sum((V(v)for v in g.v[:6]),V((0,0,0)))/6
 pivot=sum((V(v)for v in g.v[12:18]),V((0,0,0)))/6
 X=(pivot-a).normalized();Y=V((-X[1],X[0],0.)).normalized();Z=X.cross(Y).normalized()
 assert X.length>.999 and Y.length>.999 and Z.length>.999
 extent=max((V(p)-pivot).dot(X)for p in g.v[18:]);assert extent>.02
 # The same monotone coordinate map moves actual upper/lower lamina,
 # shell edge and veins together; no abrupt base displacement.
 for j in range(18,len(g.v)):
  p=V(g.v[j]);v=p-pivot;x=v.dot(X);y=v.dot(Y)
  field=smooth(x/max(.004,.13*extent))
  g.v[j]=tuple(p+X*(x*(length-1)*field)+Y*(y*(width-1)*field))
 assert g.v[:18]==original and g.f==faces
 return g
