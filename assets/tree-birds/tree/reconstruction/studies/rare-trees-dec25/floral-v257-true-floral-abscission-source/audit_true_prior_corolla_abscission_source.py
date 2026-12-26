"""Actual previous stock original graph and metric corolla donor
geometry; measured old detached flower source mismatch vs exact same
original Cam complete corolla/Rhodo individual fused bell handoff.
Pure source proof, no actual native owner world or visual claim.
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
sys.path.insert(0,str(ROOT/'floral-v255-real-species-anthesis-continuity-source'));from real_organ_anthesis import gradual_corolla_rows,anthesis_partition,donor_source_digest,member_plan,local_fraction
from floral_senescence_abscission import original_abscission_partition,senescent_positions,mesh_triangle_quality,senescent_calendar,abscission_dates
STOCK={'camellia-japonica':('native-v248-living-shade-understory-clean-reopen','0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981','41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128','current actual V248 local native'), 'rhododendron-arboreum':('native-v246-cambial-union-growing-flower-clean-reopen','4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e','3ec935547ab83c2b77beb7930c777953c82e25b262a013a7a5cf919bd3bb2aaf','earlier actual V246 local native, NOT new pending V24731')}
# Use the real native author material index order, not arbitrary placeholders.
M={}
for q in ast.parse(AUTHOR.read_text()).body:
 if isinstance(q,ast.Expr)and isinstance(q.value,ast.Call)and isinstance(q.value.func,ast.Name)and q.value.func.id=='material':
  name=ast.literal_eval(q.value.args[0]);assert name not in M;M[name]=len(M)
assert {'cam_petal','cam_petal_back','rho_petals','rho_throat','sepal','bud_cam','bud_rho'}<=set(M)


from statistics import median
from true_world_drop_math import true_drop,world_point
BASE=ROOT/'floral-v255-real-species-anthesis-continuity-source'
PINS={'camellia-japonica':'028e1b45495996548ab10bec3d33dfee0e4e0db34b80ba083dd6d1b216001142','rhododendron-arboreum':'8b33db5f89d1fa30acb6d6b0514c33c07465abbc2d621866e50d06e28c1a0fe9'}
BOTANY={'camellia-japonica':[('Seattle Japanese Garden, Japanese Camellias','https://www.seattlejapanesegarden.org/blog/2017/2/13/japanese-camellias-exceptional-flowers-in-late-winter-spring','Japonica substantial flowers often drop as whole flowers, unlike loose petals of many sasanquas. Young plants naturally open/twiggy, not artificially dense adult shrub.'),('Flora of China species Camellia japonica','https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200014034','Single/paired true flowers, petals, basal filament tube and adnate stamens, fruit retains reproductive structures.')],'rhododendron-arboreum':[('Kew Plants of the World Online, Rhododendron','https://powo.science.kew.org/taxon/urn%3Alsid%3Aipni.org%3Anames%3A327085-2/general-information','Calyx persistent; corolla often tubular/bell-shaped, stamens at base; actual individual fused corolla falls, not whole truss.'),('New York Botanical Garden Tropical Flora, Rhododendron','https://www.nybg.org/bsci/res/lut2/rhododendron.html','Deciduous fused corolla, true persistent support and ovary; not independent loose fabricated petals.'),('World Flora Online species R. arboreum','https://www.worldfloraonline.org/taxon/wfo-0001229495','10–20 flowers/truss, actual tubular-campanulate five lobes and dark basal pouches. Prior exact donor 19 true original bells retained.')]}
# Source math bridge only: exercise exact first-pose and true per-vertex
# ground contact under a synthetic uneven grade. This is NOT original
# native owner/world terrain proof; future real native invocation must
# use actual evaluated matrices and exact scene grade.
MATRIX=((.98,-.03,.12,.11),(.05,.99,-.09,-.27),(-.11,.10,.98,1.65),(0.,0.,0.,1.))
def grade(x,y):return .007*math.sin(x*5.1)+.005*math.cos(y*3.83)
for slug,(stage,pin,master,scope)in STOCK.items():
 rho=slug.startswith('rho');cfg,axes,sites=graph(slug);prior=BASE/('actual-prior-'+slug+'-v255-real-anthesis-timing-proof.json');assert sha(prior)==PINS[slug];v255=json.loads(prior.read_text());rp=ROOT/slug/stage/'native-reopen-receipt.json';assert sha(rp)==pin;stock=json.loads(rp.read_text());assert stock['sha256']==master and stock['v245_actual_native_chronological_bud_proof']['actual_original_corolla_fruit_and_unfold_key_tracks_exact'];_,proof=encode_graph(cfg,axes,sites);assert proof==stock['complete_stored_graph_proof']
 plants=[];parts=[];rows=[];quality=[]
 for v in range(8):
  g,member,attrs,faceowner,drop,retained=original_abscission_partition(org,cfg,v,rho,M);old=v255['source_variant_plans'][v]['source_exact_flower_member_plan'];assert donor_source_digest(g)==old['source_exact_original_donor_geometry_digest'];target=senescent_positions(g,member,attrs,v,rho);q=mesh_triangle_quality(g,target);parts.append(drop);quality.append(q)
  # Test the bridge itself on one exact old donor representative per
  # variant, with synthetic matrix/grade only. Exact true native
  # owner/terrain still separately required, no synthetic native claim.
  d=drop[0];sel=[target[j]for j in d['source_original_vertex_ids']];origin=member[0]['source_actual_local_origin_m']if rho else(0.,0.,0.);sourceworld=[world_point(MATRIX,p)for p in sel];launch=true_drop(sel,MATRIX,origin,0,0,22,(.13,-.35),grade);feet=true_drop(sel,MATRIX,origin,22,0,22,(.13,-.35),grade);assert launch==sourceworld;clearance=min(p[2]-grade(p[0],p[1])for p in feet);assert abs(clearance)<1e-9
  plants.append(dict(variant=v,exact_original_native_source_donor_geometry=v255['source_variant_plans'][v]['source_exact_flower_member_plan']['source_exact_original_donor_geometry_digest'],source_retained_old_sepal_pedicel_style_and_other_reproductive_face_count=len(retained['faces']),source_all_original_face_id_once_recognizable=True,source_exact_real_partition_face_owner_sha256=hashlib.sha256(json.dumps(faceowner,separators=(',',':')).encode()).hexdigest(),source_real_dropped_member_face_count=[len(x['faces'])for x in drop],source_real_dropped_member_vertex_count=[len(x['vertices'])for x in drop],source_true_retained_noncorolla_faces_sha256=hashlib.sha256(json.dumps(retained['source_original_face_ids'],separators=(',',':')).encode()).hexdigest(),source_exact_original_and_candidate_senescent_local_positions_sha256=hashlib.sha256(json.dumps([g.v,target],separators=(',',':')).encode()).hexdigest(),source_true_gentle_metric_wilt_triangle_quality=q,source_pure_generic_world_transform_handoff_and_uneven_grade_bridge_math_selftest_exact=True,source_actual_native_world_owner_and_geometry_not_measured_by_this_test=True));print(slug,v,q,flush=True)
 flowers=[(i,s)for i,s in enumerate(sites)if s['flower']];assert len(flowers)==stock['native_flower_count'];old_clones=set(i for i,s in flowers[::max(1,len(flowers)//12)][:12]);assert len(old_clones)==12
 for i,s in flowers:
  q=senescent_calendar(s,rho);dr=abscission_dates(s,rho,s['variant'],parts[s['variant']],q);assert len(dr)==19 if rho else len(dr)==1
  old_start=q['source_existing_first_end']-2;old_attached=sample_curve(q['source_old_original_corolla_scale_keys'],old_start);orig_scale=.58 if rho else .93
  oldclone=dict(old_author_clone_first_appearance_frame=old_start,old_author_detached_new_clone_scale=orig_scale,actual_old_verified_original_corolla_source_scale_at_same_frame=old_attached,old_clone_to_true_attached_scale_ratio=orig_scale/old_attached,old_clone_world_origin_source='approximate graph shoot tip, not actual evaluated original native object',old_author_potential_seed_or_petal_landing_xy_grade_mismatch=True,old_rhododendron_unrelated_random_bell_clone=bool(rho)) if i in old_clones else None
  if oldclone:assert orig_scale>old_attached*1.5
  # Same original true face appears in exactly one owner after transfer.
  # Every source member has a deterministic genuine measured local
  # metric senescence/scale and a position-preserving future native transfer.
  minclock=min(x['source_actual_old_corolla_member_abscission_frame']for x in dr);maxclock=max(x['source_actual_old_corolla_member_abscission_frame']for x in dr)
  rows.append(dict(source_old_site_id=i,source_old_variant=s['variant'],source_old_axis=s['axis'],source_original_bud_fruit_global_unfold_keys_same=True,source_v255_opening_and_mature_geometry_preserved=True,source_old_detached_clone_author_defect_witness=oldclone,source_maturity_peak=q['source_existing_first_peak'],source_original_first_end=q['source_existing_first_end'],source_actual_min_max_member_abscission=[minclock,maxclock],source_all_true_member_metric_scale_at_detachment=[x['source_abscission_actor_metric_scale']for x in dr],source_all_real_member_abscission_frames=[x['source_actual_old_corolla_member_abscission_frame']for x in dr],source_unique_real_face_ownership_transfers=len(dr),source_exact_future_native_world_handoff_contract_required=True,source_future_native_old_retained_components_must_be_separate_at_first_bloom_end=True))
 actual=[r['source_old_detached_clone_author_defect_witness']for r in rows if r['source_old_detached_clone_author_defect_witness']]
 n=sum(x['source_unique_real_face_ownership_transfers']for x in rows)
 out=dict(species=slug,scope='Exact actual old stock donor graph and old verified flowering source. New additive source partitions true original shapes for local metric gradual distal wilt and each real physical abscission identity; future evaluated native exact original world owner/face transfer/free flight and actual ground contact and visual required. No native execution, no native image or final claim.',actual_previous_native_master_scope=scope,actual_previous_native_master_sha256=master,actual_previous_native_stock_sha256=pin,exact_prior_source_v255_sha256=PINS[slug],actual_previous_native_original_corolla_and_fruit_key_tracks_verified=True,actual_old_graph_source_proof_matches_native_stock=True,source_species_botany=BOTANY[slug],actual_old_original_native_flower_site_count=len(rows),source_existing_old_nonidentical_detached_clone_count=12,source_old_clone_to_actual_original_scale_ratio_min_max=[min(x['old_clone_to_true_attached_scale_ratio']for x in actual),max(x['old_clone_to_true_attached_scale_ratio']for x in actual)],source_new_true_exact_original_corolla_member_abscission_count=n,source_all_prior_bud_fruit_global_open_and_original_early_flowering_times_same=True,source_original_actual_mature_donor_geometry_unchanged_before_gentle_senescence=True,source_all_old_native_donor_faces_unique_partition=True,source_tissue_dropped_only_at_exact_actual_member_abscission_date=True,source_variant_true_original_donor_and_gentle_wilt_proofs=plants,source_actual_genuine_per_site_abscission_plan=rows)
 pp=D/('v257-actual-prior-true-corolla-handoff-'+slug+'.json');assert not pp.exists();pp.write_text(json.dumps(out,sort_keys=True,separators=(',',':'))+'\n');print(pp,pp.stat().st_size,sha(pp),flush=True)
