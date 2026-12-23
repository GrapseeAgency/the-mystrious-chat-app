"""Prepared single-view stream for the verified neutral f1382 software sampler.

Exact archive IDs, source slots, native corner IDs and Q16/Q32 projection.
No app route, WebGL/native render, colors, loaded phone, motion or orbit.
"""
import argparse,gzip,hashlib,io,json,os,struct
from pathlib import Path
from zipfile import ZipFile
import numpy as np

WINDOW=np.dtype([("actor","<u4"),("native_proto","<u4"),("native_tri","<u4"),("native_slot","<u4"),
                 ("source_vertices","<u4",(3,)),("x_q16","<i4",(3,)),("y_q16","<i4",(3,)),("z_q32","<u4",(3,))])

def qpoints(x):
    return np.stack((x["x_q16"].astype(np.int64),x["y_q16"].astype(np.int64),x["z_q32"].astype(np.int64)),axis=-1)

def synthetic_clip(lib,q):
    d=q.astype(np.float64)
    d[:,:,:2]=d[:,:,:2]/lib["I"]/np.array([lib["W"]/2,lib["H"]/2])-1.
    d[:,:,2]=2*d[:,:,2]/lib["ZRES"]-1.
    return d

def run(reference_bytes,archive,compact,output=None):
    # Load only analyst-approved reference module bytes. This tool does not
    # fetch executable code, open a viewer, or accept an unpinned matrix.
    if hashlib.sha256(reference_bytes).hexdigest()!="81505f81787d4f67de1843b57b0063659b411d326c8b13df1cc0ba53b5a22c7a":
        raise ValueError("wrong pinned neutral raster reference source")
    lib={}
    exec(compile(reference_bytes,"f1382_neutral_id_depth.py","exec"),lib)
    p=lib["verify_path"](archive,86794357,lib["PARENT"])
    with ZipFile(p)as z:
        meta=json.loads(z.read("stage.json"));C=lib["camera"](meta)
        actor_blob=z.read("actors.ndjson")
        lib["need"](lib["sha"](actor_blob)==meta["rows"]["sha256"],"original actor roster")
        rows=actor_blob.splitlines(keepends=True)
        a=list(map(json.loads,rows))
        r=lib["read_pack"](compact,rows,C)
        G=(C@np.array([d["matrix_world"]for d in a],np.float64).reshape(-1,4,4))[:,:3]
        A=np.empty(len(r),dtype=WINDOW)
        table={}
        for pi in np.unique(r["source_proto"]):
            at=np.flatnonzero(r["source_proto"]==pi)
            q=r[at];t=q["source_tri"]
            X,T,S=lib["geometry"](z,meta["prototype_table"][pi],True)
            lib["need"](np.array_equal(q["source_vertices"],T[t])and np.array_equal(q["source_xyz"],X[T[t]])
                        and np.array_equal(q["slot"],S[t]),"native provenance")
        target=lib["Raster"]()
        for j in range(0,len(r),6000):
            q=r[j:j+6000];slot=A[j:j+len(q)]
            for k,field in (("actor","actor"),("native_proto","source_proto"),("native_tri","source_tri"),
                            ("native_slot","slot"),("source_vertices","source_vertices")):slot[k]=q[field]
            clip=lib["transform"](G[q["actor"]],q["source_xyz"].astype(np.float64))
            xy=lib["window"](clip)
            lib["need"](np.min(xy[:,:,:2])>=-(1<<31) and np.max(xy[:,:,:2])<(1<<31),"stream coordinate domain")
            slot["x_q16"]=xy[:,:,0];slot["y_q16"]=xy[:,:,1];slot["z_q32"]=xy[:,:,2]
            target.draw(q["actor"],q["source_tri"],clip)
            for i,mat in set(zip(map(int,q["actor"]),map(int,q["slot"]),strict=True)):
                names=a[i]["effective_slots"]
                table[(i,mat)]=names[mat] if 0<=mat<len(names) else None
        want=lib["sha"](target.serial())
        marker=lib["canon"](dict(schema="yoshino-f1382-neutral-fixed-view-source-stream-v1",
                   archive_sha256=lib["PARENT"],parent_draw_pack_sha256=lib["PACK"],frame=1382,raster=[390,844],
                   prepared_vertices="signed int32 Q16 viewport X,Y; unsigned int32 Q32 normalized depth",
                   model="single center, top-left, two-sided opaque, true Q16 integer software model only",
                   material_evidence="original effective slot IDs only; colors or translucent shading not computed",
                   triangle_records=len(A),record_stride=64,record_fields=A.dtype.descr,
                   deterministic_id_depth_sha256=want,production_preview_eligible=False))
        names=lib["canon"]([[actor,ordinal,desc]for (actor,ordinal),desc in sorted(table.items())])
        out=io.BytesIO()
        with gzip.GzipFile(filename="",fileobj=out,mode="wb",compresslevel=6,mtime=0)as f:
            f.write(b"YW1382\0\0"+struct.pack("<II",len(marker),len(names)))
            f.write(marker);f.write(np.ascontiguousarray(A).tobytes());f.write(names)
        b=out.getvalue()
        with gzip.GzipFile(fileobj=io.BytesIO(b),mode="rb") as f:
            lib["need"](f.read(8)==b"YW1382\0\0","fixed source stream magic")
            h,n=struct.unpack("<II",f.read(8))
            lib["need"]((h,n)==(len(marker),len(names)) and f.read(h)==marker,"fixed source stream header")
            body=f.read(64*len(A))
            read=np.frombuffer(body,dtype=WINDOW)
            lib["need"](np.array_equal(read,A)and f.read(n)==names and not f.read(1),"fixed source stream full local replay")
        ref=lib["Raster"]()
        for j in range(0,len(read),6000):
            q=read[j:j+6000];Q=qpoints(q)
            d=synthetic_clip(lib,Q)
            lib["need"](np.array_equal(lib["window"](d),Q),"one-to-one prepared-window readback")
            ref.draw(q["actor"],q["native_tri"],d)
        lib["need"](ref.serial()==target.serial(),"all fixed view reader buffer centers")
        if output is not None:lib["write_new"](output,b)
        return dict(frame=1382,raster=[390,844],triangles=len(read),native_material_slot_links=len(table),
             prepared_source_bytes=len(b),prepared_source_sha256=lib["sha"](b),
             reference_implementation_sha256=hashlib.sha256(reference_bytes).hexdigest(),
             original_compact_sha256=lib["PACK"],readback_ID_depth_sha256=want,bytes_written=output is not None,
             production_preview_eligible=False,colors_or_native_app_verified=False)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("approved_reference_source",type=Path)
    p.add_argument("archive")
    p.add_argument("compact")
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    print(json.dumps(run(a.approved_reference_source.read_bytes(),a.archive,a.compact,a.output),indent=2,
                     ensure_ascii=False))
