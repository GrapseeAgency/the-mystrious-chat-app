#!/usr/bin/env python3
"""Build a bounded, lossless R10 geometry binary and a compatibility JS envelope.

Input is local output from the verified specimen importer, never user content.
The viewer decompression does not load a URL, parse raw coordinates as JS, or
change pose. Mesh vertex/normal and instance bytes remain unchanged. Smaller
unsigned indices use their exact 16-bit values when representable.
"""
import argparse
import base64
import gzip
import hashlib
import json
from pathlib import Path
import struct

PREFIX="window.anuxeveMagnoliaSpecimen="
MAGIC=b"ANXMGPU1"
CHUNK=48*1024
LIMIT=27_000_000


def digest(data):
    return hashlib.sha256(data).hexdigest()


def recover(value,length):
    data=base64.b64decode(value,validate=True)
    if len(data)!=length: raise ValueError("wrong source stream length")
    return data


def prepare(text):
    if not text.startswith(PREFIX) or not text.endswith(";\n"):
        raise ValueError("expected offline importer output")
    meta=json.loads(text[len(PREFIX):-2])
    if meta["schema"]!="anuxeve.magnolia.specimen.gpu.v1" or not meta["fixed_view"]:
        raise ValueError("the first compact pack requires a camera-bounded R10 stage")
    raw=bytearray()
    def append(data):
        offset=len(raw)
        raw.extend(data)
        return offset
    for m in meta["meshes"]:
        vertices=recover(m.pop("vertices"),24*m["n"])
        indices=recover(m.pop("indices"),4*m["k"])
        index=struct.unpack("<"+str(m["k"])+"I",indices)
        if max(index)>=m["n"]: raise ValueError("out of bounds index")
        if max(index)<65536:
            indices=struct.pack("<"+str(m["k"])+"H",*index)
            assert struct.unpack("<"+str(m["k"])+"H",indices)==index
            m["width"]=2
        else:
            m["width"]=4
        m["v"]=append(vertices)
        m["i"]=append(indices)
    for draw in meta["draws"]:
        draw["t"]=append(recover(draw.pop("matrices"),64*draw["n"]))
    header=json.dumps(meta,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii")
    if len(header)>750_000 or len(header)+len(raw)+16>LIMIT:
        raise ValueError("mobile decode cap")
    stream=MAGIC+struct.pack("<II",len(header),len(raw))+header+raw
    return bytes(stream),len(header),len(raw)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file",type=Path);p.add_argument("dest",type=Path)
    a=p.parse_args()
    a.dest.mkdir(exist_ok=True)
    raw,header,inputs=prepare(a.file.read_text())
    gz=gzip.compress(raw,compresslevel=8,mtime=0)
    if gzip.decompress(gz)!=raw: raise ValueError("unreproducible gzip")
    if len(gz)>16_000_000: raise ValueError("compressed intake cap")
    parts=[base64.b64encode(gz[i:i+CHUNK]).decode("ascii") for i in range(0,len(gz),CHUNK)]
    script=("window.anuxeveMagnoliaCompact="+json.dumps(dict(schema="anuxeve.magnolia.gpu.bounded.v1",
            expected=len(raw),zipBytes=len(gz),chunks=parts),separators=(",",":"))+";\n").encode("ascii")
    (a.dest/"magnolia.meshbin.gz").write_bytes(gz)
    (a.dest/"magnolia-specimen-data.js").write_bytes(script)
    receipt=dict(binary_bytes=len(raw),compact_metadata_bytes=header,decoded_GPU_input_bytes=inputs,
                 binary_sha256=digest(raw),gzip_bytes=len(gz),gzip_sha256=digest(gz),
                 js_envelope_bytes=len(script),js_envelope_sha256=digest(script),chunks=len(parts))
    (a.dest/"compact-receipt.json").write_text(json.dumps(receipt,indent=2)+"\n")
    print(json.dumps(receipt,indent=2))
