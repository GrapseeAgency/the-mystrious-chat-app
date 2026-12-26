"""Genuine continuous one-panel cambial lateral root. The four exact
original root skin boundary vertices are shared, original non-socket
faces and all old coordinate payloads are retained. New 8-sided taper
begins as a buried zero-length cambial bud and grows along a shallow
curved underground arc, preserving root socket topology. No native.
"""
import numpy as np,math,collections
RING=11;OLD=13*11;SIDES=8;ARC=np.array([.065,.19,.34,.52,.70,.86,1.]);RAD=np.array([1.13,1.,.85,.64,.43,.25,.055]);UP=np.array([0.,0.,1.])
def unit(v):
 l=np.linalg.norm(v);assert l>1.e-10;return v/l
def smooth(x):
 q=float(np.clip(x,0.,1.));return q*q*q*(q*(q*6.-15.)+10.)
def oldfaces():
 f=[(j*RING+k,j*RING+(k+1)%RING,(j+1)*RING+(k+1)%RING,(j+1)*RING+k)for j in range(12)for k in range(RING)];return f+[tuple(range(RING-1,-1,-1)),tuple(12*RING+k for k in range(RING))]
def topology(face):
 F=oldfaces();assert 0<=face<132;p=F[face];new=[]
 for i in range(4):
  a,b=p[i],p[(i+1)%4];u,v,w=OLD+2*i,OLD+(2*i+1)%SIDES,OLD+(2*i+2)%SIDES
  new.extend([(a,b,v),(a,v,u),(b,w,v)])
 for j in range(len(ARC)-1):
  for i in range(SIDES):
   a=OLD+j*SIDES+i;b=OLD+j*SIDES+(i+1)%SIDES;new.append((a,b,b+SIDES,a+SIDES))
 new.append(tuple(OLD+(len(ARC)-1)*SIDES+i for i in range(SIDES)))
 keep=F[:face]+F[face+1:];allf=keep+new;ed=collections.Counter();dr=collections.Counter()
 for f in allf:
  for a,b in zip(f,np.roll(f,-1)):
   ed[tuple(sorted((a,int(b))))]+=1;dr[(a,int(b))]+=1
 assert all(v==2 for v in ed.values()) and all(dr[a,b]==dr[b,a]==1 for a,b in ed)
 used=set(x for f in allf for x in f);nv=OLD+len(ARC)*SIDES;assert used==set(range(nv))and nv-len(ed)+len(allf)==2
 return allf,keep,new,p

def geometry(old,face,date,start,finish,width=.245,length_ratio=5.5,curve=.105,down=.29):
 old=np.asarray(old,dtype='f8');assert old.shape==(13,11,3)
 j,k=divmod(face,RING);C0=old.mean(1);T=unit(C0[min(12,j+1)]-C0[j]);Txy=unit(T*np.array([1.,1.,0.]));f=oldfaces()[face];p=old.reshape(-1,3)[list(f)];C=(p[0]+p[2])*.5
 N=unit(np.cross(p[1]-p[0],p[2]-p[0])+np.cross(p[2]-p[0],p[3]-p[0]));assert np.dot(N,C-(C0[j]+C0[j+1])*.5)>0.
 side=N- np.dot(N,Txy)*Txy;side[2]=0.;S=unit(side);out=.78*S+.63*Txy;Dxy=unit(out);Vxy=unit(.90*S+.435*Txy)
 # Physical lateral extends from its own cambial surface, then continues
 # outward and gradually deeper. Root-local taper tied to actual cambial
 # radial supply, age growth never seasonal on/off.
 grow=smooth((date-start)/(finish-start));rad0=float(np.sqrt(np.mean(np.sum((old[j:j+2]-C0[j:j+2,None,:])**2,axis=-1))));assert rad0>0.
 radius=rad0*width*grow;length=rad0*length_ratio*grow
 # Equal-volume-style monotonic short lateral; old radius growth and
 # exact material axis determine size. No new generic trunk diameter.
 assert length<=.36 and radius<=.019
 root=[];cent=[];p0=p[0]-C
 if grow==0.:
  return np.concatenate([old.reshape(-1,3),np.repeat(C[None],len(ARC)*SIDES,axis=0)]).astype('f4'),dict(grow=grow,length=0.,radius=0.,source_face_outward_normal=N.tolist(),source_patch_center=C.tolist(),source_material_local_parent_rms_radius_m=rad0,root_centerline=np.repeat(C[None],len(ARC),axis=0).tolist())
 # The initial outbound direction must be genuinely toward the removed
 # original side skin, not across the remaining old solid root.
 d0=unit(.70*Dxy+.30*N-.05*UP);assert np.dot(d0,N)>.25
 # Rotate the eight perimeter positions using the original face corner
 # orientation, preserving winding into the real lateral root collar.
 B0=unit(p0-np.dot(p0,d0)*d0);Q0=np.cross(d0,B0);w=p-C;theta=np.mod(np.arctan2(w@Q0,w@B0),2.*math.pi);theta[0]=0.;assert np.all(np.diff(theta)>1.e-5)and np.all(np.diff(np.r_[theta,2.*math.pi])<math.pi-1.e-5)
 ts=np.r_[theta,2.*math.pi];aa=np.empty(SIDES);aa[::2]=ts[:-1];aa[1::2]=.5*(ts[:-1]+ts[1:])
 for i,u in enumerate(ARC):
  # Slight root-local outward bend; z starts near the existing old bark
  # side and sinks smoothly. Early burgeoning root stays small.
  tangent=unit((1.-u)*Dxy+u*Vxy+UP*(.05-2*down*u))
  if i==0:tangent=d0
  pth=C+length*(u*Dxy+curve*u*u*S+UP*(.05*u-down*u*u))
  if i==0:pth=C+d0*(max(radius*.7,length*u))
  # The actual asymmetric, material-attached collar frame is
  # transported along its curved root axis with minimum rotation. Earlier
  # code projected a long old skin panel onto the *far tip* tangent even
  # after regular rounding, where that panel can become edge-on. This was
  # a real incorrect geometric dependency in the Silk distal candidate.
  # Only the true outward first collar plane defines original azimuths.
  rot=np.cross(d0,tangent);cs=float(np.dot(d0,tangent));assert cs>-.5
  B=B0+np.cross(rot,B0)+np.cross(rot,np.cross(rot,B0))/(1.+cs);B=unit(B-np.dot(B,tangent)*tangent);Q=np.cross(tangent,B)
  blend=smooth((u-.065)/.45);ang=(1.-blend)*aa+blend*np.arange(SIDES)*2.*math.pi/SIDES
  # All old polygon windings were outward, tangent aligned with outward
  # face. Even ring vertices are ordered with that same physical face.
  ring=pth+radius*RAD[i]*(np.cos(ang)[:,None]*B+np.sin(ang)[:,None]*Q)
  root.extend(ring);cent.append(pth)
 return np.concatenate([old.reshape(-1,3),np.asarray(root)]).astype('f4'),dict(grow=grow,length=length,radius=radius,source_face_outward_normal=N.tolist(),source_patch_center=C.tolist(),source_material_local_parent_rms_radius_m=rad0,root_centerline=np.asarray(cent).tolist())
def tri(faces,fan):
 out=[]
 for f in faces:
  f=f if fan==0 else f[1:]+f[:1];out.extend((f[0],f[j],f[j+1])for j in range(1,len(f)-1))
 return np.asarray(out,dtype='i4')
