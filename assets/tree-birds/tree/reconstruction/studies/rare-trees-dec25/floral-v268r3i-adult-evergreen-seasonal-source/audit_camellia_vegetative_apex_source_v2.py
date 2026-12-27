"""Exact original Camellia source apex donor construction and local geometry
candidate. Local vector fixture for source geometry only, not Blender RNA or
native pixels. Source graph exact apex station and old clock, no native run.
"""
import sys,math,random,types,copy,json,hashlib,re
from pathlib import Path
import numpy as np
A=Path(__file__).parent;E=A/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
from camellia_vegetative_apex_candidate_v2 import refine_camellia_vegetative_apex,TARGET_LENGTHS
class Vector:
 def __init__(self,x):self.v=list(x)
 def __iter__(self):return iter(self.v)
 def __len__(self):return len(self.v)
 def __getitem__(self,k):return self.v[k]
 def __setitem__(self,k,v):self.v[k]=v
 @property
 def x(self):return self.v[0]
 @property
 def y(self):return self.v[1]
 @property
 def z(self):return self.v[2]
 @z.setter
 def z(self,x):self.v[2]=x
 def __add__(self,q):return Vector(a+b for a,b in zip(self,q))
 def __sub__(self,q):return Vector(a-b for a,b in zip(self,q))
 def __mul__(self,w):return Vector(a*w for a in self)
 __rmul__=__mul__
 def __truediv__(self,w):return self*(1/w)
 def __neg__(self):return self*-1
 def dot(self,q):return sum(a*b for a,b in zip(self,q))
 def cross(self,q):return Vector((self[1]*q[2]-self[2]*q[1],self[2]*q[0]-self[0]*q[2],self[0]*q[1]-self[1]*q[0]))
 @property
 def length(self):return math.sqrt(self.dot(self))
 def normalized(self):return self/self.length if self.length else self.copy()
 def copy(self):return Vector(self)
 def lerp(self,q,t):return self*(1-t)+q*t
mu=types.ModuleType('mathutils');mu.Vector=Vector;sys.modules['mathutils']=mu
from organs import Geo,tube,ellipsoid,leaf
from plant_graph import graph,along,length_fraction
from animation_plan import scale_rows
from audit_ap3_collar_inset_juvenile_dates import triangle_ids,contacts,ray
def h(x):return hashlib.sha256(x).hexdigest()
def js(x):return h(json.dumps(x,sort_keys=True,separators=(',',':')).encode())
def bounds(P):
 q=np.asarray(P);return dict(minimum=list(q.min(0)),maximum=list(q.max(0)),span=list(np.ptp(q,axis=0)))
def source_geo(cfg,M):
 # Original exact pre-meristem RNG sequence from compact AP3 (seed).
 rng=random.Random(cfg['seed']+503);g=Geo();S0=.026
 tube(g,[(0,0,0),(0,0,S0*.5),(0,0,S0)],[.0021,.0016,.001],M['twig_cam'],7)
 for k in range(3):leaf(g,False,(0,0,S0*(k+1)/3),k*2.399963,.037+.012*k,.022,.006,.05+.10*k,rng,M,True)
 mer=Geo();ellipsoid(mer,(0,0,.012),(.0055,.0050,.013),M['leaf_new'],10,7)
 for k in range(3):leaf(mer,False,(0,0,.006+k*.002),k*2.399963,.018+.003*k,.007,.002,rng.uniform(.8,1.1),rng,M,True)
 return mer,rng
def shell(g,first,diag):
 allowed=set(range(first+18,first+18+49*14));faces=[f for f in g.f if all(j in allowed for j in f)];return np.asarray(g.v)[triangle_ids(faces,diag)[0]]
def body(g,diag):
 lim=g.leaf_pivots[0][0];return np.asarray(g.v)[triangle_ids([f for f in g.f if max(f)<lim],diag)[0]]
