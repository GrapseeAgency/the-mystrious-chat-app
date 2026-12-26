"""Actual old V24731 native young optical and source graph. Pure real juvenile developmental clock + original lower leaf retention source; no bpy.
"""
import sys,os,resource,ast,types,math,json,hashlib,statistics,collections
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;OLD=ROOT/'floral-pair-engine-v2.3-root-ribs';JUV=ROOT/'floral-v24-juvenile-persistence';V245=ROOT/'floral-v245-young-branch-anatomy-source';SRC=ROOT/'floral-v2421-apical-runtime-source';AUTHOR=ROOT/'floral-v24731-coupled-collar-age-source/author_v24731_candidate.py'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules and sha(Path(sys.executable))=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(155,155));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,16*1024**2))
assert sha(JUV/'source_only_juvenile_audit.py')=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60';p=JUV/'source_only_juvenile_audit.py';a=ast.parse(p.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef)and x.name=='Vec');mod=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(mod);scope={'math':math};exec(compile(mod,str(p),'exec'),scope);Vec=scope['Vec'];m=types.ModuleType('mathutils');m.Vector=Vec;sys.modules['mathutils']=m
for p in (OLD,JUV,V245,SRC,D,ROOT/'floral-v241-juvenile-surface-seats'):sys.path.insert(0,str(p))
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




from preserved_low_evergreen_calendar import mature_census,replacement_source,retained_real_old_leaf_plan
from juvenile_establishment_clock import old_age,new_frame,retime_linear_rows,juvenile_census,CLOCK
from juvenile_living_organs_v241 import split_donor,leaf_plan,wood_growth
from animation_plan import foliage_rows,pioneer_rows,scale_rows,visibility_rows,branch_rows
from apical_node_plan import plan_leader_nodes
from plant_graph import length_fraction,depth_fraction
slug='rhododendron-arboreum';base=ROOT/slug;P=base/'native-v24731-living-cambium-owner-clean-dual-dialect-composed-reopen/native-reopen-receipt.json';PH='fd8f869db020a71587b3509417a2a2be0e89414e87fb650ff1e648bcb5cac716';Q=base/'native-v24731-composed-local-whole-young-f0180/complete.json';F=Q.with_name('frame-0180.png');assert sha(P)==PH;stock=json.loads(P.read_text());optic=json.loads(Q.read_text());cfg,axes,sites=graph(slug);_,gp=encode_graph(cfg,axes,sites);assert gp==stock['complete_stored_graph_proof'] and optic['scene_sha256']==stock['sha256']=='8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d' and optic['original_local_stock_receipt_sha256']==PH and optic['scene_sha256']==stock['sha256'] and optic['outputs'][0]['sha256']==sha(F) and optic['source_frame']==180 and stock['states']['180']['evergreen_cohorts']==10
from statistics import median
oldlower=stock['v24_native_juvenile_persistence'];assert oldlower['persistent_lower_wood_count']==6 and oldlower['native_attached_leaf_count']==135==oldlower['native_fallen_leaf_count']
q=mature_census(sites);assert len(q)==stock['states']['365']['evergreen_cohorts']==2971;days=(1,36,58,85,110,140,180,205,220,263,300,335,365,407,533,720);states=juvenile_census(cfg,axes,days);assert abs(states[days.index(180)]['source_actual_old_trunk_height_m']-optic['composition']['actual_live_body_wood_bounds']['max_m'][2])<.01
# Real original same-source old lower leaf donors and chronological
# attached/fallen handoff geometry. Select no new or larger donor.
rows=[];groups=[];old_by={x['site_index']:x for x in oldlower['sites']}
for i,s in enumerate(sites):
 if not s.get('juvenile'):continue
 v=s['variant'];g,S=org.foliage_geo(True,cfg,v,M,False);wood,pieces=split_donor(g,org.Geo,M,True);assert len(pieces)==old_by[i]['actual_individual_leaf_count'] and s['birth']==old_by[i]['source_birth']
 repl,why=replacement_source(cfg,axes,sites,s,q);record=[]
 for j,leaf in enumerate(pieces):
  old=leaf_plan(s,leaf,j,len(pieces),S);new=retained_real_old_leaf_plan(s,leaf,j,len(pieces),S,repl);a=scale_rows(old['attached_scale']);b=scale_rows(new['attached_scale']);assert sample_curve(a,old['drop']-1)==1 and sample_curve(b,new['drop']-1)==1 and all(sample_curve(a,f)==sample_curve(b,f)for f in range(1,old['full']+1));assert new['drop']>=old['drop'] and new['start']==old['start'] and new['full']==old['full']
  item=dict(source_old_existing_juvenile_site=i,source_original_leaf=j,source_actual_old_metric_length_m=leaf.length_m,source_actual_old_metric_width_m=leaf.width_m,source_old_true_pivot_m=leaf.pivot,source_old_exact_original_leaf_geometry_sha256=hashlib.sha256(json.dumps([leaf.geo.v,leaf.geo.f,leaf.geo.mi],separators=(',',':')).encode()).hexdigest(),source_old_actual_drop=old['drop'],source_new_retained_true_drop=new['drop'],source_old_actual_birth=old['start'],source_new_true_birth=new['start'],source_actual_old_full=old['full'],source_actual_new_full=new['full'],source_actual_old_senescence=old['senesce'],source_actual_new_senescence=new['senesce'],source_new_display_frame_of_true_drop=new_frame(new['drop']),source_old_exact_attached_scale_rows=a,source_new_exact_attached_scale_rows=b,source_new_needs_actual_native_same_leaf_pose_and_ground_at_handoff=True);record.append(item);rows.append(item)
 groups.append(dict(source_old_existing_juvenile_site=i,source_actual_replacement=why,source_old_durable_wood_unchanged=True,source_actual_prior_wood_growth_keys=scale_rows(wood_growth(s)),source_actual_old_individual_leaves=len(record),source_actual_old_drop_minmax=[min(x['source_old_actual_drop']for x in record),max(x['source_old_actual_drop']for x in record)],source_new_true_drop_minmax=[min(x['source_new_retained_true_drop']for x in record),max(x['source_new_retained_true_drop']for x in record)]));print('site',i,'replacement',repl,'new remain until',groups[-1]['source_new_true_drop_minmax'],flush=True)
