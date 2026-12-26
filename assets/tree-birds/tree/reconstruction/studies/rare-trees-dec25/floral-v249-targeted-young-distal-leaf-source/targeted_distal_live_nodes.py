"""Future selective source-only V249 young leaf emergence plan, not
an applied revision: use exact actual source distal gap census at f180
from rejected Cam/Rhodo young art and unchanged verified old graph.
Cam alternate leaves, Rhodo distinct locally clustered terminal shoots.
No generic foliage fill, fixed donor stations (never following tip), no
new wood or adult crown/clock changes. True current V24731 juvenile wood
radius source must already support the leaf; no new tissue inflation.
A full same-runtime native-limit support and genuine finite leaf physical
witness is required before any candidate could be authored.
"""
import math,random,collections
from plant_graph import length_fraction,depth_fraction,reach_frame
from animation_plan import scale_rows
from apical_node_plan import sample_curve,GOLDEN
from terminal_branch_leaf_nodes import branch_face_lookup,mapped_node
from coupled_collar_age_skin_v24731 import source_age_radius
WITNESS=180
def local_physical_clock(a,path,u,slug,rank):
 rho=slug.startswith('rho');reached=reach_frame(a,u)
 # Conservative current V24731 age-specific uninflated radius: the coupled
 # taper/junction envelope can only increase this nontrunk local baseline.
 # Real finite native limit seat still MUST be independently measured before
 # author. Do not modify original body point geometry for these new leaves.
 start=next((f for f in range(reached+1,min(WITNESS+1,a.end+8)) if source_age_radius(a,path,u,f,slug)>=.00078),None)
 if start is None:return None
 if rho:start+=rank%2
 if start>WITNESS:return None
 full=start+(16 if rho else 14);sub=start+(6 if rho else 5);drop=max(full+45,a.end+50,312+(a.id*11+rank*7)%23)
 if drop>=350:return None
 return dict(reach_frame=reached,emergence_frame=start,substantial_frame=sub,full_frame=full,senescence_frame=drop-16,abscission_frame=drop,attached_scale_rows=[(1,.00001),(start-1,.00001),(start,.10),(start+3,.36),(sub,.68),(full,1.),(drop-1,1.),(drop,.00001),(720,.00001)],attached_pitch_rows=[(1,-.74 if rho else -.65),(start,-.74 if rho else -.65),(start+3,-.50 if rho else -.42),(sub,-.16),(full,0.),(720,0.)],source_at_first_opening_conservative_current_age_radius_m=source_age_radius(a,path,u,start,slug))

