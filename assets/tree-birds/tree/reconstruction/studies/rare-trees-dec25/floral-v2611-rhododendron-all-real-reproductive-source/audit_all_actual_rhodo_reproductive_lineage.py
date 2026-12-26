"""Pure actual prior exact native source reproductive tissue/ovary identities and genuine close-up dimensional body growth; no bpy or native. One selected species.
"""
import sys,os,resource,ast,types,math,json,hashlib,statistics,collections
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;OLD=ROOT/'floral-pair-engine-v2.3-root-ribs';JUV=ROOT/'floral-v24-juvenile-persistence';V245=ROOT/'floral-v245-young-branch-anatomy-source';SRC=ROOT/'floral-v2421-apical-runtime-source';AUTHOR=ROOT/'floral-v24731-coupled-collar-age-source/author_v24731_candidate.py'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules and sha(Path(sys.executable))=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(155,155));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,16*1024**2))
assert sha(JUV/'source_only_juvenile_audit.py')=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60';p=JUV/'source_only_juvenile_audit.py';a=ast.parse(p.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef)and x.name=='Vec');mod=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(mod);scope={'math':math};exec(compile(mod,str(p),'exec'),scope);Vec=scope['Vec'];m=types.ModuleType('mathutils');m.Vector=Vec;sys.modules['mathutils']=m
for p in (OLD,JUV,V245,SRC,D,ROOT/'floral-v260-rhododendron-real-ovary-lineage-source',ROOT/'floral-v255-real-species-anthesis-continuity-source',ROOT/'floral-v257-true-floral-abscission-source',ROOT/'floral-v261-reproductive-organ-identity-source'):sys.path.insert(0,str(p))
import organs_traced as org
from plant_graph import graph
from graph_text_codec import encode_graph
from animation_plan import flower_schedule,scale_rows,flower_open_rows
from chronological_flower_bud_source import corrected_flower_rows
from apical_node_plan import sample_curve
sys.path.insert(0,str(ROOT/'floral-v256-true-species-fruit-dehiscence-source'));from species_capsule_dehiscence import complete_source_capsule
sys.path.insert(0,str(ROOT/'floral-v2561-true-seed-release-corridor-source'));from physical_seed_corridor import prepare_shell,choose_path
# Use the real native author material index order, not arbitrary placeholders.
M={}
for q in ast.parse(AUTHOR.read_text()).body:
 if isinstance(q,ast.Expr)and isinstance(q.value,ast.Call)and isinstance(q.value.func,ast.Name)and q.value.func.id=='material':
  name=ast.literal_eval(q.value.args[0]);assert name not in M;M[name]=len(M)
assert {'rho_capsule','cam_capsule','capsule_suture','rho_pedicel','sepal'}<=set(M)
INNER_MAT=len(M)



from reproductive_tissue import capture_reproductive,need
from true_ovary_body import ovary_donor_models,body_source_witness,corrected_anthesis_style,true_anthesis_ovary
from reproductive_lifecycle_calendar import cohort
from species_capsule_dehiscence import sub,mul,dot,norm
from real_organ_anthesis import donor_source_digest
from statistics import mean
V255=ROOT/'floral-v255-real-species-anthesis-continuity-source';V257=ROOT/'floral-v257-true-floral-abscission-source';V260=ROOT/'floral-v260-rhododendron-real-ovary-lineage-source'
STOCK={'camellia-japonica':('native-v248-living-shade-understory-clean-reopen','0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981','41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128'), 'rhododendron-arboreum':('native-v24731-living-cambium-owner-clean-dual-dialect-composed-reopen','fd8f869db020a71587b3509417a2a2be0e89414e87fb650ff1e648bcb5cac716','8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d')}
if len(sys.argv)!=2 or sys.argv[1]!='rhododendron-arboreum':raise SystemExit('one exact Rhodo completed real lineage source species')
slug=sys.argv[1];rho=slug.startswith('rho');stage,prev,master=STOCK[slug];p=ROOT/slug/stage/'native-reopen-receipt.json';assert sha(p)==prev;rr=json.loads(p.read_text());cfg,axes,sites=graph(slug);_,proof=encode_graph(cfg,axes,sites);assert proof==rr['complete_stored_graph_proof']and rr['editor_native']and rr['sha256']==master and rr['v245_actual_native_chronological_bud_proof']['actual_original_corolla_fruit_and_unfold_key_tracks_exact']and rr['v246_actual_native_growing_floral_bud_proof']['actual_original_corolla_fruit_positions_preserved']
ref=V255/f'actual-prior-{slug}-v255-real-anthesis-timing-proof.json';prior=json.loads(ref.read_text());p257=V257/f'v257-actual-prior-true-corolla-handoff-{slug}.json';pr257=json.loads(p257.read_text());oldrows=[(i,s)for i,s in enumerate(sites)if s['flower']];oldfruit=[i for i,s in oldrows if s['phase']<.32];assert len(oldrows)==rr['native_flower_count']==(524 if rho else 559) and len(oldfruit)==rr['states']['533']['fruit']==(175 if rho else 170)
V2601=ROOT/'floral-v2601-rhododendron-continuous-exact-interval-source';cp=V2601/'v2601-rhododendron-all-eight-true-ovary-continuous-source-closure.json';assert sha(cp)=='13026a4d171c2c0332800f3f59f0aecedd8aac2a14b4fb6a973682885ebc0cf6';source_completed=json.loads(cp.read_text());assert source_completed['source_true_variant_count']==8 and source_completed['source_actual_old_true_fruit_sites']==175 and source_completed['source_actual_continuous_pairs']==288 and source_completed['source_real_seed_donors']==1080
completed_maps={}
for v in range(8):
 q=next(p for p in source_completed['files']if p['path']==f'v2601-actual-source-ovary-continuous-variant-{v:02d}.json');p=V2601/q['path'];assert sha(p)==q['sha256'];doc=json.loads(p.read_text());assert doc['variant']==v and len(doc['source_actual_true_continuous_neighbor_proof'])==36 and len(doc['source_fully_open_neighbor_and_persistent_original_stalk_clearance_seeds'])==135;mapping={a['source_actual_original_flower_member']:a['source_old_capsule_id']for a in doc['source_true_fixed_ovary_lineage_records']};assert len(mapping)==9;completed_maps[v]=mapping
