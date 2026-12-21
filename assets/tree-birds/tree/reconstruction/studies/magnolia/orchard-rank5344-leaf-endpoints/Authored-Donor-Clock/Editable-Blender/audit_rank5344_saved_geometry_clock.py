"""Read-only static geometry and timing audit of the newly authored rank5344 donor file."""
import collections
import hashlib
import json
from pathlib import Path
import struct
import sys

from verify_orchard_station_ledger import Source, need

PINS={
 "Summer spread":"027ac61c754b895d057e17ba383ade5b9a87ab285d8a4855314ba94f0190ec09",
 "Opening blade":"cf7e1b08324145667aba57e6d06885902d82fa3d98e49977b04dfa93aaea081d",
 "Drying margins":"ba632627db639f4fe93ad8fcd7c1e81907fa9b8cf14a40b53c31f26aa115fa3a",
}
F=[9635.,9665.599609375,9690.599609375,9822.5,9845.5]
W=[[1.,0.],[1.,0.],[0.,0.],[0.,0.],[0.,1.]]
SLOTS=("Blade 10 • chlorophyll to ochre","Midrib • pale sap","Petioles • olive")
CORNERS="2b42a918703d3f0dda6ac1708650e38cd17a353e3eb15115019bb69a2d485911"
OFFSETS="7ad6ddec017f90ef95e4ddb544c19e13b1f3c7f6323257b19fa2637003935a59"
MAT="c2073de02b31e19b62580f9ff1926ceab5f996aa444017262fe5ad95fab5dca6"
BLOB="7af1691c7da6977c1185bcd0a8b24ab8b922eb554676fd2afc8acd18ba4c48c3"

def sha(b):return hashlib.sha256(b).hexdigest()

