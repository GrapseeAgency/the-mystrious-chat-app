"""A pair of curved shells: the mouth is not an alpha mask.
All distances here are metres. The native node group maps each table to
the corresponding existing fruit's axis, width, proportion and dates.
"""
from math import sin,cos,pi,exp,sqrt
import numpy as np
NROW=27
AXIS=.147
RIB=(-1.,-.92,-.61,0.,.61,.92,1.)
NC=2*len(RIB)
# The 3 surfaces within each cross-section are nap, polished lining
# and the narrow suture. The same indexed grid runs through every fold.
def measure(p):
    assert p.shape==(361,3)
    rings=p[10:253].reshape(NROW,9,3);center=rings.mean(1)
    stitch=p[253:].reshape(NROW,4,3).mean(1)-center
    z=np.array([0.,0.,-1.]);x=stitch[13].copy();x[2]=0.;x=normal(x)
    y=np.cross(z,x);basis=np.stack([x,y,z],axis=1)
    local=(center-center[0])@basis;span=local[-1,2]
    assert .138<span<.159
    assert np.linalg.norm(p[5:10].mean(0)-center[0])<1e-6
    width=np.linalg.svd(rings-center[:,None,:],compute_uv=False)[:,0]*np.sqrt(2./9.)
    peaks=np.where((width[1:-1]>width[:-2])&(width[1:-1]>width[2:]))[0]+1
    assert peaks.tolist()==[8,14,20]
    return center[0]-z*.000246,basis,np.array([1.,1.,(span+.000246)/AXIS]),local[:,:2],width
def register(p):
    global arc,radius
    _,_,_,arc,radius=measure(p)
def form(count):
    assert count==3
    return tuple(i/26. for i in (8,14,20))
def fade(u):
    x=min(max(float(u),0.),1.)
    return x*x*(3-2*x)
def normal(x):
    return x/(np.linalg.norm(x,axis=-1,keepdims=True)+1e-18)
def baseline(t,v):
    u=t*26.;k=max(0,min(25,int(u)));f=u-k
    x,y=arc[k]*(1-f)+arc[k+1]*f
    return np.array([x,y,AXIS*t])
def axes(t,v):
    z=normal(baseline(t+.0001,v)-baseline(t-.0001,v))
    a=.067*sin(pi*t*1.07)*cos(1.29*v)+.061*sin(4.18*t)*(1.-t)
    x=np.array((cos(a),sin(a),0.))
    y=normal(np.cross(z,x))
    return np.cross(y,z),y,z
