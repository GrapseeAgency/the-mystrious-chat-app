"""Bounded f726 exact typed-array ZIP codec, with no Blender import."""
from array import array
from hashlib import sha256
from pathlib import Path
import json
import math
import os
import re
import sys
import time
import zipfile

FRAME=726
PACK=42*2**20
NOVEL=128*2**20
LOGICAL=224*2**20
BANK=32*2**20
META=8*2**20
ROWS,VMAX,TMAX=12000,3600000,6500000
BLOCK=256*1024
HEX=re.compile("[0-9a-f]{64}")
FIELDS=(
 ("pos","position.f32","vertices","co",3,"f","v"),
 ("corner","corner_vertex.i32","loops","vertex_index",1,"i","c"),
 ("normal","corner_normal.f32","corner_normals","vector",3,"f","c"),
 ("tri","triangle_corner.i32","loop_triangles","loops",3,"i","t"),
 ("owner_face","triangle_face.i32","loop_triangles","polygon_index",1,"i","t"),
 ("slots","face_slot.i32","polygons","material_index",1,"i","f"),
)

class Hold(RuntimeError):pass

def need(ok,why):
    if not ok:raise Hold(why)

def js(x):
    return json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(",",":"),sort_keys=True).encode()

def parse(data):
    def uniq(pairs):
        out={}
        for k,v in pairs:
            need(k not in out,"Duplicate ZIP JSON field")
            out[k]=v
        return out
    def bad(x):raise Hold("Nonfinite ZIP JSON:"+x)
    return json.loads(data,object_pairs_hook=uniq,parse_constant=bad)

def finite(x,n):
    return isinstance(x,list) and len(x)==n and all(type(v) in (int,float) and math.isfinite(v) for v in x)

def actor(r,token):
    n=r["original_owner"]
    need(isinstance(n,str) and n and token==(n,None,None)
         and r["instance_carrier"] is None and r["persistent_id"] is None and finite(r["matrix_world"],16)
         and finite(r["object_color"],4) and r["effective_slots"]
         and all((m["original"] is None and m["linear_preview_rgba"] is None) or
                 (isinstance(m["original"],str) and m["original"] and finite(m["linear_preview_rgba"],4))
                 for m in r["effective_slots"]),"Invalid canonical original owner, placement, or material")
    return n

def cost(d,uv):
    return 12*d["v"]+16*d["c"]+16*d["t"]+4*d["f"]+8*d["c"]*uv

def dimensions(g):
    v,c,f=len(g.vertices),len(g.loops),len(g.polygons)
    d=dict(v=v,c=c,f=f,t=c-2*f);n=len(g.uv_layers)
    need(0<v<=VMAX and 0<f and 3*f<=c and d["t"]<=TMAX and 0<=n<=16
         and 0<cost(d,n)<=BANK,"Exact native prototype exceeds individual bank/array cap")
    return d

def still(deadline):
    need(time.monotonic()<deadline,"Exact f726 stream deadline")

class Ceiling:
    """The physical cap applies to every ZIP write, including final directory."""
    def __init__(self,f,cap):self.f=f;self.cap=cap
    def write(self,data):
        need(self.f.tell()+len(data)<=self.cap,"Hard physical ZIP cap")
        return self.f.write(data)
    def seek(self,o,w=0):return self.f.seek(o,w)
    def tell(self):return self.f.tell()
    def flush(self):return self.f.flush()
    def seekable(self):return True

def collect(seq,attr,w,fmt):
    a=array(fmt,[0])*(len(seq)*w)
    need(a.itemsize==4 and 0<len(a)*4<=BANK,"Unsupported bounded native array")
    seq.foreach_get(attr,a)
    if fmt=="f":need(all(math.isfinite(x) for x in a),"Nonfinite original native attribute "+attr)
    if sys.byteorder!="little":a.byteswap()
    return a