def audit(path):
    need(path.stat().st_size<=6*2**20,"small candidate only")
    need(sha(path.read_bytes())==BLOB,"exact new author candidate")
    s=Source.__new__(Source)
    s.path=path
    dna,=(b for c,_,_,_,b in s.blocks(lambda c,*_:c==b"DNA1"))
    s.layout=s.layouts(dna)
    types={r[0]:n for n,r in s.layout.items()}
    s.raw={};s.named={}
    for c,p,t,n,b in s.blocks(lambda *_:True):
        ty=types[t]
        s.raw[p]=(ty,b)
        if c in {b"ME",b"KE",b"AC",b"MA",b"SC",b"OB"}:
            name=s.string(s.field(b,ty,"id"),"ID","name")[2:]
            need((ty,name) not in s.named,"ambiguous native ID")
            s.named[ty,name]=p

    def data(p):return s.raw[p][1]
    def layer(owner,domcol,tywant):
        dom,col=domcol
        cd=s.field(owner,"Mesh",dom)
        d=s.resolve(s.pointer(cd,"CustomData","layers"),"CustomDataLayer")
        w=s.layout["CustomDataLayer"][1]
        q,=[d[i:i+w] for i in range(0,len(d),w) if s.string(d[i:i+w],"CustomDataLayer","name")==col]
        need(s.integer(q,"CustomDataLayer","type")==tywant,"serialized attribute type")
        return data(s.pointer(q,"CustomDataLayer","data"))

    m=s.by_name("Mesh","Young lamina / trunk-0-0-0-0:n0-leaf")
    o=s.by_name("Object","Blade flex 01.25.5344 | original tissue")
    need(s.pointer(o,"Object","data")==s.named["Mesh","Young lamina / trunk-0-0-0-0:n0-leaf"]
         and s.pointer(o,"Object","parent")==0,"standalone donor link")
    need(s.integer(m,"Mesh","totvert")==343 and s.integer(m,"Mesh","totpoly")==211,
         "serialized point and polygon counts")
    need(sha(layer(m,("vdata","position"),48))==PINS["Summer spread"]
         and sha(layer(m,("ldata",".corner_vert"),11))==CORNERS
         and sha(data(s.pointer(m,"Mesh","poly_offset_indices")))==OFFSETS
         and sha(layer(m,("pdata","material_index"),11))==MAT,"serialized donor mesh/source face buffers")
    mat_names=tuple(s.string(s.field(s.resolve(p,"Material"),"Material","id"),"ID","name")[2:]
                    for p, in struct.iter_unpack("<Q",data(s.pointer(m,"Mesh","mat"))))
    need(mat_names==tuple(f"Neutral slot {i} | {v}" for i,v in enumerate(SLOTS)),"serialized neutral slot names")
    k=s.by_name("Key","Key.1052")
    need(s.pointer(m,"Mesh","key")==s.named["Key","Key.1052"] and s.integer(k,"Key","type")==1,
         "serialized relative key ownership")
    blocks={}
    for q in s.entries(k,"Key","block","KeyBlock"):
        label=s.string(q,"KeyBlock","name")
        need(label in PINS and label not in blocks and s.integer(q,"KeyBlock","totelem")==343
             and s.integer(q,"KeyBlock","relative")==0 and not s.string(q,"KeyBlock","vgroup"),
             "serialized original shape names, geometry length, relative key")
        blocks[label]=sha(data(s.pointer(q,"KeyBlock","data")))
    need(blocks==PINS,"serialized original shape array bytes")
    ad=s.resolve(s.pointer(k,"Key","adt"),"AnimData")
    need(s.pointer(ad,"AnimData","action")==s.named["bAction","Key.1052Action"]
         and all(not any(s.field(ad,"AnimData",q)) for q in ("nla_tracks","drivers")),"serialized owned action")
    ac=s.by_name("bAction","Key.1052Action")
    need(s.integer(ac,"bAction","layer_array_num")==0,"serialized legacy curve layout")
    curves={}
    for q in s.entries(ac,"bAction","curves","FCurve"):
        path0=data(s.pointer(q,"FCurve","rna_path")).split(b"\0",1)[0].decode()
        need(s.integer(q,"FCurve","array_index")==0 and s.integer(q,"FCurve","extend")==0
             and not any(s.field(q,"FCurve","modifiers")) and s.pointer(q,"FCurve","driver")==0,
             "serialized exact scalar curve")
        ar=s.resolve(s.pointer(q,"FCurve","bezt"),"BezTriple")
        w=s.layout["BezTriple"][1]
        bb=[ar[j:j+w] for j in range(0,len(ar),w)]
        need(len(bb)==s.integer(q,"FCurve","totvert")==5 and all(s.integer(x,"BezTriple","ipo")==1 for x in bb),
             "serialized LINEAR clip knots")
        curves[path0]=[list(struct.unpack("<9f",s.field(x,"BezTriple","vec"))[3:5]) for x in bb]
    expected={f'key_blocks["{n}"].value':[[f,w[i]] for f,w in zip(F,W)]
              for i,n in enumerate(("Opening blade","Drying margins"))}
    need(curves==expected,"exact serialized frame/weight rows")
    scene=s.by_name("Scene","Rank 5344 | Original donor clip")
    r=s.field(scene,"Scene","r")
    need(s.integer(r,"RenderData","frs_sec")==30 and struct.unpack("<f",s.field(r,"RenderData","frs_sec_base"))==(1.,),
         "exact native playback rate")
    return {"blend_sha256":BLOB,"vertex_count":343,"polygon_count":211,"source_shape_sha256":blocks,
            "source_corner_sha256":CORNERS,"source_polygon_offset_sha256":OFFSETS,
            "source_face_material_index_sha256":MAT,"neutral_slot_names":mat_names,
            "serialized_original_scene_fps":30,"serialized_curve_knots":curves,"native_reopen":False}

if __name__=="__main__":
    print(json.dumps(audit(Path(sys.argv[1])),sort_keys=True,indent=2,ensure_ascii=False))