def plan_targeted_live_nodes(cfg,axes,sites,skin,slug,exact_census,prior_nodes):
 rho=slug.startswith('rho');frame=next(q for q in exact_census['frames']if q['frame']==WITNESS)
 targets=frame['source_largest_conservative_distal_bare_arcs'];ids={q['axis_id']for q in targets};assert len(ids)==frame['source_distinct_major_exposed_tip_count']
 actual_sites=collections.defaultdict(list)
 for s in sites:actual_sites[s['axis']].append(s['station'])
 for n in prior_nodes:actual_sites[n['source_axis']].append(n['station'])
 lookup=branch_face_lookup(skin,ids);out=[];audit=[];omitted=[]
 for d in targets:
  aid=d['axis_id'];a=axes[aid];L=skin.paths[aid].length;path=skin.paths[aid];tip=d['source_tip_station'];last=d['source_last_potential_leaf_or_descendant_station'];base_stations=sorted(actual_sites[aid]);rng=random.Random(cfg['seed']+aid*3943+24917)
  assert a.order in (1,2) and a.kind=='wood' and abs(length_fraction(a,WITNESS)-tip)<1e-12 and abs(L*(tip-last)-d['source_distal_unsupported_by_existing_leaf_arc_m'])<1e-10
  # Distinct fixed real locations within earlier exposed growing tissue,
  # sources from measured current uncovered arc, not positions placed at
  # render-frame branches or independently animated in free air.
  count=3 if rho else 1;minimum_spacing=.035 if rho else .044;options=[]
  for ci,fraction in enumerate((.26,.36,.46,.56,.66,.76)):
   center=last+(tip-last)*fraction;width=.028+.010*rng.random() if rho else 0.
   ns=[];az0=rng.random()*math.tau
   for rank in range(count):
    offset=0. if count==1 else (rank/(count-1)-.5)*width/L;u=center+offset
    if not last+.005/L<u<tip-.008/L or min((abs(v-u)*L for v in base_stations),default=1.)<minimum_spacing:continue
    t=local_physical_clock(a,path,u,slug,rank)
    if t is None:continue
    if t['source_at_first_opening_conservative_current_age_radius_m']<.00078:continue
    # Genuine calibrated leaf size from prior same species donor intervals.
    Lf=rng.uniform(.076,.119)if rho else rng.uniform(.055,.089)
    W=min(.044,Lf*rng.uniform(.29,.34))if rho else min(.057,Lf*rng.uniform(.44,.55))
    pet=rng.uniform(.010,.019)if rho else rng.uniform(.005,.009)
    n=dict(id=aid*200+ci*5+rank,source_axis=aid,station=u,arc_length_m=u*L,original_leader_pioneer_site=None,flush_group=ci,rank_within_flush=rank,nodes_in_group=count,desired_azimuth_rad=(az0+rank*GOLDEN)%math.tau,leaf_length_m=Lf,leaf_width_m=W,petiole_length_m=pet,adult_leaf_tilt=rng.uniform(-.50,.23)if rho else rng.uniform(-.18,.52),**t)
    # Existing exact V246 sealed/current V24731 identical topology; true
    # intact source triangle only, never artificial donor or floating root.
    n=mapped_node(skin,lookup,a,n)
    if n is None:continue
    n['source_at_f180_scale']=sample_curve(scale_rows(n['attached_scale_rows']),WITNESS)
    if n['source_at_f180_scale']<=.05:continue
    ns.append(n)
   if len(ns)>=count:options.append(ns)
  # Rhodo one authentic compact terminal developing group, Cam one or two
  # genuine alternate leaf nodes separated by real internode spacing.
  selected=[]
  for index in range(1 if rho else 2):
   ranked=[]
   for g in options:
    if any(abs(n['station']-q['station'])*L<.065 for n in g for q in selected):continue
    far=max(n['station']for n in g);improve=(far-last)*L
    if improve<=.015:continue
    # Maximum genuine distal support but favor living emergence already
    # substantially under way, not a just-visible artificial token tip.
    score=improve*(.60+.40*sum(n['source_at_f180_scale']for n in g)/len(g))
    ranked.append((score,far,g))
   if not ranked:break
   _,_,g=max(ranked,key=lambda q:q[:2]);options.remove(g);selected.extend(g)
  if not selected:
   omitted.append(dict(axis=aid,reason='No complete directly seated candidate on naturally reached sufficiently thick current-age tissue at f180; existing source left intact.'));continue
  far=max(n['station']for n in selected);newgap=(tip-far)*L
  audit.append(dict(source_axis=aid,original_conservative_f180_bare_gap_m=d['source_distal_unsupported_by_existing_leaf_arc_m'],proposed_conservative_f180_remaining_bare_gap_m=newgap,proposed_fixed_early_leaf_count=len(selected),true_actual_native_surface_support_not_yet_verified=True))
  out.extend(selected)
 out.sort(key=lambda n:(n['source_axis'],n['station']))
 for i,n in enumerate(out):n['id']=20000+i
 assert len({(n['source_axis'],n['station'])for n in out})==len(out) and len(out)<=len(ids)*(3 if rho else 2)
 return dict(species=slug,actual_source_census_frame=WITNESS,source_original_graph_body_and_clock_retained=True,source_original_no_extra_wood_or_adult_organs=True,source_exact_prior_v245_fixed_nodes_not_modified=True,source_targets=sorted(ids),source_candidate_distinct_fixed_leaf_nodes=out,source_gap_potential_improvement_witnesses=audit,source_omitted_physically_unseatable_candidates=omitted,future_actual_full_native_limit_support_and_finite_donor_gate_required=True,scope='Proposed native-free fixed living leaf station map on exact former V246/V24731 common unmodified source topology; not applied, no native source/render or production acceptance.')
