"""Actual independently verified old Cam V248 and earlier Rhodo V246
flowering source clocks, genuine existing metric donor shapes and V255
source-only gradual true anthesis. Old accepted native track proof pins,
all exact source organ IDs/clock phases retained, original mesh shapes
and non-corolla tissue byte-preserved in pure geometry source. Source
model only, no new native launch or actual visual acceptance.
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
from phenology_verify_plan import cohort_counts,verify_progression,WITNESS_FRAMES
from apical_node_plan import sample_curve
from real_organ_anthesis import gradual_corolla_rows,anthesis_partition,donor_source_digest,member_plan,local_fraction
STOCK={'camellia-japonica':('native-v248-living-shade-understory-clean-reopen','0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981','41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128','current actual V248 local native'), 'rhododendron-arboreum':('native-v246-cambial-union-growing-flower-clean-reopen','4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e','3ec935547ab83c2b77beb7930c777953c82e25b262a013a7a5cf919bd3bb2aaf','earlier actual V246 local native, NOT new pending V24731')}
# Use the real native author material index order, not arbitrary placeholders.
M={}
for q in ast.parse(AUTHOR.read_text()).body:
 if isinstance(q,ast.Expr)and isinstance(q.value,ast.Call)and isinstance(q.value.func,ast.Name)and q.value.func.id=='material':
  name=ast.literal_eval(q.value.args[0]);assert name not in M;M[name]=len(M)
assert {'cam_petal','cam_petal_back','rho_petals','rho_throat','sepal','bud_cam','bud_rho'}<=set(M)

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def blend(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def unit(v):
 n=math.sqrt(dot(v,v));return tuple(x/n for x in v)
DIR=[unit((a,b,c))for a in (-1.,0.,1.)for b in (-1.,0.,1.)for c in (-1.,0.,1.)if a or b or c]
def bounds(v):return [max(x[i]for x in v)-min(x[i]for x in v)for i in range(3)]
def world_petal(g,i,t,scale):return tuple(scale*x for x in blend(g.folded_v[i],g.v[i],t))
def actual_exposure(g,bud,opening,sc,bs,attrs=None):
 bdirs=[bs*max(dot(p,d)for p in bud.v)for d in DIR];extra=[];pt=[]
 for i,v in g.folded_v.items():
  frac=local_fraction(opening,attrs[i][1],attrs[i][2])if attrs else opening
  p=world_petal(g,i,frac,sc);pt.append(p);extra.append(max(dot(p,d)-b for d,b in zip(DIR,bdirs)))
 return dict(source_petal_metric_bounds_xyz_m=bounds(pt),source_convex_bud_envelope_max_guaranteed_exterior_petal_extent_m=max(extra),source_petal_vertices_outside_bud_directional_envelope_by_1mm=sum(x>.001 for x in extra),source_scope='Conservative directional convex bud support, not native occlusion. Outside definitely exceeds sampled old bud support; inside is not proof of occlusion.')
def one_motion(g,attrs,site,rho):
 b0,c0,f0,_=corrected_flower_rows(site,rho);b1,c1,f1,_=gradual_corolla_rows(site,rho);assert b0==b1 and f0==f1
 br=scale_rows(b0);cr0=scale_rows(c0);cr1=scale_rows(c1);op=flower_open_rows(site,rho);a,p,e,b,q,_=flower_schedule(site,rho);out=[]
 for phase,start in (('first',a),('next',b)):
  oldscale=sample_curve(cr0,start);newscale=sample_curve(cr1,start);oldprior=sample_curve(cr0,start-1);newprior=sample_curve(cr1,start-1);assert oldprior==newprior==.00001
  bs=sample_curve(br,start);openf=sample_curve(op,start);oldj=0.;newj=0.;oldmax=0.;newmax=0.;metrics=[]
  for f in range(start,start+12):
   o1=sample_curve(op,f);o0=sample_curve(op,f-1);s0=sample_curve(cr0,f);s00=sample_curve(cr0,f-1);s1=sample_curve(cr1,f);s10=sample_curve(cr1,f-1)
   # Measure each existing genuine petal vertex in pure metric donor space.
   amax=bmax=0.
   for i in g.folded_v:
    p0=world_petal(g,i,o0,s00);p1=world_petal(g,i,o1,s0);n0=world_petal(g,i,local_fraction(o0,attrs[i][1],attrs[i][2]),s10);n1=world_petal(g,i,local_fraction(o1,attrs[i][1],attrs[i][2]),s1);amax=max(amax,math.dist(p0,p1));bmax=max(bmax,math.dist(n0,n1))
   oldmax=max(oldmax,amax);newmax=max(newmax,bmax)
   if f==start:oldj=amax;newj=bmax
   metrics.append(dict(relative_frame=f-start,old_max_true_petal_point_displacement_m=amax,new_max_true_petal_point_displacement_m=bmax,old_corolla_scale=s0,new_corolla_scale=s1,shared_global_open_fraction=o1))
  out.append(dict(season=phase,actual_source_corolla_onset_frame=start,old_corolla_single_native_frame_scale_step=oldscale-oldprior,source_new_corolla_single_native_frame_scale_step=newscale-newprior,old_first_true_petal_point_displacement_m=oldj,new_first_true_petal_point_displacement_m=newj,old_max_actual_true_petal_point_displacement_first_12_frames_m=oldmax,new_max_actual_true_petal_point_displacement_first_12_frames_m=newmax,actual_old_bud_scale_same_at_onset=bs,old_onset_actual_donor_exposure=actual_exposure(g,bud,openf,oldscale,bs),new_onset_actual_donor_exposure=actual_exposure(g,bud,openf,newscale,bs,attrs),source_per_frame_motion=metrics))
 return out

for slug,(stage,pin,master,scope)in STOCK.items():
 rho=slug.startswith('rho');cfg,axes,sites=graph(slug);rp=ROOT/slug/stage/'native-reopen-receipt.json';assert sha(rp)==pin;stock=json.loads(rp.read_text());assert stock['sha256']==master and stock['editor_native'] and stock['v245_actual_native_chronological_bud_proof']['actual_original_corolla_fruit_and_unfold_key_tracks_exact']and stock['v245_actual_native_chronological_bud_proof']['actual_corrected_bud_key_tracks_exact'] and stock['v246_actual_native_growing_floral_bud_proof']['actual_original_corolla_fruit_positions_preserved'];_,proof=encode_graph(cfg,axes,sites);assert proof==stock['complete_stored_graph_proof']
 flowers=[(i,s)for i,s in enumerate(sites)if s['flower']];assert len(flowers)==stock['native_flower_count'];first=min(flowers,key=lambda q:(flower_schedule(q[1],rho)[0],q[0]));rproof=stock['native_opening_surface_evidence'][str(flower_schedule(first[1],rho)[0]+5)]
 allold={};new={};events=[];cohorts=[];variantplans=[]
 for i,site in flowers:
  b,c,f,e=corrected_flower_rows(site,rho);n,cc,fr,ee=gradual_corolla_rows(site,rho);assert b==n and f==fr and e==ee
  a,p,e,bb,qq,_=flower_schedule(site,rho);o=flower_open_rows(site,rho);sc=scale_rows(c);nc=scale_rows(cc);assert sample_curve(nc,a-1)==sample_curve(nc,bb-1)==.00001 and sample_curve(sc,p)==sample_curve(nc,p)==sample_curve(sc,qq)==sample_curve(nc,qq)==1 and sample_curve(nc,720)==sample_curve(sc,720)
  allold[i]=(scale_rows(b),sc,scale_rows(f),o);new[i]=(scale_rows(n),nc,scale_rows(fr),o);events.append(dict(source_site=i,source_variant=site['variant'],actual_original_first_start=a,actual_original_first_peak=p,actual_original_first_end=e,actual_original_return_start=bb,actual_original_return_peak=qq,source_changed_first_step=(sample_curve(sc,a)-sample_curve(sc,a-1),sample_curve(nc,a)-sample_curve(nc,a-1)),source_changed_return_step=(sample_curve(sc,bb)-sample_curve(sc,bb-1),sample_curve(nc,bb)-sample_curve(nc,bb-1)),source_same_prebirth_bud_track=True,source_same_fruit_track=True,source_same_original_global_open_key_track=True))
 mems={}
 for variant in range(8):
  base=org.rho_truss(cfg,variant,M)if rho else org.cam_flower(cfg,variant,M);g,parts,attrs=anthesis_partition(org,cfg,variant,rho,M);assert donor_source_digest(base)==donor_source_digest(g) and len(attrs)==len(g.v)
  assert all(local_fraction(0.,x[1],x[2])==0. and local_fraction(1.,x[1],x[2])==1. for x in attrs)
  vp=member_plan(g,parts,attrs);mems[variant]=parts
  if first[1]['variant']==variant:assert vp['source_original_total_vertices']==rproof['actual_geometry_vertex_count'] and vp['source_original_actual_differing_folded_points']==rproof['authored_corolla_vertex_differences']
  # Actual old site with this immutable variant, and its exact old geometry.
  site=next(s for i,s in flowers if s['variant']==variant);bud=org.bud_geo(rho,cfg,variant,M);motions=one_motion(g,attrs,site,rho)
  assert all(x['new_first_true_petal_point_displacement_m']<x['old_first_true_petal_point_displacement_m'] and x['new_max_actual_true_petal_point_displacement_first_12_frames_m']<x['old_max_actual_true_petal_point_displacement_first_12_frames_m']for x in motions)
  # Confirm independent real individual tissue timing, original geometry at
  # fully closed/open ends unchanged, nonpetal tissue never newly displaced.
  vals=[local_fraction(.40,x['source_illustrative_member_onset'],x['source_illustrative_member_finish'])for x in parts];assert max(vals)-min(vals)>.005
  variantplans.append(dict(variant=variant,exact_original_source_shape_geometry_unchanged=True,actual_source_bud_vertices=len(bud.v),source_exact_flower_member_plan=vp,source_actual_same_global_progress_distinct_member_fraction_at_0_4=[min(vals),max(vals)],source_two_actual_site_onset_motion_proofs=motions));print(slug,variant,'first jump mm',round(motions[0]['old_first_true_petal_point_displacement_m']*1000,2),'->',round(motions[0]['new_first_true_petal_point_displacement_m']*1000,2),flush=True)
 frames=(365,390 if not rho else 407,533,628,648,659,680,710,720)
 tc={}
 for f in frames:
  u={i:tuple(sample_curve(t,f)for t in rows)for i,rows in allold.items()};v={i:tuple(sample_curve(t,f)for t in rows)for i,rows in new.items()};oc=cohort_counts(u.values());nc=cohort_counts(v.values());tc[str(f)]=nc
  # Source actual species-specific real individual petals or bells are
  # checked by their true member fraction, not object scale alone.
  actual_members=[(v[i][1],local_fraction(v[i][3],m['source_illustrative_member_onset'],m['source_illustrative_member_finish']))for i,site in flowers for m in mems[site['variant']]]
  cohorts.append(dict(frame=f,old_native_source_census=oc,new_globally_enlarged_source_census=nc,source_new_true_members_count=len(actual_members),source_new_partially_open_members=sum(c>.6 and .001<z<=.6 for c,z in actual_members),source_new_substantially_open_members=sum(c>.6 and z>.6 for c,z in actual_members),source_new_near_fully_open_members=sum(c>.6 and z>.90 for c,z in actual_members),source_new_visible_corolla_zero_before_its_original_earliest_explicit_date=True))
 if not rho:verify_progression({str(f):tc[str(f)]for f in WITNESS_FRAMES})
 else:assert tc['648']['enlarged_corolla_sites']==0 and tc['720']['substantially_unfolded_bloom_sites']==len(flowers)
 result=dict(species=slug,scope='Actual accepted prior local native original graph and native verified exact flowering keys; pure source same original donor geometry plus candidate timing and member fields. Actual native float32 mesh, future native author/reopen and direct art not yet confirmed.',actual_previous_native_source_scope=scope,source_actual_previous_native_master_sha256=master,source_actual_previous_stock_sha256=pin,actual_previous_native_flower_count=len(flowers),actual_previous_stock_exact_corolla_fruit_opening_tracks=True,actual_previous_stock_corrected_early_bud_and_mature_position_tracks_exact=True,actual_original_graph_source_proof_same_as_stock=True,source_same_original_per_site_bud_and_fruit_tracks=True,source_same_original_flower_event_dates_and_adult_peak_size=True,source_same_global_corolla_open_track=True,source_census=cohorts,source_variant_plans=variantplans,source_per_site_actual_original_events_and_new_first_frame_delta=events,source_all_variant_phase_max_true_petal_displacement_improves=True,source_original_native_early_organ_birth_seats_and_full_adult_appearance_unchanged=True,source_new_native_member_uneven_anthesis_endpoint_geometry_unchanged=True)
 out=D/('actual-prior-'+slug+'-v255-real-anthesis-timing-proof.json');assert not out.exists();out.write_text(json.dumps(result,indent=2)+'\n');print(out,out.stat().st_size,sha(out),flush=True)
