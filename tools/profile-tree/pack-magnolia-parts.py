#!/usr/bin/env python3
"""Transcode the reviewed exact public sapling pack to bounded offline JS resource parts.

No native code or account data is generated. This tool is for a separately
authorized source promotion, not a command that publishes or builds anything.
"""
from pathlib import Path
import argparse
import base64
import gzip
import hashlib
import json
import struct
import zlib

PREFIX = "window.anuxeveMagnoliaManifest="
CHUNK = 48 * 1024
MAX_PARTS = 109
FRAME = 1258
EXPECTED = "fe3cdc53d952d37404b97fe99b606d89d3af0beffc2e511975e098a6caa8f9a0"


def digest(data):
    return hashlib.sha256(data).hexdigest()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("binary",type=Path);p.add_argument("destination",type=Path)
    a = p.parse_args()
    gz=a.binary.read_bytes()
    if digest(gz)!=EXPECTED:
        raise ValueError("this publication set is pinned to the reviewed batched sapling")
    raw=gzip.decompress(gz)
    h,n=struct.unpack_from("<II",raw,8)
    if raw[:8]!=b"ANXMGPU1" or 16+h+n!=len(raw): raise ValueError("invalid admitted binary")
    scene=json.loads(raw[16:16+h])
    if scene["source"]["frame"]!=FRAME or scene["source"].get("presentation_lod") or len(scene["draws"])!=59 or scene["triangle_instances"]!=516748:
        raise ValueError("wrong scene")
    parts=[gz[i:i+CHUNK] for i in range(0,len(gz),CHUNK)]
    if len(parts)!=MAX_PARTS: raise ValueError("wrong parts count")
    a.destination.mkdir(parents=True,exist_ok=True)
    declared=dict(schema="anuxeve.magnolia.gpu.parts.v1",frame=FRAME,expected=len(raw),
                  zipBytes=len(gz),compressedSha256=digest(gz),parts=[])
    for i, chunk in enumerate(parts):
        payload=base64.b64encode(chunk).decode("ascii")
        name=f"magnolia-sapling-p{i:03d}.js"
        code=f'window.anuxeveMagnoliaPart({i},"{payload}");\n'.encode("ascii")
        if len(code)>66_000: raise ValueError("readback limit")
        (a.destination/name).write_bytes(code)
        declared["parts"].append(dict(bytes=len(chunk),crc32=zlib.crc32(chunk),
                                       contentSha256=digest(chunk),fileSha256=digest(code)))
    js=(PREFIX+json.dumps(declared,separators=(",",":"))+";\n").encode("ascii")
    (a.destination/"magnolia-sapling-manifest.js").write_bytes(js)
    print(json.dumps(dict(part_files=len(parts),max_part_script_bytes=66000,manifest_sha256=digest(js),
                          compressed_bytes=len(gz),compressed_sha256=digest(gz),decoded_bytes=len(raw))))
