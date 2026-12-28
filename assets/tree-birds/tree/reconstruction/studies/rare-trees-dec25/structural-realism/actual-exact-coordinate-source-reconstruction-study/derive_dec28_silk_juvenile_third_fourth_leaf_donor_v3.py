"""Albizia julibrissin subsequent juvenile leaves: 2 true pinna pairs,
limited broad juvenile leaflet groups, lightly curved asymmetric rachillae.
Not mature comb templates; independent local morphology under actual old
carrier clock. Counts and dimensions provisional, not universal botany.
"""
from math import sin,cos,sqrt
from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3 import Mesh,smooth,lerp,add,scale,unit,cross,cylinder,lamina,dot,norm
def build_juvenile_later(q,actor):
    assert 0<=q<=1 and actor in (2,3)
    M=Mesh()
    if q==0:return M
    s=smooth(q);op=smooth(min(1.,q/.30));b=1-smooth(min(1.,q/.42));bl=1-.82*b;bw=1-.91*b
    L=(.050 if actor==2 else .046)*s
    alpha=lerp(.93,.19,s);d=(0,cos(alpha),sin(alpha));pet=scale(d,.24*L);end=scale(d,L)
    cylinder(M,'petiole',(0,0,0),pet,.00076*s,.00051*s)
    cylinder(M,'rachis',pet,end,.00051*s,.00018*s)
    # Early second division increases complexity gently. Distal pinna pair
    # shorter and less lush. Actual actor identity determines asymmetric
    # morphology, no randomized frame-to-frame changes.
    for k,(u,size,positions) in enumerate(((.49,1.,(.14,.36,.61,.83)),(.84,.68,(.17,.45,.76)))):
        for sign in (-1,1):
            asym=(1.+sign*(.055 if actor==2 else -.035))*(1-.035*k)
            seat=scale(d,L*(u+sign*(.008+.005*k)));theta=lerp(.65,1.13,op)+sign*.035+k*.065
            e=unit((sign*sin(theta),cos(theta),lerp(.65,.13,s)+sign*.045));h=unit(cross(e,(0,0,1)))
            ln=.030*s*size*asym;join=add(seat,scale(e,.52*ln));bend=unit(add(e,add(scale(h,sign*.13*op),(.0,0.,-.12*op))));tip=add(join,scale(bend,.48*ln))
            rad=lerp(.00051,.00018,(u-.24)/.76)*s
            cylinder(M,f'pinna{k}_{sign:+d}_proximal',seat,join,rad*.74,rad*.43)
            cylinder(M,f'pinna{k}_{sign:+d}_distal',join,tip,rad*.43,rad*.17)
            for j,x in enumerate(positions):
                for ls in (-1,1):
                    y=x+ls*(.004+.004*((j+k+actor)%3));a=seat;axis=e;hh=h;u0=y*ln
                    if y>.52:a=join;axis=bend;hh=unit(cross(bend,(0,0,1)));u0=(y-.52)*ln
                    base=add(a,scale(axis,u0));angle=lerp(.68,1.03,op)+ls*.035+(j%2)*.06
                    ray=unit(add(scale(axis,cos(angle)),add(scale(hh,ls*sin(angle)),(0,0,lerp(.46,.08,s)+ls*.025))))
                    vscale=(.80+.20*sin((x+.08)*3.14159))*(1-.11*x)*size*(1+ls*.06*sign)
                    pr=rad*lerp(.67,.24,y)
                    length=.0123*s*vscale*bl
                    # Actual finite local parent radius calculated from
                    # the piecewise authored tube (not a false leaf spacing).
                    parent=rad*(lerp(.74,.43,y/.52)if y<=.52 else lerp(.43,.17,(y-.52)/.48))
                    # Compact folded blade envelope must also emerge beyond the actual
                    # fine distal pinna: include half physical folded blade
                    # width and shell thickness during source opening only.
                    fold_clearance=b*(.5*.0052*s*vscale*bw+.5*.00010*s*bw)
                    emergence=(1.32*parent+fold_clearance)/max(1e-9,norm(cross(ray,axis)))
                    prior=max(length*.105,pr*.75);extra=max(0.,emergence-prior)
                    before=len(M.groups)
                    lamina(M,f'pinna{k}_{sign:+d}_leaflet{j}_{ls:+d}',base,ray,length,.0052*s*vscale*bw,.00010*s*bw,lerp(.30,.10,s),ls*.065,q,pr)
                    pet,leaf=M.groups[before:];assert pet[2]-pet[1]==16
                    # Keep original proximal ring/cap seated, extend the
                    # real petiolule endpoint and its attached blade only.
                    shift=scale(ray,extra)
                    for ix in list(range(pet[1]+7,pet[1]+14))+[pet[1]+15]+list(range(leaf[1],leaf[2])):M.vertices[ix]=add(M.vertices[ix],shift)
                    M.attachments[-1]['blade_base_m']=add(M.attachments[-1]['blade_base_m'],shift)
    return M
