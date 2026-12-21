"""Default: read-only exact Year25 donor/sidecar binding proof; optional unsaved imports."""
import argparse
from array import array
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys

CANDIDATE_SHA="d3ab5b6847bdaf5d4875e09a43dfc285ed057f950632c69f6eb2b8c8b1ec0a30"
WOOD_SHA="fd2c9d58329fd488dd2c3e547daca479f53963a3556cdcd3e31a3ad08033224e"
CORK_PROOF_SHA="330d85a568ea2b0e993b6762afab15965924e19c56aa9cb7a0fbf9e4a90ffea4"
CORK_GZ_SHA="3faae39367ac6884308c8bbc606f63983616559235b002d4b090c84cb5fc5ff0"
BASIS_SHA="c4bb000bdb3e23e42194d7c4690bd05a1132cb19dbbd9621a162d9744f5110df"
PLY_SHA="271e44d320873b545ce44384192955038cfb283431eb1404aaac6c5aebcfaa94"
SCENE="Year 25 | Adult Orchard archive"
ROOT="Magnolia • specimen origin"
TECHNICAL="Archive world-basis carrier"
CHANNELS={"FW Cork born":(1,"FLOAT","value"),"FW Cork coordinates":(3,"FLOAT_VECTOR","vector"),"FW Mature cortex":(3,"FLOAT_VECTOR","vector")}

def require(ok,msg):
    if not ok:raise ValueError(msg)

def sha(b):return hashlib.sha256(b).hexdigest()

def immutable_inputs(candidate,wood,cork_meta,cork_gz):
    need={candidate:CANDIDATE_SHA,wood:WOOD_SHA,cork_meta:CORK_PROOF_SHA,cork_gz:CORK_GZ_SHA}
    b={p:p.read_bytes() for p in need}
    require(len(b)==4 and all(sha(b[p])==h for p,h in need.items()),"only the four exact distinct pinned inputs are permitted")
    wood,cork=json.loads(b[wood]),json.loads(b[cork_meta])
    raw=gzip.decompress(b[cork_gz])
    require(len(raw)==cork["raw_bytes"]==1785756 and sha(raw)==cork["raw_sha256"],"exact supplemental fields")
    require(wood["raw_ply_sha256"]==cork["exact_published_wood_ply_sha256"]==PLY_SHA
            and cork["exact_wood_provenance_sha256"]==WOOD_SHA and wood["origin"]==ROOT,
            "cork sidecar refers to a different cage or ancestry")
    count=cork["published_vertex_count"]
    require(count==wood["vertex_count"]==63777 and cork["published_owner_count"]==len(wood["members"])==1025,
            "exact cage row cardinality")
    offsets=0
    for name,(w,_,_) in CHANNELS.items():
        f=cork["fields"][name];start,end=f["byte_offset"],f["byte_offset"]+f["byte_length"]
        require(start==offsets and end-start==count*w*4 and f["component_count"]==w
                and sha(raw[start:end])==f["sha256"],"column encoding")
        offsets=end
    require(offsets==len(raw),"no trailing or missing field data")
    owner_ctr=0
    join=hashlib.sha256()
    digest={n:hashlib.sha256() for n in CHANNELS}
    rows={}
    for r in wood["members"]:
        i=r["owner_index"];a=r["first_vertex"];n=r["nv"]
        require(i not in rows and i==len(rows) and a==owner_ctr,"published owner index or row offset")
        rows[i]=r
        owner_ctr+=n
        join.update(struct.pack("<HII",i,a,n)+bytes.fromhex(r["year25_xyz_sha256"]))
        for field in CHANNELS:
            digest[field].update(struct.pack("<H",i)+hashlib.sha256(slice_field(raw,cork,r,field)).digest())
    require(owner_ctr==count and join.hexdigest()==cork["owner_join_sha256"],"exact original row join witness")
    require(all(d.hexdigest()==cork["fields"][n]["owner_content_records_sha256"] for n,d in digest.items()),
            "published per-owner field slice fingerprints")
    return rows,cork,raw

def slice_field(raw,cork,owner,name):
    field=cork["fields"][name]
    stride=4*field["component_count"]
    a=field["byte_offset"]+owner["first_vertex"]*stride
    return raw[a:a+owner["nv"]*stride]

def verify_geometry(r,mesh_name,parent_name,xyz,corners,offsets,counts):
    require(mesh_name==r["mesh"] and parent_name==r["parent"],"authored mesh/parent identity")
    require(counts==(r["nv"],r["nl"],r["nf"]),"serialized mesh point/corner/face counts")
    require(sha(xyz)==r["year25_xyz_sha256"]
            and sha(corners)==r["original_corner_sha256"]
            and sha(offsets)==r["original_offsets_sha256"],"exact authored point, corner or polygon row order")

