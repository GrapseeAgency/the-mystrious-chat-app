"""AP exact integrated source dependency and comparable camera contract.
Graph/site/date census only; no wood shape dates, no native or rendering."""
import argparse,ast,hashlib,json,pathlib,sys,types,importlib.util
p=argparse.ArgumentParser();p.add_argument('base',type=pathlib.Path);p.add_argument('candidate',type=pathlib.Path);p.add_argument('stub',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old={p.name:h(p)for p in sorted(a.base.glob('*.py'))};new={p.name:h(p)for p in sorted(a.candidate.glob('*.py'))}
assert [n for n in old if old[n]!=new[n]]==['author.py'];assert set(new)-set(old)=={'juvenile_artist_camera.py'}
s=(a.candidate/'author.py').read_text()
slices={'imports':s[s.index('from plant_graph import'):s.index('p=argparse.ArgumentParser(')],'color':s[s.index('def color('):s.index('# Fresh scene only')],'materials':s[s.index('materials=[];M={}'):s.index('scale_templates={};')],'floor':s[s.index('terrain_model=RootTerrain(cfg,axes)'):s.index('# The representative adult old leaves and petals/corollas detach from')],'daylight':s[s.index('# Daylight, restrained soft shadow.'):s.index('markers=[(1,')]}
for k,v in slices.items():ast.parse(v)
assert 'Grounded-Young-V268R3ap.blend' in s and 'actual_f115_artist_portrait_fit=young_fit' in s and 'sorted(HERE.glob("*.py"))' in s
assert 'scene.camera=cam' in s and 'main fixed' in s.lower()
spec=importlib.util.spec_from_file_location('stub',a.stub);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);mu=types.ModuleType('mathutils');mu.Vector=m.Vector;sys.modules['mathutils']=mu
sys.path.insert(0,str(a.candidate))
from plant_graph import graph,length_fraction
from vascular_skin_final import Skin
from juvenile_artist_camera import FRAME,source_rows,portrait_fit,RESOLUTION
from animation_plan import branch_rows,evaluated_scalar_rows
from juvenile_arrangement import JUVENILE_ARRANGEMENT
from juvenile_foliage_spacing import JUVENILE_FOLIAGE_SPACING
rows={}
for slug in ('camellia-japonica','rhododendron-arboreum'):
 cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug)
 count={k:0 for k in ('upper','pioneer','foliage')}
 for i,q in enumerate(sites):
  k,rr,w,hidden=source_rows(q)
  if not hidden:
   assert w>.00001 and q['axis'] in skin.plans and not q['flower'];count[k]+=1
 assert all(evaluated_scalar_rows(branch_rows(a)[0],FRAME)==0 for a in axes if a.id not in skin.plans)
 assert sum(count.values())==(54 if slug.startswith('rho')else 55)and count['upper']==41
 rows[slug]={'visible_source_sites':count,'native_core_topology':skin.proof,'actual_targeted_upper_sites':len(JUVENILE_ARRANGEMENT[slug]),'actual_targeted_foliage_sites':len(JUVENILE_FOLIAGE_SPACING[slug]),'active_noncore_curves':0}
 print(slug,rows[slug]['visible_source_sites'],flush=True)
# The perspective fitting algebra checked on a deterministic cuboid; actual
# plant bounds computed/native-verified during root artist author.
pts=[m.Vector((x,y,z))for x in (-.20,.34)for y in (-.26,.30)for z in (0.,1.2)]
fit=portrait_fit(pts);assert fit['max_normalized_horizontal']<=.84+1.e-6 and fit['max_normalized_vertical']<=.84+1.e-6 and fit['resolution']==(384,682)
r={'source_only':True,'native_art_acceptance':False,'full_lifecycle_master_prepared_source_only':True,'native_actual_f115_bounds_pending':True,'source_sha256':new,'active_actual_source_census':rows,'exact_AP_source_slice_sha256':{k:hashlib.sha256(v.encode()).hexdigest()for k,v in slices.items()},'camera_math_cuboid_test':fit,'no_shape_date_calls':True,'remaining_collision_hold':{'camellia_f115_inter_site':186,'rhododendron_f115_inter_site_model':0,'rhododendron_selected_intra_donor':175,'rhododendron_W5_interbell':9194}}
a.output.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
