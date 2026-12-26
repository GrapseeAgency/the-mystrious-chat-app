"""Native prior actual stock/source clock custody plus exact pure source
species capsule geometry, true local intermediate valve rotation,
seed geometry/cavity fit and biological ripening calendar. No bpy,
no native launch/optical proof, no actual world-space release claim.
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
from species_capsule_dehiscence import complete_source_capsule
STOCK={'camellia-japonica':('native-v248-living-shade-understory-clean-reopen','0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981','41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128','current actual V248 local native'), 'rhododendron-arboreum':('native-v246-cambial-union-growing-flower-clean-reopen','4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e','3ec935547ab83c2b77beb7930c777953c82e25b262a013a7a5cf919bd3bb2aaf','earlier actual V246 local native, NOT new pending V24731')}
# Use the real native author material index order, not arbitrary placeholders.
M={}
for q in ast.parse(AUTHOR.read_text()).body:
 if isinstance(q,ast.Expr)and isinstance(q.value,ast.Call)and isinstance(q.value.func,ast.Name)and q.value.func.id=='material':
  name=ast.literal_eval(q.value.args[0]);assert name not in M;M[name]=len(M)
assert {'rho_capsule','cam_capsule','capsule_suture','rho_pedicel','sepal'}<=set(M)
INNER_MAT=len(M)

from capsule_development_calendar import fruit_calendar,seed_release_dates
from species_capsule_dehiscence import valve_points
from statistics import median
BOTANY={
 'camellia-japonica':[
  ('Flora of China, Camellia japonica','https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200014034','Globose capsule 2.5–4.5cm, three locules each one or two seeds, dry woody shell 5–8mm. Apply three separate real 5.4mm thick valves within the previous exact ~28mm closed source body; select one physical seed per locule.'),
  ('Hong Kong Herbarium','https://www.herbarium.gov.hk/sc/hk-plant-database/plant-detail/index.html?oID=7155&pType=species','Local winter/spring flowering (not universal dates), species capsule anatomy and leaves.'),
  ('International Camellia Society','https://internationalcamellia.org/en-us/grafting-and-propagation/camellia-seeds','Hard brown ripe seeds after capsule splitting. Illustrative model seeds fitted to retained source capsule.')
 ],
 'rhododendron-arboreum':[
  ('Flora of China, Rhododendron arboreum','https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200016337','Slender cylindrical species capsules about 30×6mm. Existing prior source donor smaller ~20×7.4mm retained.'),
  ('Flora of Pakistan, Rhododendron arboreum','https://efloras.org/florataxon.aspx?flora_id=5&taxon_id=200016337','Cylindrical capsules 1–2.5cm; numerous small elongated seeds 1.2–3mm. Existing nine source capsules per representative partial-set truss retained.'),
  ('Flora of China genus Rhododendron','https://www.efloras.org/florataxon.aspx?flora_id=2&taxon_id=128386','Dry capsule splits from apex along septa; numerous minute seeds. This illustrative instance has five valves, not an asserted species-wide invariant.'),
  ('University of Porto botanical collection','https://mhnc.up.pt/pt/colecoes/colecao-botanica-viva/rododendro-arboreo/','Dehiscent capsule and variable valve counts. Fifteen visible representative seeds per old capsule, not a claim of actual total seed count.')
 ]}
for slug,(stage,pin,master,scope)in STOCK.items():
 rho=slug.startswith('rho');cfg,axes,sites=graph(slug);rp=ROOT/slug/stage/'native-reopen-receipt.json';assert sha(rp)==pin;stock=json.loads(rp.read_text());assert stock['sha256']==master and stock['editor_native'] and stock['v245_actual_native_chronological_bud_proof']['actual_original_corolla_fruit_and_unfold_key_tracks_exact']and stock['v245_actual_native_chronological_bud_proof']['actual_corrected_bud_key_tracks_exact']and stock['v246_actual_native_growing_floral_bud_proof']['actual_original_corolla_fruit_positions_preserved'];_,proof=encode_graph(cfg,axes,sites);assert proof==stock['complete_stored_graph_proof']
 rows=[(i,s)for i,s in enumerate(sites)if s['flower']]
 source_fruit=[(i,s,fruit_calendar(s,rho))for i,s in rows if s['phase']<.32];assert len(rows)==stock['native_flower_count'];assert len(source_fruit)==stock['states']['533']['fruit'];assert len(source_fruit)==(175 if rho else 170)
 actual=[];var={};geo=[]
 for v in range(8):
  mesh,seeds,p=complete_source_capsule(org,cfg,v,rho,M,INNER_MAT)
  assert p['source_old_all_exterior_faces_exact_in_new_closed_native_source'] and p['source_new_true_rigid_valve_count']==(45 if rho else 3)and p['source_seed_true_metric_geometry_count']==(135 if rho else 3)
  var[v]=seeds;geo.append(p);print(slug,v,'true valves',len(mesh.valve_hinges),'seed donors',len(seeds),flush=True)
 for i,s,c in source_fruit:
  b,co,f,e=corrected_flower_rows(s,rho);old=scale_rows(f);br=scale_rows(b);full=c['exact_original_full_maturity_frame'];th=c['source_returning_bud_28_percent_frame'];de=c['source_shell_physical_abscission_frame'];seed=seed_release_dates(var[s['variant']],c,rho,s['variant'])
  assert old==c['source_exact_old_fruit_keys']and sample_curve(old,533)>.4 and all(sample_curve(c['source_capsule_metric_scale_keys'],f)==sample_curve(old,f)for f in range(1,full+1))
  assert all(sample_curve(c['source_capsule_metric_scale_keys'],f)>=.94 for f in range(full,721))and sample_curve(br,de)<.28 and sample_curve(br,th)>=.28 and all(x['source_real_release_frame']<de for x in seed)
  # Exact existing source identity is preserved. New future actor motion
  # must physically carry shell to ground and release seeds in world space,
  # not keep the size and simply disappear. Actual old bud/flower opening
  # and adult graph untouched; native integration required for same owner.
  actual.append(dict(site=i,source_existing_variant=s['variant'],source_existing_axis=s['axis'],source_original_site_birth=s['birth'],source_original_site_phase=s['phase'],source_original_attach_point=s['point'],source_original_tangent=s['tangent'],source_calendar=c,source_individual_seed_release_frame_min=min(x['source_real_release_frame']for x in seed),source_individual_seed_release_frame_max=max(x['source_real_release_frame']for x in seed),source_min_actual_seed_release_valve_progress=min(x['source_valve_open_fraction_on_seed_release']for x in seed),source_exact_pure_seed_release_plan_digest=hashlib.sha256(json.dumps(seed,sort_keys=True,separators=(',',':')).encode()).hexdigest()))
 # No fruit actor was made for an existing nonfruiting source site.
 first=source_fruit[0][2];r=[a['source_calendar']for a in actual]
 census=[]
 for f in (533,548,560,575,585,595,605,615,628,648,720):
  old_ct=sum(sample_curve(x['source_exact_old_fruit_keys'],f)>.4 for x in r)
  attached_ct=sum(sample_curve(x['source_capsule_metric_scale_keys'],f)>.4 and f<x['source_shell_physical_abscission_frame']for x in r)
  opening_ct=sum(.001<sample_curve(x['source_true_rigid_valve_angle_fraction_keys'],f)<.999 and f<x['source_shell_physical_abscission_frame']for x in r)
  seed_ct=sum(sample_curve(x['source_seed_release_phase_keys'],f)>.001 and f<x['source_shell_physical_abscission_frame']for x in r)
  census.append(dict(frame=f,old_actual_source_fruit_size_census=old_ct,new_source_attached_metric_fruit_census=attached_ct,new_source_genuinely_opening_valves_sites=opening_ct,new_source_seed_release_begun_attached_sites=seed_ct,new_source_physically_abscised_shell_sites=sum(f>=x['source_shell_physical_abscission_frame']for x in r)))
 assert not census[-1]['new_source_attached_metric_fruit_census'] and census[-1]['new_source_physically_abscised_shell_sites']==len(actual)
 docs=dict(species=slug,scope='Exact prior local actual stock source, pure closed donor mesh and actual true valve geometry/physical release calendar candidate. Native actual actor pose, continuous swept seed clearance, world-space seed and shell launch/fall/contact, native material drying and visual acceptance all pending. No total botanical seed count or production claim.',actual_previous_native_master_scope=scope,actual_previous_native_master_sha256=master,actual_previous_native_stock_sha256=pin,actual_previously_verified_flower_and_fruit_tracks_and_mature_positions=True,actual_prior_stock_f533_fruit_site_census=stock['states']['533']['fruit'],source_exact_original_graph_same_as_actual_stock=True,source_all_previous_flower_sites=len(rows),source_exact_previous_fruiting_site_id_count=len(actual),source_exact_donor_closed_exterior_all_faces_materials_and_original_pedicels_preserved=True,source_actual_species_botanical_notes=BOTANY[slug],seed_count_label='representative visible subset' if rho else'one per true original capsule locule',source_new_metric_shell_staggered_dry_and_dehiscence_dates=True,source_new_metric_shell_never_shrunk_to_make_it_disappear_after_maturity=True,source_no_future_flower_or_bud_keys_or_nonfruiting_source_id_change=True,source_true_per_variant_capsule_topology_and_seed_physics=geo,source_exact_original_true_fruit_site_and_new_biological_calendar=actual,source_actual_earliest_latest_dry_start=[min(x['source_actual_drying_start_frame']for x in r),max(x['source_actual_drying_start_frame']for x in r)],source_actual_earliest_latest_full_valve_open=[min(x['source_actual_valve_full_open_frame']for x in r),max(x['source_actual_valve_full_open_frame']for x in r)],source_actual_earliest_latest_seed_release_complete=[min(x['source_real_seed_release_complete_frame']for x in r),max(x['source_real_seed_release_complete_frame']for x in r)],source_actual_earliest_latest_physical_abscission=[min(x['source_shell_physical_abscission_frame']for x in r),max(x['source_shell_physical_abscission_frame']for x in r)],source_calendar_cohort_frames=census)
 op=D/('actual-prior-'+slug+'-v256-true-capsule-dehiscence-proof.json');assert not op.exists();op.write_text(json.dumps(docs,sort_keys=True,separators=(',',':'))+'\n');print(op,op.stat().st_size,sha(op),flush=True)
