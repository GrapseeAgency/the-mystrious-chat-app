"""Provisional Jacaranda cuspidifolia first *true* imparipinnate leaf.
Distinct from Albizia (terminal leaflet, acuminate blade and reticulate
midrib/secondary vein relief). Not a cotyledon, not a measured universal
leaflet count; dimensions derive from exact actual f15 shoot scale and
illustrated relative reach, and need real host contact before use.
"""
from math import pi,sin,cos,sqrt
from dataclasses import dataclass,field
import numpy as np
def smooth(x):x=min(1.,max(0.,float(x)));return x*x*(3.-2.*x)
def norm(x):return np.asarray(x,dtype='f8')/np.linalg.norm(x)
@dataclass
class Mesh:
    vertices:list=field(default_factory=list)
    triangles:list=field(default_factory=list)
    groups:list=field(default_factory=list)
    def add(self,name,p,t):
        i=len(self.vertices);j=len(self.triangles);self.vertices.extend(np.asarray(p,dtype='f8').tolist());self.triangles.extend((np.asarray(t,dtype='i4')+i).tolist());self.groups.append((name,i,len(self.vertices),j,len(self.triangles)))
def tube(M,name,a,b,r0,r1):
    a=np.asarray(a);b=np.asarray(b);d=norm(b-a);u=norm(np.cross(d,(0,0,1)) if abs(d[2])<.94 else np.cross(d,(0,1,0)));v=np.cross(d,u);n=9
    p=[c+r*(cos(2*pi*j/n)*u+sin(2*pi*j/n)*v)for c,r in ((a,r0),(b,r1))for j in range(n)]+[a,b];t=[]
    for j in range(n):
        k=(j+1)%n;t.extend(((j,k,k+n),(j,k+n,j+n),(2*n,k,j),(2*n+1,j+n,k+n)))
    M.add(name,p,t)
def blade(M,name,seat,dir,L,W,T,r,bend,asym,parent_axis=None):
    seat=np.asarray(seat);d=norm(dir);side=norm(np.cross(d,(0,0,1))) if abs(d[2])<.94 else np.array([1.,0.,0.]);up=norm(np.cross(side,d));# Actual local cylinder clearance: lateral petiolule traverses the
    # parent radius along its direction before its blade can emerge.
    # This preserves folded blade length and source carrier timing.
    if parent_axis is None:emergence=r*.9
    else:emergence=1.35*r/max(1e-8,float(np.linalg.norm(np.cross(d,parent_axis))))
    p=seat+d*max(.075*L,emergence)
    tube(M,name+'_petiolule',seat,p+d*r*.15,r*.61,r*.35)
    rows,cols=18,10;pts=[]
    # Acuminate tip: waist at s=.35–.48, long narrowing outer third,
    # marked midrib and low branching vein relief on a thin closed blade.
    for zsign in (1,-1):
        for i in range(rows+1):
            s=i/rows;profile=max(.004,(sin(pi*s)**.83)*(1-.42*s))*min(1.,max(.06,(1-s)/.28))
            for j in range(cols+1):
                h=2*j/cols-1;w=.5*W*profile*h*(1+asym*h);arc=bend*L*s*s
                mid=.035*W*profile*(1-abs(h))**3
                # Vein relief branches from the midrib toward tip; no raised
                # independent floating strips. Four muted secondary vein pairs.
                vv=sum(np.exp(-((s-(z+.12*abs(h)))/.025)**2)for z in (.18,.35,.52,.69))
                secondary=.009*W*profile*vv*abs(h)*(1-abs(h))
                z=arc+mid+secondary+zsign*T*.5*(.25+.75*profile)
                pts.append(p+d*(.925*L*s)+side*w+up*z)
    n=(rows+1)*(cols+1);tt=[];ix=lambda i,j:i*(cols+1)+j
    for i in range(rows):
        for j in range(cols):
            a,b,c,e=ix(i,j),ix(i,j+1),ix(i+1,j+1),ix(i+1,j);tt.extend(((a,b,c),(a,c,e),(a+n,e+n,c+n),(a+n,c+n,b+n)))
    rim=[ix(0,j)for j in range(cols+1)]+[ix(i,cols)for i in range(1,rows+1)]+[ix(rows,j)for j in range(cols-1,-1,-1)]+[ix(i,0)for i in range(rows-1,0,-1)]
    for a,b in zip(rim,rim[1:]+rim[:1]):tt.extend(((b,a,a+n),(b,a+n,b+n)))
    M.add(name+'_lamina',pts,tt)
def build_first_jac(q,nominal_reach,petiole_radius):
    assert 0<=q<=1 and 0<nominal_reach<.15 and 0<petiole_radius<.004
    M=Mesh()
    if q==0:return M
    s=smooth(q);op=smooth(q/.32);lam=smooth(q/.44);L=nominal_reach*s;rr=petiole_radius*s
    # This is local opening under the actual carrier clock. No added actor
    # angles: initial offset is genuine local folded rachis/leaflet posture.
    d=np.array([0.,cos(.38*(1-op)),sin(.38*(1-op))]);pet=.20*L*d;tip=.71*L*d
    tube(M,'petiole',np.zeros(3),pet,rr,rr*.66);tube(M,'rachis',pet,tip,rr*.66,rr*.28)
    for k,(u,size) in enumerate(((.38,1.),(.60,.92))):
        for sign in (-1,1):
            pos=u+sign*.006;a=.58+.46*op
            ray=norm((sign*sin(a),cos(a),.42*(1-op)));r=rr*(.66-.38*(pos-.20)/.51)
            blade(M,f'pair{k}_{sign:+d}',pos*L*d,ray,.32*L*size*(.22+.78*lam),.125*L*size*(.16+.84*lam),.0017*L*(.16+.84*lam),r,.27-.17*op,sign*.06,parent_axis=d)
    # Terminal leaflet distinguishes odd-pinnate Jac from Albizia's
    # paired-only first leaf pattern.
    blade(M,'terminal',tip,norm((0,1,.24*(1-op))),.29*L*(.22+.78*lam),.12*L*(.16+.84*lam),.0016*L*(.16+.84*lam),rr*.28,.24-.14*op,0.)
    return M
