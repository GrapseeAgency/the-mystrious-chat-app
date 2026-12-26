"""Source-only deterministic actual V256/V2561 donor shapes and proven
local exit paths; exercise future world transport math on a synthetic
rigid owner matrix/uneven grade, clearly not actual native coordinates.
No native or bpy, no credentials, no visual claim.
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
from source_seed_shell_handoff import actual_local_seed_at,actual_source_seed_world_launch,physical_fall_pose,physical_pose_vertices,rotate,add,sub,mul,unit
STOCK={'camellia-japonica':('native-v248-living-shade-understory-clean-reopen','0a5f8b8918eb4de4fc619838e05c45f25d545ceefc44eeac672ca395150f7981','41e311496bd821c4c3242a96f7fdef67cf10d58d40f708b47c80360544dc0128','current actual V248 local native'), 'rhododendron-arboreum':('native-v246-cambial-union-growing-flower-clean-reopen','4eb8767457402052c84334144f8aa05f3fc8d327697fe1b4b2eccbaa226c805e','3ec935547ab83c2b77beb7930c777953c82e25b262a013a7a5cf919bd3bb2aaf','earlier actual V246 local native, NOT new pending V24731')}
# Use the real native author material index order, not arbitrary placeholders.
M={}
for q in ast.parse(AUTHOR.read_text()).body:
 if isinstance(q,ast.Expr)and isinstance(q.value,ast.Call)and isinstance(q.value.func,ast.Name)and q.value.func.id=='material':
  name=ast.literal_eval(q.value.args[0]);assert name not in M;M[name]=len(M)
assert {'rho_capsule','cam_capsule','capsule_suture','rho_pedicel','sepal'}<=set(M)
INNER_MAT=len(M)


t=ast.parse((D/'actual_native_seed_exit_transport.py').read_text());f=next(x for x in t.body if isinstance(x,ast.FunctionDef)and x.name=='true_fall_data');ns={'math':math,'need':lambda x,m:(_ for _ in ()).throw(RuntimeError(m))if not x else None,'unit':unit,'rotate':rotate,'smooth':lambda t:t*t*(3-2*t)};exec(compile(ast.fix_missing_locations(ast.Module(body=[f],type_ignores=[])),str(D/'actual_native_seed_exit_transport.py'),'exec'),ns)
BASE=ROOT/'floral-v2561-true-seed-release-corridor-source';PIN={'camellia-japonica':'626fb4da9c8151aee002e28570e30d1c7052f7ee7abb385f5c9055de4072dbea','rhododendron-arboreum':'5621e9ee5d960a148ae8f869253585334efc05cd6fac8529f73521ba21fc1b0f'}
def grade(x,y):return .007*math.sin(x*5.1)+.005*math.cos(y*3.83)
T=.3;C=.96;MATRIX=((C,0.,0.,.14),(0.,C*math.cos(T),-C*math.sin(T),-.27),(0.,C*math.sin(T),C*math.cos(T),1.65),(0.,0.,0.,1.))
allrows=[]
for slug in STOCK:
 rho=slug.startswith('rho');cfg,axes,sites=graph(slug);p=BASE/('v2561-source-swept-seed-exit-'+slug+'.json');assert sha(p)==PIN[slug];prev=json.loads(p.read_text());rows=[]
 # Each exact original donor variant, three actual representative real
 # seed IDs spanning real capsules. Local physical clearance already
 # proved for every individual donor by V256.1.
 for variant in range(8):
  shell,seeds,proof=complete_source_capsule(org,cfg,variant,rho,M,INNER_MAT)
  per=prev['source_variant_actual_true_local_metric_clearance_proofs'][variant]['source_seed_path_witnesses'];paths={(q['original_real_capsule_id'],q['source_locule_id'],q['source_seed_id']):[tuple(p)for p in q['source_true_seed_metric_swept_path_centers_m']]for q in per};keys=(0,len(seeds)//2,len(seeds)-1);w=[]
  for j in keys:
   seed=seeds[j];key=(seed.get('source_original_capsule_id',0),seed['source_locule_id'],seed['source_seed_id']);path=paths[key];assert max(math.dist(x,y)for x,y in zip(actual_local_seed_at(seed,path,0.),seed['source_seed_vertices']))<1e-10
   center,shape,world0=actual_source_seed_world_launch(seed,path,MATRIX);dur=36 if rho else 24
   d=ns['true_fall_data'](center,shape,dur,rho,j,143,grade,.012);err=0;clear=math.inf
   for q in range(2*dur+1):
    t=q/(2*dur);sn=math.sin(math.pi*t);a=d['angle']*t*t*(3-2*t)
    if rho:
     k=3.6;fall=(t-(1-math.exp(-k*t))/k)/(1-(1-math.exp(-k))/k)
    else:fall=t*t
    dv=d['delta'];wnd=d['wind'];C=(center[0]+dv[0]*t+wnd[0]*sn,center[1]+dv[1]*t+wnd[1]*sn,center[2]+dv[2]*fall+d['hump']*sn);ps=physical_pose_vertices(C,shape,d['axis'],a);g=min(x[2]-grade(x[0],x[1])for x in ps);clear=min(clear,g);assert g>=-1e-8
    if q==0:err=max(math.dist(x,y)for x,y in zip(ps,world0));assert err<1e-10
    if q==2*dur:assert abs(g)<1e-9
   w.append(dict(exact_original_seed_key=key,pure_synthetic_world_launch_exact_error_m=err,pure_synthetic_grade_half_frame_min_clearance_m=clear,actual_pure_trajectory_grade_safety_lift_m=d['hump']))
  # Genuine true old capsule's full open shapes tested with same
  # optimized ground ceiling path versus unoptimized, on synthetic
  # uneven test grade only. No actual native scene grade claim.
  center=(.14,-.27,1.65);shape=shell.open;axis=unit((.7,.31,.6));angle=1.4;land=(.23,-.37);end=[rotate(q,axis,angle)for q in shape];term=max(grade(land[0]+p[0],land[1]+p[1])-p[2]for p in end);rad=max(math.sqrt(sum(y*y for y in q))for q in shape);mx=0.
  for t in (0.,.18,.42,.65,.9,1.):
   a=physical_fall_pose(center,shape,t,land,grade,axis,angle,wind=(.013,-.019));b=physical_fall_pose(center,shape,t,land,grade,axis,angle,wind=(.013,-.019),terminal_z=term,actual_ground_ceiling=.012,shape_radius=rad);mx=max(mx,math.dist(a[0],b[0]));assert mx<1e-10 and a[1:]==b[1:]
  rows.append(dict(variant=variant,source_exact_original_seed_path_proof_sha256=PIN[slug],source_synthetic_actual_geometry_math_sample_seed_count=len(w),source_synthetic_seed_world_handoff_and_contact_math=w,source_shell_optimized_grade_queries_exact_same_as_unoptimized_synthetic_math=True,source_pure_shell_position_max_error_m=mx));print(slug,variant,'true donor mock math only',len(w),mx,flush=True)
 allrows.append(dict(species=slug,source_exact_actual_local_seed_geometry_proof_sha256=PIN[slug],rows=rows))
 p=D/('v2562-pure-source-world-transport-math-proof-'+slug+'.json');assert not p.exists();p.write_text(json.dumps(allrows[-1]|dict(scope='Pure math on exact source donor shapes and conservative local exit path with synthetic world owner/uneven grade. No actual native world handoff, source collision, physical render or final quality claim.'),sort_keys=True,separators=(',',':'))+'\n');print(p,p.stat().st_size,sha(p),flush=True)
