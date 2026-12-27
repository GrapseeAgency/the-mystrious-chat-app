"""Rest source material transfer for original native actor pose samples.
This helper requires exact independently exported actual old native actor
position and rotation at the actual age; never substitutes analytic source
point or resets a field/clock. Original actor ID, donor size, birth/release/
end/phase all stay exact. New detached anchor and actual terrain contact
must be regenerated from exact new keyed pose, never reuse old profiles.
Source only, native field/chronology/contact proof separate.
"""
import math
import numpy as np
from redbud_juvenile_distal_primary_measured_growth_remap_v1 import shortest_rotation
def unit(x):return np.asarray(x,float)/max(float(np.linalg.norm(x)),1e-15)
def euler_xyz(e):
 x,y,z=map(float,e);cx,sx=math.cos(x),math.sin(x);cy,sy=math.cos(y),math.sin(y);cz,sz=math.cos(z),math.sin(z)
 return np.array(((cz,-sz,0),(sz,cz,0),(0,0,1.)))@np.array(((cy,0,sy),(0,1,0),(-sy,0,cy)))@np.array(((1.,0,0),(0,cx,-sx),(0,sx,cx)))
def xyz_euler(R):
 cy=np.hypot(R[0,0],R[1,0]);y=math.atan2(-R[2,0],cy)
 if cy>1e-10:x=math.atan2(R[2,1],R[2,2]);z=math.atan2(R[1,0],R[0,0])
 else:x=math.atan2(-R[1,2],R[1,1]);z=0.
 return np.array((x,y,z),dtype='<f4')
def radial_inside(ring,point):
 c=ring.mean(0);p=ring-c;n=len(p);A=unit(np.cross(p[0],p[n//4]));e=point-c;ax=float(e@A);rad=e-A*ax;rr=float(np.linalg.norm(rad))
 if rr<1e-10:return None,ax
 N=rad/rr;V=np.cross(A,N);X=p@N;Y=p@V;X1=np.roll(X,-1);Y1=np.roll(Y,-1);den=Y1-Y;f=np.divide(-Y,den,out=np.full_like(Y,-1.),where=np.abs(den)>1e-18);hit=X+f*(X1-X);ok=(f>=-1e-7)&(f<=1+1e-7)&(hit>1e-12)
 if not ok.any():raise RuntimeError('actual old or new actor root ray does not meet real owner ring')
 return float(np.min(hit[ok])-rr),ax
def cap_tangent(x,tree,L,row,f,ring):
 b,n,ts=L[row['owner']];r,ij=ring(x,tree,L,row['owner'],row['seat'],f);j=ij[0]
 a=x[b+n*max(0,j-1):b+n*(max(0,j-1)+1)].astype(float).mean(0);k=min(len(ts)-1,j+2);d=x[b+n*k:b+n*(k+1)].astype(float).mean(0)
 return unit(d-a)
def transfer_actual_existing_pose(oldwood,newwood,tree,L,row,f,actual_old_position,actual_old_euler,material_seat,ring):
 p=np.asarray(actual_old_position,dtype='<f4');e=np.asarray(actual_old_euler,dtype='<f4')
 if p.shape!=(3,) or e.shape!=(3,) or not np.isfinite(p).all() or not np.isfinite(e).all():raise ValueError('actual old native actor exact finite source row')
 o,n,Q,info=material_seat(oldwood,newwood,tree,L,row,f);r0,_=ring(oldwood,tree,L,row['owner'],row['seat'],f);r1,_=ring(newwood,tree,L,row['owner'],row['seat'],f)
 center=bool(info.get('actualCenterSourceSeat'))
 if center:Q=shortest_rotation(cap_tangent(oldwood,tree,L,row,f,ring),cap_tangent(newwood,tree,L,row,f,ring))
 if np.array_equal(r0,r1) and np.max(np.abs(Q-np.eye(3)))<1e-14 and np.array_equal(o,n):
  return p.copy(),e.copy(),{'actualOldNativePoseExact':True,'actualNewNativePoseExactUnchanged':True,'actualRootCenterActor':center}
 newp=(n+Q@(p.astype(float)-o)).astype('<f4');R0=euler_xyz(e);newR=Q@R0;e2=xyz_euler(newR);rot_err=float(np.max(np.abs(euler_xyz(e2)-newR)))
 if rot_err>2e-6:raise RuntimeError('actual rotated original native actor Euler matrix readback')
 oldmargin,oldax=radial_inside(r0,p.astype(float));newmargin,newax=radial_inside(r1,newp.astype(float))
 if not center and (oldmargin is None or newmargin is None or oldmargin<=0 or newmargin<=0):raise RuntimeError('actual original or candidate radial owner support outside host')
 return newp,e2,{'actualOldNativePoseExact':True,'actualOldMeasuredRootInsetM':oldmargin,'actualNewMeasuredRootInsetM':newmargin,'actualActualNativePointOffsetFromOriginalSourceM':float(np.linalg.norm(p.astype(float)-o)),'actualNewRestActorPointTravelM':float(np.linalg.norm(newp.astype(float)-p.astype(float))),'actualOldNativeRootAxialInsetM':oldax,'actualNewNativeRootAxialInsetM':newax,'actualNewRestEulerMatrixError':rot_err,'actualOriginalRootCenterActor':center,'actualNewNativePoseExactUnchanged':False}
def prepare_changed_detached_anchor(new_material_point,exact_old_release_frame,exact_old_drift_xy,original_source_tree_height,redbud_wind_offsets,actual_grade):
 """Only source anchor and destination grade, using exact original donor
 release time and original actual native directional XY drift. Caller must
 rebuild native ground resting attitude and all old 21 surface profiles from
 same original donor/fold/clock/size, actual new grade and actual old flight.
 """
 p=np.asarray(new_material_point,dtype='<f4').reshape(1,3);f=np.asarray([exact_old_release_frame],dtype='<f4')
 a=(p+redbud_wind_offsets(p,f,original_source_tree_height)).astype('<f4')[0];d=np.asarray(exact_old_drift_xy,dtype='<f4');xy=(a[:2]+d).astype('<f4');z=float(actual_grade(xy[0],xy[1]))
 return {'newExactFrozenWindAttachment':a,'newExactLandingXY':xy,'newActualOriginalTerrainGradeM':z,'actualReleaseClockUnchanged':float(f[0]),'actualDriftXYUnchanged':d,'oldGroundRestAndContactProfilesMayNotBeReused':True}
