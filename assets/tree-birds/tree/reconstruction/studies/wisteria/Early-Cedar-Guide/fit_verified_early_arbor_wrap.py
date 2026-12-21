"""Continuous transverse-slice fit for a removable loose arbor wrap. Pure Python; no native run."""
import hashlib, json, math, struct, sys
from pathlib import Path

PAYLOAD="b99ca74039c4c80266dafe51e8a7a697c5fea2c75d66f713f51d9090d700574a"
WOOD="A · arm4"
RAIL="Fujidana · upper batten 4"
Y=.146
HALF=.0045
CEDAR_CLEARANCE=.00050
BARK_CLEARANCE=.0045
THICKNESS=.0014
DIRECTIONS=96

def require(ok,msg):
    if not ok:raise RuntimeError(msg)

def mesh_hash(v,f):
    h=hashlib.sha256()
    for p in v:h.update(struct.pack("<3f",*p))
    for face in f:h.update(struct.pack(f"<{len(face)+1}I",len(face),*face))
    return h.hexdigest()

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def dot(a,b):
    return a[0]*b[0]+a[1]*b[1]

def cross(a,b):
    return a[0]*b[1]-a[1]*b[0]

def lerp(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def slab(row,lo,hi):
    """All vertices of the complete clipped triangulated surface, in the XZ projection."""
    v,f=row["xyz"],row["faces"]
    pts=[(p[0],p[2]) for p in v if lo<=p[1]<=hi]
    edges=set()
    for face in f:
        for i in range(1,len(face)-1):
            tri=(face[0],face[i],face[i+1])
            edges.update(tuple(sorted((a,b))) for a,b in zip(tri,tri[1:]+tri[:1]))
    for u,w in sorted(edges):
        a,b=v[u],v[w]
        for y in (lo,hi):
            if (a[1]-y)*(b[1]-y)<0:
                p=lerp(a,b,(y-a[1])/(b[1]-a[1]))
                pts.append((p[0],p[2]))
    return sorted(set(pts))

def clip(subject,n,bound):
    out=[]
    for a,b in zip(subject,subject[1:]+subject[:1]):
        da=dot(a,n)-bound;db=dot(b,n)-bound
        ina=da<=1e-13;inb=db<=1e-13
        if ina:out.append(a)
        if ina!=inb:out.append(lerp(a,b,da/(da-db)))
    return out

def ring(support,add):
    list_=[(-.9,3.8),(.13,3.8),(.13,4.75),(-.9,4.75)]
    for n,r in support:
        list_=clip(list_,n,r+add)
    require(len(list_)>=12,"unexpected loose wrap contour")
    result=[]
    for p in list_:
        if not result or math.dist(p,result[-1])>1e-7:result.append(p)
    if math.dist(result[0],result[-1])<1e-7:result.pop()
    return result

def radial(poly,origin,ang):
    direction=(math.cos(ang),math.sin(ang)); hits=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        edge=(b[0]-a[0],b[1]-a[1]); delta=(a[0]-origin[0],a[1]-origin[1])
        c=cross(direction,edge)
        if abs(c)<1.e-14:continue
        t=cross(delta,edge)/c
        u=cross(delta,direction)/c
        if t>=0 and -1e-12<=u<=1+1e-12:hits.append(t)
    require(bool(hits),"slice radial ray did not leave a closed ring")
    t=min(hits)
    return (origin[0]+t*direction[0],origin[1]+t*direction[1])

def segment_distance(p,a,b):
    u=(b[0]-a[0],b[1]-a[1]);v=(p[0]-a[0],p[1]-a[1])
    t=max(0,min(1,dot(v,u)/dot(u,u)))
    return math.dist(p,(a[0]+u[0]*t,a[1]+u[1]*t))

def certify(points,inner):
    """Clearance to a convex inner boundary; each edge half-plane is checked for each literal slab vertex."""
    m=(math.inf, None)
    for a,b in zip(inner,inner[1:]+inner[:1]):
        u=(b[0]-a[0],b[1]-a[1])
        for p in points:
            v=(p[0]-a[0],p[1]-a[1])
            dist=cross(u,v)/math.hypot(*u)
            if dist<m[0]:m=(dist,[a,b,p])
    return m

def make(src):
    require(sha(src)==PAYLOAD,"f420 extraction changed")
    doc=json.loads(src.read_bytes());rows={r["name"]:r for r in doc["native_actors"]}
    require(doc["diagnostic"]["number_of_complete_candidate_patches"]==0,"this method is specifically for a loose wrap, not a rigid seat")
    for n in (WOOD,RAIL):
        r=rows[n];require(mesh_hash(r["xyz"],r["faces"])==r["geometry_sha256"],"native geometry fingerprint changed")
    wood=slab(rows[WOOD],Y-HALF,Y+HALF)
    rail=slab(rows[RAIL],Y-HALF,Y+HALF)
    require(len(wood)>=16 and len(rail)>=24,"unproven exact bark or rail presence across strap")
    support=[]
    angles=[2*math.pi*i/DIRECTIONS for i in range(DIRECTIONS)]
    for t in angles:
        n=(math.cos(t),math.sin(t))
        support.append((n,max(max(dot(p,n) for p in wood)+BARK_CLEARANCE+.00018,
                              max(dot(p,n) for p in rail)+CEDAR_CLEARANCE+.00018)))
    first=ring(support,0);last=ring(support,THICKNESS)
    center=(sum(p[0] for p in first)/len(first),sum(p[1] for p in first)/len(first))
    # Include each corner angle from BOTH polygons so interpolation remains on their original faces.
    grain=sorted({round(math.atan2(p[1]-center[1],p[0]-center[0])%(2*math.pi),12) for p in first+last})
    aa=[radial(first,center,t) for t in grain]
    bb=[radial(last,center,t) for t in grain]
    min_w=certify(wood,aa)[0];min_r=certify(rail,aa)[0]
    require(BARK_CLEARANCE<=min_w<=BARK_CLEARANCE+.00025 and CEDAR_CLEARANCE<=min_r<=CEDAR_CLEARANCE+.00025,
            f"continuous independent bounds failed: wood={min_w},rail={min_r}")
    vb=[]
    for plane in (Y-HALF,Y+HALF):
        for curve in (aa,bb):vb.extend((x,plane,z) for (x,z) in curve)
    f=[];n=len(aa)
    for i in range(n):
        a=i;b=(i+1)%n
        f.extend(((a,b,b+n,a+n),(a+2*n,a+3*n,b+3*n,b+2*n),
                  (a,a+2*n,b+2*n,b),(a+n,b+n,b+3*n,a+3*n)))
    f=[tuple(reversed(face)) for face in f]
    pth_a=min(p[1] for p in wood);pth_b=max(p[1] for p in rail)
    gap=pth_a-pth_b
    require(.027<=gap<=.055,"unexpected f420 vertical gap")
    # Candidate native neighbors, for the visual Blender builder's exact intersection test.
    bounds=[(min(v[i] for v in vb),max(v[i] for v in vb)) for i in range(3)]
    neighboring=[]
    for r in rows.values():
        if r["name"] in (WOOD,RAIL):continue
        v=r["xyz"]
        if any(max(p[j] for p in v)<bounds[j][0]-.001 or min(p[j] for p in v)>bounds[j][1]+.001 for j in (0,1,2)):
            continue
        pts=slab(r,Y-HALF,Y+HALF)
        if pts:neighboring.append(r["name"])
    return {"schema":"anuxeve.wisteria.f420.soft-training-wrap.v1","exact_f420_payload":PAYLOAD,
            "wood":WOOD,"wood_geometry_sha256":rows[WOOD]["geometry_sha256"],
            "rail":RAIL,"rail_geometry_sha256":rows[RAIL]["geometry_sha256"],
            "proof":"Minimum separating half-plane distance for every vertex of each complete triangulated mesh clipped to the full closed width of the actual strap.",
            "new_wrap_is_static_and_loose":True,"native_edited":False,"y_centre_m":Y,
            "section_gap_m":gap,"inside_separating_edge_wood_clearance_mm":min_w*1000.0,
            "inside_separating_edge_cedar_clearance_mm":min_r*1000.0,
            "wood_slab_projected_vertices":len(wood),"cedar_slab_projected_vertices":len(rail),
            "additional_native_neighbor_candidates":sorted(neighboring),
            "width_mm":2*HALF*1000,"webbing_thickness_mm":THICKNESS*1000,
            "mesh":{"xyz":vb,"faces":f,"geometry_sha256":mesh_hash(vb,f)}}

if __name__=="__main__":
    need=len(sys.argv)==3
    require(need,"pass exact f420 JSON and a new output path")
    source=Path(sys.argv[1]);out=Path(sys.argv[2])
    p=make(source)
    with out.open("x",encoding="utf-8") as d:json.dump(p,d,ensure_ascii=False,allow_nan=False,separators=(",",":"))
    print(json.dumps({k:v for k,v in p.items() if k!="mesh"},ensure_ascii=False,indent=2))
