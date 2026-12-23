#!/usr/bin/env python3
"""Private native PNG to public RGB-only PNG envelope and strict final assembly."""
import argparse,hashlib,importlib.util,json,math,re,struct,sys,zlib
from pathlib import Path
W,H,FPS=384,682,16
NATIVE="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
ART="519cd77dcfbd6f7e1d4cc3d0f08db04f15471b146f669bc25864e9d4caa5d47f"
SCENE="3c33c4705187983fd3234402b8681ebc28913912bcb534e31a788e897d9a3463"
PARENT="04e5c04c32d94966ad3c625e76d1721eca5401344bffda96653df6a5fa4eeb0f"
ENCODE="93c2d3937b81c2dccf0652c14a35022d6e7554b9a717dcf39f6175d2d154f396"
FRAMES=tuple(f for n,lo,hi in ((72,1,400),(36,401,508),(18,509,526),(42,527,658),(48,659,793),(36,794,865),(36,866,960))
             for f in (lo+round((hi-lo)*i/(n-1)) for i in range(n)))
assert len(FRAMES)==288 and len(set(FRAMES))==288
NAT_REC="Yoshino-Open-Sky-Native-Frames.json"
GUARD="Yoshino-Open-Sky-Guard-Receipt.json"
PUBLIC="Yoshino-Open-Sky-Sanitized-Shard.json"
SCHEMA="anuxeve.yoshino.open-sky-sanitized-shard.v1"
SIG=b"\x89PNG\r\n\x1a\n"
# Preserve numerical sample/color/aspect chunks if present; no opaque ancillary content.
NUM={b"cHRM":32,b"gAMA":4,b"sRGB":1,b"sBIT":3,b"pHYs":9,b"bKGD":6}
DROP={b"tEXt",b"zTXt",b"iTXt",b"eXIf",b"tIME",b"oFFs"}
PRE=8
LIMIT=4_000_000
def need(ok,msg):
    if not ok:raise RuntimeError(msg)
def digest(b):return hashlib.sha256(b).hexdigest()
def hex_id(x):return isinstance(x,str) and re.fullmatch(r"[0-9a-f]{64}",x) is not None
def imgname(i):return f"Yoshino-Open-Sky-{i:04d}.png"
def camera(i):
    return "Yoshino III | A living corymb" if 509<=FRAMES[i]<=526 else "Yoshino II | Rooted garden perspective"
def obj(p,n=98_304):
    need(not p.is_symlink() and p.is_file() and 0<p.stat().st_size<n,"required regular bounded private/public proof file")
    return p.read_bytes()
def clean_png(buf):
    """Return copied retained chunks, their IDAT CRC-window SHA and filtered scanline SHA."""
    need(1024<len(buf)<LIMIT and buf.startswith(SIG),"unexpected PNG size/signature")
    p=PRE;header=False;end=False;phase=0
    output=[SIG];image=[];comp=[];meta=[];seen=set()
    while p<len(buf):
        need(p+12<=len(buf) and not end,"PNG framing or trailing data")
        n,k=struct.unpack_from(">I4s",buf,p);q=p+n+12
        need(q<=len(buf) and re.fullmatch(b"[A-Za-z][A-Za-z][A-Z][A-Za-z]",k) is not None,"PNG chunk length/type")
        payload=buf[p+8:q-4]
        need(zlib.crc32(k+payload)==struct.unpack_from(">I",buf,q-4)[0],"PNG chunk CRC mismatch")
        whole=buf[p:q];p=q
        need(header or k==b"IHDR","PNG header must be first")
        if k==b"IHDR":
            need(not header and n==13 and struct.unpack(">IIBBBBB",payload)==(W,H,8,2,0,0,0),"not the exact native RGB8 dimensions/layout")
            header=True
        elif k==b"IDAT":
            need(phase<2 and n>0,"PNG IDAT ordering")
            phase=1;image.append(whole);comp.append(payload)
        elif k==b"IEND":
            need(phase>=1 and n==0 and p==len(buf),"PNG end or appended data")
            end=True
        elif k in NUM:
            need(phase==0 and k not in seen and n==NUM[k],"unsupported numerical ancillary PNG structure")
            seen.add(k)
        elif k in DROP:
            if phase==1:phase=2
            meta.append(k.decode("ascii"));continue
        else:
            # New color profiles (including iCCP), oversized/unknown ancillary, alpha and APNG
            # are outside the proved authored PNG format. Do not export on their appearance.
            raise RuntimeError("Unexpected PNG chunk not safe to remove or publish")
        output.append(whole)
    need(end and bool(comp),"PNG missing complete image")
    stream=b"".join(comp);expected=H*(1+3*W);z=zlib.decompressobj()
    raw=z.decompress(stream,expected+1)
    need(len(raw)==expected and z.eof and not z.unused_data and not z.unconsumed_tail and
         all(raw[i]<=4 for i in range(0,expected,1+3*W)),"PNG scanlines invalid, truncated or excessive")
    return b"".join(output),digest(b"".join(image)),digest(raw),meta
