"""Restore the original Fagus cupule's 140 existing bristles to its real
four valve material surfaces. Exact original valve vertices, shape keys,
triangular nut bodies, bristle count/radii/length/clock preserved. Each old
independent bristle is attached to its nearest actual internal transverse
material edge, so the anchor is identical under either valid quad fan and
at every linear opening value. Native integration uses old Soup.tube.
"""
import math
import numpy as np
PI=math.pi
def unit(v):
 n=np.linalg.norm(v)
 if n<=1e-15:raise RuntimeError('degenerate true valve material frame')
 return np.asarray(v,float)/n
def original_valve(q):
 A=[];B=[];th=q*PI/2
 for j in range(9):
  t=(j+.12)/8.85;w=PI/4*math.sin(PI*t)**.7;h=.008+t*.021;r0=.006+.010*math.sin(PI*t)
  row=[];alt=[]
  for v in range(8):
   s=v/7;az=th+(s-.5)*2*w
   row.append((r0*math.cos(az),r0*math.sin(az),h))
   alt.append(((r0+.020*t*t)*math.cos(az),(r0+.020*t*t)*math.sin(az),h-.013*t*t))
  A.append(row);B.append(alt)
 return np.asarray(A),np.asarray(B)
def original_bristle(q,idx):
 th=q*PI/2;u=(idx+.2)/35;az=th+math.sin(idx*7.347)*.61*math.sin(PI*u)
 r=.007+.011*math.sin(PI*u);pt=np.array((r*math.cos(az),r*math.sin(az),.007+.023*u))
 tip=pt+np.array((.0047*math.cos(az),.0047*math.sin(az),.0025))
 delta=np.array((.018*u*u*math.cos(az),.018*u*u*math.sin(az),-.012*u*u))
 return pt,tip,pt+delta,tip+delta
def material_frame(G,j,k,t):
 a=G[j,k]*(1-t)+G[j,k+1]*t
 U=unit(G[j,k+1]-G[j,k]);V=G[j+1,k]*(1-t)+G[j+1,k+1]*t-G[j-1,k]*(1-t)-G[j-1,k+1]*t
 N=unit(np.cross(U,V));rad=np.r_[a[:2],0.]
 if N@rad<0:N=-N
 V=unit(np.cross(N,U))
 return a,U,V,N
def attachment(q,idx):
 A,B=original_valve(q);p0,p1,pa0,pa1=original_bristle(q,idx)
 # Exact internal transverse *material edges* rather than free sleeves.
 # Endpoint u is limited only to avoid valve margins; no shape parameter
 # altered. Choose nearest old authored location in closed position.
 choices=[]
 for j in range(1,8):
  for k in range(7):
   d=A[j,k+1]-A[j,k];u=float(np.clip((p0-A[j,k])@d/(d@d),0,1))
   a=A[j,k]+u*d;choices.append((float(np.linalg.norm(p0-a)),j,k,u))
 _,j,k,t=min(choices)
 ac,U,V,N=material_frame(A,j,k,t);ao,OU,OV,ON=material_frame(B,j,k,t)
 # Original bristle direction's tangential component expressed in actual
 # material frame, while outward normal ensures authentic projecting spur.
 oldD=unit(p1-p0);local=np.array((oldD@U,oldD@V,abs(oldD@N)))
 local=unit(local)
 D=U*local[0]+V*local[1]+N*local[2];OD=OU*local[0]+OV*local[1]+ON*local[2]
 length=float(np.linalg.norm(p1-p0));inset=.00074*.25
 # Bristle centerline crosses actual edge; root cap below physical valve.
 # Preserve old length exactly, tip follows opening frame rather than
 # independently translating free in space.
 root=ac-inset*D;tip=root+length*D;oroot=ao-inset*OD;otip=oroot+length*OD
 return (root,tip),(oroot,otip),{'row':j,'edge':k,'fraction':t,'anchorClosed':ac,'anchorOpen':ao,'originalLengthM':length,'baseInsetAlongAxisM':inset,'originalClosedBaseToNewAnchorM':float(np.linalg.norm(p0-ac)),'originalOpenBaseToNewAnchorM':float(np.linalg.norm(pa0-ao))}
def add_bristle(p,q,idx,lin):
 closed,opened,_=attachment(q,idx)
 p.tube(closed,[.00074,.000065],[lin('916d42'),lin('af8657')],0,3,alt_points=opened)
