"""Bounded static inspection of selected saved R10 SDNA records; no bpy, native eval, or sockets."""
import hashlib,json,re,struct,sys,time
from pathlib import Path
import zstandard as zstd

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
MESHES=["Fujidana · cedar upright 1.1","Fujidana · cedar upright 2.1",
        "Fujidana · long mortised header 1","Fujidana · long mortised header 2","A · stem","Mature twin · 0","Mature twin · 1"]
FORM=["A · Wisteria | Root collar","Mature twin · 2","Mature twin · 3","Twining stem · 00","Twining stem · 01",
      *["Root toe • "+str(i).zfill(2) for i in range(5)],"Sweep · hide this for transparent film"]
TARGET=set(MESHES+FORM)

def need(ok,txt):
    if not ok:raise RuntimeError(txt)

def measured(p):
    with Path(p).open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def files(p):
    with p.open("rb") as f,zstd.ZstdDecompressor().stream_reader(f) as r:
        need(r.read(12)==b"BLENDER-v403","not preserved 64-bit little-endian v4.03 file")
        consumed=12
        while True:
            h=r.read(24)
            need(len(h)==24,"unexpected block header end")
            code,n,adr,sdna,num=struct.unpack("<4sIQII",h);consumed+=24+n
            need(consumed<540_000_000 and n<30_000_000,"source stream bounds exceeded")
            if code==b"ENDB":break
            # Yield exact decompressed block contents, one bounded block at a time.
            dat=r.read(n);need(len(dat)==n,"incomplete block")
            yield code,n,adr,sdna,num,dat

def parse_dna(b):
    i=4
    def pref(x):
        nonlocal i
        need(b[i:i+4]==x,"SDNA field section mismatch")
        i+=4
    def count():
        nonlocal i
        v=struct.unpack_from("<I",b,i)[0];i+=4;return v
    def words(n):
        nonlocal i
        s=[]
        for j in range(n):
            end=b.index(0,i);s.append(b[i:end].decode());i=end+1
        i=(i+3)&~3
        return s
    pref(b"NAME"); names=words(count());pref(b"TYPE"); types=words(count());pref(b"TLEN")
    sizes=struct.unpack_from(f"<{len(types)}H",b,i);i=(i+2*len(types)+3)&~3
    pref(b"STRC");result=[];fields={}
    for _ in range(count()):
        t,m=struct.unpack_from("<HH",b,i);i+=4
        result.append(types[t])
        struct_layout={};off=0
        for j in range(m):
            ft,f=struct.unpack_from("<HH",b,i);i+=4
            a=names[f]
            domain=[int(v) for v in re.findall(r"\[([0-9]+)\]",a)]
            n=1
            for v in domain:n*=v
            w=(8 if "*" in a else sizes[ft])*n
            clean=a.split("[")[0].strip("*") if not "(" in a else a
            struct_layout[clean]=(off,w,types[ft],a);off+=w
        fields[types[t]]=(sizes[t],struct_layout,off)
    return result,fields

def slice_field(layout,typ,blob,name):
    _,table,_=layout[typ]
    if name not in table:return None
    off,w,_,_=table[name]
    return blob[off:off+w]