def static_sdna(candidate,rows):
    from verify_orchard_station_ledger import Source
    s=Source.__new__(Source)
    s.path=candidate
    dna,=(b for _,_,_,_,b in s.blocks(lambda c,*_:c==b"DNA1"))
    s.layout=s.layouts(dna)
    kinds={r[0]:n for n,r in s.layout.items()}
    s.raw={}
    # Input digest and size are already pinned by immutable_inputs.
    for code,ptr,t,n,b in s.blocks(lambda *_:True):
        s.raw[ptr]=kinds[t],b
    def d(ptr):return s.raw[ptr][1]
    def properties(b,t):
        p=s.pointer(s.field(b,t,"id"),"ID","properties")
        if not p:return {}
        root=s.resolve(p,"IDProperty")
        group=s.field(s.field(root,"IDProperty","data"),"IDPropertyData","group")
        first,last=struct.unpack("<QQ",group)
        props={};previous=0;seen=set()
        while first:
            require(first not in seen,"ID property cycle")
            seen.add(first)
            p=s.resolve(first,"IDProperty")
            nxt,back=struct.unpack_from("<QQ",p)
            require(back==previous,"ID property linkage")
            n=s.string(p,"IDProperty","name")
            t0=s.integer(p,"IDProperty","type")
            data=s.field(p,"IDProperty","data")
            require(n not in props,"ambiguous ID metadata")
            if t0==0:
                x=d(s.pointer(data,"IDPropertyData","pointer"))
                props[n]=x[:s.integer(p,"IDProperty","len")].rstrip(b"\0").decode()
            elif t0==1:props[n]=s.integer(data,"IDPropertyData","val")
            previous,first=first,nxt
        require(previous==last,"ID property tail linkage")
        return props

    scenes=[b for t,b in s.raw.values() if t=="Scene"]
    sc,=scenes
    require(s.string(s.field(sc,"Scene","id"),"ID","name")[2:]==SCENE,"correct standalone adult scene")
    sp=properties(sc,"Scene")
    require(sp.get("archived_key_block")=="Year 25" and sp.get("original_decoded_ply_sha256")==PLY_SHA
            and sp.get("shared_original_basis_sha256")==BASIS_SHA,"exact archived adult scene metadata")
    seen,live=set(),set()
    def walk(p):
        if p in seen:return
        seen.add(p);b=s.resolve(p,"Collection")
        live.update(s.pointer(i,"CollectionObject","ob") for i in s.entries(b,"Collection","gobject","CollectionObject"))
        for q in s.entries(b,"Collection","children","CollectionChild"):
            walk(s.pointer(q,"CollectionChild","collection"))
    walk(s.pointer(sc,"Scene","master_collection"))
    require(len(live)==len(rows)+2,"one root plus one technical wrapper only")
    objects={p:properties(s.resolve(p,"Object"),"Object") for p in live}
    root,=[p for p,m in objects.items() if m.get("source_object")==ROOT]
    carrier,=[p for p,m in objects.items() if m.get("study_internal_role")==TECHNICAL]
    rb=s.resolve(root,"Object")
    require(s.pointer(rb,"Object","parent")==carrier and objects[root].get("source_root_parent")=="none"
            and sha(bytes.fromhex(objects[root]["original_specimen_to_world_le_f32_hex"]))==BASIS_SHA,
            "original source root plus explicitly technical wrapper")

    def layer(b,cd_name):
        cd=s.field(b,"Mesh",cd_name)
        x=d(s.pointer(cd,"CustomData","layers"))
        w=s.layout["CustomDataLayer"][1]
        require(len(x)==w*s.integer(cd,"CustomData","totlayer"),"full mesh data layers")
        out={}
        for i in range(0,len(x),w):
            q=x[i:i+w];n=s.string(q,"CustomDataLayer","name")
            require(n not in out,"duplicate attribute name in source cage")
            out[n]=(s.integer(q,"CustomDataLayer","type"),s.pointer(q,"CustomDataLayer","data"))
        return out

    ownership={}
    meshes=set()
    for p,m in objects.items():
        if p in (root,carrier):continue
        i=m.get("source_wood_object")
        require(type(i) is int and i in rows and i not in ownership,"original owner identity absent or ambiguous")
        r=rows[i]
        ob=s.resolve(p,"Object");mp=s.pointer(ob,"Object","data")
        require(m.get("source_object")==r["object"] and m.get("source_parent")==r["parent"] and mp not in meshes,
                "original owner tags or mesh uniqueness")
        mesh=s.resolve(mp,"Mesh");mt=properties(mesh,"Mesh")
        pa=s.pointer(ob,"Object","parent")
        require(pa in objects and objects[pa].get("source_object")==r["parent"] and mt.get("source_key")==r["key"],
                "actual detached hierarchy/Key provenance")
        attrs=layer(mesh,"vdata");corners=layer(mesh,"ldata")
        require(not set(attrs)&set(CHANNELS) and attrs["position"][0]==48 and corners[".corner_vert"][0]==11,
                "existing cork channel or data type mismatch")
        verify_geometry(r,mt.get("source_mesh"),objects[pa].get("source_object"),d(attrs["position"][1]),
                        d(corners[".corner_vert"][1]),d(s.pointer(mesh,"Mesh","poly_offset_indices")),
                        tuple(s.integer(mesh,"Mesh",k) for k in ("totvert","totloop","totpoly")))
        meshes.add(mp);ownership[i]=p
    require(ownership.keys()==rows.keys(),"detached candidate did not close exact owner set")
    return len(ownership)