class Witness:
    """Digest of exact native row metadata and stable same-DG pointer-sharing groups."""
    def __init__(self):
        self.h=sha256();self.share={};self.rows=0
    def add(self,b,cap):
        d=js(b);need(0<len(d)<=cap,"Native witness size cap")
        self.h.update(len(d).to_bytes(4,"little"));self.h.update(d)
    def row(self,r):
        token,row,_,_,g,ptr=r
        self.rows+=1;need(self.rows<=ROWS,"Canonical placement cap")
        n=actor(row,token)
        need(ptr is None or type(ptr) is int and ptr>0,"Invalid native mesh pointer token")
        sh=self.share.setdefault(ptr,n) if ptr is not None else n
        self.add([row,dimensions(g),[u.name for u in g.uv_layers],sh],8192)
    def finish(self,closure):
        self.add(closure,128*1024)
        return self.h.hexdigest()

def observe(source,witness):
    """Admission phase: no archive writes or typed mesh allocation."""
    try:
        while True:
            try:r=next(source)
            except StopIteration as e:
                witness.finish(e.value)
                return e.value
            witness.row(r);yield r
    finally:source.close()

class Writer:
    def __init__(self,z,deadline,novel,logical):
        self.z=z;self.deadline=deadline;self.novel=novel;self.logical=logical
        self.pools=[];self.rows=[];self.ptr={};self.owners=set();self.total=0
        self.tri=0;self.vert=0;self.rowbytes=0;self.w=Witness()
    def put(self,path,data):
        b=memoryview(data).cast("B");h=sha256()
        self.total+=len(b)
        need(0<len(b)<=BANK and self.total<=min(self.logical,self.novel),"Decoded novel/logical member cap")
        with self.z.open(path,"w") as fp:
            for q in range(0,len(b),BLOCK):
                still(self.deadline)
                p=b[q:q+BLOCK];h.update(p);fp.write(p)
        return dict(path=path,bytes=len(b),sha256=h.hexdigest())
    def bank(self,g,orig,ptr):
        d=dimensions(g);uv=[u.name for u in g.uv_layers]
        if ptr is not None and ptr in self.ptr:
            i=self.ptr[ptr];p=self.pools[i]
            need(d==p["count"] and uv==[x[0] for x in p["uv"]],"Changed same-DG native bank")
            return i
        size=cost(d,len(uv))
        need(self.total+size<=min(self.logical,self.novel),"Native budget before typed allocation")
        self.tri+=d["t"];self.vert+=d["v"]
        need(self.tri<=TMAX and self.vert<=VMAX,"Unique native geometry cap")
        g.calc_loop_triangles()
        need(len(g.loop_triangles)==d["t"] and len(g.corner_normals)==d["c"]
             and len(set(uv))==len(uv) and all(x and isinstance(x,str) for x in uv)
             and all(len(u.uv)==d["c"] for u in g.uv_layers),"Native polygon, normal or UV closure")
        i=len(self.pools);prefix=f"mesh/{i}/";aa={}
        for k,p,q,attr,w,t,domain in FIELDS:
            still(self.deadline);seq=getattr(g,q)
            need(len(seq)==d[domain],"Changed native array domain")
            aa[k]=self.put(prefix+p,collect(seq,attr,w,t))
        uvout=[(u.name,self.put(prefix+f"uv{n}.f32",collect(u.uv,"vector",2,"f"))) for n,u in enumerate(g.uv_layers)]
        need(size==sum(a["bytes"] for a in aa.values())+sum(a[1]["bytes"] for a in uvout),"Native exact byte size disagreement")
        self.pools.append(dict(index=i,original_geometry_data=orig.data.name_full,count=d,arrays=aa,uv=uvout))
        if ptr is not None:self.ptr[ptr]=i
        return i
    def row(self,r):
        still(self.deadline);self.w.row(r)
        token,row,orig,_,g,ptr=r;n=actor(row,token)
        need(n not in self.owners,"Duplicate canonical original actor")
        self.owners.add(n)
        b=js(dict(row,prototype=self.bank(g,orig,ptr)))+b"\n"
        self.rowbytes+=len(b);need(len(b)<=8192 and self.rowbytes<=META,"Actor roster metadata cap")
        self.rows.append(b)
    def end(self,closure,admitted,census,identity):
        sig=self.w.finish(closure)
        need(sig==census.h.hexdigest() and self.w.rows==census.rows==admitted["rows"]
             and self.tri==admitted["triangle_count"] and len(self.pools)==admitted["bank_count"]
             and self.total==admitted["typed_payload_lower_bound_bytes"],"Serialization differs from native admitted census")
        ar=self.put("actors.ndjson",b"".join(self.rows))
        b=js(dict(identity,frame=FRAME,schema="wisteria.r10.f726.source-capture.v2",pools=self.pools,rows=ar,
                  admission=admitted,canonical_phase_sha256=sig,actual_fibre_rows=closure[0],native_fibre_component_rows=closure[1],
                  scope="Original same-stage evaluated storage geometry. No render, original shader execution, soil, contact, app, or animation."))
        need(len(b)<=META,"Stage metadata cap")
        self.put("stage.json",b)

