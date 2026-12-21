"""Verify saved Yoshino geometry against the original PLY bytes without opening Blender."""
import gzip
import json
import re
from pathlib import Path
import struct
import sys

from audit_mature_wood_paths import audit, load_sdna, need, sha
import zstandard

PIN="dd34181bc60eb8f4b68cec39bbd74205138e844b8419e0fd6c7bcc4d9e13152f"
FAMILIES={"TRUNK":1,"B01":209,"B02":287,"B03":332,"B04":186,"B05":129,"B06":236,"B07":57,"B08":66}
SCENE="Yoshino R11 | mature stored wood endpoints"

def expected_parts(rec, folder):
    payload=(folder/"Yoshino-R11-wood-scaffold-saved-endpoints.ply.gz").read_bytes()
    need((len(payload),sha(payload))==(1843389,"7f3a909530c2396caabe59625ead38d14ae0d7520f9a2b48c5ac5c63a40c685a"),"wrong original compressed PLY")
    raw=gzip.decompress(payload)
    need((len(raw),sha(raw))==(3494120,"45b48925ac520e703c5589b9c5a746fd8d46e094130ea0ec729d5303133d0aa4"),"wrong original PLY")
    header=raw.index(b"end_header\n")+len(b"end_header\n")
    nv,nf=116419,108157
    pos=header+12*nv
    face_by={}
    order=[]
    for _ in range(nf):
        n=raw[pos]
        need(n>=3,"bad original PLY ring")
        row=struct.unpack_from("<"+"i"*n+"H",raw,pos+1)
        if not order or order[-1]!=row[-1]:
            order.append(row[-1])
        face_by.setdefault(row[-1],[]).append(row[:-1])
        pos+=1+4*n+2
    need(pos==len(raw),"invalid original PLY size")
    expected={}
    start=0
    for role,p in enumerate(rec["source_parts_in_face_part_index_order"]):
        nv,nf=p["vertex_count"],p["polygon_count"]
        need(start==p["vertex_start_zero_based"] and role not in expected,"original vertex ownership split changed")
        xyz=raw[header+12*start:header+12*(start+nv)]
        rings=tuple(tuple(i-start for i in f) for f in face_by[role])
        need(sha(xyz)==p["last_saved_key_xyz_sha256"] and len(rings)==nf,"original actor split does not match receipt")
        expected[role]=(p,xyz,rings)
        start+=nv
    need(list(expected)==order==list(range(1503)) and start==116419,"original PLY role coverage incomplete")
    return expected