def grid(v,count):
    poses=[];faces=[];slots=[];nap=[]
    formid=form(count)
    s=np.linspace(0.,1.,NROW)
    # First the beans distend the leathery wall. Then the seam gives at
    # the beak, the two valves part and only later turn to expose the lining.
    for stage,(filled,roll,travel) in enumerate([(0.,0.,0.),(1.,0.,0.),(1.,.0,.087),(1.,.016,.278),(1.,.23,.635),(1.,.61,.934),(1.,1.,1.),(1.,.89,.967)]):
     verts=[]
     for polarity in (+1,-1):
        x0,y0,z0=[np.stack(a)for a in zip(*(axes(t,v) for t in s))]
        centers=np.stack([baseline(t,v)for t in s])
        # Integrate tangents rather than pushing the tip in a straight line.
        # The valves spring apart with slightly different pitch. Drying makes
        # them shorten along the axis as the edge curls around it.
        curl=roll*(.95+polarity*.05)
        pitch=(4.04+.27*sin(1.3*v)+.25*polarity)
        h=pitch*(s**1.10)*curl
        c=(.26+.075*cos(v))*roll
        k=(.37+.037*sin(v+polarity))*travel
        outward=k*(1.19-.65*s)+c*np.sin(h+.417*v)
        across=c*np.cos(h+.417*v)*(.86+.14*polarity)
        if stage==2:outward*=s**1.67
        if stage==3:outward*=.4+.6*s
        direction=normal(z0+(polarity*outward)[:,None]*y0+(across*polarity)[:,None]*x0)
        if stage>1:
            ds=np.linalg.norm(np.diff(centers,axis=0),axis=1)
            centers[1:]=centers[0]+np.cumsum(normal(direction[1:]+direction[:-1])*ds[:,None]*(1.-.047*curl),axis=0)
        secondary=normal(np.cross(direction,x0))
        first=np.cross(secondary,direction)
        # Handedness reverses between the two halves.
        x=first*np.cos(h)[:,None]+secondary*(np.sin(h)*polarity)[:,None]
        y=np.cross(direction,x)*polarity
        for i,t in enumerate(s):
            stop=fade((t-.036)/.19)
            cone=fade((1.-t)/.16)
            neck=(.117+.883*stop)*(.06+.94*cone)
            swell=max(exp(-((t-u)/(.085+.005*sin(v+8*u)))**2)for u in formid)
            waist=.818+.164*swell*filled+.081*(1-filled)+.016*sin(23*t+v)
            span=radius[i]*(.922+.077*filled+.019*sin(15*t+v))
            relief=(.00217+filled*(.00117+.00118*swell))*min(1.,radius[i]/.00725)
            for j,w in enumerate(RIB+RIB[::-1]):
                # Rounded broken ridge, gently pinched between the seeds.
                outside=j<len(RIB)
                fold=1.-abs(w)**2.45
                seam=.00013*(1.-fold)*(.4+.6*cos(t*53+v+w))*neck
                tall=relief*fold*(1.-.14*curl)
                thick=(.35+.65*neck)*(.00034+.000096*fold)
                d=tall+(thick+seam if outside else -.000138*max(.35,neck))
                drift=.029*sin(2.1*v+9*t)+.016*sin(39*t+v+w)
                lateral=span*w*(1.+drift*w)
                if not outside:lateral*=.986
                # Moves fibres at the fine rim without detaching the seam.
                axial=neck*(w*w*.00037*sin(22*t+v)+w*.00053*sin(4*t))
                verts.append(centers[i]+x[i]*lateral+y[i]*d+direction[i]*axial)
                if stage==0:nap.append(float(outside and i>1 and i<NROW-1))
     poses.append(np.stack(verts))
    for side in (0,1):
        off=side*NROW*NC
        def face(indices,slot):
            faces.append([z+off for z in (indices if side==0 else indices[::-1])])
            slots.append(slot)
        for i in range(NROW-1):
            for j in range(NC):
                k=i*NC+j;t=i*NC+(j+1)%NC
                face([k,k+NC,t+NC,t],2 if j in (len(RIB)-1,NC-1)or i<2 or i>NROW-3 else int(j>=len(RIB)))
        for j in range(len(RIB)-1):
            low=NC-1-j
            face([j,j+1,low-1,low],2)
            face([(NROW-1)*NC+k for k in (j,low,low-1,j+1)],2)
    return np.stack(poses),faces,slots,np.array(nap)

def bridges(poses,faces,slots,pile,v,count):
    """Short funicles retained on one lip. Thread bases follow that lip;
    the far ends draw away from the seed as the seam opens."""
    ws=[];sides=6;loops=6;old=poses.shape[1]
    for j,t in enumerate(form(count)):
      k=t*(NROW-1);b=int(k);a=k-b
      def at(pose):
         shell=pose[:NROW*NC].reshape(NROW,NC,3)
         return shell[b]*(1.-a)+shell[b+1]*a
      ref=at(poses[1])
      x,y,z=axes(t,v)
      end=baseline(t,v)+x*.00519+z*.000432
      stages=[]
      for q,pose in enumerate(poses):
        r=at(pose)
        root=.651*r[len(RIB)-1]+.349*r[len(RIB)-2]
        root+=.32*(r[len(RIB)]-r[len(RIB)-1])
        axis=normal(r[len(RIB)-1]-r[0])
        side=normal(r[3]-r[10])
        up=normal(np.cross(axis,side))
        shift=root-(.651*ref[6]+.349*ref[5]+.32*(ref[7]-ref[6]))
        scale=[.52,1.,1.,.775,.638,.55,.543,.531][q]
        free=end if q==1 else (end+shift if q<3 else root-axis*scale*.0042+side*.00013+up*.0006)
        arr=[]
        radial=normal(free-root)
        a1=normal(np.cross(up,radial));a2=normal(np.cross(radial,a1))
        for row in range(loops):
            u=row/(loops-1.)
            center=(1-u)*root+u*free+side*sin(pi*u)*.000383+up*sin(pi*u)*.000185
            for f in range(sides):
                arg=2*pi*f/sides
                width=[.00056,.000386,.000341,.00029,.00036,.00049][row]
                arr.append(center+width*(a1*cos(arg)+a2*sin(arg)*.895))
        stages.append(np.stack(arr))
      ws.append(np.stack(stages))
      off=old+sides*loops*j
      for i in range(loops-1):
        for h in range(sides):
            l=off+i*sides+h;r=off+i*sides+(h+1)%sides
            faces.append([l,r,r+sides,l+sides]);slots.append(1)
      faces.extend([[off+i for i in reversed(range(sides))],[off+i+(loops-1)*sides for i in range(sides)]])
      slots.extend([1,1])
    return np.concatenate([poses]+ws,axis=1),faces,slots,np.r_[pile,np.zeros(sides*loops*count)]
