"""Read-only Station133 geometry and Action-state custody, no bpy or master input.

python audit_station133.py DERIVATIVE.blend AUTHOR_RECEIPT.json PORTABLE_GRAPH.json.gz WOOD.ply.gz BARK.ydfields.gz
Output separates exact geometry from material saved-default admission. It writes no files.
"""
import gzip,hashlib,io,json
from pathlib import Path
import re,struct,sys
import zstandard

def sha(b):
    return hashlib.sha256(b).hexdigest()

def need(ok, reason):
    if not ok:
        raise ValueError(reason)

def load_sdna(b):
    need(b[:12] == b"BLENDER-v403","wrong derivative header")
    blocks=[]
    cursor=12
    while cursor < len(b):
        code,n,_,idx,count=struct.unpack_from("<4sIQII",b,cursor)
        cursor+=24
        need(n <= len(b)-cursor,"oversize saved block")
        blocks.append((code.rstrip(b"\0"),idx,count,memoryview(b)[cursor:cursor+n]))
        cursor+=n
    need(cursor==len(b) and blocks[-1][0]==b"ENDB","missing exact saved end")
    sdna,=[bytes(x) for c,_,_,x in blocks if c==b"DNA1"]
    need(sdna[:8]==b"SDNANAME","wrong SDNA NAME magic")
    def u32(p):return struct.unpack_from("<I",sdna,p)[0]
    def a4(p):return (p+3)&~3
    def strings(p):
        values=[]
        n=u32(p)
        p+=4
        for _ in range(n):
            e=sdna.index(0,p)
            values.append(sdna[p:e].decode("ascii"))
            p=e+1
        return values,a4(p)
    names,p=strings(8)
    need(sdna[p:p+4]==b"TYPE","wrong SDNA TYPE magic")
    types,p=strings(p+4)
    need(sdna[p:p+4]==b"TLEN","wrong SDNA TLEN magic")
    p+=4
    sizes=struct.unpack_from("<"+"H"*len(types),sdna,p)
    p=a4(p+2*len(types))
    need(sdna[p:p+4]==b"STRC","wrong SDNA STRC magic")
    n=u32(p+4)
    p+=8
    structs={}
    order=[]
    for _ in range(n):
        ti,nfields=struct.unpack_from("<HH",sdna,p)
        p+=4
        at=0
        fields={}
        for _ in range(nfields):
            ft,ni=struct.unpack_from("<HH",sdna,p)
            p+=4
            raw=names[ni]
            ident=re.search(r"\w+",raw).group()
            pointer="*" in raw
            length=1
            for extent in re.findall(r"\[(\d+)\]",raw):
                length*=int(extent)
            width=(8 if pointer else sizes[ft])*length
            fields[ident]=at,types[ft],width,length,pointer
            at+=width
        order.append(types[ti])
        structs[types[ti]]=sizes[ti],at,fields
    return blocks,order,structs


def exact_archive(p,compressed,raw):
    data=p.read_bytes()
    need(sha(data)==compressed,"wrong published input bytes")
    dec=gzip.decompress(data)
    need(sha(dec)==raw,"wrong decoded input bytes")
    return dec