def decoded(z,r,expected,deadline):
    i=z.getinfo(r["path"])
    need(i.file_size==r["bytes"]==expected and HEX.fullmatch(r["sha256"]) is not None,"ZIP typed member size/hash receipt")
    a=bytearray();h=sha256()
    with z.open(i) as f:
        while True:
            still(deadline);b=f.read(BLOCK)
            if not b:break
            need(len(a)+len(b)<=expected<=BANK,"Inflated member size cap")
            a.extend(b);h.update(b)
    need(len(a)==expected and h.hexdigest()==r["sha256"],"Decoded member SHA or actual byte count drift")
    return a

def values(b,t):
    a=array(t);a.frombytes(b)
    if sys.byteorder!="little":a.byteswap()
    return a

def audit(path,deadline,identity,packed=PACK,novel=NOVEL,logical=LOGICAL):
    """Independent readback of every array, reachability, camera, role and decoded budgets."""
    need(0<packed<=PACK and 0<novel<=NOVEL and 0<logical<=LOGICAL,"Cannot increase audit caps")
    p=Path(path)
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=packed,"Packed archive cap")
    with p.open("rb") as fp,zipfile.ZipFile(fp) as z:
        ii=z.infolist();names={x.filename for x in ii};total=sum(x.file_size for x in ii)
        need(len(ii)==len(names)<=ROWS*22+2 and not z.comment and total<=min(novel,logical) and all(
             not x.is_dir() and not x.flag_bits&1 and 0<x.file_size<=BANK
             and x.compress_type in (zipfile.ZIP_DEFLATED,zipfile.ZIP_STORED) for x in ii),
             "Duplicate, encrypted or over-budget ZIP")
        st=z.getinfo("stage.json");need(st.file_size<=META,"Stage metadata upload cap")
        s=parse(z.read(st))
        need(s["schema"]=="wisteria.r10.f726.source-capture.v2" and s["frame"]==FRAME and
             all(s[k]==v for k,v in identity.items()) and 0<len(s["pools"])<=ROWS,"Wrong f726 archive identity")
        expected={"stage.json","actors.ndjson"};slots=[];vc=tc=geometry_bytes=0
        for i,pool in enumerate(s["pools"]):
            still(deadline);d=pool["count"];uv=pool["uv"];pfx=f"mesh/{i}/"
            need(pool["index"]==i and set(d)=={"v","c","f","t"} and all(type(v) is int and v>0 for v in d.values())
                 and 3*d["f"]<=d["c"] and d["t"]==d["c"]-2*d["f"] and len(uv)<=16 and cost(d,len(uv))<=BANK,
                 "Unreadable original mesh bank")
            vc+=d["v"];tc+=d["t"];geometry_bytes+=cost(d,len(uv))
            need(vc<=VMAX and tc<=TMAX and geometry_bytes<=min(novel,logical),"Decoded native geometry budget")
            ints={};a=pool["arrays"]
            need(set(a)=={v[0] for v in FIELDS},"Unexpected typed array set")
            for k,suffix,_,__,w,t,domain in FIELDS:
                name=pfx+suffix;need(a[k]["path"]==name,"Wrong typed array path")
                expected.add(name);q=values(decoded(z,a[k],4*w*d[domain],deadline),t)
                if t=="f":need(all(math.isfinite(v) for v in q),"Nonfinite decoded native array")
                else:ints[k]=q
            need(all(0<=x<d["v"] for x in ints["corner"]) and all(0<=x<d["c"] for x in ints["tri"])
                 and all(0<=x<d["f"] for x in ints["owner_face"]) and all(0<=x<=65535 for x in ints["slots"]),
                 "Decoded original triangle/corner/face/material index out of bounds")
            # The native per-face triangles encode (loop_total-2). All source
            # loops are preserved, so recover each contiguous source face span.
            spans=array("i",[2])*d["f"]
            for x in ints["owner_face"]:spans[x]+=1
            begin=array("i",[0]);at=0
            for n in spans:
                need(n>=3,"Original face lost native tessellation");at+=n;begin.append(at)
            need(at==d["c"],"Native face spans do not cover the original loops")
            for j,x in enumerate(ints["owner_face"]):
                need(all(begin[x]<=ints["tri"][j*3+y]<begin[x+1] for y in (0,1,2)),"Triangle corner not owned by source polygon")
                if not j%65536:still(deadline)
            slots.append(set(ints["slots"]))
            uvnames=set()
            for j,(n,r) in enumerate(uv):
                name=pfx+f"uv{j}.f32"
                need(r["path"]==name and isinstance(n,str) and n and n not in uvnames,"Unbound original UV member")
                expected.add(name);uvnames.add(n)
                need(all(math.isfinite(x) for x in values(decoded(z,r,8*d["c"],deadline),"f")),"Nonfinite decoded native UV")
        ar=s["rows"];need(ar["path"]=="actors.ndjson" and ar["bytes"]<=META,"Unexpected actor stream")
        aa=decoded(z,ar,ar["bytes"],deadline).splitlines()
        ad=s["admission"]
        need(names==expected and len(aa)==ad["rows"]<=ROWS and geometry_bytes==ad["typed_payload_lower_bound_bytes"]
             and tc==ad["triangle_count"] and len(slots)==ad["bank_count"],"Archive manifest count or member reachability drift")
        seen=set();used=set()
        for row in aa:
            need(len(row)<=8192,"Over-cap decoded actor record")
            r=parse(row);n=r["original_owner"];i=r["prototype"];actor(r,(n,None,None))
            need(n not in seen and type(i) is int and 0<=i<len(slots) and all(
                 k<len(r["effective_slots"]) and r["effective_slots"][k]["original"] is not None for k in slots[i]),
                 "Decoded actor owner, bank or used material slot changed")
            seen.add(n);used.add(i)
        need(len(used)==len(slots),"Unused original mesh bank")
        return dict(packed=p.stat().st_size,decoded=total,logical=total,rows=len(aa),pools=len(used),triangles=tc)

