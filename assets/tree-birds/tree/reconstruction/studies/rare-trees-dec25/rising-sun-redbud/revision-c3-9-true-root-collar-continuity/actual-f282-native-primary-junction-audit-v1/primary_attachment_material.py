"""Keep each real original aerial node on the same measured cambial
surface material edge as its host shape changes; no new organs/dimensions.
Native author/stock later consumes these independent physical source math
and exact original source clock/donor/point data.
"""
import numpy as np
from cambial_wood import mapped,reach
from root_collar_fairing import unit
def ring(x,a,L,k,seat,f):
 b,n,t=L[k];r=np.maximum(reach(a[k],f),.00018);u=min(float(seat),reach(a[k],f));v=mapped(t,r);j=int(np.clip(np.searchsorted(v,u,side='right')-1,0,len(v)-2));tau=float(np.clip((u-v[j])/max(v[j+1]-v[j],1e-15),0,1))
 p0=x[b+j*n:b+(j+1)*n].astype(float);p1=x[b+(j+1)*n:b+(j+2)*n].astype(float)
 return (1-tau)*p0+tau*p1,(j,tau)
def frame(r,v):
 c=r.mean(0);n=len(r);res=r-c;A=unit(np.cross(res[0],res[n//4]));N=unit(v-A*(v@A));V=unit(np.cross(A,N));return c,np.stack((N,V,A),1)
def material_seat(x,y,a,L,row,f,normal=None):
 k=row['owner'];o,ij=ring(x,a,L,k,row['seat'],f);p,ij2=ring(y,a,L,k,row['seat'],f);assert ij==ij2;N=np.asarray(row['normal'] if normal is None else normal,float)
 C=o.mean(0);Z=p.mean(0);out0=C.copy();out1=Z.copy();fac=0.;edge=-1
 if np.linalg.norm(N)<1e-9:
  R=np.eye(3);return out0,out1,R,{'changedRing':not np.array_equal(o,p),'actualCenterSourceSeat':True,'sourceRingIndex':ij[0],'sourceRingFraction':ij[1]}
 r=o-C;n=len(r);A=unit(np.cross(r[0],r[n//4]));normal0=unit(N-A*(N@A));assert np.linalg.norm(normal0)>.999999;V=np.cross(A,normal0);X=r@normal0;Y=r@V;Y1=np.roll(Y,-1);X1=np.roll(X,-1);den=Y1-Y;t=np.divide(-Y,den,out=np.full_like(Y,-1.),where=np.abs(den)>1e-18);hit=X+t*(X1-X);valid=(t>=-1e-7)&(t<=1+1e-7)&(hit>1e-12)
 assert valid.any();edge=int(np.argmin(np.where(valid,hit,np.inf)));fac=float(np.clip(t[edge],0,1));m=(edge+1)%n;u0=r[edge]*(1-fac)+r[m]*fac;u1=(p[edge]-Z)*(1-fac)+(p[m]-Z)*fac;out0=C+.97*u0;out1=Z+.97*u1
 _,F0=frame(o,u0);_,F1=frame(p,u1);R=F1@F0.T;assert np.max(np.abs(R@R.T-np.eye(3)))<1e-8 and abs(np.linalg.det(R)-1.)<1e-8
 # A strict inside-polygon witness in the actual measured ring plane.
 q=p-Z;N1=F1[:,0];V1=F1[:,1];X=q@N1;Y=q@V1;Y1=np.roll(Y,-1);X1=np.roll(X,-1);den=Y1-Y;t=np.divide(-Y,den,out=np.full_like(Y,-1.),where=np.abs(den)>1e-18);hit=X+t*(X1-X);valid=(t>=-1e-7)&(t<=1+1e-7)&(hit>1e-12);assert valid.any();dist=float(np.min(hit[valid])-(out1-Z)@N1)
 return out0,out1,R,{'changedRing':not np.array_equal(o,p),'actualOldSourceMaterialEdge':edge,'actualSameMaterialEdgeInterpolationFraction':fac,'actualPhysicalNewRingInsideRadialMarginM':dist,'actualSourceRingIndex':ij[0],'actualSourceRingFraction':ij[1],'actualOldRadialDirection':F0[:,0].tolist(),'actualNewRadialDirection':F1[:,0].tolist()}
def matrix_xyz(R):
 cy=np.hypot(R[0,0],R[1,0]);y=float(np.arctan2(-R[2,0],cy));x=float(np.arctan2(R[2,1],R[2,2])) if cy>1e-10 else float(np.arctan2(-R[1,2],R[1,1]));z=float(np.arctan2(R[1,0],R[0,0])) if cy>1e-10 else 0.
 return np.asarray((x,y,z),dtype='<f4')
