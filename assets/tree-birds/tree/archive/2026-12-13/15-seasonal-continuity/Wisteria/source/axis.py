"""Rest directions and local frames for four existing shoots.
Distances are in metres, angles in degrees in the original plant's frame.
No fitting to a projected silhouette. Preserve the cursor marks left by
the original shoot clocks along each axis.
"""
import numpy as np
from math import cos,sin,pi,radians
# These four shoots ascend at different points on different faces of the braid.
# The gentle front/back offsets keep the visible buds outside thickening wood.
# Each tuple: emergence, subsequent bend, then the six local leaf attitudes.
layout={
 10:((-.043,-.128,.016),(.038,-.058,.031),
     [(-58,-13,-7),(141,-18,-6),(-29,-26,18),(-179,14,-32),(-70,4,-12),(179,20,7)]),
 11:((.041,.086,.009),(-.032,.024,.016),
     [(61,-13,14),(-57,9,4),(101,13,8),(-44,-18,12),(74,-10,23),(-28,10,-19)]),
 12:((-.041,-.108,.009),(-.025,-.046,.031),
     [(-38,0,15),(-161,18,14),(-26,8,-17),(-151,-13,-8),(-34,-9,27),(174,10,-19)]),
 13:((-.044,-.142,.021),(.045,-.037,.037),
     [(-53,-16,12),(-208,-7,19),(-46,-25,-12),(-116,-12,10),(-17,10,13),(155,19,-18)])}
def unit3(x):return x/max(1.e-12,np.linalg.norm(x))
def arc(source,idx):
 # Depart promptly into light, retain the old nodal kinks and turning apex.
 u=np.linspace(0.,1.,len(source));v=u[:,None]
 reach,bow,_=layout[idx]
 step=(1.-np.maximum(0.,1.-v/.153)**2.08)
 return source+step*np.asarray(reach)+np.sin(pi*v)*np.asarray(bow)
def joint(c,j):
 u=(.092+.147*j)*(len(c)-1);i=int(u)
 return c[i]+(u-i)*(c[i+1]-c[i])
def local_frame(v,n):
 # Infer the prior mesh's axis, and a horizontal lift using the real pinnate
 # surface (not by assuming its local Z is always the top of the blade).
 p=v[:-61*n].reshape(-1,5,3).mean(1)
 x=unit3(p[-1]-p[0]);z=np.linalg.eigh(np.cov(v.T))[1][:,0]
 # Orient a blade's positive side by the winding of a mid-blade face.
 face=v[-61*n:].reshape(n,61,3)[:,:40].reshape(n,8,5,3)
 cross=np.cross(face[:,4,2]-face[:,3,2],face[:,4,3]-face[:,4,2]).sum(0)
 if abs(cross@z)>np.linalg.norm(cross)*.15:
  if cross@z<0:z=-z
 elif z[2]<0:z=-z
 y=unit3(np.cross(z,x));z=unit3(np.cross(x,y))
 return np.column_stack([x,y,z])
def view_frame(a,b,r):
 a,b,r=map(radians,(a,b,r))
 x=np.array([cos(a)*cos(b),sin(a)*cos(b),sin(b)])
 y=np.array([-sin(a),cos(a),0.]);z=np.cross(x,y)
 return np.column_stack([x,cos(r)*y+sin(r)*z,cos(r)*z-sin(r)*y])
def attitude(idx,j,f,born):
 # A new leaf lifts with its folded tip, then yields under its own weight.
 # Gust phase is shared with its neighbours but travel and torsion differ.
 a,b,r=layout[idx][2][j]
 phase=idx*1.377+j*.81;local=f-j*1.48-idx*.31
 adv=max(0.,min(1.,(f-born)/(23. if born<600 else 51.)))
 lift=1.-adv*adv*(3.-2.*adv)
 wave=.63*sin(local*.222)+.36*sin(.118*local+phase)+.23*sin(.375*local+phase*.78)
 gyre=.84*sin(.132*local+phase-.6)+.31*cos(.442*local)
 swing=.55+.45*j/5
 return view_frame(a+(3.7*gyre-8*lift)*swing,b+lift*(36+7*sin(phase))+5.9*swing*wave,r+5.2*gyre-6.9*wave)
