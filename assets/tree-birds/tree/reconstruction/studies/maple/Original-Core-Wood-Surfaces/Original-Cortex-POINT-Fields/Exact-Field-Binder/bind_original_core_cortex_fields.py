"""Map or explicitly attach exact native Cortex POINT data. Never opens/saves a .blend."""
import argparse
from array import array
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys

CORE_GZIP="cb2010c849f85871431cc3a6ae4d47397c5ec6322e15ee60854893b2351ba694"
CORE_GLB="1922a0fe7c07aada99c63c5dc952f929152818625f6340b05f78fc038748d010"
FIELDS_GZIP="c4ae49aeb1e3d3b735012adccae006be337335ff756fec684d7cf1f9686ddcda"
FIELDS_RAW="d895de2ff708dbb8bfb059d84d473be95a121f832d82daf1669f2a48482a7c7d"
ROLE_LEDGER="01261bfdfa6582722b59fef585d1662cf49684fd2daca3113d1e0c6195b293e9"
IDS_SHA="712c7e4facfe99ad6091cf5c88e915ba76693561560a13e50695f032671ce357"
POINTS=516480
ROLE_KEY="maple_original_cortex_role"
FIELDS=(("bark_birth",0,"387ebfebdb4bc48649a27c575feccb84037bc19600156d6f71c9aea41ab124b5"),
        ("bark_light",POINTS*4,"77af2ca1d0d3045c10c46f4f954915da5af3370018a259a25057457c8e2d53d6"))

def require(test, label):
    if not test:
        raise ValueError(label)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def bounded_gzip(path,packed_n,packed_hash,raw_n,raw_hash):
    require(path.stat().st_size==packed_n,"gzip length")
    with path.open("rb") as f:
        require(hashlib.file_digest(f,"sha256").hexdigest()==packed_hash,"gzip identity")
        f.seek(0)
        with gzip.GzipFile(fileobj=f,mode="rb") as z:
            b=z.read(raw_n+1)
    require(len(b)==raw_n and sha(b)==raw_hash,"decoded identity")
    return b

def native_pos(v):
    return (v[0],-v[2],v[1])

def bytes_array(values):
    if sys.byteorder!="little":
        values.byteswap()
    return values.tobytes()

