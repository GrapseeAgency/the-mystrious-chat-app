#!/usr/bin/env python3
"""Extract two original pre-modifier Orchard wood poses from exact archived absolute keyblocks."""
import argparse
import gzip
import hashlib
import json
import math
import struct
from pathlib import Path
from verify_orchard_station_ledger import Source, SOURCE_SHA, SCENE, need

WOOD_PROVENANCE_SHA="fd2c9d58329fd488dd2c3e547daca479f53963a3556cdcd3e31a3ad08033224e"
WORLD_SHA="c4bb000bdb3e23e42194d7c4690bd05a1132cb19dbbd9621a162d9744f5110df"
ORIGIN="Magnolia • specimen origin"
DAYS={2:("02 • Sapling",1,12,1380,1218),9:("09 • Juvenile crown",71,124,10596,9634)}
IDENTITY=(1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.)
ZERO,ONE=(0.,)*3,(1.,)*3

def sha(b):return hashlib.sha256(b).hexdigest()
def f32(x):return struct.unpack("<f",struct.pack("<f",x))[0]

def transform(s,o,rotation):
    v=lambda k:struct.unpack("<3f",s.field(o,"Object",k))
    need(all(v(k)==ZERO for k in ("loc","dloc","drot","dsize")) and
         all(v(k)==ONE for k in ("size","dscale")) and
         v("rot")==rotation and s.integer(o,"Object","rotmode")==1 and
         s.integer(o,"Object","partype")==0 and not any(s.field(o,"Object","constraints")) and
         struct.unpack("<16f",s.field(o,"Object","parentinv"))==IDENTITY,
         "unexpected saved object transforms")