def import_in_memory(candidate,rows,cork,raw):
    # No load or save. User must already be in the exact detached authoring candidate.
    import bpy
    require(tuple(bpy.app.version)==(4,3,2) and bpy.data.filepath
            and Path(bpy.data.filepath).resolve()==candidate.resolve(),
            "in-memory import is restricted to exact loaded detached candidate")
    require(sys.byteorder=="little" and array("f").itemsize==array("i").itemsize==4,"exact Blender scalar storage")
    s=bpy.context.scene
    require(s.name==SCENE and s.get("original_decoded_ply_sha256")==PLY_SHA
            and s.get("shared_original_basis_sha256")==BASIS_SHA,"detached exact adult scene only")
    objects={}; meshes=set()
    for o in s.objects:
        if o.get("source_object")==ROOT or o.get("study_internal_role")==TECHNICAL:continue
        i=o.get("source_wood_object")
        require(type(i) is int and i in rows and i not in objects and o.type=="MESH","unique source owner id")
        r=rows[i];m=o.data
        require(o.get("source_object")==r["object"] and o.get("source_parent")==r["parent"]
                and m.get("source_key")==r["key"] and m.as_pointer() not in meshes and
                not set(m.attributes.keys())&set(CHANNELS),"candidate edited, shared, or already bound")
        v=array("f",[0.])*len(m.vertices)*3;m.vertices.foreach_get("co",v)
        c=array("i",[0])*len(m.loops);m.loops.foreach_get("vertex_index",c)
        f=array("i",[0])*len(m.polygons);m.polygons.foreach_get("loop_start",f);f.append(len(m.loops))
        verify_geometry(r,m.get("source_mesh"),o.parent.get("source_object") if o.parent else None,
                        v.tobytes(),c.tobytes(),f.tobytes(),(len(m.vertices),len(m.loops),len(m.polygons)))
        h=sha(struct.pack("<16f",*(v for row in o.matrix_world for v in row)))
        require(h==BASIS_SHA,"exact detached adult world transform")
        meshes.add(m.as_pointer());objects[i]=o
    require(objects.keys()==rows.keys() and len(s.objects)==len(rows)+2,"wrong exact cage closure")
    touched=[]
    try:
        for i,o in objects.items():
            m=o.data
            for n,(w,type0,component) in CHANNELS.items():
                new=m.attributes.new(name=n,type=type0,domain="POINT")
                stored_name=str(new.name);touched.append((m,stored_name))
                require(stored_name==n,"Blender renamed original channel")
                a=m.attributes.get(n)
                expected=slice_field(raw,cork,rows[i],n)
                values=array("f");values.frombytes(expected)
                a.data.foreach_set(component,values)
                check=array("f",[0.])*len(values)
                m.attributes[n].data.foreach_get(component,check)
                require(check.tobytes()==expected,"exact RNA readback of original attribute")
    except BaseException:
        for m,n in reversed(touched):
            a=m.attributes.get(n)
            if a is not None:m.attributes.remove(a)
        raise
    print(json.dumps({"in_memory_original_point_arrays":len(touched),"persisted":False,"source_master_changed":False}))

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate",type=Path)
    p.add_argument("published_wood_provenance",type=Path)
    p.add_argument("published_cork_provenance",type=Path)
    p.add_argument("published_cork_gzip",type=Path)
    p.add_argument("--apply-in-memory",action="store_true")
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
    args=immutable_inputs(a.candidate,a.published_wood_provenance,a.published_cork_provenance,a.published_cork_gzip)
    rows,cork,raw=args
    owners=static_sdna(a.candidate,rows)
    print(json.dumps({"mode":"read-only static preflight","owners":owners,"points":63777,
                      "source_point_values_matched":63777*7,"raw_cork_sha256":cork["raw_sha256"],
                      "candidate_sha256":CANDIDATE_SHA,"identity":"original owner ID + owner parent/mesh/key + exact XYZ/topology order",
                      "geometry_changed":False,"shader_or_render":False},sort_keys=True))
    if a.apply_in_memory:import_in_memory(a.candidate,rows,cork,raw)
