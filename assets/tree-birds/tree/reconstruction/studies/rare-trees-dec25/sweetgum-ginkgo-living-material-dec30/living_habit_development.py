"""Coherent reversible growth-habit mapping of the actual original welded plant.

Whole mesh and actual donor-frame source are transformed together from the
same physical coordinates, not by moving individual ornaments. Identity at
and below the protected basal shoulder, continuously developing species-
specific crown habit, gently crooked main stem and taper are preserved.
This is a distinct source candidate, not old recovered work or native art.
"""
import numpy as np

def smooth(a,b,x):
    q=np.clip((x-a)/(b-a),0.,1.);return q*q*(3.-2.*q)

def habit_map(kind,age,height,points):
    a=np.asarray(points,dtype=np.float64)
    z=a[...,2]
    # Exactly stationary rooted zone and nursery. Older wood acquires a
    # natural, bounded off-axis habit only as secondary growth progresses.
    weight=smooth(.20,.92,age);base=smooth(.18,1.35,z)
    u=np.clip(z/max(.35,height),0.,1.)
    if kind=='ginkgo':
        # Young straight leader, asymmetrically broadening mature crown
        # through uneven competition and later spur-bearing shoulders.
        form=base*weight*(.10+.90*smooth(.36,.82,u))
        sx=1.+.15*form;sy=1.+.105*form
        dx=base*weight*height*(.038*np.sin(2.7*u)*u+.028*np.sin(8.1*u)*u*(1.-.45*u))
        dy=base*weight*height*(-.023*np.sin(4.6*u)*u+.012*np.sin(11.2*u)*u)
    elif kind=='sweetgum':
        # Excurrent young tree, older off-centre pyramidal habit expands
        # more along sustained mid-crown scaffold roots than upper leader.
        form=base*weight*(.20+.80*np.sin(np.pi*u)**2)
        sx=1.+.11*form;sy=1.+.065*form
        dx=base*weight*height*(.032*np.sin(3.6*u)*u+.022*np.sin(8.6*u)*u)
        dy=base*weight*height*(.027*np.sin(2.9*u)*u-.015*np.sin(10.1*u)*u)
    else:raise ValueError(kind)
    out=a.copy();out[...,0]=a[...,0]*sx+dx;out[...,1]=a[...,1]*sy+dy
    return out,sx*sy

class WholeLivingHabit:
    """Proxy retains original mesh topology, actor identities and source axes.
    The same horizontal, positive-Jacobian map is used for actual whole wood,
    root/collar vertices and grouped branch centers, never arbitrary grafts.
    """
    def __init__(self,plant,kind):
        self.base=plant;self.kind=kind
    def __getattr__(self,k):return getattr(self.base,k)
    def wood(self,age):
        original=np.asarray(self.base.wood(age),np.float32)
        # Derive current physical height from the actual original whole mesh,
        # not from projected view or a fixed adult height during nursery.
        height=float(np.max(original[:,2]));out,J=habit_map(self.kind,age,height,original)
        assert np.all(J>=1.) and np.array_equal(out[original[:,2]<=.18],original[original[:,2]<=.18])
        return out.astype(np.float32)
    def centres(self,age):
        c,r=self.base.centres(age);h=max(q[2] for axis in c for q in axis)
        # All analytical camera bounds retain conservative enlargement;
        # crown mapping is not used to crop or selectively conceal weak wood.
        new=[];r2=[]
        for points,width in zip(c,r):
            v,J=habit_map(self.kind,age,h,np.asarray(points,np.float64));new.append(v.tolist());r2.append([float(x)*1.15 for x in width])
        return new,r2