def verify_film_header(g):
    need(g["schema"]=="anuxeve.yoshino.open-sky-native-slot.v3" and (g["mode"],g["result"])==("film","success") and
         g["source_unchanged"] is True and g["editable_sha256"]==SCENE and g["parent_sha256"]==PARENT and
         g["native_binary_sha256"]==NATIVE and g["source_script_sha256"]==ART,"wrong original native supervisor")
    x=g["guards"];cpus=x["cpus"]
    need(len(cpus)==len(set(cpus))==2 and all(type(i)==int and i>=0 for i in cpus) and x["mode"]=="film" and
         x["address_space_bytes"]==6442450944 and x["per_file_bytes"]==LIMIT and
         x["network_seccomp_deny_rules"]==21 and x["socket_eperm_proofs"]==3 and x["no_new_privileges"] is True,
         "native guard bounds were not proved")
def private_shard(frames,state,start,count):
    g0=obj(state/GUARD);g=json.loads(g0);verify_film_header(g)
    r0=obj(frames/NAT_REC);r=json.loads(r0)
    ids=list(range(start,start+count));ss=[FRAMES[i] for i in ids]
    need(g["indices"]==ids and g["frames"]==ss and r["schema"]=="anuxeve.yoshino.open-sky-frames.v3" and
         r["mode"]=="film" and r["owner_source_unchanged"] is True and r["editable_sha256"]==SCENE and
         (r["width"],r["height"],r["frame_rate"],r["denoiser"],r["samples"])==(W,H,FPS,"OPENIMAGEDENOISE",16),
         "wrong exact native shard or output settings")
    need([(z["film_index"],z["frame"]) for z in r["frames"]]==list(zip(ids,ss)),"wrong native ordering")
    names={NAT_REC}|{imgname(i) for i in ids}
    need({x.name for x in frames.iterdir()}==set(g["outputs"])==names and g["outputs"][NAT_REC]==receipt(r0),
         "private source inventory mismatch")
    out=[]
    for row in r["frames"]:
        i=row["film_index"];name=imgname(i)
        need(row["file"]==name and row["camera"]==camera(i),"unexpected original frame label")
        raw=obj(frames/name,LIMIT);ori=receipt(raw)
        need(ori==g["outputs"][name] and ori=={k:row[k] for k in ori},"native frame SHA mismatch")
        pub,idat,scan,removed=clean_png(raw)
        need(clean_png(pub)==(pub,idat,scan,[]),"metadata retained or IDAT/scanlines changed")
        out.append((pub,{"file":name,"film_index":i,"frame":FRAMES[i],"camera":camera(i),"original":ori,"sanitized":receipt(pub),
                         "idat_chunk_sha256":idat,"filtered_scanline_sha256":scan,"removed_chunk_types":removed}))
    result={"schema":SCHEMA,"source_editable_sha256":SCENE,"original_native_guard_sha256":digest(g0),
            "original_native_frame_receipt_sha256":digest(r0),"original_native_binary_sha256":NATIVE,"original_native_script_sha256":ART,
            "indices":ids,"frames":[z for _,z in out],"width":W,"height":H,"frame_rate":FPS,"samples":16,"denoiser":"OPENIMAGEDENOISE",
            "scope":"Only verified PNG metadata deletion; complete IDAT chunks and their original CRCs copied byte-for-byte. No private receipts or PNG text exported."}
    return out,result
