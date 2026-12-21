"""Static exact Form03 source geometry, per-component labels and Blender vertex group audit."""
import argparse
import json
from pathlib import Path
import struct

from build_form03_editable_states import STATES,N,F,CORNERS,OFFSETS,sha,require
from verify_orchard_station_ledger import Source

BLOB="f3b114e3bb5bf58ddef56b75cd5435c6f27ac158afd370e36662c092fc480d75"
TRACKING="58b7c371618e478ef4790ee4d88385a5b966aaced840f6028ee24cba7e5e421c"
ONE=struct.pack("<f",1.)

def audit(path,tracking):
    track=tracking.read_bytes()
    require(sha(track)==TRACKING and path.stat().st_size==162171 and sha(path.read_bytes())==BLOB,"exact new artifact/tracking pair")
    meta=json.loads(track)
    s=Source.__new__(Source)
    s.path=path
    dna,=(b for _,_,_,_,b in s.blocks(lambda c,*_:c==b"DNA1"))
    s.layout=s.layouts(dna)
    types={r[0]:n for n,r in s.layout.items()}
    s.raw={p:(types[t],b) for _,p,t,_,b in s.blocks(lambda *_:True)}
    def data(ptr):return s.raw[ptr][1]
    def attrs(mesh,dom):
        x=s.field(mesh,"Mesh",dom)
        d=s.resolve(s.pointer(x,"CustomData","layers"),"CustomDataLayer")
        w=s.layout["CustomDataLayer"][1]
        require(len(d)==w*s.integer(x,"CustomData","totlayer"),"whole original attribute table")
        out={}
        for i in range(0,len(d),w):
            q=d[i:i+w];k=s.string(q,"CustomDataLayer","name")
            require(k not in out,"ambiguous field")
            out[k]=(s.integer(q,"CustomDataLayer","type"),s.pointer(q,"CustomDataLayer","data"))
        return out
    def get(fields,n,kind):
        t,p=fields[n];require(t==kind,"exact field type");return data(p)
    out={};objects=set();meshes=set()
    for kind,scene in s.raw.values():
        if kind!="Scene":continue
        name=s.string(s.field(scene,kind,"id"),"ID","name")[2:]
        label,=[label for label,_,_ in STATES.values() if name==f"Form03 | {label} archive"]
        require(label not in out and s.pointer(scene,kind,"camera")==0,"original study scene only")
        group=s.resolve(s.pointer(scene,kind,"master_collection"),"Collection")
        require(not list(s.entries(group,"Collection","children","CollectionChild")),"unexpected scene-linked collection")
        object_row,=s.entries(group,"Collection","gobject","CollectionObject")
        o=s.pointer(object_row,"CollectionObject","ob")
        ob=s.resolve(o,"Object");p=s.pointer(ob,"Object","data");m=s.resolve(p,"Mesh")
        require(o not in objects and p not in meshes and s.pointer(ob,"Object","parent")==0
                and s.pointer(ob,"Object","adt")==0 and s.pointer(m,"Mesh","key")==0
                and s.integer(m,"Mesh","totcol")==0,"independent frozen donor only")
        objects.add(o);meshes.add(p)
        require(s.integer(m,"Mesh","totvert")==N and s.integer(m,"Mesh","totpoly")==F,"exact original mesh totals")
        v,c,f=[attrs(m,d) for d in ("vdata","ldata","pdata")]
        xyz=get(v,"position",48); corners=get(c,".corner_vert",11); offsets=data(s.pointer(m,"Mesh","poly_offset_indices"))
        face=get(f,"Archive face component ID",11); point=get(v,"Archive component ID",11)
        require(sha(xyz)==meta["raw_source_xyz_sha256"][label] and sha(corners)==CORNERS and sha(offsets)==OFFSETS,
                "exact saved original Float32 pose and polygon order")
        require(sha(face)==meta["face_component_ids_sha256"] and sha(point)==meta["point_component_ids_sha256"]
                and get(v,"Archive point order",11)==struct.pack("<"+"i"*N,*range(N)),
                "exact saved vertex/face correspondence labels")
        vg=[s.string(q,"bDeformGroup","name") for q in s.entries(m,"Mesh","vertex_group_names","bDeformGroup")]
        target=[f"Tepal {i:02} | atlas {27+i}" if i<9 else f"Heart component {i-9}" if i<11 else f"Filament {i-11:02}"
                for i in range(48)]
        require(vg==target,"exact editable original component vertex-group names")
        d=s.resolve(v[""][1],"MDeformVert");w=s.layout["MDeformVert"][1]
        require(v[""][0]==2 and len(d)==w*N,"exact vertex membership extent")
        for i,(g,) in enumerate(struct.iter_unpack("<i",point)):
            rec=d[i*w:(i+1)*w]
            require(s.integer(rec,"MDeformVert","totweight")==1,"one editable selection group per vertex")
            weight=s.resolve(s.pointer(rec,"MDeformVert","dw"),"MDeformWeight")
            require(s.integer(weight,"MDeformWeight","def_nr")==g and s.field(weight,"MDeformWeight","weight")==ONE,
                    "saved editable vertex membership and weight")
        out[label]={"vertices":N,"polygons":F,"named_vertex_groups":len(vg),"vertex_memberships":N,
                    "native_pose_sha256":sha(xyz),"original_corner_sha256":CORNERS,"original_offset_sha256":OFFSETS,
                    "face_component_labels_exact":True,"vertex_identity_and_component_labels_exact":True}
    require(set(out)=={"Tightly furled","Open"} and not any(t=="bAction" for t,b in s.raw.values()),"two frozen states only; no pose timing")
    return {"blend_sha256":BLOB,"static_source_tracking_sha256":TRACKING,"states":out,"native_cold_reopen":False,
            "rendered":False,"mounted_or_timed":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate",type=Path)
    p.add_argument("source_tracking",type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.candidate,a.source_tracking),ensure_ascii=False,sort_keys=True,indent=2))
