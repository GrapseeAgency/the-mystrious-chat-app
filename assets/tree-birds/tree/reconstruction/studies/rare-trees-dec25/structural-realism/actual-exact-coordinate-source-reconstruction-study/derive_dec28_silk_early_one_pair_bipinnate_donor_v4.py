"""Distinct V4 provisional early bipinnate source donor for existing Leaf0001.

Kanagawa exact Albizia julibrissin photographed seedlings (printed p31)
show broad oval juvenile leaflets and a simpler early pinna division than
the inherited 4–6-pair leaf templates. This is a one-pair morphology
study, not a universal measured count, cotyledon, or clock change.
Uses the already-proven V3 primitive anatomy, units and opening scheme.
"""
from math import sin,cos
from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3 import (
 Mesh,smooth,lerp,add,scale,unit,cross,cylinder,lamina)
def build_early_one_pair(development):
    q=float(development);assert 0<=q<=1
    M=Mesh()
    if q==0:return M
    t=smooth(q);s=t
    # Existing V3 later framework finishes by q=.30, first broad true
    # blade by q=.42. Use these previously defined source opening fractions
    # separately: petiole/pinna orientation before broad lamina expansion.
    # Existing V3 local compact initial fold includes +.40rad. Retain
    # that physical initial separation monotonically, not a transient bump.
    framework=smooth(min(q/.30,1.));early=1.-smooth(min(q/.42,1.));bl=1.-.82*early;bw=1.-.91*early
    # First true V3 donor nominal common reach .042m and later V3 pinna
    # .033m retained as source dimensional anchors. Only a single pair
    # of pinnae on the common terminal rachis, no mature bare extension.
    L=.042*s;alpha=lerp(1.00,.21,t);d=(0,cos(alpha),sin(alpha))
    pet=scale(d,.24*L);end=scale(d,L)
    cylinder(M,'petiole',(0,0,0),pet,.00076*s,.00054*s)
    cylinder(M,'primary_rachis',pet,end,.00054*s,.00024*s)
    for sign in(-1,1):
        seat=scale(d,L*(.985+.009*sign));theta=lerp(.23+.40,1.16,framework)
        e=unit((sign*sin(theta),cos(theta),lerp(.74,.12,t)));h=unit(cross(e,(0,0,1)));length=.033*s
        cylinder(M,f'pinna_{sign:+d}',seat,add(seat,scale(e,length)),.00032*s,.00010*s)
        # Six opposite/subopposite juvenile pairs along each of two pinnae;
        # count provisional, not a claim the photo has calibrated leaf count.
        for j,u in enumerate((.12,.265,.41,.555,.70,.845)):
            for ls in(-1,1):
                pos=u+ls*.003;qseat=add(seat,scale(e,length*pos))
                angle=lerp(.22+.40,1.09,framework)
                ldir=unit(add(scale(e,cos(angle)),add(scale(h,ls*sin(angle)),(0,0,lerp(.53,.08,t)))))
                siz=(.84,1.,.98,.93,.82,.68)[j]
                # Broad juvenile oval blade, no mature needle-like thin
                # leaflets. Local expansion retains existing q opening.
                lamina(M,f'pinna_{sign:+d}_leaflet_{j}_{ls:+d}',qseat,ldir,.0104*s*siz*bl,.0044*s*siz*bw,.000092*s*bw,lerp(.35,.12,t),ls*.035,q,.00022*s*lerp(1.,.40,u))
    return M
