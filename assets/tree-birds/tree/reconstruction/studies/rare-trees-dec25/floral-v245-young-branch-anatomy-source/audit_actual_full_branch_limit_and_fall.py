"""Pure V245 new branch physical source and actual local V244.1 body audit.
Exact current native local SDNA topology and KeyBlock coordinates, generic
limit seat support at all active integer frames, actual finite leaf geometry
and same physical fall solver. No bpy, Blender, source modification, transfer.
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
from read_current_v2441_cambial_keys import CambialKeys
import os,resource
assert len(os.sched_getaffinity(0))==1 and "bpy" not in sys.modules
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_AS,(768*1024**2,768*1024**2));resource.setrlimit(resource.RLIMIT_CPU,(75,75));resource.setrlimit(resource.RLIMIT_FSIZE,(8*1024**2,8*1024**2))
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
sys.path.insert(0,str(ROOT/'floral-v243-branch-flush-bark-source'))
from branch_limit_support_tracks import branch_tracks
from terminal_branch_leaf_nodes import scale as node_scale
candidate=D/'actual-source-terminal-branch-node-candidate-proof.json';assert sha(candidate)=='8f3dd675a4e55180de533e4f09150fa067d76ebe8f7fbab048dd7b26f05b03ba'
def interp(a,b,t):return tuple(x*(1-t)+y*t for x,y in zip(a,b))
def lerprows(rows,f):
 for (a,x),(b,y) in zip(rows,rows[1:]):
  if a<=f<=b:return x+(y-x)*(f-a)/(b-a)
 return rows[0][1]if f<rows[0][0]else rows[-1][1]
reports=[]
for expected in json.loads(candidate.read_text())['species']:
 slug=expected['species'];nodes=expected['nodes'];cfg,axes,sites=graph(slug);skin=Skin(cfg,axes,slug)
 actual=CambialKeys(slug);assert tuple(actual.faces)==tuple(skin.faces),'actual stored control topology differs'
 cc=LimitSubdivision(actual.faces,nodes);kframes=sorted(actual.coords);coords=actual.subset(cc.indices)
 assert kframes==shape_frames()
 support_rows,keys_proof=branch_tracks(actual.faces,nodes,axes,kframes,coords)
 terrain=RootTerrain(cfg,axes);grid=terrain.grid();grade=MeshGrade(grid,[(x,y,terrain.height(x,y))for x in grid for y in grid]);results=[];samples=0;vis=0;predbad=[];maxdelta=0
 for n in nodes:
  i=n['id'];start=n['emergence_frame'];drop=n['abscission_frame'];rr=support_rows[i];td=dict(rr);assert set(td)==set(kframes)|set(range(start,drop+1));vis+=drop-start+1
  # Independently ray-check real local near patches of actual stored source
  # at emergence, development witnesses, maturity and physical handoff.
  allp=[]
  for f in sorted({start,start+2,n['substantial_frame'],n['full_frame'],140,180,205,drop-1,drop}):
   if not start<=f<=drop:continue
   q0=kframes[bisect.bisect_right(kframes,f)-1];q1=kframes[bisect.bisect_left(kframes,f)];t=(f-q0)/(q1-q0)if q0!=q1 else 0.
   class Shape:
    def __getitem__(self,j):return interp(coords[q0][j],coords[q1][j],t)
   ref=cc.calculate(n,Shape(),axes,f,True);delta=math.dist(ref['seat'],td[f]);maxdelta=max(maxdelta,delta);assert delta<5e-12
   depths=ref['corrected_radial_depth_both_diagonals'];samples+=1
   if not all(v is not None and .0001<=v<=.018 for v in depths):predbad.append((i,n['source_axis'],f,depths))
   allp.append(dict(frame=f,source_candidate_depth_both_diagonals_m=depths,source_actual_stencil_difference_m=delta))
  donor=make_leaf_donor(cfg,slug.startswith('rho'),n,M)
  # Independent conservative real donor outward extents including the
  # same source pitch/wind motion, not merely a positive object scale.
  wind=[];fs=sorted({1,start,drop-1,drop,720,*range(start,drop,8)})
  for f in fs:
   e=max(0.,min(1.,(f-start)/6,(drop-f)/8))if start<f<drop else 0.
   wind.append((f,(.014*e*math.sin(f*.11+i*1.7),.025*e*math.sin(f*.14+i*2.1),.012*e*math.cos(f*.10+i*.9))))
  exterior=[]
  for q in allp:
   f=q['frame'];sc=node_scale(n,f)
   if sc<=.05:continue
   pitch=lerprows(n['attached_pitch_rows'],f);dv=tuple(lerprows([(g,v[k])for g,v in wind],f)for k in range(3))
   mx=max(math.cos(pitch)*v[0]+math.sin(pitch)*v[2]for v in donor.v);r=max(math.sqrt(sum(v*v for v in x))for x in donor.v)
   depths=q['source_candidate_depth_both_diagonals_m'];worst=max(v for v in depths if v is not None)
   lo=sc*(mx-r*sum(abs(v)for v in dv))-worst
   if lo<=.0025:predbad.append((i,n['source_axis'],f,'exterior',lo))
   exterior.append((f,lo))
  support=O('branch test');support.rotation_quaternion=orient(n);support.animation_data=types.SimpleNamespace(action=types.SimpleNamespace(fcurves=[FC(k,rr)for k in range(3)]))
  fall=fallen_leaf(None,n,donor,None,support,None,obj,bulk,scale,grade,terrain,Vec,Quat)
  land=fall['v242_landing_frame'];end=Vec(fall['v242_actual_landing_world_m']);startv=Vec(fall['v242_actual_start_world_m']);ef=Quat(fall.tracks['rotation_quaternion'][-1][1])
  pts=[end+ef@Vec(v)for v in donor.v];low=min(p.z-grade.pair(p.x,p.y)[0]for p in pts);high=min(p.z-grade.pair(p.x,p.y)[1]for p in pts)
  if high<-.003 or low>.0009:predbad.append((i,n['source_axis'],'land',high,low))
  assert 10<land-drop<43 and fall.tracks['location'][1][0]==drop and list(fall.tracks['location'][1][1])==list(startv)and fall.tracks['location'][-2][0]==land and list(fall.tracks['location'][-2][1])==list(end)
  results.append(dict(id=i,source_axis=n['source_axis'],actual_full_visible_integer_source_support_rows=len(rr),source_independent_limit_witnesses=allp,source_real_finite_leaf_exterior_lower_bounds_m=exterior,source_candidate_drop_frame=drop,source_candidate_land_frame=land,source_candidate_landed_min_clearance_upper_terrain_m=high,source_candidate_landed_min_clearance_lower_terrain_m=low,source_candidate_actual_shape_ground_handoff_finite=True))
 reports.append(dict(species=slug,exact_actual_current_local_blend_sha256=actual.digest,actual_source_control_topology_matches=True,source_node_count=len(nodes),complete_support_location_key_rows=sum(len(v)for v in support_rows.values()),complete_active_integer_source_samples=vis,source_independent_limit_ray_checks=samples,source_maximum_independent_stencil_vs_track_error_m=maxdelta,source_failure_count=len(predbad),source_failures=predbad,source_individual_geometry_and_fall_rows=results))
 del actual,cc,coords,support_rows,skin
p=D/'actual-full-branch-limit-and-fall-source-proof.json';assert not p.exists()
out=dict(scope='Read-only actual local V244.1 source topology/KeyBlock coordinates, predicted V245 branch seat and real finite donor/fall behavior. No native launch. Full source feasibility only; native stock and visual must still pass.',candidate_source_plan_sha256=sha(candidate),species=reports)
p.write_text(json.dumps(out,indent=2)+'\n');print(p.stat().st_size,sha(p))
for r in reports:print(r['species'],r['source_node_count'],r['complete_support_location_key_rows'],r['source_independent_limit_ray_checks'],r['source_failure_count'],r['source_failures'][:12])
