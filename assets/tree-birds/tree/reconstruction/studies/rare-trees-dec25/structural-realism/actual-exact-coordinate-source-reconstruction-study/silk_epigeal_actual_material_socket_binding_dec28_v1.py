"""Proposed actual-host interface for separately built Silk juvenile donors.

Requires restored exact native raw bole ring vertices and adjacent ring, not a
height-derived fake parent. Old early leaf actors and timing stay immutable.
This module deliberately performs no file loading, native edits or guessed
source ring/actor mapping. Caller must supply proven old actual ring indices
(11 circumferential vertices in the old welded source, no accidental first
point of the following ring) plus true adjacent axial ring. The host mesh
triangle clearance and full donor collision checks still gate integration.
"""
from math import sin,cos,pi
from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3 import add,sub,scale,dot,cross,norm,unit,build_epigeal_candidate
def mean(rows):return tuple(sum(x[j] for x in rows)/len(rows) for j in range(3))
def cross2(a,b):return a[0]*b[1]-a[1]*b[0]
def point_in(poly,p):
    inside=False
    for a,b in zip(poly,poly[1:]+poly[:1]):
        if (a[1]>p[1])!=(b[1]>p[1]):
            x=(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0]
            inside^=x>p[0]
    return inside

def resolve_exact_ring_socket(ring,successor,azimuth_radians,petiole_radius,reference=None):
    assert len(ring)==len(successor)==11 and petiole_radius>0
    ring=[tuple(map(float,p))for p in ring];successor=[tuple(map(float,p))for p in successor]
    center=mean(ring);axial=unit(sub(mean(successor),center))
    # Fix reference to original material first vertex, not global camera.
    ref=sub(ring[0],center) if reference is None else tuple(reference)
    x=unit(sub(ref,scale(axial,dot(ref,axial))));y=unit(cross(axial,x))
    radial=unit(add(scale(x,cos(azimuth_radians)),scale(y,sin(azimuth_radians))))
    N=(cos(azimuth_radians),sin(azimuth_radians))
    polygon=[(dot(sub(p,center),x),dot(sub(p,center),y))for p in ring]
    assert point_in(polygon,(0.,0.)), 'actual ring center not inside source contour'
    hits=[]
    for i,(a,b) in enumerate(zip(polygon,polygon[1:]+polygon[:1])):
        e=(b[0]-a[0],b[1]-a[1]);den=cross2(N,e)
        if abs(den)<1e-15:continue
        dist=cross2(a,e)/den;frac=cross2(a,N)/den
        if dist>0 and -1e-12<=frac<=1+1e-12:hits.append((dist,i,min(1.,max(0.,frac))))
    assert hits,'no actual host ray exit'
    dist,i,t=min(hits);j=(i+1)%11
    p=add(scale(ring[i],1-t),scale(ring[j],t))
    # Inward finite petiole base; actual geometric source can be tiny. Do not
    # hide a large socket inside too thin a stem, hold instead.
    assert dist>petiole_radius*1.8,'insufficient living host cross-section for donor'
    inset=petiole_radius*.72
    base=sub(p,scale(radial,inset))
    bp=(dot(sub(base,center),x),dot(sub(base,center),y))
    assert point_in(polygon,bp),'finite socket origin outside actual source ring'
    # Ring interpolation gives true source edge point. Actual adjacent mesh face
    # and full 3D volume checks still required; this is not a native acceptance.
    return dict(edge=(i,j),edge_fraction=t,surface=p,socket=base,radial=radial,axial=axial,circumferential=unit(cross(radial,axial)),radial_distance_m=dist,inset_m=inset,petiole_radius_m=petiole_radius)

def transform_donor(local,socket):
    origin=socket['socket'];X=socket['circumferential'];Y=socket['radial'];Z=socket['axial']
    # Right-handed local frame; +Y points out, +Z follows real stem.
    assert dot(cross(X,Y),Z)>.9999
    return [add(origin,add(scale(X,p[0]),add(scale(Y,p[1]),scale(Z,p[2]))))for p in local.vertices]

def cotyledon_retention_from_original_foliage_progress(first_true_leaf,last_old_juvenile_leaf):
    """Input values from actual original leaf scale/opening clocks only.
    No invented source-frame ranges: keep original cotyledon opening until
    existing first true foliage is established, then fade as later old
    juvenile foliage expands. New visibility would need an independent
    exact source/contact audit and user scene integration.
    """
    from derive_silk_epigeal_juvenile_donor_reconstruction_dec28_v3 import smooth
    a,b=float(first_true_leaf),float(last_old_juvenile_leaf)
    assert 0<=a<=1 and 0<=b<=1
    p=max(0.,min(1.,min((a-.55)/.45,b)))
    return 1.-smooth(p)