def read_pair(src_path, provenance):
    need(sha(provenance)==WOOD_PROVENANCE_SHA,"exact published wood provenance")
    p=json.loads(provenance)
    need(p["master_sha256"]==SOURCE_SHA and p["scene"]==SCENE and p["origin"]==ORIGIN,
         "cross-source reference drift")
    s=Source(src_path)
    for _,ptr,t,n,b in s.blocks(lambda k,x,p,t,n:s.types.get(t) in {"Key","KeyBlock"}):
        s.raw[ptr]=s.types[t],b
    scene=s.by_name("Scene",SCENE)
    markers={s.string(m,"TimeMarker","name"):s.integer(m,"TimeMarker","frame")
             for m in s.entries(scene,"Scene","markers","TimeMarker")}
    need(all(markers[name]==fr for name,fr,*_ in DAYS.values()),"comparison clock markers")
    objects,seen=set(),set()
    def walk(ptr):
        if ptr in seen:return
        seen.add(ptr)
        g=s.resolve(ptr,"Collection")
        objects.update(s.pointer(x,"CollectionObject","ob") for x in s.entries(g,"Collection","gobject","CollectionObject"))
        for x in s.entries(g,"Collection","children","CollectionChild"):
            walk(s.pointer(x,"CollectionChild","collection"))
    walk(s.pointer(scene,"Scene","master_collection"))
    root=s.by_name("Object",ORIGIN)
    z=3.1415927410125732
    transform(s,root,(0.,0.,z))
    need(s.named["Object",ORIGIN] in objects and s.pointer(root,"Object","parent")==s.pointer(root,"Object","adt")==0,
         "original root ownership")
    c,k=f32(math.cos(z)),f32(math.sin(z))
    world=(c,-k,0.,0.,k,c,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.)
    need(sha(struct.pack("<16f",*world))==WORLD_SHA and tuple(p["original_specimen_to_world_row_major"])==world,
         "root basis not equivalent to the adult footprint")

    def layer(m):
        cd=s.field(m,"Mesh","ldata")
        b=s.resolve(s.pointer(cd,"CustomData","layers"),"CustomDataLayer"); w=s.layout["CustomDataLayer"][1]
        q,=[b[i:i+w] for i in range(0,len(b),w) if s.string(b[i:i+w],"CustomDataLayer","name")==".corner_vert"]
        need(s.integer(q,"CustomDataLayer","type")==11,"archive polygon layout")
        return s.pointer(q,"CustomDataLayer","data")

    def clock(k):
        ad=s.resolve(s.pointer(k,"Key","adt"),"AnimData")
        need(all(not any(s.field(ad,"AnimData",n)) for n in ("nla_tracks","drivers")),"not direct owned clock")
        a=s.resolve(s.pointer(ad,"AnimData","action"),"bAction")
        need(s.integer(a,"bAction","layer_array_num")==0,"unexpected layered clock")
        q,=s.entries(a,"bAction","curves","FCurve")
        need(s.raw[s.pointer(q,"FCurve","rna_path")][1].split(b"\0",1)[0]==b"eval_time"
             and s.integer(q,"FCurve","array_index")==0 and s.pointer(q,"FCurve","driver")==0
             and not any(s.field(q,"FCurve","modifiers")),"unexpected clock curve")
        d=s.resolve(s.pointer(q,"FCurve","bezt"),"BezTriple"); w=s.layout["BezTriple"][1]
        need(len(d)==w*s.integer(q,"FCurve","totvert"),"invalid clock key array")
        rows=[struct.unpack("<9f",s.field(d[i:i+w],"BezTriple","vec"))[3:5] for i in range(0,len(d),w)]
        need(len({f for f,v in rows})==len(rows),"ambiguous frame knot")
        return s.string(s.field(a,"bAction","id"),"ID","name")[2:],dict(rows)

    requests={}
    for ref in p["members"]:
        name=ref["object"]; o=s.by_name("Object",name);m=s.by_name("Mesh",ref["mesh"])
        need(s.named["Object",name] in objects and s.pointer(o,"Object","data")==s.named["Mesh",ref["mesh"]]
             and s.pointer(o,"Object","parent")==s.named["Object",ref["parent"]],"original owner link")
        k=s.resolve(s.pointer(m,"Mesh","key"),"Key")
        need(s.integer(k,"Key","type")==0 and s.integer(k,"Key","elemsize")==12 and
             s.string(s.field(k,"Key","id"),"ID","name")[2:]==ref["key"],"absolute original Key identity")
        blocks={s.string(q,"KeyBlock","name"):q for q in s.entries(k,"Key","block","KeyBlock")}
        for year,(marker,frame,n,nv,nf) in DAYS.items():
            label=f"Year {year:02}"
            if label not in blocks:continue
            transform(s,o,ZERO)
            b=blocks[label]; action,knots=clock(k)
            pos=struct.unpack("<f",s.field(b,"KeyBlock","pos"))[0]
            need(frame in knots and knots[frame]==f32(pos*100),"original absolute key/clock knot does not match")
            need(s.integer(b,"KeyBlock","totelem")==s.integer(m,"Mesh","totvert")==ref["nv"],"source point count")
            requests[year,name]=(ref,action,pos,knots[frame],s.pointer(b,"KeyBlock","data"),layer(m),
                                  s.pointer(m,"Mesh","poly_offset_indices"))
    ids={ptr for req in requests.values() for ptr in req[4:]}
    raw={ptr:b for _,ptr,_,_,b in s.blocks(lambda k,x,p,t,n:p in ids)}
    need(raw.keys()==ids,"original buffer closure")

    data={}; report={}
    for year,(marker,frame,n,nv,nf) in DAYS.items():
        members={name:req for (y,name),req in requests.items() if y==year}
        need(len(members)==n and all(q[0]["parent"] in members or q[0]["parent"]==ORIGIN for q in members.values()),
             "archive stage membership or parent closure")
        vertex,face=bytearray(),bytearray()
        records=[]
        lo,hi=[math.inf]*3,[-math.inf]*3
        faces_started=0
        for name,(r,action,pos,eval_time,v,l,f) in members.items():
            xyz,corners,offsets=raw[v],raw[l],raw[f]
            need(len(xyz)==12*r["nv"] and sha(corners)==r["original_corner_sha256"]
                 and sha(offsets)==r["original_offsets_sha256"],"source polygon/XYZ closure")
            corners=[j for j, in struct.iter_unpack("<i",corners)]
            offsets=[j for j, in struct.iter_unpack("<i",offsets)]
            need(len(offsets)==r["nf"]+1 and offsets[0]==0 and offsets[-1]==len(corners)
                 and all(0<=j<r["nv"] for j in corners),"original polygon range")
            h=len(vertex)//12
            for a,b in zip(offsets,offsets[1:]):
                need(3<=b-a<=255,"archive polygon size")
                face.extend(struct.pack("<B"+"i"*(b-a)+"H",b-a,*(h+j for j in corners[a:b]),r["owner_index"]))
            for xyz0 in struct.iter_unpack("<3f",xyz):
                for i,x in enumerate(xyz0):
                    need(math.isfinite(x),"non-finite source position")
                    lo[i]=min(lo[i],x);hi[i]=max(hi[i],x)
            vertex.extend(xyz)
            records.append({"wood_object":r["owner_index"],"object":name,"parent":r["parent"],"mesh":r["mesh"],
                            "key":r["key"],"key_position":pos,"owned_eval_time_action":action,"eval_time_knot":eval_time,
                            "first_vertex":h,"vertex_count":r["nv"],"first_face":faces_started,
                            "face_count":r["nf"],"xyz_sha256":sha(xyz)})
            faces_started+=r["nf"]
        need(len(vertex)==12*nv and faces_started==nf,"exact original pose totals")
        header=(f"ply\nformat binary_little_endian 1.0\ncomment Magnolia Orchard raw absolute Year {year:02} wood.\n"
                f"comment Z up, metres, specimen-local. Original f{frame} clock knot; not frame evaluation.\n"
                f"comment wood_object uses the published Year25 owner index; not index within this file.\n"
                f"element vertex {nv}\nproperty float x\nproperty float y\nproperty float z\n"
                f"element face {nf}\nproperty list uchar int vertex_indices\nproperty ushort wood_object\nend_header\n").encode()
        payload=header+vertex+face
        name=f"Orchard-Raw-Year{year:02}-Wood.ply.gz"
        data[name]=gzip.compress(payload,compresslevel=9,mtime=0)
        report[year]={"author_comparison_marker":marker,"author_clock_knot_frame":frame,
                      "bounds_specimen_local_metres":[lo,hi],
                      "owners":n,"vertex_count":nv,"face_count":nf,
                      "asset":name,"decoded_sha256":sha(payload),"gzip_sha256":sha(data[name]),"members":records}
    early={r["wood_object"]:r for r in report[2]["members"]}
    juvenile={r["wood_object"]:r for r in report[9]["members"]}
    need(early.keys()<juvenile.keys() and len(juvenile.keys()-early.keys())==112,"unexpected later owner coverage")
    need(all(early[k]["xyz_sha256"]!=juvenile[k]["xyz_sha256"] for k in early),"unchanged authored early owner")
    proof={"schema":"magnolia.orchard.raw-growth-pose-pair.v1","source_sha256":SOURCE_SHA,"scene":SCENE,
           "published_wood_owner_provenance_sha256":WOOD_PROVENANCE_SHA,"common_specimen_origin":ORIGIN,
           "common_specimen_to_world_f32_row_major":world,"common_specimen_to_world_f32_sha256":WORLD_SHA,
           "scope":"Exact authored absolute Year 02 / Year 09 KeyBlocks, not evaluated frames or visibility.",
           "matched_authored_wood_object_ids":sorted(early),"later_authored_only_count":112,"endpoints":report}
    return data,proof

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    p.add_argument("published_wood_provenance",type=Path)
    p.add_argument("new_output_directory",type=Path)
    args=p.parse_args()
    files,proof=read_pair(args.original,args.published_wood_provenance.read_bytes())
    args.new_output_directory.mkdir(exist_ok=False)
    files["Orchard-Raw-Early-Pose-Pair.provenance.json"]=(json.dumps(proof,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
    for name,b in files.items():
        with (args.new_output_directory/name).open("xb") as f:f.write(b)
