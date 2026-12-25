"""Pure source-only reproduction of the unchanged fallen_leaf function using V244 physical native source support at abscission.
No bpy/native process, no writes to native master, no scene/physics/render
claim. Uses the same previous audited pure Vec3 plus independent quaternion
math and exact existing skin shape-support key interpolation. This checks
the real previously unexercised falling leaf path in the corrected source.
"""
import ast,hashlib,json,math,sys,types,bisect
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parent;OLD=ROOT/'floral-pair-engine-v2.3-root-ribs';JUV=ROOT/'floral-v24-juvenile-persistence';SURF=ROOT/'floral-v241-juvenile-surface-seats';SRC=ROOT/'floral-v2421-apical-runtime-source';NEW=ROOT/'floral-v244-integrated-physical-candidate';DIAG=ROOT/'floral-v244-apical-evaluated-skin-source'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(JUV/'source_only_juvenile_audit.py')=='661201c7bbeb9ee6983f676d0cedc782ff6f9f408c434883d0277eda956b2c60' and sha(SRC/'apical_native_organs.py')=='b3bb6ea34ee37b2176e8543874fcc06b75a2126d9343ff9011d2de6ab7765cde'
assert sha(SRC/'apical_node_plan.py')=='b416f10dbb40a18d5c1b12a8d23314cffc28d425c807c2f6d00236600e79ecc2'
p=JUV/'source_only_juvenile_audit.py';a=ast.parse(p.read_text());cl=next(x for x in a.body if isinstance(x,ast.ClassDef) and x.name=='Vec')
mod=ast.Module(body=[cl],type_ignores=[]);ast.fix_missing_locations(mod);scope={'math':math};exec(compile(mod,str(p),'exec'),scope);Vec=scope['Vec']
def normalize(self):self.v[:]=self.normalized().v
Vec.normalize=normalize
class Quat:
 def __init__(self,q,angle=None):
  if angle is None:self.w=float(q[0]);self.v=Vec(q[1:])
  else:self.w=math.cos(angle/2);self.v=Vec(q).normalized()*math.sin(angle/2)
 def __iter__(self):return iter((self.w,*self.v))
 def normalized(self):
  L=math.sqrt(self.w*self.w+self.v.dot(self.v));return Quat((self.w/L,*(self.v/L)))
 def __matmul__(self,x):
  if isinstance(x,Quat):return Quat((self.w*x.w-self.v.dot(x.v),*(self.w*x.v+x.w*self.v+self.v.cross(x.v))))
  a=self.v.cross(x)*2.;return Vec(x)+self.w*a+self.v.cross(a)
 def slerp(self,other,t):
  a=tuple(self.normalized());b=tuple(other.normalized());d=sum(x*y for x,y in zip(a,b))
  if d<0:b=tuple(-x for x in b);d=-d
  d=max(-1.,min(1.,d))
  if d>.999999:return Quat(tuple((1-t)*x+t*y for x,y in zip(a,b))).normalized()
  z=math.acos(d);u=math.sin((1-t)*z)/math.sin(z);v=math.sin(t*z)/math.sin(z)
  return Quat(tuple(u*x+v*y for x,y in zip(a,b))).normalized()
def rotation_difference(a,b):
 a=a.normalized();b=b.normalized();d=a.dot(b)
 if d<-.99999999999:
  c=a.cross(Vec((1.,0.,0.)))
  if c.length<1e-7:c=a.cross(Vec((0.,1.,0.)))
  return Quat(c.normalized(),math.pi)
 return Quat((1.+d,*a.cross(b))).normalized()
Vec.rotation_difference=rotation_difference
def orient(n):
 # The authored native mathutils Matrix consists of these same orthonormal
 # basis columns. Recover the quaternion independently by aligning its first
 # and third axes. This pure recipe is not a stock-Blender numerical claim.
 x=Vec(n['actual_radial_direction']);z=Vec(n['actual_trunk_tangent']);q=rotation_difference(Vec((1,0,0)),x);r=rotation_difference(q@Vec((0,0,1)),z);out=(r@q).normalized()
 assert ((out@Vec((1,0,0)))-x).length<2e-9
 assert ((out@Vec((0,1,0)))-Vec(n['actual_side_direction'])).length<2e-9
 assert ((out@Vec((0,0,1)))-z).length<2e-9
 return out
m=types.ModuleType('mathutils');m.Vector=Vec;sys.modules['mathutils']=m
for x in (OLD,JUV,SURF,SRC,DIAG,NEW):sys.path.insert(0,str(x))
from plant_graph import graph
from vascular_skin_final import Skin
from native_anatomy import shape_frames
from root_refinement import RootTerrain
from surface_floor import MeshGrade
from apical_node_plan import plan_leader_nodes,surface_plan,seat_from_shape
from apical_native_organs_v244 import fallen_leaf,make_leaf_donor
from limit_apical_seats import LimitSubdivision
from limit_support_track import actual_limit_tracks
from read_actual_limit_cambial_shapes import CambialKeys
import os,resource
assert len(os.sched_getaffinity(0))==1 and "bpy" not in sys.modules
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,512*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(75,75));resource.setrlimit(resource.RLIMIT_FSIZE,(8*1024**2,8*1024**2))
assert sha(NEW/"apical_native_organs_v244.py")=="eae1283602f4b0ecbd37ddd01d0f1cf4d07dc128902ec58595895e3e5f9f3074"
assert sha(NEW/"limit_support_track.py")=="2bbf7649b860143172d34b064f556fbe57353c4e2c15d22edc62dd60459f4edf"
class FC:
 def __init__(self,i,rows):self.data_path='location';self.array_index=i;self.rows=[(f,v[i]) for f,v in rows]
 def evaluate(self,f):
  for (a,x),(b,y) in zip(self.rows,self.rows[1:]):
   if a<=f<=b:return x+(y-x)*(f-a)/(b-a)
  return self.rows[0][1] if f<self.rows[0][0] else self.rows[-1][1]
