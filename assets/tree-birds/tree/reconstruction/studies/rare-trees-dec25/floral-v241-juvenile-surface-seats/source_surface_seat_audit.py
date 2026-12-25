"""Pure V23 mathematical cambial skin surface-seat plan, not native ray QA."""
from pathlib import Path
import sys,hashlib,json,math
D=Path(__file__).resolve().parent.parent/'floral-pair-engine-v2.3-root-ribs'
assert hashlib.sha256((D/'vascular_skin_final.py').read_bytes()).hexdigest()=='3f539ce04fe99716c49f1dd931ace09976474eb46dfc14d510c8d858544beea3'
sys.path.insert(0,str(D))
from plant_graph import graph,sub,add,mul,dot,norm
from vascular_skin_final import Skin
from surface_seats import plan_surface_seats,seat_from_shape
rows=[]
for slug in ('camellia-japonica','rhododendron-arboreum'):
 cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug);plans=plan_surface_seats(skin,sites,slug)
 geo={f:skin.positions(f) for f in (1,85,180,365,720)}
 entries=[]
 for p in plans:
  assert tuple(p['trunk_face_indices']) in skin.faces and all(skin.descriptors[v][0]==0 for v in p['triangle_indices'])
  oldradial=abs(dot(p['original_donor_centerline_tangent'],p['radial_direction']))
  newradial=dot(p['ascending_lateral_direction'],p['radial_direction'])
  assert oldradial<1e-10 and .68<newradial<=1
  result=[]
  for f,pts in geo.items():
   seat,point,inset=seat_from_shape(p,pts,axes,f)
   assert abs(dot(sub(point,seat),p['radial_direction'])-inset)<1e-12
   assert norm(sub(point,seat))<=.0060000001
   result.append(dict(frame=f,actual_pure_shape_triangle_surface_point_m=point,physical_support_seat_m=seat,inset_m=inset))
  L=cfg['shoot_length'];extension=newradial*L-result[-1]['inset_m']
  # Prior donor followed main trunk tangent from center, with zero genuine
  # parent-radial projection. New physical twig starts at actual source
  # tissue and has genuinely exterior growth in its true lateral direction.
  assert extension>.06
  entries.append(dict(**p,previous_twig_radial_projection_fraction=oldradial,new_twig_radial_projection_fraction=newradial,expected_base_to_tip_radial_extension_after_inset_m=extension,source_shape_seats=result))
 rows.append(dict(species=slug,source_graph_unchanged=True,source_root_skin_topology=skin.proof,persistent_physical_lateral_seats=entries))
 print(slug,'actual pure surface-face juvenile seats',len(entries),'expected external extension',[(p['site_index'],round(p['expected_base_to_tip_radial_extension_after_inset_m'],4)) for p in entries],file=sys.stderr)
print(json.dumps(dict(scope='Pure exact existing V2.3 control mesh source triangle, shape coordinates and stable surface anchor/radial extension. Native subdivided tissue contact and actual pose still require independent proof; no native launch, render or binary transfer.',species_rows=rows),indent=2))
