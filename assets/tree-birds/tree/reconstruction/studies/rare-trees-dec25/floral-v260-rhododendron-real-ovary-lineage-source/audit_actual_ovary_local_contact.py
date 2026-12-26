"""Pure same bundled Python actual previous native graph and exact source
real flowering pedicel to corresponding fruit lineage, independent bounded
variant proof. Not native/optics or full film. One variant per run.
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
sys.path.insert(0,str(ROOT/'floral-v2561-true-seed-release-corridor-source'));from physical_seed_corridor import prepare_shell,choose_path
from rhododendron_true_fruit_lineage import true_lineage
# Use the real native author material index order, not arbitrary placeholders.
M={}
for q in ast.parse(AUTHOR.read_text()).body:
 if isinstance(q,ast.Expr)and isinstance(q.value,ast.Call)and isinstance(q.value.func,ast.Name)and q.value.func.id=='material':
  name=ast.literal_eval(q.value.args[0]);assert name not in M;M[name]=len(M)
assert {'rho_capsule','cam_capsule','capsule_suture','rho_pedicel','sepal'}<=set(M)
INNER_MAT=len(M)


from rhododendron_true_fruit_lineage import source_transform,grow_fixed_pod_positions,dig,need,sub,add,mul,norm
from continuous_capsule_neighbors import local_adjust_real_crowded_valves,continuous_neighbor_proof,true_persistent_flower_support_triangles,scan_frame
from physical_seed_corridor import clearance
from species_capsule_dehiscence import intermediate_rigid_valve_witness
V255=ROOT/'floral-v255-real-species-anthesis-continuity-source';V256=ROOT/'floral-v256-true-species-fruit-dehiscence-source';V2561=ROOT/'floral-v2561-true-seed-release-corridor-source';sys.path.insert(0,str(V255));from real_organ_anthesis import donor_source_digest
P=ROOT/'rhododendron-arboreum/native-v24731-living-cambium-owner-clean-dual-dialect-composed-reopen/native-reopen-receipt.json';PH='fd8f869db020a71587b3509417a2a2be0e89414e87fb650ff1e648bcb5cac716';PG=P.with_name('guard-receipt.json');PGH='357b8d5523d2417773dd07b08251b20facde8cd5a08bee7b288e0f9f572c9c15';MASTER='8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d'
slug='rhododendron-arboreum';cfg,axes,sites=graph(slug);assert sha(P)==PH and sha(PG)==PGH
old=json.loads(P.read_text());guard=json.loads(PG.read_text());assert old['sha256']==MASTER and old['editor_native'] and guard['actual_full_original_physical_assertion_coverage'] and guard['full_single_native_process_claim']is False and guard['actual_core_original_guard_predicates_observed_pass'] and guard['actual_core_original_supervisor_exact_numeric_metrics_missing']
_,graph_proof=encode_graph(cfg,axes,sites);assert graph_proof==old['complete_stored_graph_proof'] and old['v245_actual_native_chronological_bud_proof']['actual_original_corolla_fruit_and_unfold_key_tracks_exact'] and old['v246_actual_native_growing_floral_bud_proof']['actual_original_corolla_fruit_positions_preserved']
fruit=[(i,s)for i,s in enumerate(sites)if s['flower'] and s['phase']<.32];assert len(fruit)==175==old['states']['533']['fruit'];assert len([s for s in sites if s['flower']])==524==old['native_flower_count']
reference=V255/'actual-prior-rhododendron-arboreum-v255-real-anthesis-timing-proof.json';prior=V256/'actual-prior-rhododendron-arboreum-v256-true-capsule-dehiscence-proof.json';corr=V2561/'v2561-source-swept-seed-exit-rhododendron-arboreum.json'
ref=json.loads(reference.read_text());pv=json.loads(prior.read_text());pc=json.loads(corr.read_text());assert len(ref['source_variant_plans'])==len(pv['source_true_per_variant_capsule_topology_and_seed_physics'])==len(pc['source_variant_actual_true_local_metric_clearance_proofs'])==8
if len(sys.argv)!=2 or int(sys.argv[1])not in range(8):raise SystemExit('exact one source variant 0..7 only')
v=int(sys.argv[1]);out=D/f'v260-actual-source-local-contact-only-variant-{v:02d}.json';assert not out.exists()
fl,b,o,c,pold,m,seed,seats,mp,sep,err,score,ids=true_lineage(org,cfg,v,M,INNER_MAT);assert donor_source_digest(fl)==ref['source_variant_plans'][v]['source_exact_flower_member_plan']['source_exact_original_donor_geometry_digest'];assert len(seed)==135 and len(seats)==9 and len(m.valve_hinges)==45 and all(x['source_certified_closed_convex_hull_separation_lower_bound_m']>0 for x in sep)
print(v,'old exact true old flower donor and same 175-site source roster, original unrelated pod displacement range mm',tuple(round(x*1000,3)for x in (min(math.dist(c[k]['old_base'],b[j]['true_ovary_base'])for k,j in mp.items()),max(math.dist(c[k]['old_base'],b[j]['true_ovary_base'])for k,j in mp.items()))),flush=True)
# Hold previous exact capsule body vertex and all original true floral
# support faces, not generic recreated stalk. Only old unrelated fruit
# pedicel body is removed. Preserve all original exterior source IDs
# except those unrelated duplicated pedicels.
removed=set(i for x in c for i in range(x['ped']['f0'],x['ped']['f1']));assert set(pold.original_face_to_new)-set(m.original_face_to_new)==removed
adj=local_adjust_real_crowded_valves(m,ids,b,mp);print(v,'local exact real neighbor contacting valve correction',len(adj['source_actual_local_crowded_valve_correction_events']),flush=True)

# Genuine local data only. Earlier bounded continuous proof ran out
# of time; this source explicitly does not claim all-time clearance.
record=dict(species=slug,variant=v,scope='Exact previous V24731 local actual graph and original donor; true original selected ovary seats with correction of measured local neighbor valve source contacts at fractions0,.25,.5,.75,1. Continuous neighbor/seed proof HELD, no native or world/optics claim.',source_actual_previous_master_sha256=MASTER,source_actual_previous_composed_stock_sha256=PH,source_actual_previous_composed_stock_guard_sha256=PGH,source_exact_actual_original_flower_donor_sha256=donor_source_digest(fl),source_actual_original_true_fruit_site_ids=[i for i,s in fruit],source_actual_ovary_lineage_records=seats,source_previous_unrelated_nine_fruit_pedicel_faces_removed=sorted(removed),source_closed_body_true_source_metric_edge_max_error_m=err,source_old_unrelated_original_pod_base_distances_m=[math.dist(c[k]['old_base'],b[j]['true_ovary_base'])for k,j in mp.items()],source_closed_true_pod_separation_all_actual_pairs=sep,source_actual_local_valve_contact_correction=adj,source_continuous_neighbor_and_seed_proof_certified=False,source_exact_new_actual_local_candidate_geometry_sha256=dig([m.v,m.open,m.faces,m.mi,m.source_vertices,m.source_faces,m.valve_id,m.valve_hinges,seed]))
out.write_text(json.dumps(record,sort_keys=True,separators=(',',':'))+'\n');print('SEALED_LOCAL_CONTACT_ONLY',out.name,out.stat().st_size,sha(out),flush=True)
