"""Author a lightweight static nursery interchange assembly from one published f217 capture."""
import argparse,collections,functools,gzip,hashlib,importlib.util,json,math,re,struct,sys
from pathlib import Path

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
INPUT="c0cfea0bcb315e53b7ed086f0157743d10f9780106c5b9a610867cae66a5e58d"
TRI="706c159f7e7d75a3f4f0434f9b8e78ca6fc9c4f359f7279d9f241b1f95f8c5c7"
OUT="Wisteria-f217-Full-Scale-Nursery-With-Optional-Grade.glb"
STEM="A · stem"; STAKE="Fujidana · first split stake"
ROOTS=tuple(f"A · root{i}" for i in range(3))
TIES=tuple(f"Fujidana · loose young loop {i}" for i in range(1,4))
ROLES=("Kioku • sap through silvered grain","Fujidana · split cedar end","Fujidana · soft weathered palm fibre")
ACTORS={
 STEM:(1464,1442,ROLES[0],"43564a660388d72b1ba77217f65fc616a8123643868b4cf7306b8ab30c10cd1b",True),
 STAKE:(56,54,ROLES[1],"c58c21539acdfc00141443a715b2c0aee9e62b044a42728ce0ba9a28acf83978",False),
 ROOTS[0]:(864,842,ROLES[0],"d0578b4b16cd0d27768c678601d59d8a226ae59a5aedd7c54addd390b72c16ac",True),
 ROOTS[1]:(864,842,ROLES[0],"2fa5ff1774ed70820b367bcf05fab4fcf37fb032f0ad90fe44c4ed7c26a783a7",True),
 ROOTS[2]:(864,842,ROLES[0],"f60585ef233ab8df31da9b3327aaec24a8e75ab3d5249703984772fb0bf605b0",True),
 TIES[0]:(56,44,ROLES[2],"aecd56a94968729b30727f8c7f99c05ce4dd320816fa6809ca198d1d335568d2",True),
 TIES[1]:(56,44,ROLES[2],"ae26cd3d9d23987edec4f3190b7148c4db0e0e5ba91f7761783b3898801df5ef",True),
 TIES[2]:(56,44,ROLES[2],"608782ead1aab99b11023d21447226caf6f7f8cbb4ffcee796b1b0775788e00c",True),
}
def need(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def rot(v):return (v[0],v[2],-v[1])
def compact(x):return json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
def source(p):
    b=p.read_bytes()
    need(len(b)==377211 and sha(b)==INPUT,"wrong original published readback")
    j=json.loads(b)
    need(j["master_sha256"]==MASTER if "master_sha256" in j else j["origin"]["master_sha256"]==MASTER,"wrong source master binding")
    need(j["origin"]["frame"]==217 and j["origin"]["scene"]=="Ochiba • Japanese wisteria"
         and len(j["actors"])==8 and {r["name"] for r in j["actors"]}==set(ACTORS),"different source frame or actors")
    records={}
    for r in j["actors"]:
        nv,nf,role,pin,smooth=ACTORS[r["name"]]
        v=tuple(tuple(x) for x in r["xyz"]);f=tuple(tuple(x) for x in r["faces"])
        h=hashlib.sha256()
        need(len(v)==nv and len(f)==nf and all(len(x)==3 and all(math.isfinite(c) and abs(c)<3 for c in x) for x in v)
            and all(3<=len(x)<=24 and len(set(x))==len(x) and all(isinstance(i,int) and 0<=i<nv for i in x) for x in f)
            and r["native_materials"]==[role] and r["smooth"]==[smooth]*nf and r["material_ids"]==[0]*nf,
            "saved area, topology or native role changed")
        for x in v:h.update(struct.pack("<3f",*x))
        for z in f:h.update(struct.pack(f"<{len(z)+1}I",len(z),*z))
        need(h.hexdigest()==r["geometry_sha256"]==pin,"source exact packed geometry changed")
        records[r["name"]]=(v,f)
    return records
def optional_grade(records):
    # Original f217's measured local rooting envelope, not the authored macro loam.
    # The new grade elevation is nine mm above the original origin: all three actual
    # root cages, the live stem and the first stake cross it; no ties can touch it.
    z=struct.unpack("<f",struct.pack("<f",.009))[0]
    crossings={};nominal=[]
    for n,(v,f) in records.items():
        edges={tuple(sorted((i,k))) for q in f for i,k in zip(q,q[1:]+q[:1])}
        hits=[]
        for i,k in sorted(edges):
            a,b=v[i],v[k]
            if (a[2]-z)*(b[2]-z)>=0.:continue
            t=(z-a[2])/(b[2]-a[2])
            hits.append((a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
        crossings[n]=len(hits);nominal.extend(hits)
    need(crossings==dict(zip((STEM,STAKE,*ROOTS,*TIES),(28,12,55,56,16,0,0,0))),
         "authored ground intersection no longer matches exact original nursery station")
    low=[v for a in (STEM,STAKE,*ROOTS) for v in records[a][0] if v[2]<.035]
    lo_x,hi_x=min(v[0] for v in low),max(v[0] for v in low)
    lo_y,hi_y=min(v[1] for v in low),max(v[1] for v in low)
    cx,cy=(lo_x+hi_x)*.5,(lo_y+hi_y)*.5
    rx,ry=max(.30,.75*(hi_x-lo_x)+.075),max(.22,.75*(hi_y-lo_y)+.075)
    k=24
    need(all(math.hypot((x-cx)/rx,(y-cy)/ry)<math.cos(math.pi/k)-.025 for x,y in nominal),
         "crossing not inside actual authored top disk")
    low_z=min(v[2] for a in (STEM,STAKE,*ROOTS) for v in records[a][0])-.025
    rings=[(cx+rx*math.cos(2*math.pi*i/k),cy+ry*math.sin(2*math.pi*i/k),level)
           for level in (z,low_z) for i in range(k)]
    xyz=rings+[(cx,cy,z),(cx,cy,low_z)]
    faces=[]
    for i in range(k):
        j=(i+1)%k
        faces.extend(((2*k,i,j),(2*k+1,k+j,k+i),(i,i+k,j+k),(i,j+k,j)))
    return xyz,faces,dict(new_art=True,nominal_source_z_up_grade_m=z,dimensions_x_y_depth_m=[2*rx,2*ry,z-low_z],
                           editable_optional_triangles=len(faces),verified_geometric_source_edges_crossing_plane=crossings,
                           limits="intersection with optional new grade disk only, not native terrain or mechanical seating")
def f32(a):return struct.unpack("<f",struct.pack("<f",a))[0]
def local_ring(face,positions):
    original=[positions[i] for i in face];o=original[0]
    diameter=max(math.dist(a,b) for a in original for b in original)
    need(math.isfinite(diameter) and diameter>0.,"zero stored source face diameter")
    return [tuple((x-y)/diameter for x,y in zip(v,o)) for v in original]
def split_poly(f,p,T):
    try:return tuple(T.diagonals(f,p,p)),False
    except ValueError:
        local=local_ring(f,p)
        tr=T.diagonals(list(range(len(f))),local,local)
        return tuple(tuple(f[i] for i in t) for t in tr),True
def project_normal(rel,T):
    dot=lambda a,b:sum(x*y for x,y in zip(a,b))
    n=tuple(sum(T.cross(a,b)[i] for a,b in zip(rel,rel[1:]+rel[:1])) for i in range(3))
    length=math.hypot(*n)
    need(length>0.,"zero Newell source normal")
    n=tuple(x/length for x in n)
    e=tuple(float(i==min(range(3),key=lambda k:abs(n[k]))) for i in range(3))
    x=T.cross(e,n);xn=math.hypot(*x);x=tuple(t/xn for t in x);y=T.cross(n,x)
    return [(dot(v,x),dot(v,y)) for v in rel]
def newell_split(face,encoded,T):
    p=project_normal(local_ring(face,encoded),T);k=len(p);eps=1e-12
    area=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    def on(a,b,c):return abs(area(a,b,c))<=eps and all(min(a[i],b[i])-eps<=c[i]<=max(a[i],b[i])+eps for i in (0,1))
    def crosses(a,b,c,d):
        x,y,z,w=area(a,b,c),area(a,b,d),area(c,d,a),area(c,d,b)
        return (x*y<0 and z*w<0) or any((on(a,b,c),on(a,b,d),on(c,d,a),on(c,d,b)))
    edges={(i,(i+1)%k) for i in range(k)}
    need(len(set(p))==k,"pinched original face in normal-aligned projection")
    need(not any(crosses(p[a],p[b],p[c],p[d]) for a,b in edges for c,d in edges if len({a,b,c,d})==4),
         "self-crossing original face in normal-aligned projection")
    def inside(q):
        x,y=q
        return sum((a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0] for a,b in ((p[i],p[j]) for i,j in edges))%2!=0
    @functools.lru_cache(None)
    def valid(i,j):
        if (i,j) in edges or (j,i) in edges:return True
        return inside(tuple((x+y)*.5 for x,y in zip(p[i],p[j]))) and all(not crosses(p[i],p[j],p[a],p[b]) for a,b in edges if len({i,j,a,b})==4)
    @functools.lru_cache(None)
    def cover(i,j):
        if j-i<2:return ()
        if not valid(i,j):return None
        for c in range(i+1,j):
            if area(p[i],p[c],p[j])<=eps:continue
            l,r=cover(i,c),cover(c,j)
            if l is not None and r is not None:return (*l,*r,(face[i],face[c],face[j]))
        return None
    tr=cover(0,k-1)
    need(tr is not None and len(tr)==k-2,"no exact positive cap triangulation found")
    return tr
def certify_face(face,triangles,encoded,T,newell=False):
    # This uses ONLY the serialized binary32 source vertices. Normalized points
    # determine projection/intersection predicates, not output vertex values.
    f=list(face);rel=local_ring(f,encoded);coords=dict(zip(f,rel))
    cross=lambda a,b:T.cross(a,b)
    sub=lambda a,b:tuple(x-y for x,y in zip(a,b))
    n=tuple(sum(cross(a,b)[i] for a,b in zip(rel,rel[1:]+rel[:1])) for i in range(3))
    axis=max(range(3),key=lambda i:abs(n[i]))
    need(math.hypot(*n)>0. and n[axis]!=0.,"zero original root-face normal")
    p=( dict(zip(f,project_normal(rel,T))) if newell else {i:tuple(v[k] for k in range(3) if k!=axis) for i,v in coords.items()} )
    need(len(set(p.values()))==len(f),"pinched source projection")
    area=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    B=set(zip(f,f[1:]+f[:1]));boundary={tuple(sorted(x)) for x in B}; directed=collections.Counter()
    ar=sum(p[i][0]*p[k][1]-p[i][1]*p[k][0] for i,k in B)
    need(ar!=0. and len(triangles)==len(f)-2,"missing polygon incidence")
    total=0.;minimum=math.inf
    for t in triangles:
        a,b,c=t
        need(len(set(t))==3 and set(t)<=set(f),"triangle contains another source polygon's vertices")
        ar2=area(p[a],p[b],p[c])
        real=cross(sub(encoded[b],encoded[a]),sub(encoded[c],encoded[a]))
        unit=cross(sub(coords[b],coords[a]),sub(coords[c],coords[a]))
        nd=sum(a*b for a,b in zip(n,unit))
        a3=math.hypot(*real)
        need(ar2*ar>0. and a3>0. and nd>0.,"encoded triangle lost winding, zero area or normal")
        minimum=min(minimum,a3);total+=ar2
        directed.update(((a,b),(b,c),(c,a)))
    need(abs(total-ar)<1e-12+abs(ar)*1e-10,"projected triangle area differs from source polygon")
    edges={tuple(sorted(e)) for e in directed}
    for i,k in edges:
        if (i,k) in B:req=(directed[i,k],directed[k,i])==(1,0)
        elif (k,i) in B:req=(directed[k,i],directed[i,k])==(1,0)
        else:req=(directed[i,k],directed[k,i])==(1,1)
        need(req,"edge winding/incidence differs from source polygon")
    need(boundary<=edges,"lost authored boundary")
    eps=1e-12
    def inside(a,b,c):
        return abs(area(a,b,c))<=eps and all(min(a[i],b[i])-eps<=c[i]<=max(a[i],b[i])+eps for i in (0,1))
    seq=sorted(edges)
    for si,e in enumerate(seq):
        for k in seq[si+1:]:
            shared=set(e)&set(k)
            if shared:
                q0=next(iter(shared));q1=next(v for v in e if v!=q0);q2=next(v for v in k if v!=q0)
                need(not inside(p[q0],p[q1],p[q2]) and not inside(p[q0],p[q2],p[q1]),"overlapping edges at shared point")
            else:
                a,b,c,d=[p[i] for i in e+k]
                x,y,z,w=area(a,b,c),area(a,b,d),area(c,d,a),area(c,d,b)
                cross=(x>eps and y< -eps or x< -eps and y>eps) and (z>eps and w< -eps or z< -eps and w>eps)
                need(not (cross or inside(a,b,c) or inside(a,b,d) or inside(c,d,a) or inside(c,d,b)),
                     "self-crossing or pinched source/triangle boundary")
    return minimum

def build(records,T):
    buf=bytearray();meshes=[];nodes=[];views=[];access=[];manifest={};expected=[]
    def put(data,component,count,typ,target,span=None):
        while len(buf)%4:buf.append(0)
        views.append(dict(buffer=0,byteOffset=len(buf),byteLength=len(data),target=target))
        a=dict(bufferView=len(views)-1,componentType=component,count=count,type=typ)
        if span:a.update(min=span[0],max=span[1])
        access.append(a);buf.extend(data)
        idx=len(access)-1;expected.append((idx,data))
        return idx
    def add(n,xyz,faces,role,source_proof=None):
        xyz=tuple(map(rot,xyz))
        p=[c for v in xyz for c in v];q=[i for x in faces for i in x]
        # The portable representation keeps the 1:1 vertex bank and source polygon winding;
        # portable triangles do not imply identical native per-face smoothing or tessellation.
        bounds=[list(fn(a) for a in zip(*xyz)) for fn in (min,max)]
        va=put(struct.pack(f"<{len(p)}f",*p),5126,len(xyz),"VEC3",34962,bounds)
        fa=put(struct.pack(f"<{len(q)}H",*q),5123,len(q),"SCALAR",34963)
        meshes.append(dict(name=n,primitives=[{"attributes":{"POSITION":va},"indices":fa,"material":role,"mode":4}]))
        o=dict(name=n,mesh=len(meshes)-1)
        if source_proof:o["extras"]=source_proof
        nodes.append(o)
        return len(xyz),len(faces)
    vr=tr=0; parts={}
    for n,(v,polys) in records.items():
        p=tuple(map(rot,v))
        parts[n]=[]
        enc=tuple(tuple(f32(c) for c in v) for v in p)
        for idx,f in enumerate(polys):
            tri,unit=split_poly(f,p,T)
            newell=False
            try:certify_face(f,tri,enc,T)
            except ValueError:
                tri=newell_split(f,enc,T);newell=True
                certify_face(f,tri,enc,T,newell=True)
            parts[n].append((f,tri,unit,newell))
        faces=tuple(t for _,ts,_,_ in parts[n] for t in ts)
        need(len(faces)==sum(len(f)-2 for f in polys),"source polygon conversion incomplete")
        meta=dict(source_frame=217,source_mesh_digest=ACTORS[n][3],original_material_role=ACTORS[n][2],
                  original_uniform_smooth=ACTORS[n][4],source_polygon_count=len(polys))
        nv,nf=add(n,v,faces,ROLES.index(ACTORS[n][2]),meta);vr+=nv;tr+=nf
        manifest[n]={**meta,"vertices":nv,"portable_triangles":nf}
    need(vr==4280 and tr==8432,"native nursery shape coverage differs")
    xyz,tris,grade=optional_grade(records)
    add("OPTIONAL NEW ART | low nursery grade disk",xyz,tris,3)
    while len(buf)%4:buf.append(0)
    mats=[dict(name=n,extensions={"KHR_materials_unlit":{}},doubleSided=False,
               pbrMetallicRoughness={"baseColorFactor":v,"metallicFactor":0.}) for n,v in zip(
          [r+" | neutral portable display" for r in ROLES]+["Optional authored grade • neutral loam"],
          ([.245,.161,.103,1.],[.46,.29,.145,1.],[.57,.455,.286,1.],[.23,.156,.101,1.]))]
    j=dict(asset={"version":"2.0","generator":"Wisteria exact f217 lightweight nursery assembly"},
           scene=0,scenes=[dict(name="01 • Exact f217 nursery geometry only",nodes=list(range(8))),
                           dict(name="02 • Exact f217 nursery + optional new grade",nodes=list(range(9)))],
           nodes=nodes,meshes=meshes,materials=mats,buffers=[dict(byteLength=len(buf))],
           bufferViews=views,accessors=access,extensionsUsed=["KHR_materials_unlit"])
    jd=compact(j);jd+=b" "*(-len(jd)%4)
    glb=struct.pack("<4sII",b"glTF",2,28+len(jd)+len(buf))+struct.pack("<I4s",len(jd),b"JSON")+jd+struct.pack("<I4s",len(buf),b"BIN\0")+buf
    read=json.loads(glb[20:20+len(jd)]);data=glb[28+len(jd):]
    need(read==json.loads(compact(j)) and data==buf and len(glb)<300000,"portable scope/readback failure")
    for i,v in expected:
        w=read["bufferViews"][read["accessors"][i]["bufferView"]];start=w["byteOffset"]
        need(data[start:start+w["byteLength"]]==v,"editable portable accessor content changed")
    need(read["scenes"][0]["nodes"]==list(range(8)) and read["scenes"][1]["nodes"]==list(range(9))
         and len(set(n["mesh"] for n in read["nodes"]))==9 and read["scene"]==0
         and not ({"animations","images","textures","cameras","skins"}&set(read))
         and not re.search(rb"/workspace/|/home/|/tmp/|github_pat_|ghp_[A-Za-z0-9]{15}",glb),"scene scope or privacy failed")
    def stream(i,fmt):
        vv=read["bufferViews"][read["accessors"][i]["bufferView"]];q=vv["byteOffset"];sz=vv["byteLength"]
        return struct.unpack(f"<{sz//struct.calcsize('<'+fmt)}{fmt}",data[q:q+sz])
    for i,n in enumerate(records):
        r=read["nodes"][i];a=read["meshes"][r["mesh"]]["primitives"][0]
        need(r["name"]==n and a["material"]==ROLES.index(ACTORS[n][2]),"source name or material role missing")
        vv=stream(a["attributes"]["POSITION"],"f");vi=tuple(zip(vv[::3],vv[1::3],vv[2::3]))
        need(vi==tuple(tuple(f32(c) for c in rot(v)) for v in records[n][0]),"serialized source coordinates changed")
        indices=stream(a["indices"],"H");tr0=tuple(zip(indices[::3],indices[1::3],indices[2::3]))
        need(tr0==tuple(t for _,ts,_,_ in parts[n] for t in ts),"portable winding/index bytes differ")
        floor=math.inf
        for fi,(f,ts,unit,newell) in enumerate(parts[n]):
            try:floor=min(floor,certify_face(f,ts,vi,T,newell=newell))
            except ValueError as e:raise ValueError(f"{n} polygon {fi}: {e}") from e
        manifest[n].update(face_local_numeric_retry_count=sum(unit for _,_,unit,_ in parts[n]),
                           normal_aligned_exact_polygon_clipping_count=sum(z for _,_,_,z in parts[n]),
                           exact_f32_positive_min_triangle_double_area_m2=floor,all_polygon_boundaries_and_normals_verified=True)
    opt=read["meshes"][read["nodes"][8]["mesh"]]["primitives"][0]
    optv=stream(opt["attributes"]["POSITION"],"f"); opti=stream(opt["indices"],"H")
    need(tuple(zip(optv[::3],optv[1::3],optv[2::3]))==tuple(tuple(f32(c) for c in rot(v)) for v in xyz)
         and tuple(zip(opti[::3],opti[1::3],opti[2::3]))==tuple(tris) and opt["material"]==3
         and all(len(set(t))==3 for t in tris),"optional grade bytes differ")
    return glb,dict(asset=OUT,bytes=len(glb),gzip9_deterministic_bytes=len(gzip.compress(glb,compresslevel=9,mtime=0)),
                    sha256=sha(glb),original_capture_sha256=INPUT,frame=217,
                    exact_source_counts=dict(objects=8,vertices=vr,triangles=tr),actors=manifest,
                    optional_authored_grade=grade,scope="interchange source; no foliage included, no Blender rerun, renderer, field soil, final native shading, or app claim")
if __name__=="__main__":
    sys.dont_write_bytecode=True
    arg=argparse.ArgumentParser(description=__doc__)
    for k in ("native_f217_capture","pinned_triangulator","new_output"):
        arg.add_argument(k,type=Path)
    a=arg.parse_args()
    need(not a.new_output.exists() and a.new_output.parent.is_dir() and sha(a.pinned_triangulator.read_bytes())==TRI,
         "wrong predecessor triangulator or non-fresh output")
    sp=importlib.util.spec_from_file_location("tr",a.pinned_triangulator);T=importlib.util.module_from_spec(sp);sp.loader.exec_module(T)
    b,r=build(source(a.native_f217_capture),T)
    a.new_output.mkdir(mode=0o700)
    for n,data in ((OUT,b),("nursery-f217-portable.receipt.json",compact(r)+b"\n")):
        with (a.new_output/n).open("xb") as f:f.write(data)
