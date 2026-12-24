#!/usr/bin/env python3
"""One Ginkgo V4 crown: one optical native scout or four actual lifecycle frames, no source write."""
import argparse,hashlib,json,math,re,struct,sys,time,zlib
from pathlib import Path
from mathutils import Vector
import bpy
SELF=Path(__file__).resolve().parent
if str(SELF) not in sys.path:sys.path.insert(0,str(SELF))
from rare_v4_frame_plan import W,H,FPS,IDENTITY,DETAIL_REF,PROOF,VIEWS,batch,fn
CAMERA="Portrait | tracking one same rooted specimen"
DETAIL_CAMERA="Detail | supported leaf and reproductive stations"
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
def scope(kind):return "Capsule /" if kind=="sweetgum" else "Pollen /"
def actual_instances(s,kind):
 d=bpy.context.evaluated_depsgraph_get();r=[]
 for it in d.object_instances:
  if not it.is_instance or it.parent is None or not it.parent.original.name.startswith(scope(kind)):continue
  q=it.matrix_world.translation.copy()
  r.append((it.parent.original.name,tuple(it.persistent_id),q))
 return r
def anchor(sc,kind):
 ref=DETAIL_REF[kind];sc.camera=sc.objects[CAMERA];sc.frame_set(ref);bpy.context.view_layer.update()
 front=sc.camera.location.copy();front.z=0.;front.normalize();right=Vector((-front.y,front.x,0.))
 pool=[(p,i,q) for p,i,q in actual_instances(sc,kind) if q.z>2. and abs(right.dot(q))<4.]
 need(len(pool)>=20,"no attached original reproductive macro subjects")
 f=max(pool,key=lambda row:front.dot(row[2])+.12*row[2].z-.04*abs(right.dot(row[2])))
 need(sum(1 for row in pool if row[:2]==f[:2])==1,"macro source instance identity is ambiguous")
 return f[0],f[1],f[2].copy(),front,right
def detailed(sc,kind,f,ref):
 parent,pid,old,front,right=ref
 current=[q for n,i,q in actual_instances(sc,kind) if n==parent and i==pid]
 need(len(current)==1 and (current[0]-old).length<.35,"same attached macro instance did not survive the native cut")
 q=current[0];c=sc.objects[DETAIL_CAMERA];c.animation_data_clear();c.data.animation_data_clear()
 c.data.lens=64.;c.data.sensor_fit="VERTICAL";c.data.sensor_height=24.;c.data.clip_start=.015;c.data.clip_end=420.
 c.data.dof.use_dof=True;c.data.dof.aperture_fstop=9.5
 shift=.032*math.sin((f-DETAIL_REF[kind])*.14)
 target=q+Vector((0.,0.,-.048 if kind=="sweetgum" else -.011))
 eye=target+front*(.83 if kind=="sweetgum" else .54)+right*(.05+shift)
 c.location=eye;c.rotation_euler=(target-eye).to_track_quat("-Z","Y").to_euler();c.data.dof.focus_distance=(target-eye).length
 sc.camera=c
 return {"evaluated_parent":parent,"stable_instance_persistent_id":list(pid),"reference_source_frame":DETAIL_REF[kind],
         "same_macro_seat_world_m":list(q)}