BOTANY=[('Flora of China, Rhododendron (genus)','https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=128386','Stamens inserted at corolla base; style persistent; dry septicidal capsule. Individual male tissue belongs to true old bell rather than persistent fruit support.'),('Kew Science, Plants of the World Online, Rhododendron','https://powo.science.kew.org/taxon/urn:lsid:ipni.org:names:327085-2/general-information','Persistent calyx. Superior ovary and basal corolla stamen insertion. Do not duplicate old fruit stalk/calyx.'),('Flora of China, Rhododendron arboreum','https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200016337','Species ovary conoid, 4–6 mm long, pale tomentose; individual ten unequal stamens. New actual source geometry located at genuine old flower ovary base.')] if rho else [('Hong Kong Herbarium, Camellia japonica','https://www.herbarium.gov.hk/sc/hk-plant-database/plant-detail/index.html?oID=7155&pType=species','Ovoid glabrous superior 2.5mm diameter, 3 locules. Numerous stamens fused at base to petals. Model old exact source male faces leave with one corolla.'),('Flora of China, Camellia japonica','https://efloras.org/florataxon.aspx?flora_id=2&taxon_id=200014034','Outer bract groups and larger inner sepals; inner sepals persist to young fruit. Ovoid ovary. Source compressed timings are illustrative, no universal field calendar claim.')]
variants=[];calendar=[];authored_groups=0
for v in range(8):
 mapping=completed_maps[v]
 g,T,d,C=capture_reproductive(org,cfg,v,rho,M);assert d==prior['source_variant_plans'][v]['source_exact_flower_member_plan']['source_exact_original_donor_geometry_digest'];models,fn=ovary_donor_models(org,cfg,v,rho,M);assert len(T)==len(models)==(19 if rho else 1);variants0=[]
 for j,(t,m)in enumerate(zip(T,models)):
  if j in mapping:m=fn(j,mapping[j])
  assert math.dist(t['source_actual_true_ovary_base'],m['source_existing_true_flower_pedicel_base'])<1e-12
  w=body_source_witness(m,rho);st=corrected_anthesis_style(g,t,m,rho);actual,_=true_anthesis_ovary(m,rho);Z=m['source_true_ovary_style_axis'];base=m['source_existing_true_flower_pedicel_base'];H=max(dot(sub(x,base),Z)for x in actual);rad=max(norm(sub(sub(x,base),mul(Z,dot(sub(x,base),Z))))for x in actual);pids=set(i for x in t['source_old_corolla_faces']for i in g.f[x]);near=[]
  for i in pids:
   x=sub(g.v[i],base);a=dot(x,Z)
   if -.001<=a<=H+.001:near.append(norm(sub(x,mul(Z,a))))
  assert near and min(near)>rad*.95,'actual small central ovarian body radius unexpectedly pierces old basal petal zone';w['source_actual_central_ovary_radial_extent_m']=rad;w['source_actual_near_basal_petals_min_radial_distance_m']=min(near)
  variants0.append(dict(member=j,source_new_anthesis_ovary_real_previous_outer_capsule_topology_and_growth=w,source_true_actual_original_style_contact_geometry_correction=st,source_actual_mature_capsule_body_variant_model_prior_id=m['prior_capsule'],source_true_v2601_continuous_actual_selected_identity=bool(j in mapping),source_true_original_face_ownership_digest=hashlib.sha256(json.dumps(t,sort_keys=True,separators=(',',':')).encode()).hexdigest(),source_actual_original_tissue_face_counts={k:len(t[k])for k in ('source_old_corolla_faces','source_real_male_stamen_faces','source_true_style_and_stigma_faces','source_true_calyx_faces','source_true_pedicel_faces')}))
  authored_groups+=1
 variants.append(dict(variant=v,source_exact_original_flower_geometry_digest=d,**C,source_actual_new_candidate_ovary_member_models=variants0));print(slug,v,'real organs',len(T),'old actual orphan-rho male-source faces',C['source_previous_v257_rhododendron_male_faces_misclassified_as_persistent_count'],flush=True)
 # Full Cam all existing site calendar. Rhodo actual 9 selected exact
 # source contact candidate only variant0; other variant's complete
 # geometry/tissue proof retained, not a false fruit-lineage approval.
 pieces=[dict(source_original_face_ids=x['source_old_corolla_faces'])for x in T]
 for i,s in oldrows:
  if s['variant']!=v:continue
  selected=sorted(mapping)if i in oldfruit else []
  c=cohort(s,rho,v,pieces,T,selected);assert len(c)==len(T) and sum(x['source_was_original_v256_fruiting_member']for x in c)==(len(mapping)if i in oldfruit else 0)
  row=dict(source_exact_old_site=i,source_existing_variant=v,source_original_support_axis=s['axis'],source_actual_same_old_first_season_member_tissue_count=len(c),source_real_drop_and_retention_calendar=c);calendar.append(row)
  # Keep only source reference digests for large calendar. Actual
  # reproducible full member functions retained and exact old site.
  row.pop('source_real_drop_and_retention_calendar');row['source_exact_calendar_all_organ_rows_sha256']=hashlib.sha256(json.dumps(c,sort_keys=True,separators=(',',':')).encode()).hexdigest();row['source_actual_member_census']={'male_drop_minmax':[min(x['source_actual_corolla_and_male_tissue_same_real_drop_frame']for x in c),max(x['source_actual_corolla_and_male_tissue_same_real_drop_frame']for x in c)],'calyx_detach_minmax':[min(x['source_actual_persistent_calyx_detach_frame']for x in c),max(x['source_actual_persistent_calyx_detach_frame']for x in c)],'real_fruiting_members':sum(x['source_was_original_v256_fruiting_member']for x in c)}
