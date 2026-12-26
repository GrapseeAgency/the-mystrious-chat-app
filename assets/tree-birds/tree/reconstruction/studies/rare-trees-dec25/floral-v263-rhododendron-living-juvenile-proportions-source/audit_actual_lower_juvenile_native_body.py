"""Actual local previous native SDNA physical source body of new real lower Rhodo leaf insertion candidate. No native Blender/bpy.
"""
import sys,os,resource,ast,types,math,json,hashlib,statistics,collections
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;OLD=ROOT/'floral-pair-engine-v2.3-root-ribs';JUV=ROOT/'floral-v24-juvenile-persistence';V245=ROOT/'floral-v245-young-branch-anatomy-source';SRC=ROOT/'floral-v2421-apical-runtime-source';AUTHOR=ROOT/'floral-v24731-coupled-collar-age-source/author_v24731_candidate.py'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert len(os.sched_getaffinity(0))==1 and 'bpy'not in sys.modules and sha(Path(sys.executable))=='8cdd0a850fb71c7d83e8c8748651f7175ab9af85167ca5c08d0f0acac1ca7d85'
resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(155,155));resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_FSIZE,(16*1024**2,16*1024**2))
assert sha(JUV/'source_only_juvenile_audit.py')=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60';p=JUV/'source_only_juvenile_audit.py';a=ast.parse(p.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef)and x.name=='Vec');mod=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(mod);scope={'math':math};exec(compile(mod,str(p),'exec'),scope);Vec=scope['Vec'];m=types.ModuleType('mathutils');m.Vector=Vec;sys.modules['mathutils']=m
for p in (OLD,JUV,V245,SRC,D,ROOT/'floral-v241-juvenile-surface-seats',ROOT/'floral-v243-branch-flush-bark-source',ROOT/'floral-v246-mature-cambial-union-source',ROOT/'floral-v24731-coupled-collar-age-source',ROOT/'floral-v244-integrated-physical-candidate',ROOT/'floral-v244-apical-evaluated-skin-source'):sys.path.insert(0,str(p))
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





from sealed_cambial_skin_v246 import SealedSkinV246
from juvenile_early_fixed_leaf_nodes import planned_early_nodes
from limit_apical_seats import LimitSubdivision
from limit_support_track import actual_limit_tracks
from subdivided_apical_seats import ray_quad
from plant_graph import length_fraction
from juvenile_establishment_clock import old_age,new_frame
from animation_plan import scale_rows
from apical_native_organs_v244 import make_leaf_donor
import read_current_v2441_cambial_keys as read
slug='rhododendron-arboreum';P=ROOT/slug/'native-v24731-living-cambium-owner-clean-dual-dialect-composed-reopen/native-reopen-receipt.json';Q=ROOT/slug/'native-v24731-composed-local-whole-young-f0180/complete.json';assert sha(P)=='fd8f869db020a71587b3509417a2a2be0e89414e87fb650ff1e648bcb5cac716';r=json.loads(P.read_text());o=json.loads(Q.read_text());assert r['sha256']==o['scene_sha256']=='8915716d147a68f3860437f54f823e1d7f5904ecb45470811eb5743293695f4d'
read.SPECS[slug]=('native-v24731-living-cambium-owner-clean','Rhododendron-Arboreum-Crimson-Corymb-v2.4.7.3.1-Living-Cambium-Owner-Continuity.blend',r['sha256'],42952580)
cfg,axes,sites=graph(slug);_,gp=encode_graph(cfg,axes,sites);assert gp==r['complete_stored_graph_proof'];skin=SealedSkinV246(cfg,axes,slug);nodes,omitted,isolated=planned_early_nodes(cfg,axes,sites,skin,slug);print('actual source candidate new coherent lower nodes',len(nodes),'omitted',len(omitted),flush=True)
raw=read.CambialKeys(slug);assert raw.faces==tuple(skin.faces) and raw.vertex_count==len(skin.descriptors)==34265;cc=LimitSubdivision(raw.faces,nodes);coords=raw.subset(cc.indices);kf=sorted(coords);assert len(kf)==56;tracks,proof=actual_limit_tracks(raw.faces,nodes,axes,kf,coords);print('actual local raw native body vertices',raw.vertex_count,'source support rows',sum(len(t)for t in tracks.values()),flush=True)
from bisect import bisect_left,bisect_right
def at_track(row,f):
 fs=[a for a,v in row];i=max(0,min(len(row)-2,bisect_right(fs,f)-1));(a,x),(b,y)=row[i:i+2];t=(f-a)/(b-a);return tuple(u+(v-u)*t for u,v in zip(x,y))
def shape_at(f):
 a=kf[bisect_right(kf,f)-1];b=kf[bisect_left(kf,f)];t=(f-a)/(b-a)if a!=b else 0.
 class S:
  def __getitem__(self,j):return tuple(x+(y-x)*t for x,y in zip(coords[a][j],coords[b][j]))
 return S()
