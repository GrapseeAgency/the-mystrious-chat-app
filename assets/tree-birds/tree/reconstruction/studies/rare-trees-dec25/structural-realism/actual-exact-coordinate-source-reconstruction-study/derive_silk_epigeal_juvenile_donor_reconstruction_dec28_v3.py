"""Species-specific candidate donor geometry (not a recovered historical mesh).

Persian silk tree / Albizia julibrissin has epigeal cotyledons, then
once-pinnate juvenile foliage and later twice-pinnate foliage. This module
constructs distinct physically connected local organ types at shared
attachment stations; no old scene vertices, owners, clocks or source IDs are
changed. Existing actor 0000 is only a proposed first-pinnate donor recipient.
Actual stem/socket and prior leaf-contact data must be recovered and verified
before applying any new donor or introducing cotyledon actors.

Frame numbers are model timeline labels, not plant age in days. Lengths are
artistic candidate dimensions relative to the actual ~59 mm source seedling,
not measured universal species dimensions. Shape units are metres.
"""
from math import sin, cos, pi, sqrt
from dataclasses import dataclass, field

def lerp(a,b,t):return a+(b-a)*t
def smooth(t): return t*t*(3-2*t)
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def scale(a,s):return tuple(x*s for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return sqrt(dot(a,a))
def unit(a):
    n=norm(a);assert n>0
    return scale(a,1/n)

@dataclass
class Mesh:
    vertices:list=field(default_factory=list)
    triangles:list=field(default_factory=list)
    groups:list=field(default_factory=list)
    attachments:list=field(default_factory=list)
    def append(self,v,f,name):
        a=len(self.vertices);b=len(self.triangles)
        self.vertices.extend(v);self.triangles.extend(tuple(i+a for i in t)for t in f)
        self.groups.append((name,a,len(self.vertices),b,len(self.triangles)))
        return name

def cylinder(mesh,name,a,b,r0,r1,sides=9):
    t=unit(sub(b,a));ref=(0,0,1) if abs(t[2])<.93 else (0,1,0)
    u=unit(cross(t,ref));v=unit(cross(t,u))
    pts=[add(c,scale(add(scale(u,cos(2*pi*k/sides)),scale(v,sin(2*pi*k/sides))),r))
         for c,r in ((a,r0),(b,r1)) for k in range(sides)]
    pts.extend((a,b));faces=[]
    for j in range(sides):
        k=(j+1)%sides
        faces.extend(((j,k,k+sides),(j,k+sides,j+sides),(2*sides,k,j),(2*sides+1,j+sides,k+sides)))
    mesh.append(pts,faces,name)

def lamina(mesh,name,seat,direction,length,width,thickness,bend,asym,development,station_radius):
    # A tapered petiolule begins inside the associated rachis/twig volume.
    # Its visible leaf base lies outboard of this finite tube, not the branch axis.
    q=smooth(development)
    d=unit(direction);right=unit(cross(d,(0,0,1))) if abs(d[2])<.97 else (1,0,0)
    up=unit(cross(right,d));p=add(seat,scale(d,max(length*.105,station_radius*.75)))
    cylinder(mesh,name+'_petiolule',seat,add(p,scale(d,station_radius*.18)),station_radius*.65,station_radius*.33,7)
    L=length*.895; rows=12; cols=8
    # Closed two-sided curved leaf with a tiny basal/tip width to avoid degenerate
    # triangles at positive growth. At q=0 caller emits no geometry.
    pts=[]
    for zsign in (1,-1):
        for i in range(rows+1):
            s=i/rows
            profile=max(.009,sin(pi*s)**.86)*(1.0-.23*s)
            for j in range(cols+1):
                t=2*j/cols-1
                side=width*profile*.5*t*(1+asym*t)
                # Slight longitudinal curvature and central raised midrib. Fixed
                # at base; leaf edge/tip remains thin, not a pillowy extrusion.
                arc=bend*L*s*s
                keel=.068*width*profile*(1-abs(t))**2
                z=arc+keel+zsign*thickness*.5*(.28+.72*profile)
                pts.append(add(p,add(scale(d,L*s),add(scale(right,side),scale(up,z)))))
    n=(rows+1)*(cols+1);faces=[]
    def idx(i,j):return i*(cols+1)+j
    for i in range(rows):
        for j in range(cols):
            a,b,c,d0=idx(i,j),idx(i,j+1),idx(i+1,j+1),idx(i+1,j)
            faces.extend(((a,b,c),(a,c,d0),(a+n,d0+n,c+n),(a+n,c+n,b+n)))
    boundary=[idx(0,j) for j in range(cols+1)]+[idx(i,cols) for i in range(1,rows+1)]+[idx(rows,j) for j in range(cols-1,-1,-1)]+[idx(i,0) for i in range(rows-1,0,-1)]
    for a,b in zip(boundary,boundary[1:]+boundary[:1]):
        faces.extend(((b,a,a+n),(b,a+n,b+n)))
    mesh.append(pts,faces,name+'_lamina')
    mesh.attachments.append(dict(component=name,source_seat_m=seat,blade_base_m=p,finite_petiolule_radius_m=station_radius*.65,development=q))

def build_epigeal_candidate(kind,development,nominal_scale=1.0):
    """Donor in local host frame: +Y outward, +Z up, pivot=(0,0,0).
    No clock binding implied. Caller supplies original finite host socket and
    actual growth value only after contact verification. q=0 is empty;
    positive growth tends continuously to zero at the original pivot.
    """
    q=float(development);assert 0<=q<=1 and 0<nominal_scale<=2
    mesh=Mesh()
    if q==0:return mesh
    t=smooth(q);s=nominal_scale*t
    # Emerging rachis leads folded lamina expansion; by q=.30 every original
    # bipinnate geometry is exactly V1; first-pinnate finishes at .42. Actual actor clock
    # binding is still held. This local opening factor is not a frame retime.
    early=1.-smooth(min(q/(.42 if kind=="first_pinnate" else .30),1.))
    blade_length=1.-.82*early;blade_width=1.-.91*early;spread_offset=.40*early
    if kind=='cotyledon':
        # A single epigeal cotyledon donor. Two separately seated opposite
        # actors must be derived from recovered actual hypocotyl geometry.
        L=.016*s;W=.009*s;alpha=lerp(1.13,.14,t)
        d=(0,cos(alpha),sin(alpha));base=scale(d,.003*s)
        cylinder(mesh,'cotyledon_petiole',(0,0,0),base,.00068*s,.00043*s)
        lamina(mesh,'cotyledon',base,d,L,W,.00024*s,.12,.04,q,.00043*s)
        return mesh
    if kind=='first_pinnate':
        # First true juvenile leaf: one rachis with three opposite/subopposite
        # pairs of simple leaflets. Distal pair smaller. Dimensional variation
        # deterministic, never based on camera or presentation.
        L=.042*s;alpha=lerp(1.05,.19,t)
        d=(0,cos(alpha),sin(alpha));petiole=scale(d,.24*L);end=scale(d,L)
        cylinder(mesh,'petiole',(0,0,0),petiole,.00072*s,.00051*s)
        cylinder(mesh,'primary_rachis',petiole,end,.00051*s,.00016*s)
        for k,(pos,sz) in enumerate(zip((.37,.60,.83),(1.,.91,.70))):
            for sign in (-1,1):
                a=pos+sign*(.010 if k==1 else .004)
                seat=scale(d,L*a)
                spread=lerp(.19,1.02,t)+sign*.025+k*.018+spread_offset
                side=(sign*sin(spread),cos(spread)*cos(alpha*.40),cos(spread)*sin(alpha*.40))
                r=lerp(.00051,.00016,(a-.24)/.76)*s
                lamina(mesh,f'leaflet_{k}_{sign:+d}',seat,side,.021*s*sz*blade_length,.0075*s*sz*blade_width,.00014*s*blade_width,lerp(.40,.12,t),sign*.035,q,r)
        return mesh
    if kind=='later_bipinnate':
        # Later true foliage: two pairs of pinnae, each bearing three paired
        # leaflets; clear nested compound architecture, not a six-leaf substitute.
        L=.073*s;alpha=lerp(1.00,.21,t);d=(0,cos(alpha),sin(alpha))
        p=scale(d,.24*L);end=scale(d,L)
        cylinder(mesh,'petiole',(0,0,0),p,.00076*s,.00054*s)
        cylinder(mesh,'primary_rachis',p,end,.00054*s,.00018*s)
        for k,(a,sz) in enumerate(((.44,1.),(.75,.78))):
            for sign in (-1,1):
                aa=a+sign*.009;seat=scale(d,L*aa)
                theta=lerp(.23,1.16,t)+spread_offset
                e=unit((sign*sin(theta),cos(theta),lerp(.74,.12,t)))
                length=.033*s*sz;endpoint=add(seat,scale(e,length))
                r=lerp(.00054,.00018,(aa-.24)/.76)*s
                # Secondary rachis base begins slightly inside the primary
                # center-line tube; no detached pinna/floating leaflets.
                cylinder(mesh,f'pinna_{k}_{sign:+d}',seat,endpoint,r*.74,r*.23)
                h=unit(cross(e,(0,0,1)))
                for j,u0 in enumerate((.25,.51,.77)):
                    for leafsign in (-1,1):
                        qseat=add(seat,scale(e,length*(u0+leafsign*.006)))
                        angle=lerp(.22,1.09,t)+spread_offset;ld=unit(add(scale(e,cos(angle)),add(scale(h,leafsign*sin(angle)),(0,0,lerp(.53,.08,t)))))
                        leafsize=(1.,.93,.72)[j]*sz
                        lamina(mesh,f'pinna_{k}_{sign:+d}_leaflet_{j}_{leafsign:+d}',qseat,ld,.0104*s*leafsize*blade_length,.0031*s*leafsize*blade_width,.000092*s*blade_width,lerp(.35,.12,t),leafsign*.035,q,r*lerp(.65,.28,u0))
        return mesh
    raise ValueError(kind)
