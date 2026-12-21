"""Exact original resident-core stored bark_birth/light POINT arrays as lossless sidecar."""
import gzip,hashlib,io,json,sys
from pathlib import Path
assert __debug__ and len(sys.argv)==5
reader,wire,master,portable=sys.argv[1:]
raw=Path(wire).read_bytes()
assert hashlib.sha256(raw).hexdigest()=="a4e55a15297b07de926bd61e636d947a1a27378c49b16935b0f185d614eb7ed8"
sys.argv=[sys.argv[0],reader,master]
exec(raw.decode().split("forest={}; cloud=[]",1)[0])

PACK="cb2010c849f85871431cc3a6ae4d47397c5ec6322e15ee60854893b2351ba694"
GLB="1922a0fe7c07aada99c63c5dc952f929152818625f6340b05f78fc038748d010"
with Path(portable).open("rb") as f:
    assert hashlib.file_digest(f,"sha256").hexdigest()==PACK
    f.seek(0)
    with gzip.GzipFile(fileobj=f) as z: b=z.read(7955621)
assert len(b)==7955620 and hashlib.sha256(b).hexdigest()==GLB
magic,version,end,jlen,jtype=struct.unpack_from("<4sIII4s",b)
assert (magic,version,end,jtype)==(b"glTF",2,len(b),b"JSON")
bl,btype=struct.unpack_from("<I4s",b,20+jlen)
assert btype==b"BIN\0" and 28+jlen+bl==len(b)
D=json.loads(b[20:20+jlen])
data=memoryview(b)[28+jlen:]
assert D["scenes"][0]["nodes"]==list(range(2889)) and len(D["nodes"])==len(src)==2889
keys=["bark_birth","bark_light"]
F={k:[] for k in keys}
ids=hashlib.sha256(); authored_local=hashlib.sha256(); portable_local=hashlib.sha256()
def layer_with_type(m,field):
    a=get("Mesh",m,"vdata.layers")
    k,n,p=payload[a]
    assert k=="CustomDataLayer" and len(p)==n*ddl[k][2]
    w=ddl[k][2]; vals=[]
    for i in range(n):
        row=p[i*w:(i+1)*w]
        if get(k,row,"name")==field:
            vals.append((get(k,row,"type"),payload[get(k,row,"data")][2]))
    ret,=vals
    return ret
C=0
for i,a in enumerate(src):
    name,o=O[a];p=prop(o);uid=p["source_organ_id"];node=D["nodes"][i]
    assert name==node["name"]=="Wood "+uid and node["extras"]["source_organ_id"]==uid and node["mesh"]==i
    ids.update(uid.encode()+bytes(1))
    m=meshes[get("Object",o,"data")];n=get("Mesh",m,"totvert")
    t,x=layer_with_type(m,"position");assert t==48 and len(x)==12*n
    authored_local.update(x)
    orig=np.frombuffer(x,"<f4").reshape(-1,3)
    prim,=D["meshes"][node["mesh"]]["primitives"]
    access=D["accessors"][prim["attributes"]["POSITION"]]
    v=D["bufferViews"][access["bufferView"]]
    d=v["byteOffset"]+access.get("byteOffset",0)
    assert access["count"]==n and access["componentType"]==5126 and access["type"]=="VEC3" and v["buffer"]==0 and v.get("byteStride",12)==12
    assert 0<=d<=len(data)-12*n
    rawxyz=np.frombuffer(data[d:d+12*n],"<f4").reshape(-1,3)
    inv=np.array(rawxyz[:,[0,2,1]],"<f4",order="C",copy=True)
    inv[:,1]*=np.float32(-1)
    target=np.array(orig[:,[0,2,1]],"<f4",order="C",copy=True)
    target[:,2]*=np.float32(-1)
    assert inv.tobytes()==x and target.tobytes()==rawxyz.tobytes()
    loc=np.array(get("Object",o,"loc"),"<f4")
    gl=np.array(node["translation"],"<f4")
    assert np.array([gl[0],-gl[2],gl[1]],"<f4").tobytes()==loc.tobytes()
    portable_local.update(rawxyz.tobytes())
    for k in keys:
        t,x=layer_with_type(m,k)
        assert t==10 and len(x)==4*n
        ar=np.frombuffer(x,"<f4")
        assert np.isfinite(ar).all()
        F[k].append(x)
    C+=n
assert C==516480 and ids.hexdigest()=="712c7e4facfe99ad6091cf5c88e915ba76693561560a13e50695f032671ce357"
R={k:b"".join(F[k]) for k in keys}
payload=b"".join(R[k] for k in keys)
assert len(payload)==4_131_840
out=io.BytesIO()
with gzip.GzipFile(filename="",fileobj=out,mode="wb",mtime=0,compresslevel=9) as z:z.write(payload)
packet=out.getvalue()
assert gzip.decompress(packet)==payload
H=lambda x:hashlib.sha256(x).hexdigest()
rece={"scope":"Exact original stored Blender POINT float32 Cortex channels, not sampled time/no shader replay. No geometry or model changes.",
      "core_surfaces_commit":"9e6715de1425be14e092fb7f4b8a475b12bf4279",
      "core_surface_glb_sha256":GLB,"core_surface_glb_gzip_sha256":PACK,
      "role_ledger_commit":"8b81697ed57fdd0c68e2327eff7217056f976d5c",
      "source_archive_sha256":MASTER,"actors":2889,"point_count":C,"source_ids_sha256":ids.hexdigest(),
      "native_local_coordinate_bytes_sha256":authored_local.hexdigest(),
      "portable_local_coordinate_bytes_sha256":portable_local.hexdigest(),
      "alignment":"Published GLB scene node order; vertices in each POSITION accessor order. Every local vertex bit and actor translation verified by inverse axis mapping.",
      "format":"gzip enclosing two consecutive little-endian float32 arrays; no embedded geometry or header",
      "raw_bytes":len(payload),"raw_sha256":H(payload),"gzip_bytes":len(packet),"gzip_sha256":H(packet),"fields":[]}
for i,k in enumerate(keys):
    a=np.frombuffer(R[k],"<f4")
    rece["fields"].append({"name":k,"domain":"POINT","scalar":"float32le","offset_bytes":i*C*4,
                           "count":C,"sha256":H(R[k]),"min":float(a.min()),"max":float(a.max())})
print(json.dumps(rece,indent=2,ensure_ascii=False,allow_nan=False),file=sys.stderr)
sys.stdout.buffer.write(packet)