expected_cal=len(oldrows);assert len(calendar)==expected_cal and authored_groups==(152 if rho else 8)
record=dict(species=slug,scope='Actual exact accepted local previous native master and original native-source donor identities. Genuine source missing superior ovary body and correction of actual retained male tissue/true style physical seat; actual pure geometry + illustrative site phenology. Rhodo full calendar uses actual V260.1 all-eight continuous true ovary lineage and local seed clearance source. All original 175 actual fruiting cohorts included. Native world collision/visual pending. No native or visual acceptance.',source_actual_previous_native_master_sha256=master,source_actual_previous_native_stock_sha256=prev,source_exact_old_actual_flower_site_count=len(oldrows),source_exact_old_actual_fruit_site_count=len(oldfruit),source_true_actual_all_8_original_donor_tissue_ownership_checked=True,source_real_new_candidate_ovary_leaf_bud_clock_only_unchanged=True,source_actual_all_members_ovary_geometry_count=authored_groups,source_actual_original_uniform_native_orphan_male_tissue_faces_per_variant=[x['source_previous_v257_rhododendron_male_faces_misclassified_as_persistent_count']for x in variants],source_actual_mature_outer_body_same_original_capsule_coordinates=True,source_source_botany_references=BOTANY,source_actual_true_site_calendar_census=len(calendar),source_actual_v2601_continuous_source_closure_sha256=sha(cp),source_actual_all_previous_fruiting_site_calendar_source_proved_not_native_count=sum(x['source_actual_member_census']['real_fruiting_members']>0 for x in calendar),source_actual_all_variant_geometry_and_tissue_witnesses=variants,source_actual_site_reproductive_calendar_source_witness=calendar,source_native_future_complete_same_tissue_ownership_world_motion_and_shader_required=True)
out=D/f'v2611-actual-all-real-reproductive-identity-{slug}.json';assert not out.exists();out.write_text(json.dumps(record,sort_keys=True,separators=(',',':'))+'\n');print(out.name,out.stat().st_size,sha(out),flush=True)
