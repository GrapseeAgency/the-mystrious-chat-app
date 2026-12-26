"""Existing real blades, individual cohort loss rather than whole spray shrinking."""
import random
COUNTS=(10,8,6,4,2,1)
# The prior effective area fraction was demise**2. Select the nearest
# practical retained-blade count, allowing a single full-size last leaf
# until the existing real row exit. Mature and marcescent full sprays
# stay exactly the original 10-blade donor.
LOWERS=(.9,.7,.5,.3,.15,0.)
def stage_index(area):
 for i,lo in enumerate(LOWERS[:-1]):
  if area>lo:return i
 return len(COUNTS)-1
def live_blades(group):
 # Four already independent botanical donor cohorts; leaf loss order
 # differs across them. Index is actual original alternating lamina.
 ids=list(range(10));random.Random(872211+47*int(group)).shuffle(ids)
 return tuple(tuple(sorted(ids[10-n:])) for n in COUNTS)
def retained_mesh_indices(twig_faces,blade_faces,alive):
 wanted=list(twig_faces)
 for i in alive:wanted.extend(blade_faces[i])
 return sorted(wanted)
