"""Two original saved renewal leaf cages in exactly gated authored Whip-local TRS.
No scene evaluation, attachment, observed simultaneous view, fold or animation.
"""
import argparse, hashlib, importlib.util, json, math, struct
from pathlib import Path
MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
PINS=("7fc811c2055a2a653231e730d996f9c172df8daee14c659a04eaf4e301ece6a2",
      "8e2896a1ad88497f0c69b0d83865cb6b2c4fcaed456a21aef58f05a6c510b807",
      "706c159f7e7d75a3f4f0434f9b8e78ca6fc9c4f359f7279d9f241b1f95f8c5c7")
FRAME=1090
WHIP="Whip · arm0.side0.shoot0"
NAME="Wisteria-Renewal00-01-Saved-Leaf-Pair.glb"
LEAVES=[
 ("Renewal · arm0.side0.shoot0 · 00","arm5.side1__n2__leaf__9.002","Key.490",1004.7001953125),
 ("Renewal · arm0.side0.shoot0 · 01","arm3.side2.shoot1__n1__leaf__9.002","Key.491",1027.0384521484375)]
ROLE=("06 · Chlorophyll → straw · individual timing","07 · Leaf midrib")
IDENTITY=(1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.)
def req(ok,reason):
    if not ok:raise ValueError(reason)
