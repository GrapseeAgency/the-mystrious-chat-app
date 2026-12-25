"""Independent conservative finite-organ source proof for existing native
visible f140/f180/f205 exterior reach gate. The real native donor geometry
and exact existing opening/wind/scale curves remain unchanged. The largest
per-species candidate source depth from actual stored local geometry is
subtracted from all samples. The wind displacement bound uses the whole
leaf vertex radius and sum of absolute angular changes; no pixel or native
acceptance claim. No bpy, native launch, or opaque operations.
"""
import ast,pathlib,sys,types,math,json,hashlib
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parent
JUV=ROOT/'floral-v24-juvenile-persistence';p=JUV/'source_only_juvenile_audit.py'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(p)=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60'
a=ast.parse(p.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef) and x.name=='Vec');m=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(m);scope={'math':math};exec(compile(m,str(p),'exec'),scope);Vec=scope['Vec'];M=types.ModuleType('mathutils');M.Vector=Vec;sys.modules['mathutils']=M
for x in ('floral-pair-engine-v2.3-root-ribs','floral-v24-juvenile-persistence','floral-v241-juvenile-surface-seats','floral-v2421-apical-runtime-source'):sys.path.insert(0,str(ROOT/x))
from plant_graph import graph
from animation_plan import scale_rows
from apical_node_plan import sample_curve
from apical_native_organs import make_leaf_donor
def sample_tuple(rows,f):return tuple(sample_curve([(g,v[k])for g,v in rows],f)for k in range(3))
mat=('twig_rho','twig_cam','vein_rho','vein_cam','rho_under','cam_under','leaf_new','leaf_dark','leaf_green','leaf_deep','leaf_vein_shadow','sepal');M={x:i for i,x in enumerate(mat)}
paths=[ROOT/'floral-v2421-camellia-native-ledger-readonly/actual-apical-native-ledger-comparison/actual-native-apical-ledger-canonical.json',ROOT/'floral-v2421-same-bundled-python-ledger-proof/same-runtime-readable-proof/rhododendron-expected-same-runtime-pure-ledger-canonical.json']
pro=ROOT/'floral-v244-apical-evaluated-skin-source/actual-cage-vs-stock-limit-local-physical-proof.json'
assert sha(pro)=='75f483a765e4f98d586fa7fc2bf85fc9d9bbd7e867227e8dc80aca4691a9f558'
depths={v['species']:v['maximum_new_candidate_local_depth_m']for v in json.loads(pro.read_text())['species']}
result=[]
for p in paths:
 d=json.loads(p.read_text());slug=d['species'];cfg,axes,sites=graph(slug);rho=slug.startswith('rho');maxdepth=math.ceil(depths[slug]*10**8)/10**8;rs=[]
 for n in d['active_nodes']:
  i=n['id'];start=n['emergence_frame'];drop=n['abscission_frame'];g=make_leaf_donor(cfg,rho,n,M);frames=sorted({1,start,drop-1,drop,720,*range(start,drop,8)});wind=[]
  for f in frames:
   env=max(0.,min(1.,(f-start)/6,(drop-f)/8))if start<f<drop else 0.
   wind.append((f,(.014*env*math.sin(f*.11+i*1.7),.025*env*math.sin(f*.14+i*2.1),.012*env*math.cos(f*.1+i*.9))))
  for f in (140,180,205):
   k=sample_curve(scale_rows(n['attached_scale_rows']),f)
   if k<=.05:continue
   t=sample_curve(n['attached_pitch_rows'],f);delta=sample_tuple(wind,f);mx=max(math.cos(t)*v[0]+math.sin(t)*v[2] for v in g.v);r=max(math.sqrt(sum(x*x for x in v))for v in g.v)
   lo=k*(mx-r*sum(abs(x)for x in delta))-maxdepth
   rs.append(dict(candidate_exterior_projection_lower_bound_m=lo,node_id=i,frame=f,source_scale=k,real_donor_outward_peak_m=mx,source_pitch_wind_delta_rad=delta))
 assert all(x['candidate_exterior_projection_lower_bound_m']>.0025 for x in rs)
 rs.sort(key=lambda x:x['candidate_exterior_projection_lower_bound_m'])
 result.append(dict(species=slug,source_apical_ledger_sha256=sha(p),actual_candidate_source_conservative_max_depth_m=maxdepth,unchanged_actual_source_finite_leaf_gate_samples=len(rs),lowest_guard_exterior_projection_lower_bound_m=rs[0]['candidate_exterior_projection_lower_bound_m'],worst_five_samples=rs[:5]))
assert 'bpy'not in sys.modules
print(json.dumps(dict(scope='Conservative pure finite-organ source prediction for original strict gate f140/f180/f205. Not actual stock native candidate result or photographic proof.',source_calibrated_local_geometry_proof_sha256=sha(pro),species=result),indent=2))