rows=[];bad=[];total_checks=0
for n in nodes:
 nid=n['id'];start=n['emergence_frame'];drop=n['abscission_frame'];tr=tracks[nid];assert n['station']<=length_fraction(axes[0],start);d=make_leaf_donor(cfg,True,n,M);R=n['actual_radial_direction'];S=scale_rows(n['attached_scale_rows']);needq=tuple(tr[0][1]);p0=cc.plan[nid];checks=[];min_depth=1.;min_ext=1.
 # Every actual visible integer frame plus key half transitions and
 # exact new target display age f140/f180. Body geometry read from
 # actual previously verified native KeyBlocks, not approximation.
 dates=sorted(set(range(start,drop+1))|{start+.5,start+2.5,drop-.5,old_age(140),old_age(180)});w=sorted({1,start,drop-1,drop,720,*range(start,drop,8)});wind=[(x,(.014*max(0.,min(1.,(x-start)/6,(drop-x)/8))*math.sin(x*.11+nid*1.7),.025*max(0.,min(1.,(x-start)/6,(drop-x)/8))*math.sin(x*.14+nid*2.1),.012*max(0.,min(1.,(x-start)/6,(drop-x)/8))*math.cos(x*.10+nid*.9)))for x in w]
 for f in dates:
  if f<start or f>drop:continue
  q=at_track(tr,f);shape=shape_at(f);_,near,_,_,_=p0;quads=[v for j in near for v in cc.evaluate_patch(j,shape)];depth=[]
  for diag in (0,1):
   hit=[x for qq in quads for x in ray_quad(q,R,qq,diag)if -.038-1e-9<=x<=.04+1e-9];depth.append(max(hit)if hit else None)
  total_checks+=1
  if not all(v is not None and .0001<=v<=.018 for v in depth):bad.append((nid,f,'actual true old body ray inset',depth));continue
  md=min(depth);min_depth=min(min_depth,md);scale=sample_curve(S,f);out=None
  if scale>.05:
   pitch=sample_curve(n['attached_pitch_rows'],f);dv=tuple(sample_curve([(x,q[j])for x,q in wind],f)for j in range(3));mx=max(math.cos(pitch)*v[0]+math.sin(pitch)*v[2]for v in d.v);rad=max(math.sqrt(sum(y*y for y in v))for v in d.v);out=scale*(mx-rad*sum(abs(x)for x in dv))-max(depth);min_ext=min(min_ext,out)
   if out<=.0025:bad.append((nid,f,'actual real donor exterior under conservative wind',out))
  if f in {start,start+.5,n['substantial_frame'],n['full_frame'],drop,old_age(140),old_age(180)}:checks.append(dict(source_old_age_frame=f,actual_prior_native_body_physical_bark_depths_m=depth,conservative_new_true_leaf_exterior_m=out,actual_source_new_leaf_support_m=q))
 rows.append(dict(source_true_fixed_new_node=n,actual_previous_native_body_support_tracks=tr,actual_previous_native_body_true_limit_support_proof=proof[nid],actual_new_finite_true_leaf_donor_sha256=hashlib.sha256(json.dumps([d.v,d.f,d.mi],separators=(',',':')).encode()).hexdigest(),actual_new_true_leaf_source_min_physical_inset_m=min_depth,actual_new_true_leaf_source_min_exposed_extent_m=min_ext,actual_previous_native_body_source_physical_witnesses=checks));print('node',nid,'inset',min_depth,'exterior',min_ext,flush=True)
if bad:raise RuntimeError('actual new source support/finite physical gate failures '+str(bad[:30]))
# Earlier existing V242 plan count starts above .26. Actual new fixed
# node true source visibility in growing leader at both demanded ages.
new_census=[]
for f in (36,58,85,110,140,180,205):
 age=old_age(f);front=length_fraction(axes[0],age);leaf=[n for n in nodes if n['station']<=front and sample_curve(scale_rows(n['attached_scale_rows']),age)>.05];hi=max((n['station']for n in leaf),default=None);new_census.append(dict(display_frame=f,source_real_old_age=age,actual_true_new_fixed_leaf_count=len(leaf),source_new_actual_lower_leader_highest_real_leaf_gap_m=(front-hi)*skin.paths[0].length if hi is not None else None))
o=dict(scope='Actual earlier verified native V24731 local body source, exact native raw geometry/control topology and actual same body KeyBlocks physical smooth-limit source seat tracks. Additive candidate 20 true lower leader nodes in earlier actual bare interval; no moved tip proxy, old mature/branch/root/native source untouched. Source real finite leaf geometric projection and true existing physical seat gates passed; actual future independent native actor, visual and source ground handoff needed.',source_exact_actual_prior_native_body_sha256=raw.digest,source_exact_actual_prior_composed_stock_sha256=sha(P),source_exact_original_native_control_mesh_vertices=raw.vertex_count,source_exact_original_native_control_mesh_faces=raw.face_count,source_exact_original_native_body_keys=len(kf),source_true_real_new_fixed_juvenile_node_count=len(nodes),source_new_real_omitted_for_physical_source_collar_or_incomplete_group=omitted+isolated,source_actual_old_bare_earliest_leader_source_station_cutoff=.26,source_actual_new_candidate_node_source_physical_comparisons=total_checks,source_new_true_candidate_physical_native_body_witnesses=rows,source_candidate_true_juvenile_leaf_census=new_census,source_new_future_native_independent_actual_actor_handoff_and_ground_required=True)
p=D/'v2631-actual-rhodo-lower-true-juvenile-native-body-source-proof.json';assert not p.exists();p.write_text(json.dumps(o,sort_keys=True,separators=(',',':'))+'\n');print(p.name,p.stat().st_size,sha(p),flush=True)