def receipt(b):return {"bytes":len(b),"sha256":digest(b)}
def emit(frames,state,out,start,count):
    need(type(start)==int and 0<=start<len(FRAMES) and 1<=count<=8 and start+count<=len(FRAMES),"out of scope six-frame shard")
    need(not out.exists() and out.parent.is_dir() and all(out.resolve()!=x.resolve() and x.resolve() not in out.resolve().parents for x in (frames,state)),
         "new public directory separate from all native files")
    frames,manifest=private_shard(frames,state,start,count)
    out.mkdir(mode=0o700);pngdir=out/"frames";pngdir.mkdir(mode=0o700)
    for png,row in frames:
        with (pngdir/row["file"]).open("xb") as f:f.write(png)
    m=json.dumps(manifest,sort_keys=True,indent=2).encode()+b"\n"
    with (out/PUBLIC).open("xb") as f:f.write(m)
    with (out/"public-shard.sha256").open("x") as f:f.write(digest(m)+"\n")
def checked_public(args):
    need(args.blend_sha==SCENE,"wrong exact public assembly editable")
    all_rows={};seen_public=set();seen_original=set();seen_guard=set()
    def pair(x):
        need(set(x)=={"bytes","sha256"} and type(x["bytes"])==int and 1024<x["bytes"]<LIMIT and hex_id(x["sha256"]),"invalid image fingerprint")
    for frames,source,seal in args.batch:
        p=Path(source);imgdir=Path(frames)
        need(imgdir==p/"frames" and not p.is_symlink() and not imgdir.is_symlink() and
             {x.name for x in p.iterdir()}=={"frames",PUBLIC,"public-shard.sha256"},"only sealed sanitized artifact layout")
        data=obj(p/PUBLIC);m=json.loads(data)
        need(hex_id(seal) and digest(data)==seal and obj(p/"public-shard.sha256",66)==(seal+"\n").encode(),"artifact manifest digest mismatch")
        need(m["schema"]==SCHEMA and m["source_editable_sha256"]==SCENE and (m["width"],m["height"],m["frame_rate"],m["samples"],m["denoiser"])==(W,H,FPS,16,"OPENIMAGEDENOISE") and
             m["original_native_binary_sha256"]==NATIVE and m["original_native_script_sha256"]==ART and
             hex_id(m["original_native_frame_receipt_sha256"]) and hex_id(m["original_native_guard_sha256"]) and
             m["original_native_guard_sha256"] not in seen_guard,"unexpected public lineage")
        seen_guard.add(m["original_native_guard_sha256"])
        rows=m["frames"];indices=m["indices"]
        # Only the public workflow assembles this route: 48 disjoint ordered blocks, six per block.
        need(len(indices)==len(rows)==6 and all(type(i)==int and 0<=i<len(FRAMES) for i in indices) and
             indices[0]%6==0 and indices==list(range(indices[0],indices[0]+6)) and
             [a["film_index"] for a in rows]==indices and {x.name for x in imgdir.iterdir()}=={imgname(i) for i in indices},
             "native shard scope/artifact contents mismatch")
        for row in rows:
            i=row["film_index"];q=imgdir/imgname(i)
            need(i not in all_rows and row["file"]==q.name and row["frame"]==FRAMES[i] and row["camera"]==camera(i),
                 "duplicate or foreign native time")
            native,pub=row["original"],row["sanitized"];pair(native);pair(pub)
            need(native["sha256"] not in seen_original and pub["sha256"] not in seen_public,"duplicate native image")
            raw=obj(q,LIMIT)
            allowed,crc,scan,stripped=clean_png(raw)
            types=row["removed_chunk_types"]
            need(allowed==raw and stripped==[] and pub==receipt(raw) and native["bytes"]>=pub["bytes"] and
                 crc==row["idat_chunk_sha256"] and scan==row["filtered_scanline_sha256"] and
                 all(isinstance(t,str) and t.encode("ascii") in DROP for t in types),
                 "public frame changed, contains metadata, or contradicts original IDAT/raster")
            seen_original.add(native["sha256"]);seen_public.add(pub["sha256"])
            final={"file":q.name,"film_index":i,"frame":FRAMES[i],"camera":camera(i),**pub,
                   "original_native_png_sha256":native["sha256"],"original_native_png_bytes":native["bytes"],
                   "original_idat_chunk_sha256":crc,"original_filtered_scanline_sha256":scan,
                   "removed_png_metadata_types":types,"original_native_guard_sha256":m["original_native_guard_sha256"],
                   "public_sanitization_manifest_sha256":seal}
            all_rows[i]=(q,final)
    need(len(seen_guard)==48 and set(all_rows)==set(range(len(FRAMES))),"full exact privacy-cleared native sequence unavailable")
    return [all_rows[i] for i in range(len(FRAMES))],len(seen_guard)
