"""True source seed/shell local exit and actual evaluated-owner world
handoff math for future native execution. Exact V256.1 conservative
continuous local seed path unchanged. Source matrix must be the real
native owner at seed clearance; actual native mesh grade supplied by
caller. No generated clone, scale erasure or false native claim.
"""
import math
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(v):return math.sqrt(dot(v,v))
def unit(v):return mul(v,1/norm(v))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def smooth(t):t=max(0.,min(1.,t));return t*t*(3-2*t)
def world(matrix,p):return tuple(dot(row,(*p,1.))for row in matrix[:3])
def rotate(v,axis,angle):
 c=math.cos(angle);s=math.sin(angle);return add(add(mul(v,c),mul(cross(axis,v),s)),mul(axis,dot(axis,v)*(1-c)))
def center_on_verified_path(path,progress):
 need=lambda x,m:(_ for _ in ()).throw(RuntimeError(m))if not x else None
 need(len(path)in (2,3),'exact straight or one-bend verified capsule seed corridor');t=max(0.,min(1.,progress))
 # Motion follows the same continuous certified line segments; smooth
 # parameterization changes no geometry of local clearance proof.
 length=[math.dist(a,b)for a,b in zip(path,path[1:])];need(all(x>0 for x in length),'invalid original seed exit segment')
 u=smooth(t)*sum(length)
 for a,b,l in zip(path,path[1:],length):
  if u<=l:return add(a,mul(sub(b,a),u/l))
  u-=l
 return tuple(path[-1])
def actual_local_seed_at(seed,path,progress):
 assert tuple(seed['source_seed_center_m'])==tuple(path[0]);C=center_on_verified_path(path,progress);d=sub(C,seed['source_seed_center_m'])
 return [add(p,d)for p in seed['source_seed_vertices']]
def actual_source_seed_world_launch(seed,path,matrix):
 C=world(matrix,path[-1]);v=[world(matrix,p)for p in actual_local_seed_at(seed,path,1.)];shape=[sub(p,C)for p in v];assert all(math.dist(add(C,p),q)<1e-10 for p,q in zip(shape,v))
 return C,shape,v

def physical_fall_pose(center,shape,progress,land_xy,grade,axis,angle,wind=(0.,0.),rho_seed=False,terminal_z=None,actual_ground_ceiling=None,shape_radius=None):
 """Input real world seed/shell launch center and exact source shape.
 Parameter is compressed native source time, not real second scale.
 Rhodo minute wind-borne seeds use drag-like descent; Cam heavy seeds
 and woody shells gravity-like acceleration. Preserve actual launch and
 every final vertex contact at its own real grade XY. External plant
 obstacle clearance still requires actual native scene validation.
 """
 t=max(0.,min(1.,progress));axis=unit(axis);ang=angle*smooth(t);x=center[0]+(land_xy[0]-center[0])*t+wind[0]*math.sin(math.pi*t);y=center[1]+(land_xy[1]-center[1])*t+wind[1]*math.sin(math.pi*t)
 if terminal_z is None:
  end=[rotate(p,axis,angle)for p in shape];end_z=max(grade(land_xy[0]+q[0],land_xy[1]+q[1])-q[2]for q in end)
 else:end_z=terminal_z
 if rho_seed:
  # Integrated velocity approaching a terminal descent: starts gently
  # then approaches a drift rather than heavy seed acceleration.
  k=3.6;fall=(t-(1-math.exp(-k*t))/k)/(1-(1-math.exp(-k))/k)
 else:fall=t*t
 z=center[2]+(end_z-center[2])*fall
 if 0<t<1 and actual_ground_ceiling is not None and shape_radius is not None and z-shape_radius>actual_ground_ceiling+1e-6:return (x,y,z),axis,ang
 rr=[rotate(p,axis,ang)for p in shape];floor=max(grade(x+q[0],y+q[1])-q[2]for q in rr)
 if t==0.:
  assert math.dist((x,y,z),center)<1e-10 and center[2]>=floor-1e-8
  z=center[2]
 else:z=max(z,floor)
 c=(x,y,z)
 if t==1.:assert abs(z-floor)<1e-9
 return c,axis,ang
def physical_pose_vertices(center,shape,axis,angle):
 return [add(center,rotate(p,axis,angle))for p in shape]
