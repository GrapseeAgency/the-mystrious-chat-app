"""Exact prior native local adult follicle/site census pins and source
renewal actors, actual leaf/petiole/midrib geometry, physically fixed same
old twig socket, real old donor topology, source controlled leaf opening.
No native actual author/reopen/art pass or mature old leafy canopy loss.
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
from fixed_seat_renewal_leaf import real_prior_leaf_seats,corrected_full_renewal_vertices,old_native_source_seat_at_scale,local_triangle_shape_witness
STOCK={'camellia-japonica':('native-v248-living-shade-understory-clean-reopen','0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981','41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128','current actual V248 local native'), 'rhododendron-arboreum':('native-v246-cambial-union-growing-flower-clean-reopen','4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e','3ec935547ab83c2b77beb7930c777953c82e25b262a013a7a5cf919bd3bb2aaf','earlier actual V246 local native, NOT new pending V24731')}
# Use the real native author material index order, not arbitrary placeholders.
M={}
for q in ast.parse(AUTHOR.read_text()).body:
 if isinstance(q,ast.Expr)and isinstance(q.value,ast.Call)and isinstance(q.value.func,ast.Name)and q.value.func.id=='material':
  name=ast.literal_eval(q.value.args[0]);assert name not in M;M[name]=len(M)
assert {'cam_petal','cam_petal_back','rho_petals','rho_throat','sepal','bud_cam','bud_rho'}<=set(M)


import statistics
from animation_plan import foliage_rows,renewal_rows
from fixed_seat_renewal_leaf import leaf_visibility_and_maturity,local_progress,avg,dig
BOTANY={
 'camellia-japonica':[('North Carolina State Extension Camellia japonica','https://plants.ces.ncsu.edu/plants/camellia-japonica/','True evergreen woody small tree, fresh growth after flowers; preserve existing old foliage and new leaf stage.'),('NCSU Extension woody ornamentals','https://content.ces.ncsu.edu/extension-gardener-handbook/11-woody-ornamentals','Camellia may shed oldest leaves in spring with new growth; not deciduous. Do not turn full crown bare.'),('RHS species Camellia japonica','https://www.rhs.org.uk/plants/2845/camellia-japonica/details','Adult leathery oval/glossy leaves; genuine exact old source blade shape preserved.')],
 'rhododendron-arboreum':[('Primary study Singh et al., Heliyon 2023','https://pmc.ncbi.nlm.nih.gov/articles/PMC10238909/','Actual region-specific R. arboreum leaf flush during spring through summer, four developmental stages, young lighter leaves vs older dark and altered hairy underside. Illustrative compressive calendar, no universal months claim.'),('World Flora Online Rhododendron arboreum','https://www.worldfloraonline.org/taxon/wfo-0001229495','Leathery broadleaf evergreen oblong-lanceolate/oblanceolate, underside indumentum and actual persistent old foliage; exact original mature donor shape and own existing material source.')]}
for slug,(stage,pin,master,scope)in STOCK.items():
 rho=slug.startswith('rho');cfg,axes,sites=graph(slug);rp=ROOT/slug/stage/'native-reopen-receipt.json';assert sha(rp)==pin;stock=json.loads(rp.read_text());assert stock['sha256']==master and stock['editor_native'];_,proof=encode_graph(cfg,axes,sites);assert proof==stock['complete_stored_graph_proof']
 mature=[(i,s)for i,s in enumerate(sites)if not s.get('juvenile',False) and not s.get('interim',False)]
 target=[(i,s)for i,s in mature if s['phase']<.42]
 assert len(mature)==stock['states']['533']['evergreen_cohorts'];var=[];src={};siteproof=[];drift=[];mature_mat=set()
 for v in range(8):
  m,n,leaves=real_prior_leaf_seats(org,cfg,v,rho,M);assert n.leaf_count==3
  q=local_triangle_shape_witness(n,leaves,rho,v);z=[]
  for leaf in leaves:
   j=leaf['j'];r=leaf['source_original_actual_leaf_range'];o=leaf['source_true_fixed_petiole_base_m'];vi=r['first_vertex'];seat=leaf['source_existing_mature_twig_conservative_inscribed_radius_m'];w=[]
   # Choose exact same original mature physical donor tissue color by
   # nearest genuine pre-existing central leaf along matching twig.
   donor=min(m.leaf_ranges,key=lambda x:math.dist(x['pivot'],o));mindex=next(m.mi[i]for i in range(donor['first_face'],donor['last_face'])if m.mi[i]in {M['leaf_dark'],M['leaf_green'],M['leaf_deep']});mname=next(k for k,q0 in M.items()if q0==mindex);mature_mat.add(mname)
   for t in (.015,.10,.16,.40,.68,.93,1.):
    vv=corrected_full_renewal_vertices(n,leaves,t,rho,v);center=avg(vv[vi:vi+6]);old=old_native_source_seat_at_scale(leaf,t);err=math.dist(center,o);d=math.dist(old,o);cap=max(math.hypot(p[0]-o[0],p[1]-o[1])for p in vv[vi:vi+6]);assert err<1e-10 and cap<seat
    w.append(dict(original_native_cohort_growth_fraction=t,source_new_independent_leaf_growth_fraction=local_progress(t,j,v,rho),source_new_actual_petiole_base_center_error_m=err,source_old_global_scale_petiole_anchor_displacement_m=d,source_new_actual_base_ring_radial_extent_m=cap,source_actual_parent_inscribed_radius_m=seat))
   z.append(dict(leaf,source_future_genuine_mature_leaf_material_name=mname,source_actual_original_leaf_new_material_name='leaf_new',source_leaf_pose_witnesses=w))
  assert corrected_full_renewal_vertices(n,leaves,1.,rho,v)==n.v
  src[v]=leaves;var.append(dict(variant=v,source_exact_original_old_mature_twig_and_leaf_donor_geometry_sha256=dig([m.v,m.f,m.mi]),source_exact_original_renewal_donor_geometry_sha256=dig([n.v,n.f,n.mi]),source_actual_same_renewal_leaf_count=3,source_full_old_renewal_mesh_topology_material_and_mature_positions_exact=True,source_actual_existing_seat_and_physical_growth_proofs=z,source_actual_intermediate_triangle_and_positive_orientation_witnesses=q));print(slug,v,'three real fixed seats',max(x['source_leaf_pose_witnesses'][0]['source_old_global_scale_petiole_anchor_displacement_m']for x in z),flush=True)
 for i,s in target:
  n=src[s['variant']];rows=scale_rows(renewal_rows(s,rho));a=next(f for f,x in rows if x>.00001);full=next(f for f,x in rows if x>=1.);oldmature=scale_rows(foliage_rows(s));assert sample_curve(oldmature,a)==1. and sample_curve(oldmature,full)==1.
  # Each actual old original renewal actor still exactly one; its three
  # leaf points extend from fixed real adult twig rather than moving
  # through the entire shoot as old object scale grows.
  parts=[leaf_visibility_and_maturity(s,rho,s['variant'],j)for j in n];assert len(parts)==3
  drift+= [math.dist(j['source_true_fixed_petiole_base_m'],old_native_source_seat_at_scale(j,sample_curve(rows,a)))for j in n]
  siteproof.append(dict(source_original_renewal_actor='New flush %04d'%i,source_site_id=i,source_source_axis=s['axis'],source_exact_variant=s['variant'],source_existing_mature_evergreen_actor_scale_already_full_at_first_renewal=True,source_existing_renewal_site_original_scale_key_digest=dig(rows),source_true_fixed_seat_individual_leaf_dates=parts))
 assert len(target)>0 and len(mature)>len(target)
 result=dict(species=slug,scope='Actual previous independently reopened local source graph and adult evergreen actor census; pure source reconstructs exact old original spring renewal donor and old object-scale schedule. Actual future native renewal actor mesh/FCurve/seat world displacement, material and optics must be verified. No native launch or completion claim.',actual_previous_local_native_stock_scope=scope,actual_previous_local_master_sha256=master,actual_previous_native_stock_sha256=pin,actual_stock_original_mature_evergreen_census=stock['states']['533']['evergreen_cohorts'],source_full_original_adult_graph_and_old_mature_evergreen_count_match_native_stock=True,source_original_actual_renewal_actor_sites=len(siteproof),source_original_actual_real_renewal_leaf_count=len(siteproof)*3,source_old_renewal_first_visible_native_source_seat_sliding_median_m=statistics.median(drift),source_old_renewal_first_visible_native_source_seat_sliding_max_m=max(drift),source_candidate_true_fixed_seat_max_error_m=max(w['source_new_actual_petiole_base_center_error_m']for p in var for leaf in p['source_actual_existing_seat_and_physical_growth_proofs']for w in leaf['source_leaf_pose_witnesses']),source_all_exact_old_mature_renewal_leaf_donor_faces_material_ids_and_positions_unchanged=True,source_original_adult_evergreen_canopy_actors_untouched=True,source_original_existing_renewal_site_calendar_same=True,source_existing_true_new_leaf_age_mature_target_materials=sorted(mature_mat),source_botanical_references=BOTANY[slug],source_true_eight_variant_existing_renewal_donor_fixed_seats=var,source_exact_every_real_existing_renewal_site_new_independent_leaf_clock=siteproof)
 p=D/('v258-true-fixed-evergreen-renewal-source-proof-'+slug+'.json');assert not p.exists();p.write_text(json.dumps(result,sort_keys=True,separators=(',',':'))+'\n');print(p,p.stat().st_size,sha(p),flush=True)
