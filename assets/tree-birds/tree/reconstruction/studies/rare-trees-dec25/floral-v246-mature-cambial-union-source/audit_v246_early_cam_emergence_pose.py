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
sys.path.insert(0,str(ROOT/'floral-v244-apical-evaluated-skin-source'));sys.path.insert(0,str(ROOT/'floral-v244-integrated-physical-candidate'))
from apical_native_organs_v244 import make_leaf_donor
def sample_tuple(rows,f):return tuple(sample_curve([(g,v[k])for g,v in rows],f)for k in range(3))
mat=('twig_rho','twig_cam','vein_rho','vein_cam','rho_under','cam_under','leaf_new','leaf_dark','leaf_green','leaf_deep','leaf_vein_shadow','sepal');M={x:i for i,x in enumerate(mat)}
proof=ROOT/'floral-v246-mature-cambial-union-source/v246-actual-body-support-recalibration-proof.json'
assert sha(proof)=='9dcbd554514d16f7043aaad42e4041948d4d86b9d5aaa4aa4c636691222ca01a'
d=json.loads(proof.read_text())['species'][0]
p=ROOT/'floral-v2421-camellia-native-ledger-readonly/actual-apical-native-ledger-comparison/actual-native-apical-ledger-canonical.json'
assert sha(p)=='1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644';doc=json.loads(p.read_text())
cfg,axes,sites=graph('camellia-japonica')
bad={x[0]for x in d['source_predicted_failures']};assert bad=={1,25,40}
def newrows(n,pitch):
 start=n['emergence_frame']
 return [(f,pitch if f in (1,start)else max(v,pitch)if f==start+3 else v)for f,v in n['attached_pitch_rows']]
def exterior(n,g,row,pitch_rows):
 f=row['frame'];sc=sample_curve(scale_rows(n['attached_scale_rows']),f)
 if sc<=.05:return None
 start=n['emergence_frame'];drop=n['abscission_frame'];frames=sorted({1,start,drop-1,drop,720,*range(start,drop,8)});wind=[]
 for q in frames:
  e=max(0.,min(1.,(q-start)/6,(drop-q)/8))if start<q<drop else 0.
  wind.append((q,(.014*e*math.sin(q*.11+n['id']*1.7),.025*e*math.sin(q*.14+n['id']*2.1),.012*e*math.cos(q*.1+n['id']*.9))))
 t=sample_curve(pitch_rows,f);delta=sample_tuple(wind,f);mx=max(math.cos(t)*v[0]+math.sin(t)*v[2]for v in g.v);r=max(math.sqrt(sum(x*x for x in v))for v in g.v)
 return sc*(mx-r*sum(abs(x)for x in delta))-max(row['candidate_local_depths_m'])
results=[]
for n in doc['active_nodes']:
 if n['id']not in bad:continue
 row=next(x for x in d['source_node_comparison_and_physics']if x['id']==n['id'])
 real=make_leaf_donor(cfg,False,n,M);old_pitch=n['attached_pitch_rows'][0][1]
 # smallest outward first-opening adjustment retaining normal progressive
 # opening and exact original larger-leaf source pose. Source target
 # 2.65mm at every real visible physical witness (0.15mm margin).
 found=None
 for k in range(0,130):
  t=round(old_pitch+.005*k,3)
  if t>-.24:break
  rows=newrows(n,t);v=[exterior(n,real,q,rows)for q in row['source_recalibrated_physical_witnesses']];v=[x for x in v if x is not None]
  if min(v)>.00265:found=t;break
 assert found is not None
 rows=newrows(n,found)
 witnesses=[dict(frame=q['frame'],old_bound_m=exterior(n,real,q,n['attached_pitch_rows']),new_donor_exterior_bound_m=exterior(n,real,q,rows))for q in row['source_recalibrated_physical_witnesses']]
 results.append(dict(node=n['id'],old_initial_pitch_rad=old_pitch,new_initial_pitch_rad=found,old_pitch_rows=n['attached_pitch_rows'],new_pitch_rows=rows,same_original_real_donor_node_scale_and_all_clock=True,physical_inset_gate_unchanged=True,real_physical_witnesses=witnesses))
d=dict(scope='Actual body shape-bound V246 source real finite Cam leaf opening only, preserves original node dimensions, source growth and abscission/scale clocks. All other leaf nodes unchanged. No native launch.',species='camellia-japonica',source_actual_body_recalibration_proof_sha256=sha(proof),results=results)
q=D/'v246-early-cam-emergence-pose-source-proof.json';q.write_text(json.dumps(d,indent=2)+'\n');print([(x['node'],x['old_initial_pitch_rad'],x['new_initial_pitch_rad'],min(a['new_donor_exterior_bound_m']for a in x['real_physical_witnesses']if a['new_donor_exterior_bound_m'] is not None))for x in results]);print(q.stat().st_size,sha(q))