def assemble(a):
    # Execute the exact known assembler, with only encoders' location pins changed after host package verification.
    src=obj(a.assembler)
    tools=json.loads(obj(a.encoder_receipt,8192))["tool_sha256"]
    our={"ffmpeg":"51ed6e2755d9e0a99607670e0783784be02bde417c933e7fc41ec5693b450983",
         "ffprobe":"026397cbb06826b42acfaf121526b77b4b08645ef4dd394a43ac0d0b8233f5b1"}
    data=src
    for k,h in our.items():
        found=tools[k];need(hex_id(found),"encoder provenance missing")
        after=f'Path("/usr/bin/{k}"):"{found}"'.encode()
        before=f'Path("/usr/bin/{k}"):"{h}"'.encode()
        need(data.count(after)==1,"only exact verified encoder path hash binding allowed")
        data=data.replace(after,before,1)
    need(digest(data)==ENCODE and a.assembler_sha==digest(src),"encode source not the exact pinned existing assembler")
    spec=importlib.util.spec_from_file_location("trusted_open_sky_assembler",a.assembler)
    module=importlib.util.module_from_spec(spec)
    exec(compile(src,a.assembler.name,"exec"),module.__dict__)
    need(module.FRAMES==FRAMES,"different exact source time map")
    module.checked_chunks=checked_public
    sys.argv=[str(a.assembler),"--blend-sha",SCENE,"--out",str(a.out)]
    for args in a.batch:sys.argv.extend(["--batch",*args])
    module.main()
def main():
    p=argparse.ArgumentParser();s=p.add_subparsers(dest="mode",required=True)
    q=s.add_parser("scrub")
    for k in ("frames","state","out"):q.add_argument("--"+k,type=Path,required=True)
    for k in ("start","count"):q.add_argument("--"+k,type=int,required=True)
    q=s.add_parser("assemble")
    for k in ("assembler","encoder-receipt","out"):q.add_argument("--"+k,type=Path,required=True)
    q.add_argument("--assembler-sha",required=True)
    q.add_argument("--batch",action="append",nargs=3,metavar=("SANITIZED_FRAMES","PUBLIC_SHARD","MANIFEST_SHA"),required=True)
    a=p.parse_args()
    if a.mode=="scrub":emit(a.frames,a.state,a.out,a.start,a.count)
    else:assemble(a)
if __name__=="__main__":main()
