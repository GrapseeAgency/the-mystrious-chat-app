"""Static byte audit for an exact previously authored detached Renewal 00 BLEND."""
import hashlib, importlib.util, json, re, struct, sys
from pathlib import Path

PORTABLE="dff3ec36df457c8c9cda55d5cc3bd2d1bf17fbcfde089240dec735f310ad07cc"
SDNA="7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2"
BLEND="06681491c3cb5b5f7b1fb427f848c678d7e738f1254e6497335cdb047bad3e35"
NAMES=["Full form (saved basis)","Folded primordium (saved)","Air · distal flex (saved)"]
def need(ok,message):
    if not ok: raise ValueError(message)
def sha(v): return hashlib.sha256(v).hexdigest()
def f32(x):return struct.unpack("<f",struct.pack("<f",x))[0]
def trip(v):return tuple(zip(v[::3],v[1::3],v[2::3]))
def zup(v):return tuple((x,-z,y) for x,y,z in trip(v))
def audit(native,portable,D):
    src=portable.read_bytes()
    need(len(src)==57928 and sha(src)==PORTABLE,"wrong independent portable asset")
    i=struct.unpack_from("<I",src,12)[0];j=json.loads(src[20:20+i]);bank=src[28+i:]
    def acc(i,fmt):
        a=j["accessors"][i];v=j["bufferViews"][a["bufferView"]]
        return struct.unpack(f"<{v['byteLength']//struct.calcsize('<'+fmt)}{fmt}",bank[v["byteOffset"]:v["byteOffset"]+v["byteLength"]])
    base=acc(0,"f")
    points=[zup(base),*(zup([f32(x+y) for x,y in zip(base,acc(i,"f"))]) for i in (1,4))]
    faces=acc(2,"H")+acc(3,"H")
    wants=[(0,)*952+(1,)*772]
    times=tuple(f32(t*30.) for t in acc(5,"f")); w=acc(6,"f")
    want=dict(zip(NAMES[1:],(w[::2],w[1::2])))
    b=native.read_bytes()
    rx=rb"(?:/workspace/|/home/|/tmp(?:/|\x00)|/Users/|/root/|/mnt/|[a-z]:[\\/]|file://|github_pat_[A-Za-z0-9]+|ghp_[A-Za-z0-9]{15,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
    need(len(b)==619728 and sha(b)==BLEND and b[:12]==b"BLENDER-v403" and not re.search(rx,b,re.I),
         "wrong native output or prohibited private path pattern")
    r={}; off=12; dna=None; glob=None
    while off+24<=len(b):
        c,n,a,t,k=struct.unpack_from("<4sIQII",b,off);off+=24
        if c==b"ENDB":break
        data=b[off:off+n];off+=n
        need(len(data)==n,"truncated native block")
        if c==b"DNA1":dna=data
        elif c==b"GLOB":glob=data
        else:
            need(a not in r,"duplicate native address")
            r[a]=(c,t,k,data)
    need(c==b"ENDB" and off==len(b) and dna and glob,"invalid native header/closure")
    ty,l=D.parse_dna(dna)
    exact=("Scene","RenderData","FileSelectParams","FileGlobal","Collection","CollectionObject","Object","Mesh","Key",
           "KeyBlock","AnimData","bAction","FCurve","BezTriple","CustomData","CustomDataLayer")
    need(all(l[t][0]==l[t][2] for t in exact),"unverified source SDNA offsets")
    m=lambda t,o,k,f:D.mp(l,t,o,k,f)
    sl=lambda t,o,k:D.slice_field(l,t,o,k)
    def get(addr,typ,count=1):
        _,t,n,o=r[addr];need(ty[t]==typ and n==count,"native pointer ownership or count mismatch");return o
    def one(role):
        a=[p for p,(_,t,_,_) in r.items() if ty[t]==role]
        need(len(a)==1,"missing or duplicate "+role)
        return a[0], get(a[0],role)
    def path_arr(data,n):
        need(len(data)==n and data[:3]==b"//\0" and set(data[3:])<={0,109},"native path field residue")
        return dict(field_bytes=n,sha256=sha(data),benign_tail_bytes=data[3:].count(b"m"))
    fs=path_arr(sl("FileSelectParams",one("FileSelectParams")[1],"dir"),1090)
    gf=sl("FileGlobal",glob,"filename")
    need(len(gf)==1024 and not any(gf),"native global path not entirely blank")
    _,s=one("Scene")
    pic=path_arr(sl("RenderData",sl("Scene",s,"r"),"pic"),1024)
    need(not ({"Library","Image","Text","Camera","Light","World","MovieClip","Sound","Volume"} & {ty[t] for _,t,_,_ in r.values()}),
         "unexpected external, text or scene asset")
    need(not any(m("Scene",s,f,"Q") for f in ("camera","world","adt")),"unexpected animated scene or optics")
    col=get(m("Scene",s,"master_collection","Q"),"Collection")
    h,t=m("Collection",col,"gobject","Q")
    need(h==t and not any(m("Collection",col,"children","Q")),"unexpected scene nesting")
    cl=get(h,"CollectionObject")
    obaddr,ob=one("Object"); meshaddr,me=one("Mesh")
    need(m("CollectionObject",cl,"ob","Q")==obaddr and m("Object",ob,"data","Q")==meshaddr
         and not any(m("Object",ob,k,"Q") for k in ("adt","parent"))
         and not any(m("Object",ob,k,"Q")[0] for k in ("modifiers","constraints"))
         and m("Object",ob,"type","h")==1 and m("Object",ob,"loc","f")==[0.]*3
         and m("Object",ob,"size","f")==[1.]*3 and m("Object",ob,"rot","f")==[0.]*3,
         "not the detached unchanged Mesh object")
    need(tuple(m("Mesh",me,k,"i") for k in ("totvert","totpoly","totloop"))==(1102,1724,5172),"wrong native topology totals")
    offs=struct.unpack("<1725i",r[m("Mesh",me,"poly_offset_indices","Q")][3])
    need(offs==tuple(range(0,5173,3)),"serialized polygon offsets changed")
    fields={}
    for d,target,typ in (("vdata","position",48),("ldata",".corner_vert",11),("pdata","material_index",11)):
        wrap=sl("Mesh",me,d)
        count=m("CustomData",wrap,"totlayer","i")
        a=m("CustomData",wrap,"layers","Q")
        layers=get(a,"CustomDataLayer",count);size=l["CustomDataLayer"][0]
        matches=[]
        for i in range(count):
            row=layers[i*size:(i+1)*size]
            if D.txt(sl("CustomDataLayer",row,"name"))==target and m("CustomDataLayer",row,"type","i")==typ:
                matches.append(m("CustomDataLayer",row,"data","Q"))
        need(len(matches)==1,"serialized mesh role missing")
        fields[target]=r[matches[0]][3]
    need(trip(struct.unpack("<3306f",fields["position"]))==points[0]
         and struct.unpack("<5172i",fields[".corner_vert"])==faces
         and struct.unpack("<1724i",fields["material_index"])==wants[0],"serialized vertex/face/role changed")
    keyaddr,key=one("Key")
    need(m("Mesh",me,"key","Q")==keyaddr and m("Key",key,"from","Q")==meshaddr
         and m("Key",key,"type","B")==1 and m("Key",key,"elemsize","i")==12,"wrong relative Mesh Key owner")
    h,t=m("Key",key,"block","Q")
    need(h==m("Key",key,"refkey","Q"),"wrong reference KeyBlock")
    targets=[]; prev=0
    for i,nm in enumerate(NAMES):
        kb=get(h,"KeyBlock")
        coords=r[m("KeyBlock",kb,"data","Q")][3]
        slider=[m("KeyBlock",kb,k,"f") for k in ("slidermin","slidermax")]
        need(D.txt(sl("KeyBlock",kb,"name"))==nm and m("KeyBlock",kb,"prev","Q")==prev
             and m("KeyBlock",kb,"totelem","i")==1102 and not any(m("KeyBlock",kb,k,"h") for k in ("relative","flag","type"))
             and not D.txt(sl("KeyBlock",kb,"vgroup")) and slider==([-1.,1.] if i==2 else [0.,1.])
             and trip(struct.unpack("<3306f",coords))==points[i],"wrong saved shape geometry, basis or slider")
        targets.append(dict(name=nm,slider=slider,saved_coordinate_array_sha256=sha(coords)))
        prev,h=h,m("KeyBlock",kb,"next","Q")
    need(not h and prev==t,"unverified native shape list terminator")
    ad=get(m("Key",key,"adt","Q"),"AnimData")
    acaddr,ac=one("bAction")
    need(m("AnimData",ad,"action","Q")==acaddr and m("bAction",ac,"layer_array_num","i")==0
         and m("bAction",ac,"idroot","i")==int.from_bytes(b"KE","little")
         and all(not any(m("AnimData",ad,k,"Q")) for k in ("drivers","nla_tracks")),"wrong signed Action owner")
    h,t=m("bAction",ac,"curves","Q");prev=0
    curves=[]
    for nm in NAMES[1:]:
        fc=get(h,"FCurve")
        need(D.txt(r[m("FCurve",fc,"rna_path","Q")][3])==f'key_blocks["{nm}"].value'
             and not m("FCurve",fc,"driver","Q") and not any(m("FCurve",fc,"modifiers","Q"))
             and m("FCurve",fc,"prev","Q")==prev and m("FCurve",fc,"totvert","i")==383
             and not any(m("FCurve",fc,k,"h") for k in ("extend",)) and m("FCurve",fc,"array_index","i")==0,
             "wrong native track binding")
        data=get(m("FCurve",fc,"bezt","Q"),"BezTriple",383)
        points=[]
        for i in range(383):
            it=data[i*72:(i+1)*72]; x,y=m("BezTriple",it,"vec","f")[3:5]
            need(m("BezTriple",it,"ipo","B")==1,"native key lacks LINEAR interpolation")
            points.append((x,y))
        need(tuple(points)==tuple(zip(times,want[nm])),"serialized key times/weights differ from GLB")
        key_bytes=b''.join(struct.pack("<ff",*xy) for xy in points)
        curves.append(dict(shape=nm,keys=383,x_frame_y_weight_sha256=sha(key_bytes),
                           min_weight=min(want[nm]),max_weight=max(want[nm]),interpolation="LINEAR"))
        prev,h=h,m("FCurve",fc,"next","Q")
    need(not h and prev==t,"unverified native action list terminator")
    return dict(asset=native.name,bytes=len(b),sha256=sha(b),source_portable_sha256=PORTABLE,
                key_owner="single detached Mesh relative shape-key datablock",curves=curves,shapes=targets,
                geometry=dict(exact_shared_vertex_and_role_indices=True,vertices=1102,triangles_by_role=[952,772]),
                closest_interval_frames=min(y-x for x,y in zip(times,times[1:])),frame_interval=[times[0],times[-1]],fps=30,
                serialized_browser_directory=fs,serialized_render_path=pic,fileglobal_filename_all_zero=True,
                whole_file_private_path_credential_scan=True,master_opened=False,rendered=False,cold_reopened=False)
if __name__=="__main__":
    sys.dont_write_bytecode=True
    n,p,d=map(Path,sys.argv[1:])
    need(sha(d.read_bytes())==SDNA,"wrong independently published SDNA reader")
    spec=importlib.util.spec_from_file_location("sdna",d);D=importlib.util.module_from_spec(spec);spec.loader.exec_module(D)
    print(json.dumps(audit(n,p,D),ensure_ascii=False,indent=2))
