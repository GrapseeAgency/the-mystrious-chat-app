#!/usr/bin/env python3
"""One authorized exact native V2 beauty shot. Official CPU OIDN, no .blend mutation."""
import argparse,hashlib,json,math,re,struct,sys,zlib
from pathlib import Path
import bpy
from mathutils import Vector
W,H=384,682
NATIVE="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
SPEC={
 "sweetgum":("American-Sweetgum-The-First-Star-Opens-v2.blend","American Sweetgum | The First Star Opens",51989,566),
 "ginkgo":("Autumn-Gold-Ginkgo-Short-Shoots-Clear-Light-v2.blend","Autumn Gold Ginkgo | Short Shoots, Clear Light",81145,572)}
CAMERA="Portrait | tracking one same rooted specimen"
DETAIL_CAMERA="Detail | supported leaf and reproductive stations"
VIEWS=("nursery","summer","autumn","winter","return","detail")
SIG=b"\x89PNG\r\n\x1a\n"
# Preserve numerical sample/color/aspect chunks if present; no opaque ancillary content.
NUM={b"cHRM":32,b"gAMA":4,b"sRGB":1,b"sBIT":3,b"pHYs":9,b"bKGD":6}
DROP={b"tEXt",b"zTXt",b"iTXt",b"eXIf",b"tIME",b"oFFs"}
PRE=8
LIMIT=4_000_000
def need(ok,msg):
    if not ok:raise RuntimeError(msg)
def digest(b):return hashlib.sha256(b).hexdigest()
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
def sha(p):
 with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def frame_for(kind,view):
 return {"nursery":26,"summer":506,"autumn":SPEC[kind][3],"winter":615,"return":640,"detail":SPEC[kind][3] if kind=="sweetgum" else 447}[view]
def attached_detail(sc,kind):
 # Find an actual attached evaluated V2 reproductive organ, selecting the forward crown pocket.
 d=bpy.context.evaluated_depsgraph_get();full=sc.objects[CAMERA]
 front=full.location.copy();front.z=0.;front.normalize();right=Vector((-front.y,front.x,0.))
 pool=[]
 prefix="Capsule /" if kind=="sweetgum" else "Pollen /"
 for it in d.object_instances:
  if not it.is_instance or it.parent is None or not it.parent.original.name.startswith(prefix):continue
  q=it.matrix_world.translation.copy()
  if q.z>2. and abs(right.dot(q))<4.0:pool.append(q)
 need(len(pool)>=20,"no attached mature reproductive subjects inside native scene")
 q=max(pool,key=lambda x:front.dot(x)+.12*x.z-.04*abs(right.dot(x)))
 c=sc.objects[DETAIL_CAMERA]
 c.animation_data_clear();c.data.animation_data_clear()
 c.data.lens=64.;c.data.sensor_fit="VERTICAL";c.data.sensor_height=24.;c.data.clip_start=.015;c.data.clip_end=420.
 c.data.dof.use_dof=True;c.data.dof.aperture_fstop=9.5
 target=q+Vector((0.,0.,-.048 if kind=="sweetgum" else -.011))
 eye=target+front*(.83 if kind=="sweetgum" else .54)+right*.05
 c.location=eye;c.rotation_euler=(target-eye).to_track_quat("-Z","Y").to_euler();c.data.dof.focus_distance=(target-eye).length
 sc.camera=c
 return {"kind":"actual original parent-attached "+prefix.split()[0].lower(),"world_m":list(q),"cohort_candidates":len(pool)}
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=tuple(SPEC),required=True);p.add_argument("--view",choices=VIEWS,required=True)
 p.add_argument("--master-sha",required=True);p.add_argument("--raw",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
 a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);src=Path(bpy.data.filepath).resolve();sc=bpy.context.scene
 name,title,nv,af=SPEC[a.species]
 need(bpy.app.version==(4,3,2) and src.name==name and sha(src)==a.master_sha and sc.name==title and sc.frame_end==640,"only exact V2 editable")
 note=json.loads(bpy.data.texts["00 | Botanical provenance and authored lifecycle map"].as_string())
 need(note["edition"]=="native-v2" and note["total_wood_vertices"]==nv,"V2 edit identity")
 need(a.raw.is_dir() and a.out.is_dir() and not list(a.raw.iterdir()) and not list(a.out.iterdir()) and not a.raw.is_symlink() and not a.out.is_symlink(),"fresh disjoint outputs")
 sc.render.engine="CYCLES";sc.render.resolution_x=W;sc.render.resolution_y=H;sc.render.resolution_percentage=100
 sc.render.threads_mode="FIXED";sc.render.threads=2;sc.render.use_persistent_data=False;sc.render.use_stamp=False;sc.render.film_transparent=False
 sc.render.image_settings.file_format="PNG";sc.render.image_settings.color_mode="RGB";sc.render.image_settings.color_depth="8";sc.render.image_settings.compression=35
 c=sc.cycles;c.device="CPU";c.samples=16;c.use_denoising=True;c.denoiser="OPENIMAGEDENOISE";c.denoising_input_passes="RGB_ALBEDO_NORMAL"
 c.denoising_prefilter="ACCURATE";c.denoising_use_gpu=False;c.use_adaptive_sampling=True;c.adaptive_min_samples=8;c.adaptive_threshold=.042
 c.seed=4018;c.use_animated_seed=False
 i=frame_for(a.species,a.view);sc.camera=sc.objects[CAMERA];sc.frame_set(i);bpy.context.view_layer.update()
 selection=attached_detail(sc,a.species) if a.view=="detail" else None
 stem=f"Rare-v2-{a.species}-{a.view}-f{i:04d}.png"
 raw=a.raw/stem;q=a.out/stem
 sc.render.filepath=str(raw)
 need(bpy.ops.render.render(write_still=True)=={"FINISHED"} and raw.is_file() and 1024<raw.stat().st_size<LIMIT,"bounded real Cycles RGB image")
 b=raw.read_bytes();v,idat,raw_scan,meta=clean_png(b)
 need(clean_png(v)==(v,idat,raw_scan,[]),"exact raster preservation/public PNG metadata closure")
 with q.open("xb") as f:f.write(v)
 need(sha(src)==a.master_sha,"native visual proof modified its source")
 r={"schema":"anuxeve.rare-trees.native-v2-beauty.v1","species":a.species,"view":a.view,"frame":i,"source_sha256":a.master_sha,"source_unchanged":True,
    "image_file":q.name,"width":W,"height":H,"samples":16,"denoiser":"OPENIMAGEDENOISE","native_image_bytes":len(b),"native_image_sha256":digest(b),
    "sanitized_image_bytes":len(v),"sanitized_image_sha256":digest(v),"metadata_types_removed":meta,
    "original_idat_chunks_with_crc_sha256":idat,"unchanged_filtered_scanline_sha256":raw_scan,"attached_detail":selection}
 with (a.out/"Rare-V2-Beauty-Receipt.json").open("x") as f:json.dump(r,f,sort_keys=True,indent=2)
 print("RARE_VISUAL_PROOF",json.dumps({"file":q.name,"sha256":digest(v),"bytes":len(v)}),flush=True)
if __name__=="__main__":main()
