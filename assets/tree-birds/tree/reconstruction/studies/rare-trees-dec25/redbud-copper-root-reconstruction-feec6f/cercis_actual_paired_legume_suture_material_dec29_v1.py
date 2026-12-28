"""Actual qualified closed Cercis paired shell: restore visible dorsal/
ventral seam lines along their real flattened material boundary. Preserve
all old geometry, petioles, body palette, phase and actor clocks. Only
two actual angular material vertices per existing ring get the original
dark pericarp artist swatch; never imply every pod opens or seeds release.
"""
import math
import numpy as np
from cercis_paired_flat_legume_seed_chamber_surface_dec28_v1 import shell
def record(j,lin,slerp):
    V,F,B,centers,S=shell(j);dark=lin('765044');light=lin('a3785d');colors=[]
    for i in range(3):colors.extend([lin(('7b5350','926747')[min(i,1)])]*5)
    for s in S:
        span=math.sin(math.pi*s)**.67;colors.extend([slerp(dark,light,.22+.36*span+.10*math.sin(s*49))]*20)
    colors.append(slerp(dark,light,.22+.36*math.sin(math.pi)**.67+.10*math.sin(49.)))
    old=np.asarray(colors,float);new=old.copy();seams=[]
    for ring,s in zip(B,S):
        # Source angular sectors 5/15 are exactly y=0, x extrema:
        # both real valve boundaries. Keep pedicel and tip original;
        # the original material span attenuates toward both ends.
        q=ring[[5,15]];assert np.max(np.abs(V[q,1]))<1e-9 and V[q[0],0]==min(V[ring,0]) and V[q[1],0]==max(V[ring,0])
        w=math.sin(math.pi*s)**.67
        for v in q:new[v]=slerp(old[v],dark,w)
        seams.extend(map(int,q))
    return V,F,old,new,np.asarray(seams,int)
def append_material_sutured_paired_legumes(p,lin,slerp):
    for j in range(2):
        V,F,O,N,I=record(j,lin,slerp);ids=[p.pt(v,tuple(c)) for v,c in zip(V,N)]
        for face in F:p.face(tuple(ids[i] for i in face),0)
    return p
