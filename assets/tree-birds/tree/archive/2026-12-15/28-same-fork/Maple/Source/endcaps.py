"""Carry the tender rounded tip across the next four original leader sections."""
import math
from first_green_utils import *
from seats import NS,mod
from growth import vis

def round_end(folder,shaft,birth,fade,end):
    rings=len(shaft.data.vertices)//16
    p,g,out=mod(shaft,'Tender end on '+shaft.name.split()[-1][:7])
    C=p.ring(g,rings-1,'Free terminal ring centre')
    alive=p.ramp(p.clock(),fade,end,1.,0.,'The following original leader takes over')
    vv=p.node('GeometryNodeInputIndex','The original shaft topology').outputs['Index']
    idx=p.m('GREATER_THAN',vv,16*(rings-1)-.5,'Only the last original ring')
    amount=p.m('MULTIPLY',p.m('MULTIPLY',idx,alive,'Only at the exposed stage'),.15,'Round the original free edge')
    p.put(out,0,p.set(g,p.mix(p.p,C,amount,'Round off the last cortex ring')))
    P=[];rings0=8;K=16;F=[];steps=[]
    for i in range(rings0):
        for j in range(K):
            a=j*math.tau/K
            P.append((.001*math.cos(a),.001*math.sin(a),.001*i/(rings0-1)))
            steps.append((math.cos(a),math.sin(a),i/(rings0-1)))
            if i:
                u=i*K+j;q=i*K+(j+1)%K
                F.append((u-K,q-K,q,u))
    F.append(tuple(range((rings0-1)*K,rings0*K)))
    cap=obj(folder,NS+'Tender terminal tissue '+shaft.name.split()[-1][:7],P,F,[shaft.data.materials[0]])
    stamp(cap,'same_fork_terminal',steps)
    k,g,out=mod(cap,'Round continuation of the same leader '+shaft.name.split()[-1][:7])
    a=k.info(shaft,'RELATIVE','The exact live leader in the same clearing')['Geometry']
    E=k.ring(a,rings-1,'Moving terminal ring centre')
    B=k.ring(a,rings-2,'Last original section')
    dr=k.unit(k.sub(E,B,'Tip growth direction'),'Actual direction of the new end')
    A=k.spot(a,(rings-1)*16,'The existing bark at the new tip')
    u=k.unit(k.sub(A,E,'Across the native rim'),'First genuine surface direction')
    w=k.unit(k.v('CROSS_PRODUCT',dr,u,'Across the tip from the real geometry'),'Second genuine surface direction')
    rad=k.dist(A,E,'The visible diameter of this same shoot')
    age=k.ramp(k.clock(),fade,end,1.,0.,'End of this young surface stage')
    is0=k.node('ShaderNodeSeparateXYZ','Along and around the soft end');k.put(is0,0,k.att('same_fork_terminal','FLOAT_VECTOR'))
    x,y,v=is0.outputs
    z=k.m('MULTIPLY',rad,k.m('SUBTRACT',k.m('MULTIPLY',v,1.11,'Dome height follows the stem width'),.21,'Root touches the old bark'),'Length in native metres')
    z=k.m('MULTIPLY',z,age,'Following leader takes over quietly')
    h=k.m('POWER',v,1.72,'Natural short rounded dome')
    width=k.m('SQRT',k.m('MAXIMUM',k.m('SUBTRACT',1.,h,'Round tissue drawn to the free tip'),.000000001,'Never open at the tip'),None,'Native soft cross section')
    taper=k.m('MULTIPLY',k.m('MULTIPLY',width,rad,'Same stem width'),k.m('MULTIPLY',1.005,age,'Draw the cap inside at handoff'),'The capsule begins in the native cortex')
    offset=k.add(k.mul(dr,z,'Along the rising shoot'),
                 k.add(k.mul(u,k.m('MULTIPLY',x,taper,'Live cross section a'),'Across the leader'),
                       k.mul(w,k.m('MULTIPLY',y,taper,'Live cross section b'),'Across the other side'),'In the rounded ring'),'Tip offset')
    k.put(out,0,k.set(g,k.add(E,offset,'The same living end at its own wood')))
    vis(cap,birth,end-1)
    return dict(actor=cap.name,shaft=shaft.name,start=birth,fade=fade,end=end,cross_section_ring=rings-1)