assert len(rows)==135;actual_old_at180=sum(sample_curve(x['source_old_exact_attached_scale_rows'],180)>.00001 for x in rows);assert actual_old_at180==optic['composition']['actual_native_visible_counts_by_type']['V24 attached juvenile leaf ']==52,(actual_old_at180,optic['composition']['actual_native_visible_counts_by_type'])
# Exact old original real apical leader nodes, trunk/pioneer and mature
# source clocks; new all same physical age, lower retained leaf cohorts
# separate. No source point position or root/body rescale.
nodes,_=plan_leader_nodes(cfg,axes,sites,slug);for_states=[]
for s in states:
 f=s['frame'];age=s['actual_old_source_age'];old=f;old_base=sum(sample_curve(x['source_old_exact_attached_scale_rows'],f)>.05 for x in rows);new_base=sum(sample_curve(x['source_new_exact_attached_scale_rows'],age)>.05 for x in rows);new_sub=sum(sample_curve(x['source_new_exact_attached_scale_rows'],age)>.45 for x in rows);old_c=sum(sample_curve(r,f)>.45 for i,x,r in q);new_c=sum(sample_curve(r,age)>.45 for i,x,r in q);prior_leaf=sum(sample_curve(scale_rows(n['attached_scale_rows']),f)>.45 for n in nodes);cur_leaf=sum(sample_curve(scale_rows(n['attached_scale_rows']),age)>.45 for n in nodes);new_hi=max((n['station']for n in nodes if sample_curve(scale_rows(n['attached_scale_rows']),age)>.05 and n['station']<=length_fraction(axes[0],age)),default=0.)
 s.update(source_old_actual_low_juvenile_leaves=old_base,source_new_clock_plus_retained_true_low_juvenile_leaves=new_base,source_new_substantial_low_juvenile_leaves=new_sub,source_old_actual_substantial_upper_mature_cohorts=old_c,source_new_same_age_substantial_upper_mature_cohorts=new_c,source_original_planned_main_leaf_count_substantial=prior_leaf,source_new_same_age_original_main_leaf_count_substantial=cur_leaf,source_new_current_tip_gap_to_highest_planned_true_leaf_m=max(0.,length_fraction(axes[0],age)-new_hi)*cfg['adult_height_m']);for_states.append(s)