def block_access(b):
    blocks,order,types=load_sdna(b)
    ids={}; codes={}; cursor=12
    for c,t,n,x in blocks:
        addr=struct.unpack_from("<Q",b,cursor+8)[0]
        cursor+=24+len(x)
        if addr and c not in {b"REND",b"GLOB",b"DNA1",b"TEST"}:
            need(addr not in ids,"ambiguous saved data pointer")
            ids[addr]=(order[t],x)
        codes.setdefault(c,[]).append((addr,order[t],x))
    def field(t,name,x):
        offset=0
        for k in name.split("."):
            declared,actual,fields=types[t]
            need(declared==actual,"unsupported saved layout: "+t)
            delta,t,w,num,p=fields[k]
            offset+=delta
        return x[offset:offset+w],t,w,num,p
    def read(t,k,x,form):
        v,_,w,n,p=field(t,k,x)
        need(w==struct.calcsize("<"+form),"unexpected field width: "+k)
        return struct.unpack("<"+form,v)
    def scalar(t,k,x,form="i"):return read(t,k,x,form)[0]
    def ptr(t,k,x):
        val,_,w,n,p=field(t,k,x)
        need(p and (w,n)==(8,1),"expected single pointer: "+k)
        return struct.unpack("<Q",val)[0]
    def text(t,k,x):
        val,t,w,n,p=field(t,k,x)
        need(t=="char" and not p and w==n,"expected inline text")
        return bytes(val).split(b"\0",1)[0].decode("utf-8")
    def saved(a):return ids[a][1]
    def linked(t,a):
        used=set()
        while a:
            need(a not in used and ids[a][0]==t,"invalid saved "+t+" chain")
            used.add(a)
            x=saved(a);yield x
            a=ptr(t,"next",x)
    def attr(mesh,domain,name,qty,optional=False):
        ptr0=ptr("Mesh",domain+".layers",mesh)
        n=scalar("Mesh",domain+".totlayer",mesh)
        if not n:
            need(optional,"required data layer not present")
            return None
        ds=types["CustomDataLayer"][0]; ls=saved(ptr0)
        variants=[]
        for i in range(n):
            x=ls[i*ds:(i+1)*ds]
            if text("CustomDataLayer","name",x)==name:
                variants.append((scalar("CustomDataLayer","type",x),saved(ptr("CustomDataLayer","data",x))))
        if optional and not variants:return None
        need(len(variants)==1,"missing or ambiguous saved field: "+name)
        t,v=variants[0]
        need(len(v)>=qty and not any(v[qty:]),"wrong field byte length: "+name)
        return t,bytes(v[:qty])
    return codes,field,read,scalar,ptr,text,saved,linked,attr

