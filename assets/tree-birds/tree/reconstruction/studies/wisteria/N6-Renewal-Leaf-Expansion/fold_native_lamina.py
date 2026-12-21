"""Source-only n6 Renewal 00 leaf expansion; no automatic scene I/O.

A closed bud at the n6 axil and this pinnate leaf farther along the native
whip are different organs. This controls the latter only. It is not a shape
key from the old fallen leaf or the flowering n6 raceme. The intended
artist read is a loose folded fan: outer blade margins cup along each
lateral midrib, then level out, while the petiole, main rachis, native
midribs, attachment vertices and expanded endpoint remain fixed.

The input must come from a separately admitted evaluation of the exact R10
Renewal f1016 witness. Positions, original polygons and face roles remain
in the same evaluated leaf-local coordinate system (metres). This module
doesn't attest provenance or fetch Blender data. An owner/whip contact
witness and independent source-to-study readback are still needed; no such
native data or render is bundled. Vertices never get averaged, merged or
reordered. Colour, timing, season length, renderer and UVs are untouched.
"""
from math import cos, dist, isfinite, pi, radians, sin, sqrt

MASTER = "89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
SCENE = "Ochiba • Japanese wisteria"
FRAME = 1016
HOST = "A · arm0.side0.shoot0"
AXIL = "Axil · arm0.side0.shoot0/n6"
WHIP = "Whip · arm0.side0.shoot0"
LEAF = "Renewal · arm0.side0.shoot0 · 00"
MESH = "arm5.side1__n2__leaf__9.002"
LAMINA = "06 · Chlorophyll → straw · individual timing"
RIB = "07 · Leaf midrib"
# Independent display samples only, not reported authoring dates.
PRESETS = {"folded": .20, "opening": .55, "expanded": 1.0}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def point(item):
    q = tuple(item)
    require(len(q) == 3 and all(isfinite(x) for x in q), "invalid coordinates")
    return q


def dot(a, b):
    return sum(x*y for x,y in zip(a,b))


def minus(a,b):
    return tuple(x-y for x,y in zip(a,b))


def cross(a,b):
    x,y,z=a
    s,t,u=b
    return y*u-z*t,z*s-x*u,x*t-y*s


def magnitude(v):
    return sqrt(dot(v,v))


def smooth(u):
    u = min(1.0,max(0.0,u))
    return u*u*(3.0-2.0*u)


def index(value,size):
    require(type(value) is int and 0 <= value < size,"invalid native vertex/face index")
    return value


