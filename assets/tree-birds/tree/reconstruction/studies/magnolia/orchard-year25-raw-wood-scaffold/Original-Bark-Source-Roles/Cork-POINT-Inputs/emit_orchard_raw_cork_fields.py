"""Emit only the three immutable original POINT shader channels for Orchard Year 25 wood."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import struct
from verify_orchard_station_ledger import Source, SOURCE_SHA, SCENE, need

WOOD="fd2c9d58329fd488dd2c3e547daca479f53963a3556cdcd3e31a3ad08033224e"
ROLE="d1801f5ad84b2aef6d4b327aec545529357d621deced8d5c401fb774ac87a5d7"
PYL_GZ="557beee58bcabedd483df4fe03918ba05d32d7feb0332e26c0be804ac62dd9aa"
PLY="271e44d320873b545ce44384192955038cfb283431eb1404aaac6c5aebcfaa94"
CHANNELS={"FW Cork born":(10,1),"FW Cork coordinates":(48,3),"FW Mature cortex":(48,3)}
PINS={
 "FW Cork born":"0ac72cfc21ed4b4734b361e9bd1de4bc4afa2404641e0689611fda2218db5584",
 "FW Cork coordinates":"bb17da277557d5c88360b0ff2ecf2bf34796aece7e2923912ba0966f2b743580",
 "FW Mature cortex":"3085a2b1ab815a94b511c5b6953d1a72eb405e1e130b4574586f69090aed0d90",
}
N=63777
COUNT=1025

def sha(b):return hashlib.sha256(b).hexdigest()
def produce(archive,wood,ply,role):
    need(sha(wood)==WOOD and sha(role)==ROLE and sha(ply)==PYL_GZ,"exact published dependency file bytes")
    meta,roles=json.loads(wood),json.loads(role)
    need(meta["master_sha256"]==roles["source_archive_sha256"]==SOURCE_SHA
         and meta["scene"]==roles["scene"]==SCENE and roles["wood_provenance_sha256"]==WOOD,
         "exact Orchard archived input lineage")
    full=gzip.decompress(ply)
    need(len(full)==meta["raw_ply_bytes"]==1905424 and sha(full)==meta["raw_ply_sha256"]==PLY,
         "exact complete published raw cage bytes")
    head,delim,body=full.partition(b"end_header\n")
    need(delim and b"element vertex 63777\n" in head and b"property float x\nproperty float y\nproperty float z\n" in head,
         "exact little-endian published PLY vertex layout")
    pos=memoryview(body)[:12*N]
    need(sha(pos)==meta["vertex_bytes_sha256"] and len(meta["members"])==COUNT and meta["vertex_count"]==N,
         "published PLY position table")

    s=Source(archive)
    for _,p,t,_,b in s.blocks(lambda _,z,p,t,n:s.types.get(t) in {"Key","KeyBlock"}):
        s.raw[p]=s.types[t],b
    def point_table(m):
        cd=s.field(m,"Mesh","vdata")
        b=s.resolve(s.pointer(cd,"CustomData","layers"),"CustomDataLayer")
        step=s.layout["CustomDataLayer"][1]
        need(len(b)==step*s.integer(cd,"CustomData","totlayer"),"original POINT storage")
        layers={}
        for i in range(0,len(b),step):
            q=b[i:i+step]
            n=s.string(q,"CustomDataLayer","name")
            if n in CHANNELS:
                need(n not in layers and s.integer(q,"CustomDataLayer","type")==CHANNELS[n][0],
                     "unique actual source POINT channel and data type")
                layers[n]=s.pointer(q,"CustomDataLayer","data")
        need(layers.keys()==CHANNELS.keys(),"all required POINT fields present")
        return layers
    requests={}
    start=0
    for ident,r in enumerate(meta["members"]):
        m=s.by_name("Mesh",r["mesh"])
        o=s.by_name("Object",r["object"])
        nv=r["nv"]
        need(ident==r["owner_index"] and start==r["first_vertex"] and
             s.pointer(o,"Object","data")==s.named["Mesh",r["mesh"]] and s.integer(m,"Mesh","totvert")==nv,
             "public PLY owner/row offset, original Object to Mesh, and original POINT count")
        k=s.resolve(s.pointer(m,"Mesh","key"),"Key")
        need(s.string(s.field(k,"Key","id"),"ID","name")[2:]==r["key"]
             and s.integer(k,"Key","type")==0 and s.integer(k,"Key","elemsize")==12,
             "exact owner's absolute source key bank")
        aff,=[q for q in s.entries(k,"Key","block","KeyBlock") if s.string(q,"KeyBlock","name")=="Year 25"]
        need(s.integer(aff,"KeyBlock","totelem")==nv,"Year 25 original vertex order domain")
        requests[ident]=(r,s.pointer(aff,"KeyBlock","data"),point_table(m))
        start+=nv
    need(start==N,"complete exact cage POINT domain")
    ptr={p for r,key,attrs in requests.values() for p in (key,*attrs.values())}
    need(0 not in ptr,"missing archived bytes")
    data={p:b for _,p,_,_,b in s.blocks(lambda c,z,p,t,n:p in ptr)}
    need(data.keys()==ptr,"complete serialized input buffers")
    buf={n:bytearray() for n in CHANNELS}
    per_field={n:hashlib.sha256() for n in CHANNELS}
    owner_join=hashlib.sha256()
    for ident,(r,key,attrs) in requests.items():
        a=r["first_vertex"]; b=a+r["nv"]; stored=data[key]
        need(len(stored)==r["nv"]*12 and sha(stored)==r["year25_xyz_sha256"]
             and stored==pos[a*12:b*12],
             "original KeyBlock float32 row order exactly matches published Year25 PLY owner vertices")
        owner_join.update(struct.pack("<HII",ident,a,r["nv"])+bytes.fromhex(r["year25_xyz_sha256"]))
        for fld,p in attrs.items():
            block=data[p]
            size=r["nv"]*CHANNELS[fld][1]*4
            need(len(block)==size,"unaltered original field buffer byte count")
            per_field[fld].update(struct.pack("<H",ident)+hashlib.sha256(block).digest())
            buf[fld].extend(block)
    fields={}; compiled=bytearray()
    for n,b in buf.items():
        kind,width=CHANNELS[n]
        need(len(b)==N*width*4,"entire source channel")
        route=per_field[n].hexdigest()
        need(route==PINS[n]==roles["admissible_raw_input_digests"][n]["owner_plus_field_sha256_records_sha256"]
             and roles["admissible_raw_input_digests"][n]["owner_count"]==COUNT,
             "independent previous source-role audit pin")
        fields[n]={"byte_offset":len(compiled),"byte_length":len(b),"component_count":width,
                   "source_sdna_custom_data_type":kind,"sha256":sha(b),"owner_content_records_sha256":route}
        compiled.extend(b)
    lossless=gzip.compress(compiled,compresslevel=9,mtime=0)
    need(gzip.decompress(lossless)==compiled,"exact lossless payload")
    receipt={
        "schema":"magnolia.orchard.year25.raw-cork-point-sidecar.v1",
        "source_archive_sha256":SOURCE_SHA,"source_scene":SCENE,"exact_wood_provenance_sha256":WOOD,
        "exact_source_roles_sha256":ROLE,"exact_published_wood_ply_sha256":PLY,
        "field_encoding":"column-major across fields, contiguous raw little-endian float32 row values within each field",
        "physical_geometry_payload":"none","published_vertex_count":N,"published_owner_count":COUNT,
        "owner_join_records":"little-endian uint16 owner index, uint32 first_vertex, uint32 rows, 32 raw SHA256 bytes (exact PLY-matched owner XYZ digest); ordered by owner index",
        "owner_join_sha256":owner_join.hexdigest(),"raw_bytes":len(compiled),"raw_sha256":sha(compiled),
        "gzip_bytes":len(lossless),"gzip_sha256":sha(lossless),"fields":fields,
        "scope":"Only three original unapplied POINT inputs; no positions, topology, style, shaders, computed fields, or evaluated frame."
    }
    return lossless,receipt

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive",type=Path)
    p.add_argument("published_wood_provenance",type=Path)
    p.add_argument("published_raw_wood_ply_gzip",type=Path)
    p.add_argument("published_original_roles",type=Path)
    p.add_argument("new_output_directory",type=Path)
    a=p.parse_args()
    b,r=produce(a.archive,a.published_wood_provenance.read_bytes(),a.published_raw_wood_ply_gzip.read_bytes(),a.published_original_roles.read_bytes())
    a.new_output_directory.mkdir(exist_ok=False)
    for name,data in (("Orchard-Year25-Original-Cork-POINT.bin.gz",b),
                      ("Orchard-Year25-Original-Cork-POINT.provenance.json",(json.dumps(r,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode())):
        with (a.new_output_directory/name).open("xb") as f:f.write(data)