def verify():
 from plant_graph import SPECIES
 cfg=SPECIES['camellia-japonica'];prior=json.loads((A/'camellia-vegetative-apex-source-proof.json').read_text());assert all(h((E/n).read_bytes())==v for n,v in prior['source_sha256'].items());M={n:i for i,n in enumerate(re.findall(r'material\("([A-Za-z0-9_]+)"',(E/'author.py').read_text()))}
 old,rng=source_geo(cfg,M);state=rng.getstate();new=copy.deepcopy(old);refine_camellia_vegetative_apex(new)
 assert rng.getstate()==state and old.f==new.f and old.mi==new.mi and old.cam_leaf_uv==new.cam_leaf_uv and old.leaf_count==new.leaf_count==3
 assert len(old.v)==len(new.v) and old.leaf_pivots[0][0]==62
 actual_body_count=62;parts=[]
 for k,((a,b,base),(aa,bb,base1))in enumerate(zip(old.leaf_pivots,new.leaf_pivots)):
  assert (a,b)==(aa,bb)
  thickness0=min(math.dist(old.v[j],old.v[j+1])for j in range(a+18,a+18+49*14,2))
  thickness1=min(math.dist(new.v[j],new.v[j+1])for j in range(aa+18,aa+18+49*14,2))
  assert abs(new.cam_leaf_frames[a][3]-TARGET_LENGTHS[k])<1e-12 and thickness1>=.00014
  parts.append(dict(member=k,original_base=base,actual_inner_core_base=base1,original_length_m=old.cam_leaf_frames[a][3],new_length_m=new.cam_leaf_frames[a][3],original_min_shell_thickness_m=thickness0,new_min_shell_thickness_m=thickness1,original_leaf_bounds=bounds(old.v[a:b]),new_leaf_bounds=bounds(new.v[a:b])))
 metrics=[];holds=[]
 for d in (0,1):
  B0,B1=body(old,d),body(new,d);L0=[shell(old,a,d)for a,b,p in old.leaf_pivots];L1=[shell(new,a,d)for a,b,p in new.leaf_pivots]
  for i in range(3):
   p=np.asarray(new.leaf_pivots[i][2]);r=p.copy();r[2]=0;r/=np.linalg.norm(r)
   seat=ray(B1,p,r)
   if seat is None or seat<=0:holds.append(dict(diagonal=d,member=i,issue='unseated actual folded leaf origin',depth=seat))
   c0=sum(contacts(L0[i],B0).values());c1=sum(contacts(L1[i],B1).values())
   # Tissue root inside bud is intentional; strict leaf/body crossings
   # are recorded separately. Do not worsen original blade/core overlap.
   if c1>c0:holds.append(dict(diagonal=d,member=i,issue='increased core/blade crossings',original=c0,current=c1))
   metrics.append(dict(diagonal=d,member=i,new_actual_core_seat_m=seat,old_core_blade_crossings=c0,new_core_blade_crossings=c1))
   for j in range(i+1,3):
    a0=sum(contacts(L0[i],L0[j]).values());a1=sum(contacts(L1[i],L1[j]).values())
    if a1>a0:holds.append(dict(diagonal=d,members=[i,j],issue='increased strict primordia shell contacts',original=a0,current=a1))
    metrics.append(dict(diagonal=d,members=[i,j],old_strict_contacts=a0,new_strict_contacts=a1))
 # Actual original source host apex point, tangent and unchanged original scale clock.
 w=prior['actual_original_apex_witnesses'];original_clock_hash=prior['exact_original_scale_clock_sha256'];assert js(w)==prior['exact_original_meristem_apex_path_sha256']
 return dict(scope='Actual original three-member Camellia source meristem donor in source-vector fixture. No native, no graph/actor origin or clock change, no flower bud, local physical contacts only. AP4 collar optics separate.',source_sha256={n:h((E/n).read_bytes())for n in ('author.py','plant_graph.py','organs.py','animation_plan.py')},candidate_sha256=h((A/'camellia_vegetative_apex_candidate_v2.py').read_bytes()),exact_original_face_hash=js(old.f),actual_candidate_face_hash=js(new.f),old_material_hash=js(old.mi),actual_candidate_material_hash=js(new.mi),original_primitive_geometry_sha256=js(old.v),new_primitive_geometry_sha256=js(new.v),old_body=bounds(old.v[:62]),new_body=bounds(new.v[:62]),old_whole_apex=bounds(old.v),new_whole_apex=bounds(new.v),actual_three_primordia=parts,original_leaf_uv_exact=True,original_rng_state_exact=True,actual_original_apex_witnesses=w,exact_original_meristem_apex_path_sha256=js(w),exact_original_scale_clock_sha256=original_clock_hash,prior_host_source_proof_sha256=h((A/'camellia-vegetative-apex-source-proof.json').read_bytes()),contact_metrics=metrics,holds=holds)
if __name__=='__main__':print(json.dumps(verify(),sort_keys=True,indent=2))
