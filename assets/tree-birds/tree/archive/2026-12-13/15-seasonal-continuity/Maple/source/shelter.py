"""Windrows. Calculate the contact bed and the shelter behind an open strip.
All working points are in the same world space as the inherited leaf fields.
"""
import numpy as np
from math import floor
def read(o,k):
    v=o.data.attributes[k]
    name,m,dt=('vector',3,'f')if v.data_type=='FLOAT_VECTOR'else('value',1,'i'if v.data_type=='INT'else'f')
    a=np.empty(len(o.data.vertices)*m,dt);v.data.foreach_get(name,a)
    return a.astype(float) if m==1 else a.reshape(-1,3).astype(float)
def store(o,k,p):
    isvector=p.ndim>1
    o.data.attributes.new(k,'FLOAT_VECTOR'if isvector else'FLOAT','POINT')
    o.data.attributes[k].data.foreach_set('vector'if isvector else'value',np.asarray(p,'f').ravel())
def smooth(v):
    v=np.clip(v,0.,1.)
    return v*v*(3.-2.*v)
class Meadow:
    # An envelope, not a collision mesh. Resolve the thickest tuft in a
    # 14 mm neighbourhood of each patch. Neighbouring cells may support
    # a blade only if it spans them.
    names=['Garden | broken moss in the shade','Clearing | low grass between patches of moss',
       'Under the keys | moss hummocks','Under the keys | fine grass','Acer | blades in the low light']
    step=.0135
    def __init__(self,D,g):
        self.grid=np.zeros((840,840),'f');self.observations=[]
        for name in self.names:
            o=D.objects[name].evaluated_get(g);m=o.data
            f=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',f)
            M=np.asarray(o.matrix_world);p=f.reshape(-1,3)@M[:3,:3].T+M[:3,3]
            j=(p[:,2]>.0)&(p[:,2]<.119)
            a,b=self.cell(p[j,:2])
            np.maximum.at(self.grid,(a,b),p[j,2])
            self.observations.append([name,len(m.vertices),int(j.sum()),float(p[:,2].min()),float(p[:,2].max())])
    def cell(self,p):
        return np.clip(np.round(p/self.step).astype('i')+420,4,835).T
    def bed(self,p,radius):
        a,b=self.cell(p)
        h=np.zeros(len(p));ht=np.zeros(len(p))
        for i in range(-3,4):
            for j in range(-3,4):
                d=self.step*(np.hypot(i,j))
                g=self.grid[a+i,b+j]
                k=smooth((radius+.016-d)/.018)
                h=np.maximum(h,(g-.41*d)*k)
                ht=np.maximum(ht,g*k)
        return h,ht
def rollout(o,rand,variants,ground):
    q=read(o,'landing_point_m');n=len(q);length=read(o,'chord_m')
    angles=read(o,'ground_facing')
    variant=read(o,'variant').astype('i')
    v=rand.random((n,8))
    # A narrow eddy curls around the foot, with leaves caught parallel to an
    # opening in the bank. Broad exposed ground retains fewer whole leaves.
    x,y=q[:,:2].T.copy()
    sc=.146*np.sin(5.9*x+2.27*y)+.278*np.sin(x*2.75-y*1.28+1.38)
    pulse=1.7*y-.63*x+.145*np.sin(3.6*x)+sc
    b=np.sin(3.64*pulse)
    stripe=.5+.5*np.cos(3.64*pulse)
    trough=np.exp(-((y+.48-.143*np.sin(3.6*x))/.23)**2)*np.exp(-((x-.05)/1.34)**2)
    rim=smooth((.9-np.hypot(x,y))/.4)
    x+=.067*b+.103*np.sin(2.7*y-1.88*x+.42)+.038*v[:,0]
    y-=.104*b+.09+.064*stripe+.041*np.cos(9.2*x+6.17*y)
    radius=np.hypot(x,y);vec=np.c_[x,y]/np.maximum(.001,radius)[:,None]
    # Keep resting blades outside the wood. Retain an open channel at the shoulder.
    rmin=.332+.036*np.cos(np.arctan2(y,x)*4.9)+.059*v[:,3]
    q[:,:2]=vec*(radius+smooth((rmin+.06-radius)/.118)*(rmin+.018-radius))[:,None]
    q[:,:2]+=vec*.035*v[:,2:3]*rim[:,None]
    angle_x,angle_y,angle_z=angles.T
    # Resolve the folded blade rather than simply placing its origin at the floor.
    # Z component of an XYZ Euler is independent of yaw.
    axis=np.stack([-np.sin(angle_y),np.sin(angle_x)*np.cos(angle_y),np.cos(angle_x)*np.cos(angle_y)],axis=1)
    underside=np.empty(n)
    for i,verts in enumerate(variants):
        j=np.flatnonzero(variant==i)
        if len(j):underside[j]=np.min(axis[j]@verts.T,axis=1)*length[j]
    # Aim toward each lamina's centre of mass. Its size is meaningful, so
    # bigger blades can bridge wider gaps and ride higher on the same turf.
    heel=q[:,:2]+length[:,None]*.45*np.stack([-np.sin(angle_z),np.cos(angle_z)],axis=1)
    high,contacts=ground.bed(heel,.31*length)
    nest=smooth((high-.006)/.039)
    lee=np.clip(.033+.5*stripe+.24*nest+.3*trough+.13*rim,.04,1.)
    base=np.clip(high*(.50+.29*v[:,1])-.001,.0003,.046)
    drift_angle=.13+.43*np.sin(pulse+.79)+.92*(v[:,2]-.5)
    distance=length*(.079+.987*v[:,5])*(1.-.729*lee)
    skid=distance[:,None]*np.c_[np.cos(drift_angle),np.sin(drift_angle)]
    stop=heel+skid
    fit,targets=ground.bed(stop,.31*length)
    seat=np.clip(fit*(.47+.29*v[:,1])-.002,.00028,.044)
    # Landing angle, web and petiole are the original variant's own.
    q[:,2]=base-underside
    slide=np.c_[skid,seat-base]
    # Leaves blown into shelter last into the next spring without becoming
    # live foliage again. Shorter persistence represents burial and redistribution.
    u=v[:,4]
    long=u < (.037+.547*lee**2)
    rest=read(o,'retention')
    duration=np.where(long,39.+49.*v[:,6]+44.*lee,5.+14.*v[:,7]+11.*lee)
    duration+=np.minimum(16.,.68*np.maximum(0.,rest-12.))
    duration=np.minimum(duration,148.)
    for name,val in [('wr_touch',q),('wr_slide',slide),('wr_age_limit',duration),('wr_shelter',lee)]:
        store(o,name,val)
    o.data.update()
    return dict(points=n,long_lived=int(long.sum()),at_grass=int((high>.001).sum()),mean_roll_mm=round(float(distance.mean()*1000),4),
        bottom_mm=[round(float(1000*seat.min()),5),round(float(1000*seat.max()),5)],
        maximum_shift_m=round(float(np.linalg.norm(q[:,:2]-read(o,'landing_point_m')[:,:2],axis=1).max()),5))

