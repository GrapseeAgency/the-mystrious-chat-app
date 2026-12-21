"""Map original R11 resident core mesh material role to existing portable nodes."""
import gzip
import hashlib
from pathlib import Path
import sys
assert __debug__ and len(sys.argv)==5
reader,wire,master,portable=sys.argv[1:]
raw=Path(wire).read_bytes()
assert hashlib.sha256(raw).hexdigest()=="a4e55a15297b07de926bd61e636d947a1a27378c49b16935b0f185d614eb7ed8"
sys.argv=[sys.argv[0],reader,master]
exec(raw.decode().split("forest={}; cloud=[]",1)[0])

with Path(portable).open("rb") as f:
    assert hashlib.file_digest(f,"sha256").hexdigest()=="cb2010c849f85871431cc3a6ae4d47397c5ec6322e15ee60854893b2351ba694"
    f.seek(0)
    with gzip.GzipFile(fileobj=f) as z: P=z.read(7955621)
assert len(P)==7955620 and hashlib.sha256(P).hexdigest()=="1922a0fe7c07aada99c63c5dc952f929152818625f6340b05f78fc038748d010"
n,t=struct.unpack_from("<I4s",P,12);assert t==b"JSON"
P=json.loads(P[20:20+n])
assert len(P["nodes"])==len(P["meshes"])==len(src)==2889
role=set(); nfaces=ntri=0; uid_hash=hashlib.sha256()
def layer_names(md,g):
    t,n,d=payload[get("Mesh",md,g+".layers")]
    assert t=="CustomDataLayer"
    w=ddl[t][2]
    return [get(t,d[i*w:(i+1)*w],"name") for i in range(n)]
fields={"bark_birth":[],"bark_light":[]}
for i,a in enumerate(src):
    name,o=O[a];uid=prop(o)["source_organ_id"]
    node=P["nodes"][i];assert node["name"]==name and node["extras"]["source_organ_id"]==uid
    assert name=="Wood "+uid and node["mesh"]==i
    m=meshes[get("Object",o,"data")]
    assert get("Object",o,"totcol")==get("Mesh",m,"totcol")==1
    op=get("Object",o,"matbits")
    assert op and payload[op][2] and set(payload[op][2])=={0}
    mp=get("Mesh",m,"mat")
    mat,=unpack("Q",payload[mp][2]);assert mat
    role.add(mat)
    assert not {"material_index",".material_index"}.intersection(layer_names(m,"pdata"))
    f=get("Mesh",m,"totpoly")
    vr=get("Mesh",m,"totvert")
    prim,=P["meshes"][i]["primitives"]
    assert P["accessors"][prim["attributes"]["POSITION"]]["count"]==vr
    n0=P["accessors"][prim["indices"]]["count"]
    assert n0==3*(2*(f-2)+28) and n0%3==0
    nfaces+=f;ntri+=n0//3
    uid_hash.update(uid.encode()+bytes(1))
    for label,summary in fields.items():
        d=np.frombuffer(layer(m,"vdata",label),"<f4")
        assert len(d)==vr and np.isfinite(d).all()
        summary.append((float(d.min()),float(d.max()),len(d)))
assert len(role)==1 and (nfaces,ntri)==(476034,1021404)

cap={};active=False
for c,a,i,n,b in blocks(master):
    if c!=b"DATA":active=c==b"MA" and a in role
    if active:
        assert a not in cap
        cap[a]=(order[i],n,b)
p,=role
k,n,m=cap[p];assert k=="Material" and n==1
name=get(k,m,"id.name")[2:]
assert name=="Cortex | fine juvenile grain; no mature fissures" and get(k,m,"use_nodes")==1
ng=get(k,m,"nodetree");t,n,tree=cap[ng];assert t=="bNodeTree"
def walk(start,what):
    cur,last=start;found=[]
    while cur:
        t,n,b=cap[cur];assert t==what and n==1
        found.append((cur,b));cur=get(t,b,"next")
    assert not found or found[-1][0]==last
    return found
