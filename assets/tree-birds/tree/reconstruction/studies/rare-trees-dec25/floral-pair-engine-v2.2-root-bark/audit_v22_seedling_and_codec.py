"""Source-only final early root settlement and exact graph storage regression."""
import sys,json,hashlib,collections,ast,math,re,argparse
from pathlib import Path
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from plant_graph import graph,length_fraction
from vascular_skin import Skin as EarlierSkin
from vascular_skin_final import Skin
from root_refinement import RootTerrain
from native_anatomy import shape_frames
from graph_text_codec import encode_graph,check_stored_graph

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(slug):
 cfg,axes,sites=graph(slug);older=EarlierSkin(cfg,axes,slug);skin=Skin(cfg,axes,slug);terrain=RootTerrain(cfg,axes)
 assert skin.proof==older.proof and skin.descriptors==older.descriptors and skin.faces==older.faces
 actual=[]
 for f in tuple(x for x in shape_frames() if x<90)+(365,720):
  points=skin.positions(f);r=collections.defaultdict(list);trunk=[]
  for p,(i,j,k) in zip(points,skin.descriptors):
   if i==0:trunk.append(p[2])
   if axes[i].kind=='root' and skin.plans[i]['us'][j]>=.75:r[i].append(p[2]-terrain.height(p[0],p[1]))
  assert len(r)==sum(x.kind=='root' for x in axes) and all(max(z)<0 for z in r.values())
  # Exact adult/late geometry and entire Camellia are identical to the earlier
  # immutable V2.2 geometry, not merely similar topology. Exact apex growth
  # is preserved in early Rhodo; only groundward root seat deformation changes.
  if not slug.startswith('rhodo') or f>=54:assert points==older.positions(f)
  actual.append(dict(frame=f,distal_root_surface_max_soil_clearance_m=max(max(z) for z in r.values()),per_root_distal_surface_clearance_m={str(i):max(z) for i,z in r.items()},trunk_top_surface_m=max(trunk),exact_unmodified_stage=(not slug.startswith('rhodo') or f>=54)))
 doc,proof=encode_graph(cfg,axes,sites);assert check_stored_graph(doc,proof)==proof['canonical_graph_sha256']
 return dict(species=slug,topology_retained_exact=True,root_seedling_and_adult_contact=actual,exact_bounded_full_graph_codec=proof)
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--prior-guard',type=Path,required=True);o=a.parse_args()
 old=ast.parse(o.prior_guard.read_text());new=ast.parse((H/'guard_native_author.py').read_text())
 names=('run','worker','no_net','stop','host','rss_kb','pins')
 def funcs(m):return {f.name:ast.dump(f,include_attributes=False) for f in m.body if isinstance(f,ast.FunctionDef)}
 assert all(funcs(old)[n]==funcs(new)[n] for n in names),'resource guard helper changed'
 for p in H.glob('*.py'):ast.parse(p.read_text())
 print(json.dumps(dict(scope='Pure final early-root settlement and bounded JSON source regression. No native author/reopen/render.',native_launched=False,old_guard_helpers_exact=True,source_pins={f:sha(H/f) for f in ('vascular_skin.py','vascular_skin_final.py','root_refinement.py','plant_graph.py','graph_text_codec.py','author.py','verify_native.py','bark_refinement.py','guard_native_author.py','audit_v22_seedling_and_codec.py')},species=[run(s) for s in ('camellia-japonica','rhododendron-arboreum')]),indent=2))
