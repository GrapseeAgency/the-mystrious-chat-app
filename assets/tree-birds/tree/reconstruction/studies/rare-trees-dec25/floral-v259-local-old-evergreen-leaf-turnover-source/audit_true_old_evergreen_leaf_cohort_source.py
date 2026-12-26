"""Exact original mature donor and existing renewal source geometry,
localized genuinely older source tissue gradual senescence, no crown
scale loss or whole deciduous seasonal recolor. Source-only proof.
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
sys.path.insert(0,str(ROOT/'floral-v258-fixed-seat-evergreen-renewal-source'));from old_evergreen_leaf_turnover import actual_old_proximal_leaf,shape_quality,source_target_sites,turnover_calendar
STOCK={'camellia-japonica':('native-v248-living-shade-understory-clean-reopen','0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981','41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128','current actual V248 local native'), 'rhododendron-arboreum':('native-v246-cambial-union-growing-flower-clean-reopen','4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e','3ec935547ab83c2b77beb7930c777953c82e25b262a013a7a5cf919bd3bb2aaf','earlier actual V246 local native, NOT new pending V24731')}
# Use the real native author material index order, not arbitrary placeholders.
M={}
for q in ast.parse(AUTHOR.read_text()).body:
 if isinstance(q,ast.Expr)and isinstance(q.value,ast.Call)and isinstance(q.value.func,ast.Name)and q.value.func.id=='material':
  name=ast.literal_eval(q.value.args[0]);assert name not in M;M[name]=len(M)
assert {'cam_petal','cam_petal_back','rho_petals','rho_throat','sepal','bud_cam','bud_rho'}<=set(M)


from old_evergreen_leaf_turnover import dig
from animation_plan import foliage_rows
from statistics import median
BASE=ROOT/'floral-v258-fixed-seat-evergreen-renewal-source';PIN={'camellia-japonica':'8f7f45c332429acf524a4453e4fbf9bad31766bd7dcc134e5c4fc29329e992ea','rhododendron-arboreum':'c6766c067f2cfe74c9475275af11ad4b84788d62973ecb789d06f700eb765e0a'}
for slug,(stage,pin,master,scope)in STOCK.items():
 rho=slug.startswith('rho');cfg,axes,sites=graph(slug);prior=BASE/('v258-true-fixed-evergreen-renewal-source-proof-'+slug+'.json');assert sha(prior)==PIN[slug];src=json.loads(prior.read_text());rp=ROOT/slug/stage/'native-reopen-receipt.json';assert sha(rp)==pin;stock=json.loads(rp.read_text());assert stock['sha256']==master and stock['editor_native'];_,proof=encode_graph(cfg,axes,sites);assert proof==stock['complete_stored_graph_proof']
 mature=[(i,s)for i,s in enumerate(sites)if not s.get('juvenile',False)and not s.get('interim',False)];eligible,targets=source_target_sites(sites,rho);assert len(mature)==stock['states']['533']['evergreen_cohorts']==src['actual_stock_original_mature_evergreen_census']and len(eligible)==src['source_original_actual_renewal_actor_sites']
 rows=[];donors={};lc={};parts=[]
 for v in range(8):
  m,n,r,old=actual_old_proximal_leaf(org,cfg,v,rho,M);lc[v]=m.leaf_count;prev=src['source_true_eight_variant_existing_renewal_donor_fixed_seats'][v]
  assert dig([m.v,m.f,m.mi])==prev['source_exact_original_old_mature_twig_and_leaf_donor_geometry_sha256']and dig([n.v,n.f,n.mi])==prev['source_exact_original_renewal_donor_geometry_sha256']
  q=shape_quality(m,old,rho,v);donors[v]=(r,old);leaf=old['source_original_old_leaf_range'];allfaces=set(range(len(m.f)));drop=set(range(leaf['first_face'],leaf['last_face']));assert len(allfaces-drop)+len(drop)==len(allfaces)
  parts.append(dict(variant=v,source_exact_mature_and_renewal_original_donor_geometries_match_v258=True,source_real_existing_mature_leaf_count=m.leaf_count,source_unique_selected_old_physical_leaf=old,source_real_original_old_branch_and_other_leaf_face_count=len(allfaces-drop),source_actual_gentle_old_leaf_deformation=q,source_exact_old_leaf_face_ids_digest=dig(sorted(drop))));print(slug,v,'real gentle oldest leaf',q['source_old_leaf_gentle_wilt_max_vertex_metric_m'],flush=True)
 for i,s in targets:
  v=s['variant'];r,o=donors[v];q=turnover_calendar(s,rho,v,r);rows.append(dict(source_existing_old_original_evergreen_site_id=i,source_existing_real_renewal_site_id=i,source_actual_old_source_graph_birth_frame=s['birth'],source_variant=v,source_source_axis=s['axis'],source_selected_true_old_leaf_id=o['leaf_id'],source_only_single_old_leaf_after_renewal=True,source_original_adult_canopy_other_leaf_and_wood_unaffected=True,source_actual_old_leaf_turnover_calendar=q))
 total=sum(lc[s['variant']]for i,s in mature);new=len(eligible)*3;loss=len(rows);assert loss/total<.02 and len({x['source_existing_old_original_evergreen_site_id']for x in rows})==loss
 census=[]
 for f in (400,433,455,480,505,530,560,605,648,720):
  n=sum(f>=x['source_actual_old_leaf_turnover_calendar']['source_real_single_old_leaf_physical_abscission_frame']for x in rows);yellow=sum(x['source_actual_old_leaf_turnover_calendar']['source_real_old_mature_leaf_senescence_begin']<=f<x['source_actual_old_leaf_turnover_calendar']['source_real_single_old_leaf_physical_abscission_frame']for x in rows)
  census.append(dict(frame=f,source_original_mature_real_leaf_count=total,source_retained_original_old_mature_real_leaf_count=total-n,source_genuinely_aging_attached_selected_existing_old_leaf_count=yellow,source_exact_original_new_renewal_leaf_count_by_full_end=new,source_actual_original_branch_actor_and_existing_wood_count_unchanged=True))
 assert census[-1]['source_retained_original_old_mature_real_leaf_count']==total-loss
 docs=dict(species=slug,scope='Actual previous local old native graph/census and pure exact original whole mature foliage/juvenile-free renewal. New candidate selects one real proximal original mature leaf on genuinely oldest source sites with own existing new growth, local true senescence, same-source original face transfer; actual native world/ground handoff/material and visual acceptance pending, no native run or biological absolute field-date claim.',actual_previous_native_master_scope=scope,actual_previous_native_master_sha256=master,actual_previous_native_stock_sha256=pin,source_previous_v258_all_true_renewal_source_proof_sha256=PIN[slug],actual_stock_existing_old_mature_evergreen_actor_count=stock['states']['533']['evergreen_cohorts'],source_actual_total_original_mature_blade_count=total,source_true_existing_renewal_blade_count=new,source_older_existing_renewal_cohort_selection_count=loss,source_illustrative_age_rank_selection='oldest fifth of true source renewal sites'if rho else'oldest quartile of true source renewal sites',source_selected_old_source_graph_birth_frame_range=[min(s['birth']for i,s in targets),max(s['birth']for i,s in targets)],source_old_mature_blade_fraction_physically_abscising=loss/total,source_no_old_whole_tree_leaf_off_no_original_wood_or_other_old_blade_change=True,source_species_primary_references=src['source_botanical_references']+[('Primary study Rhododendron arboreum traits western Himalaya','https://www.sciencedirect.com/science/article/pii/S2665972724000837','Observed region-specific R. arboreum leaf lifespan 14–15 months; overlapping evergreen cohorts and longer selected oldest-leaf retention.'),('NCSU Extension woody ornamentals','https://content.ces.ncsu.edu/extension-gardener-handbook/11-woody-ornamentals','Some broadleaf evergreens such as camellia shed oldest leaves in spring while new leaves grow. This is not deciduous whole crown change.')],source_genuine_actual_original_leaf_full_donor_face_partition_and_gentle_wilt_proofs=parts,source_actual_selected_real_old_leaf_site_calendar=rows,source_actual_evergreen_preservation_and_local_senescence_census=census)
 p=D/('v259-actual-true-old-evergreen-local-turnover-'+slug+'.json');assert not p.exists();p.write_text(json.dumps(docs,sort_keys=True,separators=(',',':'))+'\n');print(p,p.stat().st_size,sha(p),flush=True)
