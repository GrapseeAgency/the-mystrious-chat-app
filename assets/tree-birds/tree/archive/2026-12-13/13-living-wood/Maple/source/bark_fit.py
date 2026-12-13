"""Fit the surface of the existing leader and three lateral bark sheets to their own woody rings.
NumPy only. Project samples onto the inherited ordered trunk and branch cuts. Preserve the
original shape keys and return additional offsets, not replacement surfaces.
"""
import numpy as np
pi=np.pi
def norm(x):
    return np.sqrt(np.sum(x*x,axis=-1))
def unit(x):
    return x/np.maximum(norm(x)[...,None],1.e-9)
def smooth(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)
def matrix(P,K,main):
    # Tangent frame of the inherited ring. Trunk rings are level; three
    # side limbs use parallel-transport frames along their existing spines.
    c=P.mean(1)
    ex=unit(P[:,0]-c);ey=unit(P[:,P.shape[1]//4]-c)
    normal=unit(np.cross(ex,ey))
    if main:
        normal=np.tile((0.,0.,1.),(len(P),1))
        if np.median(np.cross(ex,ey)[:,2])<0:normal=-normal
    return c,ex,ey,normal
def assignments(base,main,p):
    c,u,v,n=matrix(base,None,main)
    span=base.shape[1]
    if main:
        axis=np.interp(p[:,2],c[:,2],np.arange(len(c)))
    else:
        dif=p[:,None]-c
        near=np.argmin(np.sum(dif*dif,axis=-1),axis=1)
        sign=np.sum(n[near]*(p-c[near]),axis=-1)*np.sign(np.sum(n[near]*np.gradient(c,axis=0)[near],axis=1))
        i0=np.clip(near-(sign<0).astype(int),0,len(c)-2)
        f0=np.sum((p-c[i0])*n[i0],axis=1)
        f1=np.sum((p-c[i0+1])*n[i0+1],axis=1)
        axis=i0+np.clip(np.divide(f0,(f0-f1),out=np.zeros_like(f0),where=(abs(f0-f1)>1.e-8)),0.,1.)
    i=np.clip(np.floor(axis).astype(int),0,len(c)-2);q=(axis-i)[:,None]
    def interp(w):return (1.-q)*w[i]+q*w[i+1]
    d=p-interp(c)
    x=np.sum(d*unit(interp(u)),axis=1);y=np.sum(d*unit(interp(v)),axis=1)
    theta=(np.arctan2(y,x)*span/(2.*pi))%span
    return axis,theta,np.hypot(x,y)
def sample(r,h,a):
    i=np.clip(h.astype(int),0,len(r)-2);j=a.astype(int);v=j%r.shape[1];w=(j+1)%r.shape[1]
    return (r[i,v]*(1.-(a-j))+r[i,w]*(a-j))*(1.-(h-i))+(r[i+1,v]*(1.-(a-j))+r[i+1,w]*(a-j))*(h-i)
def filter_cell(x,h,w,maxmode=False):
    def mix(a,b,c):return np.maximum.reduce([a,b,c]) if maxmode else .25*(a+2.*b+c)
    t=x.copy()
    for k in range(h):
        b=np.pad(t,((1,1),(0,0)),mode='edge')
        t=mix(b[:-2],b[1:-1],b[2:])
    for k in range(w):
        t=mix(np.roll(t,1,1),t,np.roll(t,-1,1))
    return t
def fit(base,T,p,main):
    c=base.mean(1)[:,None,:]
    r=norm(T-c)
    h,a,b=assignments(base,main,p)
    j=np.rint(a).astype(int)%r.shape[1];i=np.rint(h).astype(int)
    needed=(.00355+.034*b if main else .0016+.032*b)
    extra=b+needed-sample(r,h,a)
    delta=np.zeros_like(r)
    np.maximum.at(delta,(i,j),extra)
    # Surround each wood sample by a larger smooth patch. Height and
    # angle have different scale on the bole and the three scaffold arms.
    broad=filter_cell(delta,4 if main else 1,5 if main else 2,True)
    blurred=filter_cell(broad,10 if main else 3,10 if main else 3)
    pad=np.maximum(broad-blurred,0.)
    out=blurred+filter_cell(pad,4 if main else 2,4 if main else 2)
    if not main:
        # Remaining distal sections become fine red twigs, not swollen
        # branches. No bark pads over a child narrower than its own bend.
        u=np.arange(len(out))/(len(out)-1.)
        out*=smooth((.93-u)/.23)[:,None]
        pad=smooth((.41-u)/.14)[:,None]
        out=np.minimum(out,.0017+.00125*pad+r*(.71+.62*pad))
    else:
        out*=smooth((len(out)-1.-np.arange(len(out)))/3.)[:,None]
    return out[:,:,None]*unit(T-c)
def collar(base,T,main,parentage):
    # Geometry accumulated at the two real low fork exits. The external
    # ridge is narrower on the top, with the slung collar below it.
    c=base.mean(1)[:,None];v=T-c
    arc=np.arctan2(v[:,:,1],v[:,:,0])
    if main:
        z=base[:,:,2]
        center=2.78-.60*(z-.275)
        d=np.arctan2(np.sin(arc-center),np.cos(arc-center))
        rad=norm(v)
        thickness=rad[:,0]*.0+np.mean(rad,axis=1)
        shoulder=np.interp(.263,z[:,0],thickness)
        size=np.clip(shoulder*.46,.014,.071)
        q=(z-.241-.060*shoulder)/size
        cross=d*(shoulder/size)
        band=np.sqrt((cross-.143*q)**2+(q/1.26)**2)
        high=smooth((q+.36)/1.12)
        low=(1.-high)
        roll=.19*low*np.exp(-((band-1.17)/.44)**2)
        shell=.114*np.exp(-.67*(cross*cross+(q-.02)**2))
        seam=.138*high*np.exp(-((band-1.16)/.19)**2)
        inner=-.024*high*np.exp(-((band-1.39)/.16)**2)
        line=.07*smooth((q-1.23)/.5)*np.exp(-((cross+.045*q-.27)/.29)**2-((q-1.48)/1.26)**2)
        return size*(roll+shell+seam+inner+line)[:,:,None]*unit(v)
    cumul=np.r_[0.,np.cumsum(norm(np.diff(c[:,0],axis=0)))]
    u=unit(v);belt=norm(v)
    rise=np.clip(u[:,:,2],-1.,1.)
    # Radius of the union moves the visible edge along the arm as the
    # parent puts on wood. The fold travels with that edge.
    r0=float(belt[0].mean())
    r1=parentage
    center=max(.015,r1-.009)+.58*r0
    run=(cumul[:,None]-center)/max(r0,.008)
    bank=np.exp(-((run-.27-.39*rise)/1.0)**2)*(.095-.055*rise)
    raised=.036*np.exp(-((run-.65-.17*rise)/.24)**2)
    return u*(belt*(bank+raised))[:,:,None]

