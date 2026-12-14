"""Work in the angles of the existing five rings; no imported silhouette.
The rest guide for a lobe is a sinus, a flank, and a tip on each ring.
"""
import numpy as np
from math import pi, sin, cos, exp
import random
counts=(6,8,10,11,10,8,6)
spans=((17,22),(27,33),(38,43),(50,56),(62,68),(72,79),(83,89))
def landmarks(x):
    r=np.linalg.norm(x[421:526]-x[0],axis=-1)
    tip=[a+int(np.argmax(r[a:b]))for a,b in spans]
    sinuses=[14]
    for i,(a,b)in enumerate(zip(tip,tip[1:])):
        a+=3;b-=2
        sinuses.append(a+int(np.argmin(r[a:b])))
    sinuses.append(91)
    result=[]
    for n,t in enumerate(tip):
        for v in sinuses[n:n+2]:
            c=int(round(.46*t+.54*v))
            result.append([v,c,t])
    result.extend([[i,i,i]for i in list(range(91,105))+list(range(14))])
    reach=[]
    for layer in range(5):reach.extend((np.array(result)+1+105*layer).tolist())
    reach.extend([[i]*3 for i in range(526,582)])
    reach.append([0,0,0])
    guide=np.zeros((694,3),np.float32)
    guide[:len(reach)]=np.asarray(reach,np.float32)
    return guide,dict(tips=tip,sinuses=sinuses)
def outline():
    rng=random.Random(11208);U=rng.uniform
    rays=[]
    for j,n in enumerate(counts):
        for wing in (0,1):
            # One large tooth and one smaller tooth between the veins.
            jumps=np.array([U(.848,1.132)for k in range(n)])
            if n>8:jumps[0]*=.848
            lengths=jumps/jumps.sum()
            q=[]
            for k,ds in enumerate(lengths):
                amplitude=U(.042,.068) * (.97 if j in (0,6) else 1.)
                shallow=U(.29,.57) if rng.random()>.11 else .062
                short=U(.303,.446);long=U(.740,.852)
                phases=[(0.,-.16),(.151,.014),(short,shallow),(short+.126,-.09),(long-.168,.073),(long,1.)]
                for u,offset in phases:
                    t=float(np.sum(lengths[:k])+ds*u)
                    roll=max(0.,sin(pi*t))
                    fade=min(1.,roll*3.33)
                    tooth=amplitude*offset*fade
                    bulge=(.43+.09*sin(13*wing+3*j))*(4*t*(1.-t))
                    skirt=.118 if (j==0 and wing==0)or(j==6 and wing==1)else .058
                    rim=skirt*(1.+.38*sin(3*j+wing*4.57))*sin(pi*t)**1.63*(1.-.41*t)
                    taper=.053*exp(-(t/.093)**2) if (j>0 or wing) and (j<6 or not wing) else 0.
                    sharp=.023*exp(-((1-t)/.108)**2)
                    wt=np.array([(1-t)*(1-bulge),bulge,t*(1-bulge)])*(1.+rim-taper+sharp)
                    raised=exp(-((1-t)/.036)**2)
                    sweep=sin(6.65*t-.554*j)*.0056+sin(16*t+j*1.18)*.0025
                    q.append((2*j+wing,wt,t,tooth,raised,sweep*roll, n,k+u,long))
            if wing:
                q=q[:0:-1]
                q.insert(0,(2*j+1,np.array([0.,0.,1.023]),1.,0.,1.,0.,n,n,.8))
            rays.extend(q)
    for k in range(28):
        rays.append((14+k,np.array([1.,0.,0.]),0.,0.,0.,0.,0,0.,.8))
    assert len(rays)==12*sum(counts)+28
    return rays
def create():
    rays=outline();width=len(rays);rng=random.Random(11207)
    # Each point reads three indexed source vertices and their deformed positions.
    root=42*5+56
    refs=[];weights=[];lift=[];vein=[];collars=[];features=[];faces=[];mats=[]
    def point(ref,wt,displace,uv,relative,features1):
        refs.append(ref);weights.append(wt);lift.append(displace)
        vein.append(uv);collars.append(relative);features.append(features1)
    point(root,(1.,0.,0.),(0.,0.,0.),(0.,0.,1.),(0.,0.,0.),(0.,0.,0.))
    def face(v,m=0):faces.append(v);mats.append(m)
    for band in range(5):
        r=(band+1)*.2
        for i,(seg,coeff,t,tooth,spine,dz,n,coord,phase)in enumerate(rays):
            f=r*r*r
            tooth*=max(0.,(r-.73)/.27)
            # The original marginal shape keys still supply the torsion and cup.
            w=coeff*(1.+tooth)
            z=dz*r**1.67 + spine*(.00288-.00233*r)*min(1.,r*3.)
            if n:
                z+=.0019*sin(coord*pi*2. + seg)*r**1.9*(1.-spine)
            slot=seg+42*band
            point(slot,w,(0.,0.,z),((coord+.136*n)*r-.136*n,phase,t),
                  (t,r,1. if n else 0.),(tooth,spine,float(n)))
            a=1+band*width+i;b=1+band*width+(i+1)%width
            if band==0:face((0,b,a))
            else:face((a-width,b-width,b,a))
    start=len(refs)
    for k in range(56):
        ring=k//8;w=k%8
        a=2*pi*w/8.
        swell=(.0028,.00187,.00068,.00014,0.,.00039,.00199)[ring]
        point(42*5+k,(1.,0.,0.),(swell*cos(a),0.,swell*sin(a)),(0.,0.,0.),(0.,0.,0.),(0.,0.,0.))
        if ring:
            m=start+k;b=start+8*ring+(w+1)%8
            face((m-8,b-8,b,m),1)
    face(tuple(reversed(range(start,start+8))),1)
    # Small tufts sit beneath the node where the blade meets its petiole.
    tufts=len(refs)
    for j in range(22):
        phi=2.*pi*j/22.+rng.uniform(-.12,.12)
        v=np.array([cos(phi),sin(phi),0.])
        perp=np.array([-v[1],v[0],0.])
        span=rng.uniform(.00013,.000286);rise=rng.uniform(.0048,.0113)
        inside=rng.uniform(.0003,.00233)
        idx=len(refs)
        for k,f in enumerate((0.,.46,1.)):
            u=v*(inside+.0063*f)
            u[2]=-.00011-rise*f+.0022*f*f
            for side in (-1.,1.):
                point(root,(1.,0.,0.),u+side*(1.-.95*f)*span*perp,(0.,0.,0.),(0.,0.,0.),(0.,0.,0.))
            if k:
                x=idx+2*k
                face((x-2,x-1,x+1,x),2)
    return dict(width=width,petiole=start,fuzz=tufts,refs=np.asarray(refs,'i'),weights=np.asarray(weights,'f'),lift=np.asarray(lift,'f'),vein=np.asarray(vein,'f'),collars=np.asarray(collars,'f'),features=np.asarray(features,'f'),faces=faces,mats=mats)
def sample(x,guide,stencil):
    p=np.asarray(x[guide[stencil['refs']].astype('i')],float)
    base=np.sum((p-x[0])*stencil['weights'][:,:,None],axis=1)+x[0]
    out=np.array(stencil['refs'])
    valid=out<210
    out[valid]=out[valid]%42+168
    ref=np.asarray(x[guide[out].astype('i')],float)
    target=np.sum((ref-x[0])*stencil['weights'][:,:,None],axis=1)*stencil['collars'][:,1,None]+x[0]
    base[valid,:2]=.09*base[valid,:2]+.91*target[valid,:2]
    return base+stencil['lift']