def fold_native_lamina(snapshot, opening):
    """Return positions only; authored faces/UV/corner/material arrays stay with caller.

    snapshot keys:
      provenance: {master, scene, frame, host, axil, whip, leaf, mesh}
      xyz: sequence of native leaf-local 3-tuples
      polygons: sequence of native vertex-ID rows, face_roles: native names
      protected: native attachment/rachis IDs beyond all non-lamina face vertices
      leaflets: original, independently identified lamina face sets, each with
        faces, root_xyz, axis, crosswise, surface_normal, junctions, length_m, node_station_m, and
        side (-1 or +1 for lateral, 0 for apical).

    Each chart lists native (lamina ID, protected rib ID) junction pairs.
    A measured native outward normal is required to orient each frame; the
    extractor must derive it from the admitted named mesh, not this module.
    """
    require(type(opening) in (float,int) and isfinite(opening) and 0<=opening<=1,
            "opening must lie in [0,1]")
    ids = dict(master=MASTER,scene=SCENE,frame=FRAME,host=HOST,axil=AXIL,whip=WHIP,leaf=LEAF,mesh=MESH)
    require(snapshot["provenance"]==ids,"wrong original Wisteria renewal identity")
    require(0 < len(snapshot["xyz"]) <= 18000,"bounded leaf only")
    xyz = tuple(point(v) for v in snapshot["xyz"])
    require(0<len(snapshot["polygons"])<=18000,"bounded source polygon inventory")
    polys = tuple(tuple(index(i,len(xyz)) for i in f) for f in snapshot["polygons"])
    roles = tuple(snapshot["face_roles"])
    require(0<len(polys)<=18000 and len(polys)==len(roles) and
            all(3<=len(f)<=12 and len(f)==len(set(f)) for f in polys),
            "wrong source polygons/roles")
    # Lock every shared boundary or junction carried by a native rib/other face.
    protected = {index(i,len(xyz)) for i in snapshot["protected"]}
    require(len(protected)>=3 and RIB in roles,"missing independently marked main attachment")
    protected.update(i for f,role in zip(polys,roles) if role!=LAMINA for i in f)
    blade_faces = {i for i,r in enumerate(roles) if r==LAMINA}
    charts = tuple(snapshot["leaflets"])
    require(len(charts) in (15,17,19),"must use the admitted original pinnate leaflet count")
    stations = {-1:[],0:[],1:[]}
    owned_faces = set()
    vertex_chart = {}
    locked_shared = set()
    for chart in charts:
        station,side=chart["node_station_m"],chart["side"]
        require(type(side) is int and side in stations and isfinite(station),
                "unproven original apical/lateral order")
        stations[side].append(station)
        used = tuple(index(i,len(polys)) for i in chart["faces"])
        require(len(used)>1 and len(set(used))==len(used)
                and set(used)<=blade_faces-owned_faces,"aliased or non-lamina source faces")
        owned_faces.update(used)
        origin,axis,width = (point(chart[k]) for k in ("root_xyz","axis","crosswise"))
        length = chart["length_m"]
        require(abs(magnitude(axis)-1)<1e-4 and abs(magnitude(width)-1)<1e-4
                and abs(dot(axis,width))<1e-4 and .012<=length<=.16,
                "invalid relationship to original leaflet midrib")
        normal = cross(axis,width)
        outward = point(chart["surface_normal"])
        require(abs(magnitude(outward)-1)<1e-4 and dot(outward,normal)>.97,
                "unproven original outward leaf surface")
        verts = {j for i in used for j in polys[i]}
        # Some native rib/lamina seats are coincident but use distinct vertices.
        # The caller must identify both actual sides; lock both instead of welding them.
        pairs = tuple((index(a,len(xyz)),index(b,len(xyz))) for a,b in chart["junctions"])
        require(0<len(pairs)<=len(verts) and all(a in verts and b in protected and
                dist(xyz[a],xyz[b])<=.00025 for a,b in pairs),
                "no verified-data original lamina/midrib junction")
        locked_shared.update(a for a,_ in pairs)
        for j in verts:
            if j in vertex_chart:
                locked_shared.add(j)
            vertex_chart[j]=(origin,axis,width,normal,length,side,station)
    pairs = (sorted(stations[-1]), sorted(stations[1]))
    require(owned_faces==blade_faces and len(stations[0])==1 and
            len(pairs[0])==len(pairs[1]) and
            all(abs(a-b)<=.009 for a,b in zip(*pairs)) and
            all(b-a>.002 for seq in pairs for a,b in zip(seq,seq[1:])) and
            stations[0][0]>max(*pairs[0],*pairs[1]),"source compound leaf pairing is ambiguous")
    protected.update(locked_shared)
    if opening==1:
        return xyz  # exact source numbers at endpoint; no drift
    lo=min(*pairs[0],*pairs[1]); hi=stations[0][0]
    out=list(xyz)
    openness=smooth(opening)
    for i,(root,axis,width,normal,length,side,station) in vertex_chart.items():
        if i in protected:
            continue
        rel=minus(xyz[i],root); along=dot(rel,axis); across=dot(rel,width)
        u=along/length
        if not 0<u<1:
            continue
        row=(station-lo)/(hi-lo)
        # Less fold near petiolules and the terminal seam, with a milder basal pair.
        # Stagger left/right by three degrees, not equal accordion segments.
        envelope=smooth((u-.08)/.23)*smooth((.98-u)/.31)
        angle=radians(43+18*row+3*side)*(1-openness)*envelope
        sign=1 if across>=0 else -1
        delta=across*(cos(angle)-1)
        lift=sign*across*sin(angle)
        out[i]=tuple(v+delta*w+lift*n for v,w,n in zip(xyz[i],width,normal))
    require(max(dist(a,b) for a,b in zip(xyz,out))>1e-6 and
            all(out[i]==xyz[i] for i in protected),"fold did not move blade or moved a seat")
    # Reject collapses/stretching instead of welding or inventing new faces.
    for f in polys:
        for i,j in zip(f,(*f[1:],f[0])):
            before=dist(xyz[i],xyz[j])
            after=dist(out[i],out[j])
            require(before>1e-8 and .64*before<=after<=1.36*before,
                    "leaflet fold would tear or collapse a native edge")
        a,b,c=f[:3]
        before=magnitude(cross(minus(xyz[b],xyz[a]),minus(xyz[c],xyz[a])))
        after=magnitude(cross(minus(out[b],out[a]),minus(out[c],out[a])))
        require(before>1e-12 and after>=.5*before,"native face collapse")
    return tuple(out)