nodes=walk(get("bNodeTree",tree,"nodes"),"bNode")
links=walk(get("bNodeTree",tree,"links"),"bNodeLink")
assert (len(nodes),len(links))==(157,209)
names={a:get("bNode",n,"name") for a,n in nodes}
assert len(set(names.values()))==len(names)
def sn(a):
    k,n,b=cap[a];assert k=="bNodeSocket"
    return get(k,b,"identifier")
wires=[]
for _,l in links:
    x,y,z,t0=[get("bNodeLink",l,k) for k in ("fromnode","fromsock","tonode","tosock")]
    wires.append([names[x],sn(y),names[z],sn(t0)])
assert ["Principled BSDF","BSDF","Material Output","Surface"] in wires
ramps=[];attrs=[];constants=[]
for a,b in nodes:
    ty=get("bNode",b,"idname");st=get("bNode",b,"storage")
    if ty=="ShaderNodeValToRGB":
        c,q,d=cap[st];assert (c,q)==("ColorBand",1)
        tot=get(c,d,"tot");assert 2<=tot<=32
        arr=[]
        for n in range(tot):
            e=d[8+24*n:8+24*(n+1)]
            arr.append([get("CBData",e,x) for x in ("pos","r","g","b","a")])
        assert all(0<=v[0]<=1 and np.isfinite(v).all() for v in arr)
        ramps.append({"node":names[a],"modes_native_integers":[get(c,d,x) for x in ("ipotype","ipotype_hue","color_mode")],
                      "stops_position_rgba":arr,"incoming":[x for x in wires if x[2]==names[a]],"outgoing":[x for x in wires if x[0]==names[a]]})
    if ty=="ShaderNodeRGB":
        out,=walk(get("bNode",b,"outputs"),"bNodeSocket")
        v=cap[get("bNodeSocket",out[1],"default_value")]
        assert v[:2]==("bNodeSocketValueRGBA",1)
        constants.append({"node":names[a],"rgba":get(v[0],v[2],"value"),"outgoing":[x for x in wires if x[0]==names[a]]})
    if ty=="ShaderNodeAttribute":
        c,q,d=cap[st];assert (c,q)==("NodeShaderAttribute",1)
        attrs.append({"node":names[a],"attribute_name":get(c,d,"name"),"selector_native_integer":get(c,d,"type"),"outgoing":[x for x in wires if x[0]==names[a]]})
assert (len(ramps),len(constants),len(attrs))==(9,2,6)
assert any(w[0]=="bark_birth" and w[2]=="Time since extension" for w in wires)
assert any(w[0]=="bark_light" and w[2]=="Wine on the sunny side" for w in wires)
out={"scope":"Original stored resident core material assignment and raw parameter ledger; no change to either source model. No baked shader, material parity, rendering, age evaluation or app claim.",
     "source_archive_sha256":MASTER,"core_portable_commit":"9e6715de1425be14e092fb7f4b8a475b12bf4279",
     "core_portable_sha256":"1922a0fe7c07aada99c63c5dc952f929152818625f6340b05f78fc038748d010",
     "selector":{"core_portable_default_scene":0,"node_index_range_inclusive":[0,2888],"role_index":0,
                 "source_actor_ids_sha256_ascii_nul_delimited_in_node_order":uid_hash.hexdigest(),
                 "actor_count":len(src),"original_polygons":nfaces,"portable_fan_triangles":ntri},
     "roles":[{"role":name,"source_mesh_material_slot":0,"object_overrides":False,
               "material_index_layer_present":False,"absent_face_index_default":0,
               "saved_display_rgba":[get("Material",m,x) for x in ("r","g","b","a")],
               "saved_display_parameters":{x:get("Material",m,x) for x in ("roughness","metallic","spec")},
               "node_shading_enabled":True,"display_swatches_are_not_shader_base_color":True}],
     "raw_shader":{"nodes":len(nodes),"links":len(links),"surface_output_link":["Principled BSDF","BSDF","Material Output","Surface"],
                   "principled_inputs":[x for x in wires if x[2]=="Principled BSDF"],
                   "ramps":ramps,"literal_RGB_nodes":constants,"geometry_attribute_nodes":attrs},
     "resident_source_point_field_census":{label:{"points":sum(z for x,y,z in d),"min":min(x for x,y,z in d),"max":max(y for x,y,z in d)} for label,d in fields.items()}}
print(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False))