def sha(b):return hashlib.sha256(b).hexdigest()
def paths_hash(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def load(p,pin):
    req(p.is_file() and not p.is_symlink() and paths_hash(p)==pin,"reader pin mismatch")
    s=importlib.util.spec_from_file_location("original_"+p.stem,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def read_placement(master,D):
    types,L=D.parse_dna(next(t for c,_,_,_,_,t in D.files(master) if c==b"DNA1"))
    capture=("Object","Mesh","Key","AnimData","bAction","FCurve","BezTriple")
    req(all(L[k][0]==L[k][2] for k in capture),"unsupported saved field layout")
    get=lambda t,b,k,f:D.mp(L,t,b,k,f)
    lb=lambda t,b,k:struct.unpack("<QQ",D.slice_field(L,t,b,k))
    objects={}; related={x[0] for x in LEAVES}|{WHIP}
    mesh_ids={};key_ids={};pool={}; saved_frame=None
    for c,_,a,v,n,b in D.files(master):
        t=types[v]
        if t in ("AnimData","bAction","FCurve"):
            req(n==1 and a not in pool,"undocumented animation record");pool[a]=(t,b)
        if c==b"DATA":continue
        if t in ("Mesh","Key"):
            label=D.nname(L,t,b)
            if t=="Mesh" and label in {q[1] for q in LEAVES}:mesh_ids[label]=(a,b)
            if t=="Key" and label in {q[2] for q in LEAVES}:key_ids[label]=(a,b)
        if t=="Object":
            name=D.nname(L,t,b)
            if name in related:
                req(name not in objects,"duplicate original Object");objects[name]=(a,b)
        if t=="Scene" and D.nname(L,t,b)=="Ochiba • Japanese wisteria":
            saved_frame=get("RenderData",D.slice_field(L,t,b,"r"),"cfra","i")
    req(saved_frame==726 and set(objects)==related and len(mesh_ids)==2 and len(key_ids)==2,"wrong source context")
    def take(ptr,k):
        t,b=pool[ptr];req(t==k,"saved ID pointer type mismatch");return b
    needs=set(); records={}
    identity={}
    for n,mesh,key,show in LEAVES:
        o=objects[n][1]; ma,mb=mesh_ids[mesh]; ka,kb=key_ids[key]
        req(get("Object",o,"parent","Q")==objects[WHIP][0] and get("Object",o,"data","Q")==ma
            and get("Mesh",mb,"key","Q")==ka and get("Key",kb,"from","Q")==ma,"original identity/backlink chain")
        req(get("Object",o,"partype","h")==0 and get("Object",o,"rotmode","h")==1
            and tuple(get("Object",o,"parentinv","f"))==IDENTITY and not lb("Object",o,"constraints")[0],
            "not clean Whip-local parenting/XYZ source")
        for channel,witness in (("dloc",[0.,0.,0.]),("drot",[0.,0.,0.]),("dscale",[1.,1.,1.])):
            req(get("Object",o,channel,"f")==witness,"unsupported authored delta transform "+channel)
        a=take(get("Object",o,"adt","Q"),"AnimData")
        req(not lb("AnimData",a,"drivers")[0] and not lb("AnimData",a,"nla_tracks")[0] and
            get("AnimData",a,"act_influence","f")==1.,"unsupported native object action influence/ownership")
        b=take(get("AnimData",a,"action","Q"),"bAction")
        name=D.nname(L,"bAction",b)
        req(name==n+"Action" and get("bAction",b,"layer_array_num","i")==0,"wrong native Object action")
        head,tail=lb("bAction",b,"curves");seen=set()
        rows=[]
        while head:
            req(head not in seen and len(seen)<30,"unexpected native action graph");seen.add(head)
            r=take(head,"FCurve")
            g=lambda k,f:get("FCurve",r,k,f)
            p,z,nk=(g(k,f) for k,f in (("rna_path","Q"),("bezt","Q"),("totvert","i")))
            needs.update((p,z))
            rows.append((p,z,nk,g("array_index","i"),g("extend","h"),
                         g("flag","h"),bool(g("driver","Q") or lb("FCurve",r,"modifiers")[0])))
            head=g("next","Q")
        req(tail in seen,"curve chain incomplete")
        records[n]=rows
        identity[n]={"mesh":mesh,"key_datablock":key,"object_action":name,
                     "source_has_modifier_list":bool(lb("Object",o,"modifiers")[0]),
                     "original_parent":WHIP,"show_source_frame":show}
    req(0 not in needs and len(needs)<90,"curve input budget")
    payload={a:(types[v],n,d) for c,_,a,v,n,d in D.files(master) if a in needs}
    req(set(payload)==needs,"complete saved terminal action curves unavailable")
    for name,rows in records.items():
        channels={}
        for p,z,n,i,ext,flag,modified in rows:
            ch=D.txt(payload[p][2])
            if ch not in ("location","rotation_euler","scale","hide_render","hide_viewport"):continue
            # Published Blender 4.3.2 FCurve flag schema: visibility booleans carry
            # INT_VALUES | DISCRETE_VALUES, separate from muted/disabled bits.
            # Gate the exact observed source values, never assume 6147 means muted.
            expected_flag=6147 if ch.startswith("hide_") else 3
            req(not modified and ext==0 and 0<n<=80 and flag==expected_flag,"unproved terminal authored channel "+ch)
            t,num,r=payload[z];bs=L[t][0]
            req(t=="BezTriple" and n==num and len(r)==bs*n,"unsupported native key rows")
            points=[]
            for j in range(n):
                b=r[j*bs:(j+1)*bs];v=get(t,b,"vec","f")
                req(all(math.isfinite(x) for x in v),"nonfinite saved axis key")
                points.append((v[3],v[4],get(t,b,"ipo","B")))
            req(all(a[0]<b[0] for a,b in zip(points,points[1:])) and points[-1][0]<=FRAME,
                "no exact held terminal value at selected frame")
            req((ch,i) not in channels,"duplicate terminal channel")
            channels[ch,i]=points[-1]
        def xyz(ch):return [list(channels[ch,j]) for j in range(3)]
        h1=channels["hide_render",0];h2=channels["hide_viewport",0]
        req(h1==h2 and h1==(identity[name]["show_source_frame"],0.,0),"exact common presence not authored")
        identity[name]["terminal_keys"]={ch:xyz(ch) for ch in ("location","rotation_euler","scale")}
        identity[name]["terminal_keys"]["both_show"]=list(h1)
    return identity

def quaternion_xyz(a):
    x,y,z=(v*.5 for v in a); c=math.cos; s=math.sin
    return (s(x)*c(y)*c(z)-c(x)*s(y)*s(z), c(x)*s(y)*c(z)+s(x)*c(y)*s(z),
            c(x)*c(y)*s(z)-s(x)*s(y)*c(z), c(x)*c(y)*c(z)+s(x)*s(y)*s(z))

def assemble(shapes,ids,B):
    binary=bytearray(); views=[]; acc=[]; nodes=[]; meshes=[]; details={}
    def accessor(data,count,form,component,target,span=None):
        while len(binary)%4:binary.append(0)
        v=len(views);views.append({"buffer":0,"byteOffset":len(binary),"byteLength":len(data),"target":target})
        binary.extend(data)
        r={"bufferView":v,"componentType":component,"count":count,"type":form}
        if span:r.update(min=span[0],max=span[1])
        i=len(acc);acc.append(r);return i
    for i,(name,mesh,key,show) in enumerate(LEAVES):
        shape=shapes[i]; a=shape["saved_static_not_evaluated"]
        v=tuple(map(B.rotate,a["full_form"]))
        req(shape["object"]==name and shape["mesh"]==mesh and shape["parent"]==WHIP and
            a["positions"]==a["full_form"] and len(v)==1102 and len(a["polygons"])==878,"unexpected exact saved basis")
        flat=[k for p in v for k in p];span=([min(c) for c in zip(*v)],[max(c) for c in zip(*v)])
        a_pos=accessor(struct.pack(f"<{len(flat)}f",*flat),len(v),"VEC3",5126,34962,span)
        groups={k:[] for k in ROLE}
        for f,role in zip(a["polygons"],a["face_roles"]):
            req(role in groups,"not exact original bladewood partition")
            groups[role]+=B.diagonals(f,v,v)
        prim=[]
        for j,k in enumerate(ROLE):
            ii=[x for t in groups[k] for x in t]
            ai=accessor(struct.pack(f"<{len(ii)}H",*ii),len(ii),"SCALAR",5123,34963)
            prim.append({"attributes":{"POSITION":a_pos},"indices":ai,"material":j,"mode":4})
        req(sum(len(g) for g in groups.values())==sum(len(f)-2 for f in a["polygons"]),"saved polygon loss")
        keys=ids[name]["terminal_keys"]
        value=lambda ch:tuple(k[1] for k in keys[ch])
        tran=B.rotate(value("location"));sc=value("scale")
        qx,qy,qz,qw=quaternion_xyz(value("rotation_euler"))
        rot=(qx,qz,-qy,qw)  # conjugate by the same Blender Z-up → glTF Y-up basis
        req(abs(math.hypot(*rot)-1)<1e-12 and sc[0]==sc[1]==sc[2] and 0<sc[0]<2,"unsupported relative TRS")
        nodes.append({"name":name,"mesh":i,"translation":tran,"rotation":rot,"scale":sc})
        meshes.append({"name":mesh+" | saved Full form only","primitives":prim})
        details[name]={"native_full_key_sha256":shape["saved_shape_hashes"]["Full form"],
                       "vertices":len(v),"source_polygons":len(a["polygons"]),
                       "triangles_by_role":{k:len(v) for k,v in groups.items()},"encoded_TRS":nodes[-1]}
    while len(binary)%4:binary.append(0)
    mat=[{"name":r+" (neutral)","doubleSided":True,"extensions":{"KHR_materials_unlit":{}},
        "pbrMetallicRoughness":{"baseColorFactor":B.PALETTE[i],"metallicFactor":0.}} for i,r in enumerate(ROLE)]
    g={"asset":{"version":"2.0","generator":"Exact saved Renewal 00/01 relative cage study"},
       "buffers":[{"byteLength":len(binary)}],"bufferViews":views,"accessors":acc,
       "nodes":[*nodes,{"name":WHIP+" | datum only, no surface","children":[0,1]}],
       "meshes":meshes,"scenes":[{"nodes":[2]}],"scene":0,"materials":mat,"extensionsUsed":["KHR_materials_unlit"]}
    js=json.dumps(g,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode();js+=b" "*((-len(js))%4)
    blob=struct.pack("<4sII",b"glTF",2,28+len(js)+len(binary))
    blob+=struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(binary),b"BIN\0")+binary
    read=json.loads(blob[20:20+len(js)]);pay=blob[28+len(js):]
    req(read==json.loads(json.dumps(g)) and pay==binary and "animations" not in read and
        struct.unpack_from("<4sII",blob)==(b"glTF",2,len(blob)),"stored pair transport mismatch")
    return blob,{"source_master":MASTER,"source_scene_saved_frame":726,"comparison_authored_channel_frame":FRAME,
        "position_scope":"exact terminal Object action channel values in same parent local frame; not evaluated world transforms",
        "relative_common_parent":WHIP,"saved_full_cages_only":True,"not_a_native_frame_image_or_attachment":True,
        "units":"metres", "leaf_01_later_show_frames":LEAVES[1][3]-LEAVES[0][3],
        "raw_local_origin_spacing_mm":math.dist(nodes[0]["translation"],nodes[1]["translation"])*1000,
        "names_and_authored_channels":ids,"geometry":details,"asset_sha256":sha(blob),"bytes":len(blob)}

if __name__=="__main__":
    pa=argparse.ArgumentParser(description=__doc__)
    for n in ("master","sdna","saved_shape_reader","neutral_exporter","fresh_output"):
        pa.add_argument(n,type=Path)
    a=pa.parse_args()
    req(a.master.stat().st_size==104719949 and paths_hash(a.master)==MASTER,"exact original input only")
    D=load(a.sdna,PINS[0]);S=load(a.saved_shape_reader,PINS[1]);B=load(a.neutral_exporter,PINS[2])
    ids=read_placement(a.master,D)
    shapes=[]
    for name,mesh,key,show in LEAVES:
        # Narrow exact saved-reader identity to each same-parent leaf; both topologies/roles still gated.
        S.LEAF=name;S.MESH=mesh
        shapes.append(S.read(a.master,a.sdna,True))
    data,proof=assemble(shapes,ids,B)
    out=a.fresh_output
    req(paths_hash(a.master)==MASTER and not out.exists() and out.parent.is_dir(),"unchanged original and fresh output only")
    out.mkdir(mode=0o700)
    for n,b in ((NAME,data),("portable-pair.receipt.json",json.dumps(proof,ensure_ascii=False,allow_nan=False,indent=2).encode()+b"\n")):
        with (out/n).open("xb") as p:p.write(b)
    print(json.dumps({"sha256":proof["asset_sha256"],"bytes":proof["bytes"],
                      "authored_relative_origin_spacing_mm":proof["raw_local_origin_spacing_mm"],
                      "triangle_census":{k:x["triangles_by_role"] for k,x in proof["geometry"].items()}},ensure_ascii=False))
