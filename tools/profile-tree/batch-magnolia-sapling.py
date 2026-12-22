#!/usr/bin/env python3
"""Losslessly batch small runs of the admitted, fixed-camera Magnolia f1258 sapling.

No world-space rebake: each vertex keeps its exact source POSITION/NORMAL bytes
and carries original instance-matrix and material-table indices instead. No
material sorting: original draw, instance and triangle order stay the same.
"""
from array import array
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys

MAGIC=b"ANXMGPU1"
CHUNK=48*1024
LIMIT=27_000_000


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_asset(path):
    decoded=gzip.decompress(path.read_bytes())
    if len(decoded)>LIMIT or decoded[:8]!=MAGIC:
        raise ValueError("bounded original required")
    meta,payload=struct.unpack_from("<II",decoded,8)
    if len(decoded)!=16+meta+payload:
        raise ValueError("binary lengths")
    header=json.loads(decoded[16:16+meta])
    if header.get("batch_tables") or header["source"]["frame"]!=1258 or header["source"].get("presentation_lod") or not header["fixed_view"]:
        raise ValueError("scope permits only the exact fixed-camera Profile f1258 sapling")
    return header,memoryview(decoded)[16+meta:]


def plan(original, cutoff):
    """Keep large and multiply-instanced draws in their native order."""
    run=[]; capacity=0
    for i,d in enumerate(original["draws"]):
        n=original["meshes"][d["m"]]["n"]
        if d["n"]!=1 or n>cutoff or d["k"]>cutoff*9 or capacity+n>65535:
            if run: yield run
            run=[]; capacity=0
            if d["n"]!=1 or n>cutoff or d["k"]>cutoff*9:
                yield [i]
                continue
        run.append(i); capacity+=n
    if run: yield run