def audit(blend,auth,archive_path,wood_path,bark_path):
    receipt=json.loads(auth.read_bytes())
    packed=blend.read_bytes()
    need(len(packed)==receipt["artifact"]["bytes"] and sha(packed)==receipt["artifact"]["sha256"],"derivative receipt does not match input")
    with zstandard.ZstdDecompressor().stream_reader(io.BytesIO(packed),read_across_frames=True) as f:
        b=f.read(3_000_001)
    need(len(b)<=3_000_000,"decoded derivative exceeds static cap")
    archive=json.loads(exact_archive(archive_path,"af2122140a502d66c369b0e6a0eb0ad293b870332351b251f34f9346cdc9f053","38107a99830247e8d1fccb104f321a9526c644e083328585f7b41ce1769a0648"))
    wood=exact_archive(wood_path,"7f3a909530c2396caabe59625ead38d14ae0d7520f9a2b48c5ac5c63a40c685a","45b48925ac520e703c5589b9c5a746fd8d46e094130ea0ec729d5303133d0aa4")
    bark=exact_archive(bark_path,"47db183ef9fbc02d25484a94647f57ec564644a367218af8370653ea687e231f","d7c0f3da5f898ce4fed740073408ece316470b38293cb193d42ca83a3af05434")
    n,=struct.unpack_from("<Q",bark)
    h=json.loads(bark[8:8+n]);r=h["per_original_source_part"][2]
    need((r["source_part"],r["source_object"],r["vertex_start"],r["vertex_count"],r["face_count"],r["material_slot"])==(2,"B01.1",453,48,44,0),"wrong exact branchlet input")
    codes,field,read,I,P,T,U,L,A=block_access(b)
    (op,_,o),=codes[b"OB"]; (mp,_,m),=codes[b"ME"]; (matp,_,mat),=codes[b"MA"]; (_,_,sc),=codes[b"SC"]
    need(not any(k in codes for k in (b"LI",b"CA",b"LA")),"unapproved dependency IDs")
    need(T("Object","id.name",o)=="OBB01.1 | detached stored local original" and P("Object","data",o)==mp and
         not any(P("Object",k,o) for k in ("parent","adt","modifiers.first","constraints.first")) and not P("Mesh","key",m),
         "not the exact original standalone fixed owner")
    root=U(P("Scene","master_collection",sc))
    (link,)=list(L("CollectionObject",P("Collection","gobject.first",root)))
    need(P("CollectionObject","ob",link)==op and not P("Collection","children.first",root),"unproven scene ownership")
    need(T("Scene","id.name",sc)=="SCYoshino R11 | detached B01.1 original bark study","unexpected source scene")
    for k,want in {"loc":(0.,)*3,"rot":(0.,)*3,"size":(1.,)*3,"dloc":(0.,)*3,"drot":(0.,)*3,"dscale":(1.,)*3}.items():
        need(read("Object",k,o,"3f")==want,"saved local placement is not identity: "+k)
    need(I("Object","rotmode",o,"h")==1,"unexpected editable rotation mode")
    need((I("Mesh","totvert",m),I("Mesh","totpoly",m))==(48,44),"wrong saved cage counts")
    need(I("Mesh","totcol",m,"h")==I("Object","totcol",o)==1 and
         U(P("Object","matbits",o))[0]==0 and struct.unpack_from("<Q",U(P("Mesh","mat",m)))==(matp,) and
         T("Material","id.name",mat)=="MAFine reddish cherry branchlet","wrong original slot-zero material pointer")
    fi=A(m,"pdata","material_index",44*4,True)
    need(fi is None or fi==(11,bytes(44*4)),"not original zero face slot")
    need(A(m,"pdata","source_part",44*4)==(11,struct.pack("<i",2)*44),"saved polygon ownership differs")
    vstart=wood.index(b"end_header\n")+11
    xyz=wood[vstart+453*12:vstart+501*12]
    need(sha(xyz)=="dc2dcb47035ed633f3daa165c959e8ff639b14fb3756eed639914db42d0bc29d" and
         A(m,"vdata","position",576)==(48,xyz),"saved local endpoint XYZ differs")
    p=vstart+116419*12
    for _ in range(r["face_start"]):p+=1+4*wood[p]+2
    loops=[]
    for _ in range(44):
        q=wood[p]; f=struct.unpack_from("<"+"i"*q+"H",wood,p+1);p+=1+4*q+2
        need(q>=3 and f[-1]==2 and all(453<=k<501 for k in f[:-1]),"wrong portable face role/order")
        loops.append(tuple(k-453 for k in f[:-1]))
    nc=I("Mesh","totloop",m)
    offsets=U(P("Mesh","poly_offset_indices",m))
    need(len(offsets)==45*4,"wrong saved polygon offset cardinality")
    off=struct.unpack("<45i",offsets)
    ty,bytes0=A(m,"ldata",".corner_vert",nc*4);ids=struct.unpack("<"+"i"*nc,bytes0)
    need(ty==11 and off[0]==0 and off[-1]==nc and [ids[a:b] for a,b in zip(off[:-1],off[1:])]==loops,
         "saved polygon loop ordering differs")
    for k,pin in {"yd_cork_chart":"1db2db3208bf42c8229b0226b3e75eabd5e5cccad6ce89e3654165e3b4dd5bba","yd_cork_tissue":"b39d91ac7fcd5d1712c84d62bc6cae988f9dc7c6d1edd376598057434ed5ff86"}.items():
        fr=r["fields"][k]; i=8+n+fr["payload_byte_offset"]; raw=bark[i:i+576]
        need(fr["scalar_count"]==144 and sha(raw)==fr["sha256"]==pin and A(m,"vdata",k,576)==(48,raw),"saved POINT field differs: "+k)

    # Independent saved shader default vs original Action endpoint. Neither is a render.
    root_tree=U(P("Material","nodetree",mat))
    group_node,=[x for x in L("bNode",P("bNodeTree","nodes.first",root_tree)) if T("bNode","name",x)=="Group"]
    cork=U(P("bNode","id",group_node))
    need(T("bNodeTree","id.name",cork)=="NTYoshino | cork lines","wrong material Action owner")
    vn,=[x for x in L("bNode",P("bNodeTree","nodes.first",cork)) if T("bNode","name",x)=="Value"]
    so,=L("bNodeSocket",P("bNode","outputs.first",vn))
    need(T("bNodeSocket","identifier",so)=="Value","wrong cork control socket")
    sv=U(P("bNodeSocket","default_value",so))
    actual=bytes(field("bNodeSocketValueFloat","value",sv)[0])
    ref,=[x for x in archive["original_cork_group_graph"]["nodes"] if x["name"]=="Value"]
    ro,=[x for x in ref["outputs"] if x["identifier"]=="Value"]
    original=bytes.fromhex(ro["default"]["saved_fields"]["value"]["little_endian_hex"])
    ad=U(P("bNodeTree","adt",cork)); action=U(P("AnimData","action",ad))
    need(T("bAction","id.name",action)=="ACYoshino | cork linesAction" and not P("AnimData","nla_tracks.first",ad)
         and not P("AnimData","drivers.first",ad),"wrong Action owner or active dependencies")
    f,=L("FCurve",P("bAction","curves.first",action))
    need(bytes(U(P("FCurve","rna_path",f))).split(b"\0",1)[0]==b'nodes["Value"].outputs[0].default_value'
         and I("FCurve","array_index",f)==0 and I("FCurve","totvert",f)==30,"wrong exact Action track")
    keys=U(P("FCurve","bezt",f))
    stride=len(keys)//30
    need(stride*30==len(keys),"wrong saved key record storage")
    xy=[]
    for i,k in enumerate(archive["cork_action"]["bezier_triple_control_records"]):
        key=keys[i*stride:(i+1)*stride]
        vec=read("BezTriple","vec",key,"9f")
        need(struct.pack("<9f",*vec).hex()==k["vec"]["little_endian_hex"] and
             all(I("BezTriple",v,key,"B")==k[v] for v in ("h1","h2","ipo","easing")),"saved Action key provenance differs")
        xy.append(vec)
    need(xy[0][3]==1.0,"original f1 key absent")
    first=struct.pack("<f",xy[0][4])
    clock=tuple(I("Scene",k,sc,t) for k,t in (("r.sfra","i"),("r.efra","i"),("r.frs_sec","h"),("r.frs_sec_base","f")))
    need(clock==(1,1702,24,1.),"original material clock differs")
    result={"scope":"Static branchlet identity/geometry/field custody only. Not visual or procedural parity or release permission.",
      "artifact_sha256":sha(packed),"decoded_blend_sha256":sha(b),"exact_fixed_cage_geometry_fields_and_slot":True,
      "exact_saved_action_key_records_and_control_modes":True,"clock":clock,
      "saved_cork_socket_default":{"source_f32_le":original.hex(),"candidate_f32_le":actual.hex(),"matches_source":actual==original},
      "original_action_frame_1_key":{"f32_le":first.hex(),"stored_candidate_equals_key":actual==first,
           "interpretation":"Numeric equality only. Does not prove an evaluated shader, distinguish how bytes changed, or substitute for source default."},
      "saved_default_gate":"pass" if actual==original else "HOLD: compared against the original saved default, not the f1 key",
      "publication_authorized_by_this_audit":False}
    return result

if __name__=="__main__":
    need(len(sys.argv)==6,"expected derivative, author receipt and three published portable inputs")
    result=audit(*(Path(a) for a in sys.argv[1:]))
    print(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False))
    if not result["saved_cork_socket_default"]["matches_source"]:sys.exit(23)
