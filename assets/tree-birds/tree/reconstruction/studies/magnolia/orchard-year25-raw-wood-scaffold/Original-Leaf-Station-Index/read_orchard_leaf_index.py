#!/usr/bin/env python3
"""Read one exact authored Orchard foliage carrier row; never emit a leaf or assign a twig."""
import argparse
import hashlib
import json
import math
import struct
from pathlib import Path
from verify_orchard_station_ledger import Source, SOURCE_SHA, SCENE, need

OWNER = "Leaf • living calendar"
MESH = OWNER + " • anchors"
ORIGIN = "Magnolia • specimen origin"
DRAW = "Draw of Air · 01 / Leaf • living calendar"
COLLAR = "R9 Magnolia | orchard | protected collar"
N = 23643
REFERENCE_SHA = "7df61959f5b06ee7dd8a9f96d919c95120d53b581a4922789ac737fe92443079"
WORLD_SHA = "c4bb000bdb3e23e42194d7c4690bd05a1132cb19dbbd9621a162d9744f5110df"
FINGERPRINTS = {
    "born": "762797e72973838044f90b372e34838d3090759ee182b2a842dbe0efd85640e7",
    "retire": "e472b05e990c3daed1e41e9650b5fa33d376089aec1fdd40febee762cf0da9d0",
    "start": "c895b1922107668d0eed95056e8b271b2adf177ae6ca88944ea0affeb122ec97",
    "end": "a978fae84f90532699d312f8ad17fa49ac275a082e5c983c556b6a5748720d0c",
    "form": "4e83a874e1dbab64bcfdebf09db52a54974a43ea30f10fcdce2423f6671f3d82",
    "Parent knot": "d6d5676661ff77fbd6f20c3b4c5ee46e37e7acb8c1e2a7bceb3bef68093ee86d",
    "position": "eb4207fdf346d3dc2be053f9b7fb98c10366a274adabbcfb7f3c23ce9b4fde19",
    "axis": "86c3329f3191eaf7259003d71ff9e7212859b157b1783e7fb6ab9d081e70168c",
}
IDENTITY = (1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.)
ZERO, ONE = (0.,)*3, (1.,)*3

def sha(data): return hashlib.sha256(data).hexdigest()
def f32(x): return struct.unpack("<f", struct.pack("<f", x))[0]

def source_basis(s):
    t = "Object"
    p = s.named[t, ORIGIN]
    root, owner = s.resolve(p, t), s.by_name(t, OWNER)
    v = lambda b, k: struct.unpack("<3f", s.field(b,t,k))
    for b, rot in ((root,(0.,0.,3.1415927410125732)), (owner,ZERO)):
        need(all(v(b,k)==ZERO for k in ("loc","dloc","drot","dsize"))
             and all(v(b,k)==ONE for k in ("size","dscale")) and v(b,"rot")==rot
             and s.integer(b,t,"rotmode")==1 and s.integer(b,t,"partype")==0
             and struct.unpack("<16f", s.field(b,t,"parentinv"))==IDENTITY
             and not any(s.field(b,t,"constraints")), "original transform/basis mismatch")
    need(s.pointer(root,t,"parent")==s.pointer(root,t,"adt")==0 and s.pointer(owner,t,"parent")==p,
         "original static root link")
    a = s.resolve(s.pointer(owner,t,"adt"),"AnimData")
    need(all(not any(s.field(a,"AnimData",k)) for k in ("nla_tracks","drivers")), "unexpected transform animation")
    a = s.resolve(s.pointer(a,"AnimData","action"),"bAction")
    need(s.integer(a,"bAction","layer_array_num")==0, "unexpected layered carrier action")
    paths = [s.raw[s.pointer(q,"FCurve","rna_path")][1].split(b"\0",1)[0]
             for q in s.entries(a,"bAction","curves","FCurve")]
    need(sorted(paths)==[b"hide_render",b"hide_viewport"], "non-visibility object animation")
    # Prove Orchard scene ownership and two original modifier groups, not a Profile namesake.
    sc = s.by_name("Scene",SCENE)
    seen, members = set(), set()
    def walk(q):
        if q in seen: return
        seen.add(q)
        c = s.resolve(q,"Collection")
        members.update(s.pointer(x,"CollectionObject","ob")
                       for x in s.entries(c,"Collection","gobject","CollectionObject"))
        for x in s.entries(c,"Collection","children","CollectionChild"):
            walk(s.pointer(x,"CollectionChild","collection"))
    walk(s.pointer(sc,"Scene","master_collection"))
    need({p,s.named[t,OWNER]} <= members, "carrier/root not linked into the original Orchard")
    s.verify_owner(OWNER,MESH,DRAW)
    m = s.by_name("Mesh",MESH)
    need(all(s.integer(m,"Mesh",k)==0 for k in ("totedge","totloop","totpoly")), "not a POINT-only carrier")
    z=v(root,"rot")[2]
    c,h=f32(math.cos(z)),f32(math.sin(z))
    matrix=(c,-h,0.,0.,h,c,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.)
    need(sha(struct.pack("<16f",*matrix))==WORLD_SHA, "world transform fingerprint")
    return matrix

def read_row(s, rank, reference):
    need(0 <= rank < N, "raw index out of range")
    need(sha(reference)==REFERENCE_SHA, "wood/habitat reference pin")
    w = source_basis(s)
    requests=s.columns(MESH,N,FINGERPRINTS)
    pointer={p:k for k,(p,_) in requests.items()}
    need(len(pointer)==len(FINGERPRINTS), "unexpected shared storage")
    data={pointer[p]:b for _,p,_,_,b in s.blocks(lambda _,size,p,t,n:p in pointer)}
    need(data.keys()==FINGERPRINTS.keys()
         and all(len(b)==requests[k][1] and sha(b)==FINGERPRINTS[k] for k,b in data.items()),
         "raw holder columns do not match original")
    row={}
    for k,b in data.items():
        values=struct.unpack_from("<3f" if k in {"position","axis"} else "<f",b,rank*(len(b)//N))
        need(all(math.isfinite(x) for x in values), "nonfinite authored row")
        row[k]=values if len(values)==3 else values[0]
    x,y,z=row["position"]
    return {
        "schema":"magnolia.orchard.raw-leaf-index.v1",
        "master_sha256":SOURCE_SHA, "scene":SCENE, "carrier":OWNER, "mesh":MESH,
        "wood_habitat_reference_sha256":REFERENCE_SHA, "original_point_count":N,
        "authored_address":{"raw_index":rank}, "original_row_f32_values":row,
        "shared_original_local_to_world_f32_row_major":w,
        "raw_point_in_world_metres_using_original_basis":[w[0]*x+w[1]*y,w[4]*x+w[5]*y,z],
        "branch_owner":None, "evaluated_pose":None,
        "scope":"Original unevaluated carrier data only; no leaf instance, contact, season or branch assignment.",
    }

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("original",type=Path)
    p.add_argument("wood_habitat_reference",type=Path)
    p.add_argument("raw_index",type=int)
    a=p.parse_args()
    print(json.dumps(read_row(Source(a.original),a.raw_index,a.wood_habitat_reference.read_bytes()),
                     ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False))