def read_plan(core,fields,roles):
    b=bounded_gzip(core,5897673,CORE_GZIP,7955620,CORE_GLB)
    dd=bounded_gzip(fields,1476992,FIELDS_GZIP,4131840,FIELDS_RAW)
    require(roles.stat().st_size==16466,"role ledger length")
    rb=roles.read_bytes()
    require(sha(rb)==ROLE_LEDGER,"role ledger identity")
    r=json.loads(rb)
    require(r["core_portable_sha256"]==CORE_GLB and r["selector"]["core_portable_default_scene"]==0 and
            r["selector"]["node_index_range_inclusive"]==[0,2888] and
            r["selector"]["source_actor_ids_sha256_ascii_nul_delimited_in_node_order"]==IDS_SHA and
            r["selector"]["role_index"]==0 and len(r["roles"])==1,"role route")
    role=r["roles"][0]
    require(role["source_mesh_material_slot"]==0 and role["object_overrides"] is False and
            role["material_index_layer_present"] is False and role["node_shading_enabled"] is True,
            "role ownership")
    m,v,l,h,t=struct.unpack_from("<4sIII4s",b)
    bs,bt=struct.unpack_from("<I4s",b,20+h)
    require((m,v,l,h,t,bs,bt)==(b"glTF",2,len(b),1730064,b"JSON",6225528,b"BIN\0") and len(b)==28+h+bs,
            "portable core GLB")
    d=json.loads(b[20:20+h]);raw=memoryview(b)[28+h:];data=memoryview(dd)
    require(d["scene"]==0 and d["scenes"][0]["nodes"]==list(range(2889)) and len(d["nodes"])==len(d["meshes"])==2889,
            "portable core actor order")
    def span(i,fmt,c,t):
        a=d["accessors"][i];view=d["bufferViews"][a["bufferView"]]
        n=a["count"];o=a.get("byteOffset",0);w=struct.calcsize(fmt)
        require(a["type"]==t and a["componentType"]==c and view["buffer"]==0 and
                "sparse" not in a and view.get("byteStride",w)==w and 0<=o<=view["byteLength"]-n*w,
                "portable local accessor")
        base=view["byteOffset"]+o
        require(0<=base<=len(raw)-n*w,"buffer byte range")
        return raw[base:base+n*w],n
    id_digest=hashlib.sha256()
    by_field={key:hashlib.sha256() for key,_,_ in FIELDS}
    boundary=hashlib.sha256()
    offset=0;mesh_ids=set(); rows=[];tri=0
    for i,node in enumerate(d["nodes"]):
        x=node["extras"];oid=x["source_organ_id"]
        require(node["name"]=="Wood "+oid and node["mesh"]==i and oid not in mesh_ids,
                "authored actor identity")
        mesh_ids.add(oid);id_digest.update(oid.encode("ascii")+bytes(1))
        p,=d["meshes"][i]["primitives"]
        require(p["mode"]==4 and set(p["attributes"])=={"POSITION"},"geometry route")
        vv,n=span(p["attributes"]["POSITION"],"<3f",5126,"VEC3")
        tt,nn=span(p["indices"],"<H",5123,"SCALAR")
        require(n%16==0 and 112<=n<=304 and nn%3==0 and 2*n-4==nn//3 and offset+n<=POINTS,"partition boundary")
        tri+=nn//3
        f={}
        for key,base,_ in FIELDS:
            s=base+4*offset
            w=data[s:s+4*n]
            require(len(w)==4*n,"field slice")
            by_field[key].update(w)
            f[key]=w
        coords=b"".join(struct.pack("<3f",*native_pos(q)) for q in struct.iter_unpack("<3f",vv))
        loc=struct.pack("<3f",*native_pos(node["translation"]))
        boundary.update(oid.encode("ascii")+bytes(1)+struct.pack("<II",offset,n))
        rows.append((oid,x["source_parent_id"],coords,loc,tt,f,n))
        offset+=n
    require(offset==POINTS and tri==1021404 and id_digest.hexdigest()==IDS_SHA,"complete source coverage")
    require(all(by_field[k].hexdigest()==digest for k,_,digest in FIELDS),"raw contiguous field comparison")
    return role["role"],rows,{"scope":"Exact original Cortex POINT field binding plan. No shader assignment, geometry edits, render, native maturity or runtime claim.",
        "core_glb_sha256":CORE_GLB,"sidecar_decoded_sha256":FIELDS_RAW,"role_ledger_sha256":ROLE_LEDGER,
        "actor_ids_order_sha256":IDS_SHA,"actor_partition_sha256":boundary.hexdigest(),"native_cortex_role":role["role"],
        "actors":len(rows),"points_per_field":offset,"triangles":tri,"field_sha256":{k:by_field[k].hexdigest() for k,_,_ in FIELDS}}

def apply_in_memory(role,rows):
    # Capability gate is deliberately off unless an explicitly authorized
    # Blender caller invokes the opt-in argument. This module does not save.
    import bpy
    require(bpy.app.version==(4,3,2),"pinned Blender API")
    sc=bpy.context.scene
    objs={}
    for o in sc.objects:
        k=o.get("source_organ_id")
        require(isinstance(k,str) and k not in objs and o.type=="MESH","recipient object's source ID")
        objs[k]=o
    require(set(objs)=={r[0] for r in rows},"recipient must contain the complete original static core and no other objects")
    seen=set()
    for oid,pid,positions,loc,indices,values,n in rows:
        o=objs[oid];m=o.data
        require(o.name=="Wood "+oid and m.name=="Mesh "+oid and m.as_pointer() not in seen and
                o.get("source_parent_id")== (pid or "") and m.get("source_organ_id")==oid and
                o.parent is None and m.shape_keys is None and not o.animation_data and not o.constraints and
                not o.modifiers and o.rotation_mode=="XYZ" and tuple(o.rotation_euler)==(0.,0.,0.) and
                tuple(o.scale)==(1.,1.,1.) and tuple(o.delta_scale)==(1.,1.,1.) and
                tuple(o.delta_location)==(0.,0.,0.) and tuple(o.delta_rotation_euler)==(0.,0.,0.) and
                struct.pack("<3f",*o.location)==loc and ROLE_KEY not in m,
                "recipient exact static placement/ownership")
        seen.add(m.as_pointer())
        require(len(m.vertices)==n and len(m.loops)==len(indices)//2 and len(m.polygons)==len(indices)//6 and
                not any(key in m.attributes for key,_,_ in FIELDS),"recipient topology or field collision")
        p=array("f",[0.])*(3*n)
        m.vertices.foreach_get("co",p)
        require(bytes_array(p)==positions,"all local POSITION bits must match")
        t=array("i",[0])*len(m.loops)
        m.loops.foreach_get("vertex_index",t)
        require(tuple(t)==tuple(x[0] for x in struct.iter_unpack("<H",indices)),"all local triangle indices must match")
        a=array("i",[0])*len(m.polygons);m.polygons.foreach_get("loop_start",a)
        require(tuple(a)==tuple(range(0,len(m.loops),3)),"all polygon boundaries must match")
    added=[]
    props=[]
    try:
        for oid,_,_,_,_,values,n in rows:
            mesh=objs[oid].data
            for k,_,_ in FIELDS:
                attr=mesh.attributes.new(name=k,type="FLOAT",domain="POINT")
                added.append((mesh,attr.name))
                require(attr.name==k and attr.domain=="POINT" and len(attr.data)==n,"new native POINT attribute contract")
                x=array("f");x.frombytes(values[k])
                if sys.byteorder!="little":x.byteswap()
                attr.data.foreach_set("value",x)
                actual=array("f",[0.])*n
                attr.data.foreach_get("value",actual)
                require(bytes_array(actual)==values[k],"exact attribute payload readback")
            mesh[ROLE_KEY]=role
            props.append(mesh)
    except BaseException:
        for mesh in reversed(props):
            if ROLE_KEY in mesh:del mesh[ROLE_KEY]
        for mesh,name in reversed(added):
            a=mesh.attributes.get(name)
            if a is not None:mesh.attributes.remove(a)
        raise

def main(args):
    a=argparse.ArgumentParser()
    a.add_argument("core",type=Path)
    a.add_argument("fields",type=Path)
    a.add_argument("roles",type=Path)
    a.add_argument("--apply-to-current-blender-scene",action="store_true")
    q=a.parse_args(args)
    role,rows,out=read_plan(q.core,q.fields,q.roles)
    if q.apply_to_current_blender_scene:apply_in_memory(role,rows)
    out["blender_runtime_invoked"]=q.apply_to_current_blender_scene
    out["originals_saved_or_modified"]=False
    print(json.dumps(out,indent=2,allow_nan=False,ensure_ascii=False))
if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