def batch(original, raw, cutoff):
    mesh_out=[]; draw_out=[]; payload=bytearray()
    mats=bytearray(); shades=bytearray(); shade_keys={}; copies={}
    proof=[]
    def append(values):
        offset=len(payload);payload.extend(values);return offset
    mesh=original["meshes"]; draw=original["draws"]
    for run in plan(original,cutoff):
        if len(run)==1:
            s=run[0]; d=draw[s]; m=mesh[d["m"]]
            if d["m"] not in copies:
                copies[d["m"]]=len(mesh_out)
                vs=append(raw[m["v"]:m["v"]+24*m["n"]])
                ix=append(raw[m["i"]:m["i"]+m["width"]*m["k"]])
                mesh_out.append(dict(m,v=vs,i=ix))
            t=append(raw[d["t"]:d["t"]+64*d["n"]])
            proof.append(dict(source_draw=s,output_draw=len(draw_out),mode="instanced",source_instances=d["n"]))
            draw_out.append(dict(d,m=copies[d["m"]],t=t))
            continue
        positions=bytearray()
        indices=array("H")
        next_id=len(draw_out)
        for s in run:
            d=draw[s]; m=mesh[d["m"]]; width=m["width"]
            pos=raw[m["v"]:m["v"]+m["n"]*24]
            idx=struct.unpack_from("<"+str(d["k"])+{2:"H",4:"I"}[width],raw,m["i"]+d["first"]*width)
            if max(idx)>=m["n"]: raise ValueError("invalid source index")
            keys=list(dict.fromkeys(idx))
            vertex_map={old:ordinal for ordinal,old in enumerate(keys)}
            light=struct.pack("<4f",*d["rgb"],1.)
            if light not in shade_keys:
                shade_keys[light]=len(shades)//16
                shades.extend(light)
            paint=shade_keys[light]
            matrix=raw[d["t"]:d["t"]+64]
            if len(matrix)!=64 or d["n"]!=1: raise ValueError("invalid source matrix/run")
            matrix_index=len(mats)//64
            mats.extend(matrix)
            tagging=struct.pack("<II",matrix_index,paint)
            base=len(positions)//32
            for i in keys:
                positions.extend(pos[24*i:24*(i+1)])
                positions.extend(tagging)
            proof.append(dict(source_draw=s,source_mesh=d["m"],output_draw=next_id,mode="batched",
                              source_first=d["first"],output_first=len(indices),count=d["k"],
                              matrix=matrix_index,paint=paint,source_matrix_sha256=digest(matrix)))
            indices.extend(base+vertex_map[i] for i in idx)
        if indices.itemsize!=2: raise ValueError("uint16 buffer required")
        if sys.byteorder!="little": indices.byteswap()
        vs=append(positions); ix=append(indices.tobytes())
        draw_out.append(dict(m=len(mesh_out),first=0,k=len(indices),n=1,rgb=[0,0,0],batched=True))
        mesh_out.append(dict(n=len(positions)//32,k=len(indices),v=vs,i=ix,width=2,stride=32))
    if len(proof)!=len(draw) or not mats or len(draw_out)>=len(draw):
        raise ValueError("no useful lossless batch")
    if sum(d["n"]*(d["k"]//3) for d in draw_out)!=original["triangle_instances"]:
        raise ValueError("missing triangle or instance")
    matrix_offset=append(mats)
    palette_offset=append(shades)
    meta=dict(original,meshes=mesh_out,draws=draw_out,
              batch_tables=dict(matrix_offset=matrix_offset,matrix_rows=len(mats)//64,
                                palette_offset=palette_offset,palette_rows=len(shades)//16))
    h=json.dumps(meta,ensure_ascii=True,allow_nan=False,separators=(",",":")).encode("ascii")
    if len(h)>750_000 or len(payload)+len(h)+16>LIMIT:
        raise ValueError("batch exceeds the bounded input memory")
    return MAGIC+struct.pack("<II",len(h),len(payload))+h+payload, meta, proof, len(payload)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("original",type=Path);p.add_argument("dest",type=Path)
    p.add_argument("--cutoff",type=int,default=512);a=p.parse_args()
    original, raw=load_asset(a.original)
    data, meta, records, input_bytes=batch(original,raw,a.cutoff)
    archived=gzip.compress(data,compresslevel=8,mtime=0)
    if len(archived)>16_000_000 or gzip.decompress(archived)!=data: raise ValueError("gzip")
    chunks=[base64.b64encode(archived[i:i+CHUNK]).decode("ascii") for i in range(0,len(archived),CHUNK)]
    envelope=bytes("window.anuxeveMagnoliaCompact="+json.dumps(dict(schema="anuxeve.magnolia.gpu.bounded.v1",
                    expected=len(data),zipBytes=len(archived),chunks=chunks),separators=(",",":"))+";\n","ascii")
    a.dest.mkdir(exist_ok=True)
    (a.dest/"magnolia-sapling-batched.meshbin.gz").write_bytes(archived)
    (a.dest/"magnolia-sapling-data.js").write_bytes(envelope)
    ownership="".join(json.dumps(item,separators=(",",":"))+"\n" for item in records).encode()
    (a.dest/"source-draw-range-map.ndjson").write_bytes(ownership)
    summary=dict(baseline_sha256=digest(a.original.read_bytes()),output_sha256=digest(archived),
                 indexed_draws=len(meta["draws"]),original_draws=len(original["draws"]),cutoff=a.cutoff,
                 exact_actor_rows=original["source"]["exact_actors"],source_instance_ranges=len(records),
                 matrix_rows=meta["batch_tables"]["matrix_rows"],palette_rows=meta["batch_tables"]["palette_rows"],
                 triangle_instances=meta["triangle_instances"],bytes_decoded=len(data),
                 GPU_input_bytes=input_bytes,gzip_bytes=len(archived),js_bytes=len(envelope),js_sha256=digest(envelope),
                 range_map_sha256=digest(ownership))
    (a.dest/"sapling-batch-receipt.json").write_text(json.dumps(summary,indent=2)+"\n")
    print(json.dumps(summary,indent=2))