def mp(layout,typ,blob,name,fmt):
    b=slice_field(layout,typ,blob,name)
    if b is None:return None
    n=struct.calcsize("<"+fmt)
    need(n and len(b)%n==0,"wrong raw field width "+typ+"."+name)
    t=list(struct.unpack("<"+fmt*(len(b)//n),b))
    return t[0] if len(t)==1 else t

def txt(b):
    return b.split(b"\0",1)[0].decode("utf-8",errors="strict") if b is not None else None

def nname(layout,typ,blob):
    return txt(slice_field(layout,"ID",slice_field(layout,typ,blob,"id"),"name"))[2:]

def static_read(source):
    need(source.stat().st_size==104719949 and measured(source)==MASTER,"source is not exact published R10")
    dna,dn=next((data,n) for code,n,adr,s,num,data in files(source) if code==b"DNA1")
    index,layout=parse_dna(dna)
    expected=("ID","Object","Mesh","AnimData","bAction","FCurve","BezTriple","ListBase")
    for t in expected:
        sz,fields,ends=layout[t]
        need(sz==ends,f"{t} authored SDNA offsets require unsupported padding")
    keep_types={"AnimData","bAction","FCurve"}; ids={}; pool={}; meshes={}
    source_objects=0;cache=0
    for code,n,adr,s,num,data in files(source):
        typ=index[s] if s<len(index) else None
        if typ=="Object" and code not in (b"DATA",b"ENDB"):
            nm=nname(layout,typ,data);source_objects+=1
            if nm in TARGET:
                need(nm not in ids,"duplicate selected object identity")
                ids[nm]=(adr,data)
        elif typ in keep_types and adr:
            need(num==1 and n>=layout[typ][0],f"unexpected ID record shape {typ}")
            pool[adr]=(typ,data);cache+=n
        elif typ=="Mesh" and code not in (b"DATA",b"ENDB") and adr:
            meshes[adr]={"source_data_name":nname(layout,typ,data),
                         "raw_vertex_count":next((mp(layout,typ,data,k,"i") for k in ("verts_num","totvert") if k in layout[typ][1]),None),
                         "raw_face_count":next((mp(layout,typ,data,k,"i") for k in ("faces_num","totface") if k in layout[typ][1]),None)}
        need(cache<60_000_000,"animation metadata indexing budget")
    def follow(ptr,kind):
        if not ptr:return None
        a,d=pool[ptr];need(a==kind,f"pointer schema mismatch {kind}/{a}");return d
    curves={};datawant=set();result=[]
    for name in MESHES+FORM:
        if name not in ids:
            result.append({"object":name,"present_as_raw_ID":False});continue
        ptr,o=ids[name]
        get=lambda n,f:mp(layout,"Object",o,n,f)
        obj_type=get("type","h");flag=get("restrictflag","h")
        record={"object":name,"present_as_raw_ID":True,"geometry_raw_type_code":obj_type,
                "geometry_raw_type":{1:"MESH",2:"CURVE"}.get(obj_type,"other"),
                "raw_saved_restrictflag":flag,
                "raw_saved_hide_viewport":bool(flag&1),"raw_saved_hide_render":bool(flag&4),
                "raw_saved_location":get("loc","f"),"raw_saved_scale":get("size","f"),
                "raw_saved_rotation_mode":get("rotmode","h"),"raw_saved_quaternion":get("quat","f"),
                "raw_saved_transform_matrix_fields":{k:get(k,"f") for k in layout["Object"][1]
                           if layout["Object"][1][k][3].endswith("[4][4]") and layout["Object"][1][k][2]=="float"},
                "raw_parent_linked":bool(get("parent","Q")),
                "raw_has_object_constraints":bool(struct.unpack("<QQ",slice_field(layout,"Object",o,"constraints"))[0]),
                "stored_mesh_source_metadata":meshes.get(get("data","Q")),
                "no_evaluated_world_matrix_is_asserted":True, "raw_visibility_tracks":[]}
        result.append(record)
        a=follow(get("adt","Q"),"AnimData")
        if a is None:
            record["authored_animation"]="none at Object ADT level";continue
        record["has_NLA"]=bool(struct.unpack("<QQ",slice_field(layout,"AnimData",a,"nla_tracks"))[0])
        record["has_object_drivers"]=bool(struct.unpack("<QQ",slice_field(layout,"AnimData",a,"drivers"))[0])
        act=follow(mp(layout,"AnimData",a,"action","Q"),"bAction")
        if act is None:
            record["authored_animation"]="no object action";continue
        record["native_saved_action_name"]=nname(layout,"bAction",act)
        layers=mp(layout,"bAction",act,"layer_array_num","i")
        record["raw_action_layer_count"]=layers
        need(layers==0,"this static audit refuses to interpret layered/NLA action binding")
        head,last=struct.unpack("<QQ",slice_field(layout,"bAction",act,"curves"))
        q=head;seen=set();structures=[]
        while q:
            need(q not in seen and len(seen)<255,"raw FCurve loop or unbounded scope")
            seen.add(q);f=follow(q,"FCurve");getf=lambda key,fmt:mp(layout,"FCurve",f,key,fmt)
            path=getf("rna_path","Q");keys=getf("bezt","Q");count=getf("totvert","i")
            need(path and 0<=count<10000,"unsupported raw FCurve")
            datawant.add(path)
            if keys:datawant.add(keys)
            structures.append((path,keys,count,getf("flag","h"),getf("extend","h"),getf("array_index","i"),
                               bool(getf("driver","Q")),bool(struct.unpack("<QQ",slice_field(layout,"FCurve",f,"modifiers"))[0])))
            q=getf("next","Q")
        if structures:need(last in seen,"FCurve tail does not match lists")
        curves[name]=structures
    data={}
    for _,n,adr,s,num,content in files(source):
        if adr in datawant:
            need(n<900000,"raw selected FCurve data budget")
            data[adr]=(index[s],n,num,content)
    for row in result:
        for path,keys,count,flag,extend,arr,drv,mod in curves.get(row["object"],[]):
            path_name=txt(data[path][3])
            if path_name not in ("hide_viewport","hide_render","location","rotation_euler","rotation_quaternion","scale"):continue
            is_hide=path_name.startswith("hide_")
            if not is_hide:row.setdefault("raw_transform_definition_tracks",set()).add(path_name);continue
            need(keys in data and data[keys][0]=="BezTriple" and data[keys][2]==count and 0<count<=100,"visibility curve storage unexpected")
            blob=data[keys][3];step=layout["BezTriple"][0];read=[]
            for j in range(count):
                b=blob[j*step:(j+1)*step];coords=mp(layout,"BezTriple",b,"vec","f")
                read.append({"frame":coords[3],"value":coords[4],"interpolation_code":mp(layout,"BezTriple",b,"ipo","B")})
            anchored=None
            before=[e for e in read if e["frame"]<=832]
            after=[e for e in read if e["frame"]>832]
            # Blender constant interpolation enum 0; avoid approximating animated Bezier/nla/driven values.
            if before and before[-1]["interpolation_code"]==0 and not drv and not mod and not(row.get("has_NLA") or row.get("has_object_drivers")):
                anchored=before[-1]["value"]
            row["raw_visibility_tracks"].append({"path":path_name,"curve_flags":flag,"extend":extend,"array_index":arr,
              "has_driver":drv,"has_modifier":mod,"source_keys":read,"actual_raw_constant_segment_includes_f832":anchored,
              "next_raw_key_after_f832":after[0]["frame"] if after else None})
        if "raw_transform_definition_tracks" in row:row["raw_transform_definition_tracks"]=sorted(row["raw_transform_definition_tracks"])
    need(measured(source)==MASTER,"original source changed")
    return {"source_sha256":MASTER,"source_format_marker":"BLENDER-v403","dna_block_bytes":dn,
            "scope":"Raw saved exact ID, transform parts and animation definitions only; no Blender/depsgraph, no f832 evaluated geometry or camera ray. Saved inverse/parent matrices are not an evaluated world transform.",
            "master_source_objects_seen":source_objects,"required_actor_rows":[q for q in result if q["object"] in MESHES],
            "additional_braided_registration_context":[q for q in result if q["object"] in FORM]}

if __name__=="__main__":
    report=static_read(Path(sys.argv[1]))
    print(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False))
