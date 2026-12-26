"""Future actual native drop bridge, pure coordinate math only. Inputs
must be the evaluated original native object's 4x4 matrix and exact
already-open/locally-senescent original member vertices at transfer;
actual mesh grade supplied from existing live scene, not prior XY
terrain sample or a generic replacement flower. No native launch.
"""
import math
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(v):return math.sqrt(dot(v,v))
def unit(v):
 n=norm(v);assert n>0;return mul(v,1/n)
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def rotation(p,axis,angle):
 c=math.cos(angle);s=math.sin(angle);return add(add(mul(p,c),mul(cross(axis,p),s)),mul(axis,dot(axis,p)*(1-c)))
def world_point(matrix,p):
 assert len(matrix)==4 and all(len(x)==4 for x in matrix)
 return tuple(dot(row,(*p,1.))for row in matrix[:3])
def original_member_world_launch(source_points,actual_original_owner_world_matrix,origin_local):
 # This exact geometry at f=launch is the only allowed detached donor.
 # Applied to true actual locally-evaluated tissue, not fully opened
 # default clone, not old graph approximate shoot tip.
 C=world_point(actual_original_owner_world_matrix,origin_local)
 pp=[world_point(actual_original_owner_world_matrix,p)for p in source_points]
 local_world_metric_shape=[sub(p,C)for p in pp]
 assert len(pp)==len(source_points)
 return C,local_world_metric_shape,pp
def true_drop(source_points,actual_original_owner_world_matrix,origin_local,frame,start,landing_frame,land_xy,grade,spin_axis=(.8,-.45,.36),spin_angle=1.35,drift=(.018,-.022)):
 center,shape,old=original_member_world_launch(source_points,actual_original_owner_world_matrix,origin_local)
 assert landing_frame>start and frame>=start
 t=max(0.,min(1.,(frame-start)/(landing_frame-start)));axis=unit(spin_axis);angle=spin_angle*(t*t*(3-2*t));r=[rotation(p,axis,angle)for p in shape]
 x=center[0]+(land_xy[0]-center[0])*t+drift[0]*math.sin(math.pi*t)
 y=center[1]+(land_xy[1]-center[1])*t+drift[1]*math.sin(math.pi*t)
 # Ground terminal translates to the real grade evaluated separately
 # at every actual final vertex XY. No invented flat floor clearance.
 terminal_shape=[rotation(p,axis,spin_angle)for p in shape];terminal_z=max(grade(land_xy[0]+p[0],land_xy[1]+p[1])-p[2]for p in terminal_shape)
 # Gravity-accelerated drop; final orientation and real grade determine
 # earliest shell/petal tissue contact with actual terrain. Preserve
 # launch exactly, do not adjust pre-launch donor to fit a guessed floor.
 z=center[2]+(terminal_z-center[2])*t*t
 needed=max(grade(x+p[0],y+p[1])-p[2]for p in r)
 assert center[2]>=max(grade(center[0]+p[0],center[1]+p[1])-p[2]for p in shape)-1e-8
 if frame==start:assert t==0. and max(math.dist(add(center,p),q)for p,q in zip(shape,old))<1e-10;return old
 z=max(z,needed);rr=[add((x,y,z),p)for p in r]
 assert all(v[2]+1e-9>=grade(v[0],v[1])for v in rr)
 if t==1.:assert min(v[2]-grade(v[0],v[1])for v in rr)<1e-9
 return rr
