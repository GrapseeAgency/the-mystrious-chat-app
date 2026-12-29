"""Root neck follows the already contracted living frontier at establishment.
The previous compact aperture had tiny dormant collar rings for roots 2/3
while their genuine root axes had developed. This candidate corrects only
those proximal rings using the source's actual mapped root centre and
radius/taper, and retains the same compact parent boundary and all life clocks.
No native or whole-life acceptance implied."""
import inspect,textwrap
from vascular_skin_final import Skin
import vascular_skin_final as vascular
from floral_ap3_camellia_temporal_root23_grade_dec28 import compose as original_compose
from copy import copy

def derive():
 source=textwrap.dedent(inspect.getsource(Skin.positions))
 old="collar_live=(a.kind=='wood' and i!=0 and k==0 and a.birth<=frame<365 and front>1e-6)"
 new="collar_live=(a.kind=='wood' and i!=0 and k==0 and a.birth<=frame<365 and front>1e-6) or (self.slug=='camellia-japonica' and i in (2,3) and k==0 and a.birth<=frame and front>1e-6 and front<self.start[i])"
 assert source.count(old)==1
 # The root first ring is already longitudinally mapped by effective();
 # existing whole ring grade translation uses this current live radius.
 ns=dict(vars(vascular));exec(compile(source.replace(old,new),__file__,'exec'),ns)
 return ns['positions']
class LivingRootSkin(Skin):
 positions=derive()

def compose(original,frame,basal):
 o=copy(original);o.__class__=LivingRootSkin
 return original_compose(o,frame,basal)
