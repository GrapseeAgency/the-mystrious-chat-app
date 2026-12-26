"""Exact prior V256 true capsule and all eight source variant
continuous conservative seed sweep at fully open valve, including
adjacent real pod geometry, actual internal septa, old pedicels/styles.
Future native physical flight after this exit still required.
"""
import sys,os,resource,ast,types,math,json,hashlib,statistics,collections
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;OLD=ROOT/'floral-pair-engine-v2.3-root-ribs';JUV=ROOT/'floral-v24-juvenile-persistence';V245=ROOT/'floral-v245-young-branch-anatomy-source';SRC=ROOT/'floral-v2421-apical-runtime-source';AUTHOR=ROOT/'floral-v24731-coupled-collar-age-source/author_v24731_candidate.py'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules and sha(Path(sys.executable))=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(155,155));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,16*1024**2))
assert sha(JUV/'source_only_juvenile_audit.py')=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60';p=JUV/'source_only_juvenile_audit.py';a=ast.parse(p.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef)and x.name=='Vec');mod=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(mod);scope={'math':math};exec(compile(mod,str(p),'exec'),scope);Vec=scope['Vec'];m=types.ModuleType('mathutils');m.Vector=Vec;sys.modules['mathutils']=m
for p in (OLD,JUV,V245,SRC,D):sys.path.insert(0,str(p))
import organs_traced as org
from plant_graph import graph
from graph_text_codec import encode_graph
from animation_plan import flower_schedule,scale_rows,flower_open_rows
from chronological_flower_bud_source import corrected_flower_rows
from apical_node_plan import sample_curve
sys.path.insert(0,str(ROOT/'floral-v256-true-species-fruit-dehiscence-source'));from species_capsule_dehiscence import complete_source_capsule
from physical_seed_corridor import prepare_shell,choose_path
STOCK={'camellia-japonica':('native-v248-living-shade-understory-clean-reopen','0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981','41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128','current actual V248 local native'), 'rhododendron-arboreum':('native-v246-cambial-union-growing-flower-clean-reopen','4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e','3ec935547ab83c2b77beb7930c777953c82e25b262a013a7a5cf919bd3bb2aaf','earlier actual V246 local native, NOT new pending V24731')}
# Use the real native author material index order, not arbitrary placeholders.
M={}
for q in ast.parse(AUTHOR.read_text()).body:
 if isinstance(q,ast.Expr)and isinstance(q.value,ast.Call)and isinstance(q.value.func,ast.Name)and q.value.func.id=='material':
  name=ast.literal_eval(q.value.args[0]);assert name not in M;M[name]=len(M)
assert {'rho_capsule','cam_capsule','capsule_suture','rho_pedicel','sepal'}<=set(M)
INNER_MAT=len(M)


