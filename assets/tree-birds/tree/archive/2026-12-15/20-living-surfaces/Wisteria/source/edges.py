"""Millimetre-scale reworking of the inherited nine-island bud cage.
No new attachment points; each state has the same index layout and clock."""
from math import cos,sin,pi
import numpy as np
def adjust(points,form,state):
    q=points.copy()
    curl=(-.31,-.11,.18,.37)[form]
    # Sink the projection, and pull the heel down along the cane.
    # Preserve the original nine-point pith reference ring.
    x,y,z=points[:253].T.copy()
    start=np.clip((x-.05)/1.7,0.,1.)
    q[:253,0]=x*(.829+.033*curl)+.026*y+.034*y*y*start
    q[:253,1]=y*(1.03+.041*curl)+.10*np.sin(1.3*z+2*curl)*start
    q[:253,2]=z*(1.-.264*start)+start*(.082*y*y-.064*y)
    for j,(w,h,tilt)in enumerate([(0,0,0),(.04,.63,.01),(.14,1.04,.13),(.125,.84,.21),(.066,.43,.127),(.026,.158,.065)]):
        m=q[j*9:j*9+9]
        m[:,1]*=1.+w
        m[:,2]-=h*(1-.37*np.sin(np.arange(9)*2*pi/9))+.026*w*m[:,1]
        m[:,0]-=tilt
    # Small interrupted vascular impressions within a wider low oval.
    for n in range(3):
        ring=q[148+n*35:183+n*35]
        center=np.mean(ring,axis=0)
        ring[:,1:]=(ring[:,1:]-center[1:])*(.79+.065*sin(n*2.7+form))+center[1:]
        ring[:,1]+=.067*sin(2.91*n+form)
        ring[:,2]+=.041*cos(1.91*n-form)
        ring[:,0]-=.015*cos(2.8*n+form)
    # Adpressed living apex. The responsive tip bows differently on each node.
    bare=state==0;green=state==1;open_=state==2
    span=(1.-.505*green)
    for j in range(8):
        t=j/7.
        ring=q[253+j*9:262+j*9]
        ring[:,0]-=.348*(1.-t*.81)+open_*.192*sin(t*pi)
        ring[:,1]+=open_*(.24+.37*curl)*t**2
        ring[:,2]+=open_*.521*t**3
    # Open about a common midline, not by widening the very tip of
    # the lamina into a cut tube. Keep the margins thin and turned.
    for i in range(3):
        start=325+81*i
        rows=q[start:start+81].reshape(9,9,3)
        for j,m in enumerate(rows):
            t=j/8;w=sin(pi*t);v=np.linspace(-1.,1.,9)
            c=m[4].copy()
            angle=(.688,2.809,4.931)[i]+curl+.324*t-.162*w+.19*curl*t*t
            tangent=np.array([-sin(angle),cos(angle),0.])
            normal=np.array([cos(angle),sin(angle),0.])
            spread=(.523+.17*i)
            shoulder=1.-(.15+.158*i)*t**4
            taper=shoulder*(1.-(.824 if open_ else .29)*t**5)
            m[:]=c+(m-c)*taper
            # Step the outer cover first and let a dry bract ease out.
            m[:]-=.356*(1.-.81*t)*np.array([1.,0.,0.])
            m[:]+=open_*normal*(spread-.74)*t**1.34
            m[:]+=tangent*(.25+curl*.54)*t**2*span
            m[:,2]+=span*(.215*sin(i+form)*t**2-.014*t**4*v*v+.133*w*v)
            rib=.062*np.sin(4.55*v+2.11*t+form+i)*w*span
            edge=.088*abs(v)**4*w*span*(1.+.54*v*curl)
            m[:]+=np.outer(rib+edge,normal)
    return q