def write_partial(path,source,admitted,census,identity,deadline,phase=None,*,packed=PACK,novel=NOVEL,logical=LOGICAL):
    """Creates only a partial scratch file. Caller owns final source guard and no-clobber promotion."""
    need(0<packed<=PACK and 0<novel<=NOVEL and 0<logical<=LOGICAL,"Cannot increase archive caps")
    need(0<admitted["typed_payload_lower_bound_bytes"]<=min(novel,logical),
         "Admitted exact typed payload cannot fit current novel/logical caps")
    p=Path(path);part=p.with_suffix(p.suffix+".partial")
    need(p.suffix==".zip" and p.parent.is_dir() and not p.parent.is_symlink()
         and not p.exists() and not part.exists() and not part.is_symlink(),"Output must be fresh scratch ZIP")
    owned=False
    try:
        with part.open("xb") as f:
            owned=True
            with zipfile.ZipFile(Ceiling(f,packed),"w",compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=False) as z:
                writer=Writer(z,deadline,novel,logical)
                while True:
                    try:r=next(source)
                    except StopIteration as e:
                        closure=e.value;break
                    writer.row(r)
                    if phase and writer.w.rows%256==0:phase("f726_stream_rows",rows=writer.w.rows,novel_bytes=writer.total)
                writer.end(closure,admitted,census,identity)
            f.flush();os.fsync(f.fileno())
        return part,audit(part,deadline,identity,packed,novel,logical)
    except BaseException:
        if owned:part.unlink(missing_ok=True)
        raise
    finally:source.close()