from seed_exit_calendar import verified_seed_calendar,verified_seed_release_dates
from capsule_development_calendar import fruit_calendar
import statistics
BASE=ROOT/'floral-v256-true-species-fruit-dehiscence-source'
PINS={'camellia-japonica':'a22f71dc31fd0f168653db0ea12a8b2c0e6b4e56a1d6d355c13b5dac7a0ecdf0','rhododendron-arboreum':'ee223e8e3f1f6783ddd4c58cd72211775754dcba7dd980436cd8ba881f567051'}
for slug in STOCK:
 rho=slug.startswith('rho');cfg,axes,sites=graph(slug);p=BASE/('actual-prior-'+slug+'-v256-true-capsule-dehiscence-proof.json');assert sha(p)==PINS[slug];v256=json.loads(p.read_text());variants=[];allpaths={};donors={};failed=[]
 for variant in range(8):
  mesh,seeds,proof=complete_source_capsule(org,cfg,variant,rho,M,INNER_MAT)
  assert proof['source_exact_new_closed_and_open_geometry_sha256']==v256['source_true_per_variant_capsule_topology_and_seed_physics'][variant]['source_exact_new_closed_and_open_geometry_sha256']and proof['source_exact_seed_geometry_sha256']==v256['source_true_per_variant_capsule_topology_and_seed_physics'][variant]['source_exact_seed_geometry_sha256']
  triangles=prepare_shell(mesh,1.0);vals=[];paths={};donors[variant]=seeds;allpaths[variant]=paths
  for seed in seeds:
   key=(seed.get('source_original_capsule_id',0),seed['source_locule_id'],seed['source_seed_id'])
   c,p,n=choose_path(seed,triangles,rho)
   if c<1.005:failed.append(dict(variant=variant,key=key,max_attempted_conservative_ellipsoid_clearance_ratio=c));continue
   paths[key]=p;vals.append(dict(original_real_capsule_id=key[0],source_locule_id=key[1],source_seed_id=key[2],source_true_seed_metric_swept_path_centers_m=p,source_conservative_continuous_ellipsoid_to_actual_shell_triangles_min_normalized_distance_lower_bound=c,actual_shell_triangle_segment_comparisons=n))
  variants.append(dict(variant=variant,source_real_seed_donor_count=len(seeds),source_continuous_ellipsoid_clear_pass_count=len(vals),source_true_all_capsule_triangles=len(triangles),source_seed_path_witnesses=vals));print(slug,variant,'seed corridors',len(vals),'/',len(seeds),'min',round(min(x['source_conservative_continuous_ellipsoid_to_actual_shell_triangles_min_normalized_distance_lower_bound']for x in vals),4),flush=True)
 if failed:
  p=D/('source-corridor-failed-'+slug+'.json');p.write_text(json.dumps(failed,indent=2)+'\n');print('ACTUAL SOURCE COLLISION',len(failed),flush=True);raise RuntimeError('no complete proof; preserve exact failures')
 rows=[]
 for i,s in enumerate(sites):
  if not s['flower']or s['phase']>=.32:continue
  old=fruit_calendar(s,rho);new=verified_seed_calendar(s,rho);assert new['source_capsule_metric_scale_keys']==old['source_capsule_metric_scale_keys']and new['source_true_wood_desiccation_keys']==old['source_true_wood_desiccation_keys']and new['source_true_rigid_valve_angle_fraction_keys']==old['source_true_rigid_valve_angle_fraction_keys']and new['source_shell_physical_abscission_frame']==old['source_shell_physical_abscission_frame'];v=s['variant'];seeds=verified_seed_release_dates(donors[v],new,rho,v,allpaths[v]);rows.append(dict(source_site=i,source_variant=v,source_local_true_seed_exit_begin_min=min(x['source_actual_local_seed_clear_time_range'][0]for x in seeds),source_local_true_seed_exit_end_max=max(x['source_actual_local_seed_clear_time_range'][1]for x in seeds),source_exact_seed_exit_plan_sha256=hashlib.sha256(json.dumps(seeds,sort_keys=True,separators=(',',':')).encode()).hexdigest(),source_all_seed_corridors_finished_by_true_capsule_abscission=True))
 out=dict(species=slug,scope='Prior V256 exact donor source geometry, source conservative continuous nonrotating ellipsoid translation clearance in fully opened static local capsule. Future actual native same-time world-space attachment/rigid motion and other external scene collisions/seed flight/optics are not yet verified. Capsule and seed source native execution not claimed.',source_prior_v256_proof_sha256=PINS[slug],source_prior_v256_donor_geometry_all_exact=True,source_true_every_existing_seed_donor_continuous_swept_clearance_pass=True,source_all_original_maturity_dry_shape_abscission_bud_and_flower_clocks_unchanged=True,source_variant_actual_true_local_metric_clearance_proofs=variants,source_site_original_true_fruit_actor_release_proofs=rows,source_fruit_site_count=len(rows),source_true_total_unique_donor_seed_count=sum(len(x['source_seed_path_witnesses'])for x in variants),source_lowest_clearance_lower_bound=min(x['source_conservative_continuous_ellipsoid_to_actual_shell_triangles_min_normalized_distance_lower_bound']for q in variants for x in q['source_seed_path_witnesses']))
 p=D/('v2561-source-swept-seed-exit-'+slug+'.json');assert not p.exists();p.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(p,p.stat().st_size,sha(p),flush=True)