assert for_states[days.index(180)]['source_new_same_age_trunk_height_m']<3 and for_states[days.index(180)]['source_new_clock_plus_retained_true_low_juvenile_leaves']>90 and all(x['source_new_same_age_trunk_height_m']==x['source_actual_old_trunk_height_m']for x in for_states if x['frame']>=365)
# Prove exact interpolation composition on actual representative old
# chronological wood and true lower leaf scalar tracks (not synthetic).
tracks=[]
for a in [axes[0],*axes[1:8],*[x for x in axes if x.order==1][:6]]:tracks.extend((s,False)for s in branch_rows(a))
for x in rows:tracks.extend(((x['source_new_exact_attached_scale_rows'],False),(visibility_rows(x['source_new_exact_attached_scale_rows']),True)))
worst=0;maximum_rows=0;checks=0
for old,const in tracks:
 n=retime_linear_rows(old,const);maximum_rows=max(maximum_rows,len(n));k=[f for f in (1,33.5,59,85,114.25,140.5,179.5,180,205.25,245,300.5,335,365,407,720)]
 if not const:
  for f in k:
   v=sample_curve(old,old_age(f));w=sample_curve(n,f);worst=max(worst,abs(v-w));checks+=1
 else:
  import bisect
  ox=[x for x,v in old];nx=[x for x,v in n]
  for f in k:
   v=old[max(0,bisect.bisect_right(ox,old_age(f))-1)][1];w=n[max(0,bisect.bisect_right(nx,f)-1)][1];assert v==w;checks+=1
assert worst<1e-10
slopes=[(y-x)/(j-i)for(i,x),(j,y)in zip(CLOCK,CLOCK[1:])];assert min(slopes)>.4 and max(slopes)<1.6 and all(old_age(f)==f for f in range(365,721))
D0=dict(scope='Actual previous exact Rhodo V24731 current f180 native optical failure, source 5.08m axial extension too early, actual52/135 juvenile leaf donors present while upper cohort just10. Distinct same physical development clock and true existing low evergreen retained through near actual crown replacement. No geometrical scaling, old adult root/body/season states exact, all true old source leaf identities, dimensions born same age. Native all-action physical pose retime, updated existing leaf actual world fall/ground and actual optical acceptance pending; no photometric exact shade claim.',actual_previous_source_master_sha256=optic['scene_sha256'],actual_previous_composed_stock_sha256=PH,actual_previous_native_optical_frame_receipt_sha256=sha(Q),actual_previous_native_optical_image_sha256=sha(F),source_actual_previous_graph_exact=gp,source_actual_old_native_attached_low_juvenile_count_f180=52,source_actual_old_all_true_low_juvenile_donor_count=135,source_actual_physical_same_age_source_piecewise_development_knots=CLOCK,source_actual_map_min_max_positive_rate=[min(slopes),max(slopes)],source_all_original_f365_plus_source_age_exact=True,source_actual_original_low_true_donors_geometry_and_seats_preserved=True,source_retained_low_evergreen_leaf_ownership_and_dates=rows,source_actual_low_shoot_replacement_source_groups=groups,source_actual_existing_true_older_wood_and_leaf_clock_census=for_states,source_exact_real_original_retimed_linear_and_constant_track_witness_count=checks,source_max_composed_same_age_linear_error=worst,source_max_new_real_action_keys_witness=maximum_rows,source_actual_full_native_shape_and_other_original_actions_remap_requires_separate_stock=True)
p=D/'v263-actual-rhodo-young-age-and-living-low-evergreen-source-proof.json';assert not p.exists();p.write_text(json.dumps(D0,sort_keys=True,separators=(',',':'))+'\n');print(p.name,p.stat().st_size,sha(p),flush=True)
