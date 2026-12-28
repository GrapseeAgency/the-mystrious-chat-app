"""New Rhodo compact native candidate bridge to independent qualified source.
Recompute exact ordinary source-double tip/leaf equations and hashes, then
require actual native world array error <=1um, preserving source 3um gap
margin. No claim of native equality before actual guarded execution.
"""
import ast,hashlib,json,struct,types,math
from pathlib import Path
import numpy as np
from floral_ap3_rhodo_dec28_qualified_artist_candidate import compose_grade_and_tips,apply_existing_leaf,QUALIFIED_LEAVES
D=Path(__file__).resolve().parent
PROOF=D/'floral-ap3-rhodo-native-order-composed-source-proof.json'
PROOF_SHA='f5b854bc5fde177bd1b5a822609fb634d0aeea80d59df45ee371b6a98b4c9368'
ORGAN_SHA='44847b84c143e6d3a0ef01118e4a80dd732290ce6b9ed07475a9a7cd802cf847'
PRED_SHA='788cae8cc7fb9f2ad5558f30df645189d0e4108126ebf2507bf322424d2da2e7'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def phash(v):return hashlib.sha256(b''.join(struct.pack('<fff',*x)for x in v)).hexdigest()
def fhash(v):return hashlib.sha256(json.dumps(v,separators=(',',':')).encode()).hexdigest()
def exact_expected(engine,skin,raw,tracks,sites,M,basal):
 assert sha(PROOF)==PROOF_SHA and skin.slug=='rhododendron-arboreum'
 q=json.loads(PROOF.read_text());assert q['pass_composed'] and not q['native_or_continuous_acceptance']
 source=engine/'organs.py';assert sha(source)==ORGAN_SHA
 s=source.read_text();assert s.count('from mathutils import Vector')==1
 organ=types.ModuleType('dec28_ordinary_independent_rhodo_geometry')
 exec(compile(s.replace('from mathutils import Vector','from floral_ap3_source_vector_double_dec28 import Vector'),str(source)+' independent ordinary source geometry','exec'),organ.__dict__)
 pred=D/'audit_floral_ap3_rhodo_supported_tip_and_leaf_dec28.py';assert sha(pred)==PRED_SHA
 names={'qt_mul','qt_normal','quat_xyz','matrix','rotation'};tree=ast.parse(pred.read_text());nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in names];assert {n.name for n in nodes}==names
 from animation_plan import wind_bin,wind_samples,evaluated_scalar_rows
 from juvenile_artist_camera import source_rows
 ns=dict(np=np,math=math,wind_bin=wind_bin,wind_samples=wind_samples,evaluated_scalar_rows=evaluated_scalar_rows)
 # Correct actual Blender world semantics: delta rotation pre-multiplies base.
 # The old source predicted the failed native-vs-source error within 26.4nm.
 # Requalified both triangles and all visible donor contacts at this order.
 rot=next(n for n in nodes if n.name=='rotation')
 code=ast.unparse(rot);assert code.count('matrix(host) @ matrix(wind)')==1
 nodes=[ast.parse(code.replace('matrix(host) @ matrix(wind)','matrix(wind) @ matrix(host)')).body[0]if n.name=='rotation'else n for n in nodes]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),str(pred)+' exact corrected independent source transform functions','exec'),ns)
 candidate,tips=compose_grade_and_tips(skin,raw,115,basal,organ,M)
 expected={'tip-'+str(i):dict(points=t['points'],faces=t['faces'])for i,t in tips.items()}
 for i in QUALIFIED_LEAVES:
  s=sites[i];k,rows,w,hidden=source_rows(s);assert k=='upper' and not hidden
  g=organ.juvenile_upper_leaf_geo(True,skin.cfg,s['variant'],M)
  apply_existing_leaf(g,i,s['variant'],115)
  off=dict(tracks[i])[115]if i in tracks else (0.,0.,0.)
  loc=np.asarray(s['point'])+np.asarray(off)
  world=w*np.asarray(g.v)@ns['rotation'](s,s['real_leaf_azimuth']).T+loc
  expected['leaf-'+str(i)]=dict(points=world,faces=g.f)
 byname={o['name']:o for o in q['actual_compound_actor_geometry']}
 for name,d in expected.items():
  r=byname[name]
  assert len(d['points'])==r['vertex_count'] and len(d['faces'])==r['face_count'] and phash(d['points'])==r['raw_f32_hash'] and fhash(d['faces'])==r['faces_sha256'],name
 assert phash(candidate.points)==q['new_root_raw_sha256'] and fhash(candidate.faces)==q['new_root_faces_sha256']
 return expected
def verify_actual_obj(o,name,expected,limit_m=.000001):
 assert 0<limit_m<=.000001
 d=expected[name];actual=[tuple(o.matrix_world@v.co)for v in o.data.vertices]
 faces=[tuple(f.vertices)for f in o.data.polygons]
 assert len(actual)==len(d['points'])and fhash(faces)==fhash(d['faces'])
 err=max(math.dist(a,b)for a,b in zip(actual,d['points']))
 assert err<=limit_m,(name,err,limit_m)
 return dict(name=name,actual_native_world_f32_sha256=phash(actual),independent_source_world_f32_sha256=phash(d['points']),actual_native_faces_sha256=fhash(faces),actual_max_native_source_world_error_m=err,actual_vertex_count=len(actual),actual_face_count=len(faces))