def serialized_geometry(blend, age_folder):
    encoded=(age_folder/"wood-scaffold-saved-endpoints.receipt.json.gz").read_bytes()
    need((len(encoded),sha(encoded))==(74924,"bb0a8abed76b8ebe3a708365b92dbf049243e53a2d6d73ccb877363a7b7485d1"),
         "wrong original compressed source receipt")
    r0=gzip.decompress(encoded)
    need(len(r0)==663517 and sha(r0)==PIN,"wrong original source receipt")
    receipt=json.loads(r0)
    with blend.open("rb") as c,zstandard.ZstdDecompressor().stream_reader(c,read_across_frames=True) as f:
        b=f.read(35_000_001)
    need(len(b)<=35_000_000,"decoded derivative exceeds policy")
    blocks,order,types=load_sdna(b)
    # Recover serialized addresses from the same block headers. No Blender data or handle is opened.
    addrmap={}
    scenes={}
    oblocks=set()
    meshes=set()
    images=[]
    cursor=12
    for code,idx,n,x in blocks:
        p=struct.unpack_from("<Q",b,cursor+8)[0]
        cursor+=24+len(x)
        if p and code not in {b"REND",b"GLOB"}:
            need(p not in addrmap,"ambiguous saved block pointer")
            addrmap[p]=x,order[idx]
        if code==b"SC":
            scenes[p]=x
        if code==b"OB":
            oblocks.add(p)
        if code==b"ME":
            meshes.add(p)
        if code==b"IM":
            images.append(x)
        need(code not in {b"LI",b"MA",b"CA",b"LA",b"AC"},"unplanned external or appearance data block")
    def field(kind,path,x):
        offset=0
        for name in path.split("."):
            a,actual,fields=types[kind]
            need(a==actual,"unexpected alignment of "+kind)
            p,kind,n,m,ptr=fields[name]
            offset+=p
        return x[offset:offset+n],kind,n,m,ptr
    def pointer(kind,path,x):
        q,_,n,m,ptr=field(kind,path,x)
        need(n==8 and m==1 and ptr,"expected one saved pointer")
        return struct.unpack("<Q",q)[0]
    def fixed_str(kind,path,x):
        q,k,n,m,ptr=field(kind,path,x)
        need(k=="char" and n==m and not ptr,"expected original inline text")
        return bytes(q).split(b"\0",1)[0].decode("utf-8")
    def scalar(kind,path,x,fmt="i"):
        q,k,n,m,ptr=field(kind,path,x)
        need(not ptr and n==struct.calcsize("<"+fmt),"expected fixed saved scalar")
        return struct.unpack("<"+fmt,q)[0]
    def saved(p):
        return addrmap[p][0]
    def linked(start,kind):
        visited=set()
        while start:
            need(start not in visited,"unexpected saved pointer cycle")
            visited.add(start)
            x=saved(start)
            yield x
            start=pointer(kind,"next",x)
    def props(o,wanted):
        d=saved(pointer("Object","id.properties",o))
        source={}
        for q in linked(pointer("IDProperty","data.group.first",d),"IDProperty"):
            name=fixed_str("IDProperty","name",q)
            if name not in wanted:
                continue
            ty=scalar("IDProperty","type",q,"b")
            if ty==0:
                val=bytes(saved(pointer("IDProperty","data.pointer",q))).split(b"\0",1)[0].decode("utf-8")
            else:
                need(ty==1,"unexpected source role property type")
                val=scalar("IDProperty","data.val",q)
            need(name not in source,"duplicate source property")
            source[name]=val
        need(set(source)==wanted,"missing source object/key labels")
        return source
    def attribute(mesh,domain,name,bytes_expected):
        p=pointer("Mesh",domain+".layers",mesh)
        rows=saved(p)
        n=scalar("Mesh",domain+".totlayer",mesh)
        size=types["CustomDataLayer"][0]
        need(n*size<=len(rows),"short saved attribute table")
        out=[]
        for k in range(n):
            a=rows[k*size:(k+1)*size]
            if fixed_str("CustomDataLayer","name",a)==name:
                out.append(saved(pointer("CustomDataLayer","data",a)))
        q,=out
        need(len(q)>=bytes_expected and all(v==0 for v in q[bytes_expected:]),"attribute size or padding mismatch")
        return bytes(q[:bytes_expected])
    need(len(images)==1,"unexpected saved factory image inventory")
    empty_preview,=images
    need(fixed_str("Image","id.name",empty_preview)=="IMRender Result"
         and scalar("Image","source",empty_preview,"h")==5
         and not any(field("Image","name",empty_preview)[0])
         and not pointer("Image","packedfile",empty_preview)
         and not pointer("Image","packedfiles.first",empty_preview),"factory Render Result must be empty and internal")
    seen_o=set()
    seen_m=set()
    sc,=[x for p,x in scenes.items() if fixed_str("Scene","id.name",x)=="SC"+SCENE]
    master=saved(pointer("Scene","master_collection",sc))
    need(not pointer("Collection","gobject.first",master),"unexpected root-level mature objects")
    groups={}
    for child in linked(pointer("Collection","children.first",master),"CollectionChild"):
        coll=saved(pointer("CollectionChild","collection",child))
        name=fixed_str("Collection","id.name",coll)
        group=name.removeprefix("GR").removesuffix(" | Original wood name family")
        need(name=="GR"+group+" | Original wood name family" and group in FAMILIES and group not in groups
             and not pointer("Collection","children.first",coll),"invalid editor name family")
        groups[group]=coll
    need(set(groups)==set(FAMILIES),"missing editor family")
    roles=expected_parts(receipt,age_folder)
    used=set()
    vcount=fcount=0
    for group,coll in groups.items():
        rows=list(linked(pointer("Collection","gobject.first",coll),"CollectionObject"))
        need(len(rows)==FAMILIES[group],"stored family actor count differs")
        for q in rows:
            op=pointer("CollectionObject","ob",q)
            need(op not in seen_o and op in oblocks,"shared/unaccounted object data")
            seen_o.add(op)
            ob=saved(op)
            prop=props(ob,{"original_source_part","original_source_object","original_absolute_key_name","original_key_xyz_f32le_sha256"})
            role=prop["original_source_part"]
            need(role not in used and role in roles,"missing or duplicate original source part")
            used.add(role)
            src,xyz,rings=roles[role]
            owner=src["source_object"]
            prefix=owner if owner=="TRUNK" else owner.split(".",1)[0]
            need(prefix==group and re.fullmatch(r"TRUNK|B0[1-8](?:\..+)?",owner) is not None,"source name family differs")
            need((prop["original_source_object"],prop["original_absolute_key_name"],prop["original_key_xyz_f32le_sha256"])==
                 (src["source_object"],src["last_saved_key"],src["last_saved_key_xyz_sha256"]),"serialized provenance owner changed")
            need(not pointer("Object","parent",ob) and not pointer("Object","adt",ob) and not pointer("Object","modifiers.first",ob),
                 "serialized object has inherited modifier, transform parent, or action")
            for k,target in {"loc":(0.,0.,0.),"rot":(0.,0.,0.),"size":(1.,1.,1.)}.items():
                need(struct.unpack("<3f",field("Object",k,ob)[0])==target,"serialized object transform changed")
            mp=pointer("Object","data",ob)
            need(mp not in seen_m and mp in meshes,"shared/unaccounted editable mesh data")
            seen_m.add(mp)
            mesh=saved(mp)
            nv,nf,nc=(scalar("Mesh",k,mesh) for k in ("totvert","totpoly","totloop"))
            need((nv,nf,nc)==(src["vertex_count"],len(rings),sum(map(len,rings))),"saved mesh counts differ")
            need(attribute(mesh,"vdata","position",nv*12)==xyz,"serialized source vertex bytes differ")
            ends=saved(pointer("Mesh","poly_offset_indices",mesh))
            need(len(ends)>=4*(nf+1) and all(v==0 for v in ends[4*(nf+1):]),"unexpected polygon-offset array length")
            offs=struct.unpack_from("<"+"i"*(nf+1),ends)
            ids=struct.unpack("<"+"i"*nc,attribute(mesh,"ldata",".corner_vert",4*nc))
            need(offs[0]==0 and offs[-1]==nc and tuple(ids[a:b] for a,b in zip(offs[:-1],offs[1:]))==rings,
                 "serialized polygon order/loops differ")
            need(attribute(mesh,"pdata","source_part",4*nf)==struct.pack("<i",role)*nf,
                 "serialized face ownership differs")
            vcount+=nv
            fcount+=nf
    need(used==set(roles) and len(scenes)==1 and oblocks==seen_o and meshes==seen_m,"unmatched serialized editable objects")
    need((vcount,fcount)==(116419,108157),"serialized total vertex or polygon count differs")
    return {"canonical_original_ply_sha256":"45b48925ac520e703c5589b9c5a746fd8d46e094130ea0ec729d5303133d0aa4",
            "canonical_original_receipt_sha256":PIN,"exact_saved_points_polygon_loops_and_face_part_roles":True,
            "scene":SCENE,"editable_original_parts":len(used),"vertices":vcount,"polygons":fcount,
            "editor_name_family_counts":FAMILIES,"opened_with_blender":False}

if __name__=="__main__":
    need(len(sys.argv)==4,"usage: python audit_mature_wood_geometry.py DERIVATIVE.blend AUTHOR_RECEIPT.json ORIGINAL_ADULT_PLY_FOLDER")
    blend,receipt,age=map(Path,sys.argv[1:])
    out=audit(blend.read_bytes(),receipt.read_bytes())
    out["serialized_geometry"]=serialized_geometry(blend,age)
    print(json.dumps(out,indent=2,sort_keys=True,ensure_ascii=False))