def main():
 p=argparse.ArgumentParser();p.add_argument("--species",choices=tuple(IDENTITY),required=True);p.add_argument("--mode",choices=("proof","film"),required=True)
 p.add_argument("--start",type=int,default=0);p.add_argument("--count",type=int,default=0);p.add_argument("--proof-view",choices=VIEWS)
 p.add_argument("--master-sha",required=True);p.add_argument("--master-bytes",type=int,required=True)
 p.add_argument("--raw",type=Path,required=True);p.add_argument("--out",type=Path,required=True)
 a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);src=Path(bpy.data.filepath).resolve();sc=bpy.context.scene
 name,title,nv,prev=IDENTITY[a.species];h=a.master_sha;n=a.master_bytes
 need(re.fullmatch(r"[a-f0-9]{64}",h) is not None and 1_000_000<n<80_000_000 and bpy.app.version==(4,3,2) and src.name==name and src.stat().st_size==n and sha(src)==h and sc.name==title and sc.frame_start==1 and sc.frame_end==640 and sc.render.fps==24,"only exact independently pinned V4 master")
 note=json.loads(bpy.data.texts["00 | Botanical provenance and authored lifecycle map"].as_string())
 need(note["edition"]=="native-v4" and note["previous_v3_clean_native_sha256"]==prev and note["total_wood_vertices"]==nv,"exact native V4 root lineage")
 need(a.raw.is_dir() and a.out.is_dir() and not list(a.raw.iterdir()) and not list(a.out.iterdir()) and not a.raw.is_symlink() and not a.out.is_symlink(),"fresh private and sanitized outputs only")
 todo=batch(a.species,a.mode,a.start,a.count,a.proof_view)
 r=sc.render;r.engine="CYCLES";r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100;r.threads_mode="FIXED";r.threads=2
 r.use_persistent_data=False;r.use_stamp=False;r.film_transparent=False;r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8";r.image_settings.compression=35
 c=sc.cycles;c.device="CPU";c.samples=16;c.use_denoising=True;c.denoiser="OPENIMAGEDENOISE";c.denoising_input_passes="RGB_ALBEDO_NORMAL";c.denoising_prefilter="ACCURATE"
 c.denoising_use_gpu=False;c.use_adaptive_sampling=True;c.adaptive_min_samples=8;c.adaptive_threshold=.042;c.seed=4018;c.use_animated_seed=False
 ref=anchor(sc,a.species) if any(v=="detail" for i,f,v in todo) else None
 rows=[]
 for i,f,v in todo:
  t=time.monotonic();sc.camera=sc.objects[CAMERA];sc.frame_set(f);bpy.context.view_layer.update()
  macro=detailed(sc,a.species,f,ref) if v=="detail" else None
  native_peak=None
  if a.mode=="proof" and v=="autumn":
   native_peak=sum(it.is_instance and it.parent is not None and it.parent.original.name.startswith("Leaf and falling cohort") for it in bpy.context.evaluated_depsgraph_get().object_instances)
   need(native_peak>(35000 if a.species=="sweetgum" else 40000),"exact selected peak autumn native foliage cohort missing")
  name=fn(a.species,i,f,v);raw=a.raw/name;out=a.out/name
  r.filepath=str(raw);need(bpy.ops.render.render(write_still=True)=={"FINISHED"} and raw.is_file() and 1024<raw.stat().st_size<LIMIT,"actual bounded official native RGB image")
  b=raw.read_bytes();san,idat,scan,types=clean_png(b);need(clean_png(san)==(san,idat,scan,[]),"privacy-only PNG rewrite")
  with out.open("xb") as file:file.write(san)
  row={"film_index":i,"source_frame":f,"view":v,"camera":sc.camera.name,"file":name,"seconds":round(time.monotonic()-t,3),
       "original":{"bytes":len(b),"sha256":digest(b)},"sanitized":{"bytes":len(san),"sha256":digest(san)},
       "original_idat_chunks_crc_sha256":idat,"same_filtered_scanline_sha256":scan,"removed_chunks":types,"macro":macro,"native_peak_leaf_instances":native_peak}
  rows.append(row);print("RARE_NATIVE_FILM_SAMPLE",json.dumps({"film_index":i,"frame":f,"file":name,"sha256":digest(san)},sort_keys=True),flush=True)
 need(sha(src)==h,"source native asset modified")
 receipt={"schema":"anuxeve.rare-trees.v4.native-sanitized-frames","species":a.species,"mode":a.mode,"source_sha256":h,"source_unchanged":True,
          "width":W,"height":H,"fps":FPS,"samples":16,"denoiser":"OPENIMAGEDENOISE","frames":rows}
 with (a.out/"Rare-V4-Native-Frames.json").open("x") as file:json.dump(receipt,file,sort_keys=True,indent=2)
if __name__=="__main__":main()
