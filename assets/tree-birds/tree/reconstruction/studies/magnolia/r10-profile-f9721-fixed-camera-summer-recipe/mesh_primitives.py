"""Small offline geometry primitives from the published Magnolia tools.
Only the functions required for this optical recipe are included. Origins are
byte-pinned in source-and-output-pins.json. This module is not a renderer.
"""
from array import array
import base64
from base64 import b64encode
from collections import defaultdict
import hashlib
import json
import math
import struct
import sys

C = (1.,0.,0.,0., 0.,0.,1.,0., 0.,-1.,0.,0., 0.,0.,0.,1.)

CI = (1.,0.,0.,0., 0.,0.,-1.,0., 0.,1.,0.,0., 0.,0.,0.,1.)

def multiplication(a, b):
    return tuple(sum(a[r*4+k]*b[k*4+c] for k in range(4)) for r in range(4) for c in range(4))

def inverse_rigid_view(m):
    m=numbers(m,16)
    if any(abs(dot - int(r==c)) > 1e-4 for r in range(3) for c in range(3)
           for dot in [sum(m[4*r+k]*m[4*c+k] for k in range(3))]) or m[12:]!=(0,0,0,1):
        raise ValueError("authored camera matrix is not rigid")
    parts=[]
    for r in range(3):
        line=[m[4*c+r] for c in range(3)]
        parts.extend(line+[-sum(line[c]*m[c*4+3] for c in range(3))])
    return tuple(parts+[0,0,0,1])

def rotated(v):
    return (v[0],v[2],-v[1])

def transform(m,v):
    return tuple(sum(m[r*4+k]*v[k] for k in range(3))+m[r*4+3] for r in range(3))

def transposed(matrix):
    return tuple(matrix[i*4+j] for j in range(4) for i in range(4))

def numbers(seq, length):
    if len(seq)!=length or any(not isinstance(x,(int,float)) or isinstance(x,bool) or not math.isfinite(x) for x in seq):
        raise ValueError("invalid vector")
    return tuple(seq)

def packed(code, items):
    return b64encode(struct.pack("<"+str(len(items))+code,*items)).decode("ascii")

def rgb(name):
    # The source capture preserves Blender material identities, not executable
    # shaders. This is a neutral viewer palette, not an approximation sold as the render.
    n = name.casefold()
    if any(s in n for s in ("orchard floor","soil","grade","litter","ground")):
        return [.29,.25,.19]
    if any(s in n for s in ("petal","tepal","flower","anther","pollen")):
        return [.91,.71,.77] if not any(s in n for s in ("pollen", "anther")) else [.80,.64,.36]
    if any(s in n for s in ("leaf","lamina","blade","petiole")):
        return [.43,.51,.25] if not any(s in n for s in ("fall","autumn","dry","senesc")) else [.64,.40,.22]
    if any(s in n for s in ("stipule","velvet","casing","bud","folded skin")):
        return [.53,.37,.31]
    return [.43,.37,.30]

class Pack:
    def __init__(self):
        self.bounds = [[math.inf]*3,[-math.inf]*3]
        self.meshes = []
        self.actors = defaultdict(list)
        self.expanded = 0
        self.fixed_view = None

    def mesh(self, vertices, groups):
        first=0
        ranges={}
        indices=[]
        for key, group in sorted(groups.items()):
            if len(group)%3 or not group or min(group)<0 or max(group)>=len(vertices):
                raise ValueError("invalid triangle indices")
            ranges[key]=first,len(group)
            indices.extend(group); first+=len(group)
        proxy = [[min(v[k] for v in vertices) for k in range(3)],[max(v[k] for v in vertices) for k in range(3)]]
        idx = len(self.meshes)
        self.meshes.append((dict(n=len(vertices),k=len(indices),
                                 vertices=packed("f",[x for vertex in vertices for x in vertex]),
                                 indices=packed("I",indices)),ranges,proxy))
        return idx

    def actor(self, mesh, matrix, palette):
        matrix = numbers(matrix,16)
        if matrix[12:] != (0,0,0,1):
            raise ValueError("non-affine scene matrix")
        det = matrix[0]*(matrix[5]*matrix[10]-matrix[6]*matrix[9])-matrix[1]*(matrix[4]*matrix[10]-matrix[6]*matrix[8])+matrix[2]*(matrix[4]*matrix[9]-matrix[5]*matrix[8])
        if abs(det)<1e-12:
            raise ValueError("degenerate scene matrix")
        _, ranges, (lo,hi) = self.meshes[mesh]
        for bits in range(8):
            point = transform(matrix, [hi[k] if bits & (1<<k) else lo[k] for k in range(3)])
            for k in range(3):
                self.bounds[0][k] = min(self.bounds[0][k], point[k])
                self.bounds[1][k] = max(self.bounds[1][k], point[k])
        for key, (first,count) in ranges.items():
            self.actors[(mesh,first,count,tuple(palette[key]))].append(transposed(matrix))
            self.expanded += count//3

    def finish(self,label,meta):
        count = sum(len(g) for g in self.actors.values())
        draws=[dict(m=m,first=f,k=k,n=len(mats),rgb=colour,
                    matrices=packed("f",[n for matrix in mats for n in matrix]))
               for (m,f,k,colour),mats in self.actors.items()]
        if not draws or max(abs(x) for x in self.bounds[0]+self.bounds[1])>200:
            raise ValueError("invalid outlying bounds")
        if len(self.meshes)>2048 or len(draws)>4096 or count>200000 or self.expanded>6500000:
            raise ValueError("exact scene exceeds this mobile renderer budget; no silent culling")
        if sum(p[0]["n"]*24+p[0]["k"]*4 for p in self.meshes)+count*64>64000000:
            raise ValueError("exact geometry exceeds native pack memory cap")
        return dict(schema="anuxeve.magnolia.specimen.gpu.v1",label=label,
                    bounds=self.bounds[0]+self.bounds[1],meshes=[a[0] for a in self.meshes],
                    draws=draws,source=meta,triangle_instances=self.expanded,fixed_view=self.fixed_view)

PREFIX="window.anuxeveMagnoliaSpecimen="

MAGIC=b"ANXMGPU1"

LIMIT=27_000_000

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

def digest(data):
    return hashlib.sha256(data).hexdigest()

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