class O(dict):
 def __init__(self,name):super().__init__();self.name=name;self.tracks={}
def obj(n,m,c):return O(n)
def bulk(o,prop,rows,n):o.tracks[prop]=rows
def scale(o,rows,share=False):o.tracks['scale']=rows
material_names=('twig_rho','twig_cam','vein_rho','vein_cam','rho_under','cam_under','leaf_new','leaf_dark','leaf_green','leaf_deep','leaf_vein_shadow','sepal')
M={x:i for i,x in enumerate(material_names)}
paths=(ROOT/'floral-v2421-camellia-native-ledger-readonly/actual-apical-native-ledger-comparison/actual-native-apical-ledger-canonical.json',ROOT/'floral-v2421-same-bundled-python-ledger-proof/same-runtime-readable-proof/rhododendron-expected-same-runtime-pure-ledger-canonical.json')
assert sha(paths[0])=='1575df2749e958bf2dc84999c90d06befe2e32177224c036b4d8c063f4721644' and sha(paths[1])=='c720abcfb011ac25169bcfa422b9ebbc33a29e6a1c8db27724ed6a1c7766abda'
all_rows=[]
for p in paths:
 expected=json.loads(p.read_text());slug=expected['species'];cfg,axes,sites=graph(slug);nodes=expected['active_nodes']
 actual=CambialKeys(slug);cc=LimitSubdivision(actual.faces,nodes);kframes=sorted(actual.coords);coords=actual.subset(cc.indices)
 support_rows,keys_proof=actual_limit_tracks(actual.faces,nodes,axes,kframes,coords)
 assert sum(len(v)for v in support_rows.values())==(7255 if slug.startswith('cam')else 16730)
 del actual,coords,cc
 terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);rows=[]
 for n in nodes:
  i=n['id'];drop=n['abscission_frame'];support=O('V242 apical real node %03d'%i);support.rotation_quaternion=orient(n)
  support.animation_data=types.SimpleNamespace(action=types.SimpleNamespace(fcurves=[FC(j,support_rows[i])for j in range(3)]))
  model=make_leaf_donor(cfg,slug.startswith('rho'),n,M)
  fall=fallen_leaf(None,n,model,None,support,None,obj,bulk,scale,grade,terrain,Vec,Quat);land=fall['v242_landing_frame'];start=Vec(fall['v242_actual_start_world_m']);end=Vec(fall['v242_actual_landing_world_m'])
  loc=fall.tracks['location'];rot=fall.tracks['rotation_quaternion']
  assert loc[0][0]==1 and rot[0][0]==1 and loc[1][0]==rot[1][0]==drop and list(loc[1][1])==list(start) and loc[-2][0]==rot[-2][0]==land and list(loc[-2][1])==list(end) and list(loc[-1][1])==list(end)
  assert fall.tracks['scale']==[(1,.00001),(drop-1,.00001),(drop,1.),(720,1.)] and drop+10<land<365
  end_q=Quat(rot[-1][1]);points=[end+end_q@Vec(v) for v in model.v]
  minlow=min(p.z-grade.pair(p.x,p.y)[0] for p in points);minhigh=min(p.z-grade.pair(p.x,p.y)[1] for p in points)
  radial=Vec(n['actual_radial_direction']);radial.z=0.;radial.normalize()
  outward=(end-start).dot(radial);assert outward>.015
  assert abs(minlow-.00015)<1e-9 and minhigh>-.003
  normal=end_q@Vec(model.leaf_ranges[0]['blade_normal']);assert (normal-Vec((0,0,1))).length<2e-8
  assert all(math.isfinite(q) for p in points for q in p)
  rows.append(dict(node_id=i,drop_frame=drop,land_frame=land,start_world_m=list(start),end_world_m=list(end),outward_drift_m=outward,exact_pure_lower_quad_envelope_clearance_m=minlow,pure_upper_quad_envelope_clearance_m=minhigh,real_finite_blade_vertices=len(points),leaf_landing_surface_normal=list(normal),source_motion_keys=len(loc),source_motion_final_stable=True))
 assert len(rows)==len(nodes)
 all_rows.append(dict(species=slug,source_nodes=len(rows),all_source_falls_landed_before_frame365=True,min_land_frame=min(r['land_frame'] for r in rows),max_land_frame=max(r['land_frame'] for r in rows),minimum_source_ground_envelope_clearance_m=min(r['pure_upper_quad_envelope_clearance_m'] for r in rows),min_source_outward_drift_m=min(r['outward_drift_m'] for r in rows),max_source_outward_drift_m=max(r['outward_drift_m'] for r in rows),actual_source_support_keys_used=kframes,rows=rows))
 print(slug,len(rows),'source leaf falls, max land',max(r['land_frame'] for r in rows),'min upper clearance',min(r['pure_upper_quad_envelope_clearance_m'] for r in rows),file=sys.stderr)
print(json.dumps(dict(scope='Pure source-only execution of V244 unchanged fallen_leaf and exact corrected source support track from old actual local native master at handoff; old exact soil grade and finite donor, pure vector/quaternion. No actual future native execution, stock-native, transfer or image claim.',native_launch=False,source_hash=sha(NEW/'apical_native_organs_v244.py'),physical_support_track_source_sha256=sha(NEW/'limit_support_track.py'),species=all_rows),indent=2))
