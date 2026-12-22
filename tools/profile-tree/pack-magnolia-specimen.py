#!/usr/bin/env python3
"""Convert one reviewed, public Magnolia GLB or exact R10 capture into a local GPU pack.

This never reads personal data. No generated geometry, reparenting, interpolation,
decimation, texture equivalence or animated biological clock is claimed.
"""
from base64 import b64encode
from collections import defaultdict
from contextlib import ExitStack
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import zipfile

ID = (1., 0., 0., 0., 0., 1., 0., 0., 0., 0., 1., 0., 0., 0., 0., 1.)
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


def surface_normals(xyz, indices):
    # Some exact neutral studies intentionally ship POSITION and topology only.
    # Compute display normals from triangle area; positions/topology stay exact.
    normals=[[0.,0.,0.] for _ in xyz]
    for i in range(0,len(indices),3):
        tri=indices[i:i+3]
        a,b,c=(xyz[j] for j in tri)
        u=[b[k]-a[k] for k in range(3)]
        v=[c[k]-a[k] for k in range(3)]
        normal=(u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0])
        for n in tri:
            for k,x in enumerate(normal): normals[n][k]+=x
    lengths=[math.hypot(*v) for v in normals]
    return [tuple(x/d for x in v) if d>1e-12 else (0.,1.,0.) for v,d in zip(normals,lengths)]


def via_glb(path,pack):
    data = path.read_bytes()
    magic,version,length,jbytes,jtype=struct.unpack_from("<4sIIII",data)
    if (magic,version,length,jtype)!=(b"glTF",2,len(data),0x4E4F534A):
        raise ValueError("not GLB 2")
    doc = json.loads(data[20:20+jbytes])
    offset=20+jbytes
    n,kind=struct.unpack_from("<II",data,offset)
    binary=data[offset+8:offset+8+n]
    if kind!=0x004E4942 or len(binary)!=n or doc.get("extensionsRequired"):
        raise ValueError("expected self-contained uncompressed mesh")
    def read(index,vector):
        a=doc["accessors"][index]; view=doc["bufferViews"][a["bufferView"]]
        if "sparse" in a or view.get("buffer")!=0 or a.get("normalized"):
            raise ValueError("unsupported accessor")
        code={5121:"B",5123:"H",5125:"I",5126:"f"}[a["componentType"]]
        if vector and (a["type"]!="VEC3" or code!="f"): raise ValueError("not f32 VEC3")
        if not vector and (a["type"]!="SCALAR" or code=="f"): raise ValueError("not unsigned indices")
        fmt=struct.Struct("<"+(3 if vector else 1)*code)
        start=view.get("byteOffset",0)+a.get("byteOffset",0)
        stride=view.get("byteStride",fmt.size)
        return [fmt.unpack_from(binary,start+i*stride) for i in range(a["count"])]
    prepared = {}
    def walk(index,parent):
        n=doc["nodes"][index]; matrix=parent
        if "camera" in n and "mesh" not in n and not n.get("children"): return
        if "matrix" in n: matrix=multiplication(parent,transposed(numbers(n["matrix"],16)))
        elif "translation" in n:
            t=n["translation"]; matrix=multiplication(parent,(1,0,0,t[0], 0,1,0,t[1], 0,0,1,t[2], 0,0,0,1))
        if "rotation" in n or "scale" in n: raise ValueError("unsupported TRS; preserve exact matrix first")
        if "mesh" in n:
            k=n["mesh"]
            if k not in prepared:
                group=[]
                for primitive in doc["meshes"][k]["primitives"]:
                    attrib=primitive["attributes"]
                    if primitive.get("mode",4)!=4:
                        raise ValueError("expected indexed triangles")
                    xyz=read(attrib["POSITION"],True)
                    indices=[x[0] for x in read(primitive["indices"],False)]
                    if not indices or len(indices)%3 or min(indices)<0 or max(indices)>=len(xyz): raise ValueError("indices")
                    norms=read(attrib["NORMAL"],True) if "NORMAL" in attrib else surface_normals(xyz,indices)
                    if len(xyz)!=len(norms): raise ValueError("normal and vertex lengths differ")
                    idx=pack.mesh([numbers(x+y,6) for x,y in zip(xyz,norms)], {0:indices})
                    role=doc["meshes"][k].get("name",n.get("name",""))
                    authored=doc.get("materials",[])
                    base=authored[primitive["material"]].get("pbrMetallicRoughness",{}).get("baseColorFactor") if "material" in primitive else None
                    group.append((idx,base[:3] if base else rgb(role)))
                prepared[k]=group
            for idx,colour in prepared[k]:
                pack.actor(idx,matrix,{0:colour})
        for child in n.get("children",[]): walk(child,matrix)
    for node in doc["scenes"][doc.get("scene",0)]["nodes"]: walk(node,ID)
    return {"format":"glTF 2.0","file":path.name,"sha256":hashlib.sha256(data).hexdigest()}


def via_r10(path,pack,overlay_path=None):
    with ExitStack() as stack:
        archive=stack.enter_context(zipfile.ZipFile(path))
        header=json.loads(archive.read("stage.json"))
        overlay=None
        alternate=set()
        lod=None
        if overlay_path is not None:
            overlay=stack.enter_context(zipfile.ZipFile(overlay_path))
            adjusted=json.loads(overlay.read("stage.json"))
            lod=adjusted.pop("presentation_lod")
            if lod["mode"]!="fixed-camera-distant-geometry-proxy" or lod["fit_height_max_css_px"]!=168 or lod["device_pixel_ratio_max"]!=3:
                raise ValueError("unknown camera-bounded LOD")
            if not lod["requires_exact_source_projection_and_rotation"] or not lod["zoom_yaw_prohibited"]:
                raise ValueError("LOD without locked projection")
            if lod["source_archive_sha256"]!=hashlib.sha256(path.read_bytes()).hexdigest() or lod["unchanged_actor_bytes"]!=header["rows"]["sha256"]:
                raise ValueError("LOD archive lineage")
            ids={int(k) for k in lod["prototypes"]}
            if not ids or len(ids)>16: raise ValueError("LOD scope")
            alternate={f"mesh/{i}/{kind}.i32" for i in ids for kind in ("triangle_corner","triangle_face")}
            expected=alternate|{"stage.json"}
            if set(overlay.namelist())!=expected or len(overlay.namelist())!=len(expected):
                raise ValueError("overlay member scope")
            if set(adjusted)!=set(header) or any(adjusted[key]!=header[key] for key in header if key!="prototype_table"):
                raise ValueError("overlay changed the declared stage/camera/actors")
            prior={int(x["index"]):x for x in header["prototype_table"]}
            after={int(x["index"]):x for x in adjusted["prototype_table"]}
            if prior.keys()!=after.keys() or not ids.issubset(prior):
                raise ValueError("overlay changed prototypes")
            for k,old in prior.items():
                new=after[k]
                if k not in ids:
                    if old!=new: raise ValueError("overlay changed a non-LOD prototype")
                    continue
                if set(old)!=set(new) or any(old[key]!=new[key] for key in old if key not in ("counts","streams")):
                    raise ValueError("overlay changed prototype provenance")
                if set(old["counts"])!=set(new["counts"]) or any(old["counts"][key]!=new["counts"][key] for key in old["counts"] if key!="triangle"):
                    raise ValueError("overlay changed source vertex/corner/face roster")
                if set(old["streams"])!=set(new["streams"]): raise ValueError("overlay stream roster")
                for key,d in old["streams"].items():
                    replacement=new["streams"][key]
                    if replacement["path"]!=d["path"] or (d["path"] not in alternate and replacement!=d):
                        raise ValueError("overlay changed exact geometry stream")
            header=adjusted
        if header["schema"]!="magnolia-profile-stage-capture-v1": raise ValueError("stage")
        camera=header["camera"]
        width,height=camera["raster"]
        if camera["type"]!="ORTHO" or not (1<=width<=4096 and 1<=height<=4096):
            raise ValueError("the authored specimen requires a bounded orthographic camera")
        view = multiplication(inverse_rigid_view(camera["world_matrix"]),CI)
        clip = multiplication(numbers(camera["projection_matrix"],16),view)
        pack.fixed_view = {"clip":transposed(clip),"aspect":width/height,"height_css":168,"max_dpr":3}
        def read(desc):
            source=overlay if desc["path"] in alternate else archive
            info=source.getinfo(desc["path"])
            if info.file_size!=desc["bytes"] or info.file_size>64_000_000: raise ValueError("stream size")
            raw=source.read(info)
            if hashlib.sha256(raw).hexdigest()!=desc["sha256"]: raise ValueError("stream digest")
            return raw
        idx={}
        for mesh in header["prototype_table"]:
            def unpack(key,typ,size):
                raw=read(mesh["streams"][key])
                if len(raw)!=size*4: raise ValueError("stream count")
                return struct.unpack("<"+str(size)+typ,raw)
            v,c,t,f = (mesh["counts"][k] for k in ("vertex","corner","triangle","face"))
            xyz=unpack("xyz_f32","f",3*v); normal=unpack("corner_normal_f32","f",3*c)
            corner=unpack("corner_vertex_i32","i",c)
            tri=unpack("triangle_corner_i32","i",3*t)
            faces=unpack("triangle_face_i32","i",t)
            slots=unpack("face_material_i32","i",f)
            if min(corner)<0 or max(corner)>=v or min(faces)<0 or max(faces)>=f: raise ValueError("topology")
            # Exact co-located corners only, preserving split normals.
            vertices=[]; seen={}; remap=[]
            for n,p in enumerate(corner):
                combined=numbers(rotated(xyz[p*3:p*3+3])+rotated(normal[n*3:n*3+3]),6)
                q=seen.get(combined)
                if q is None: q=len(vertices); seen[combined]=q; vertices.append(combined)
                remap.append(q)
            groups=defaultdict(list)
            for i,face in enumerate(faces):
                corners=tri[3*i:3*i+3]
                if min(corners)<0 or max(corners)>=c: raise ValueError("corner")
                groups[slots[face]].extend(remap[k] for k in corners)
            idx[mesh["index"]] = pack.mesh(vertices,groups)
        rows=read(header["rows"])
        num_actors=0
        for line in rows.splitlines():
            actor=json.loads(line); mesh=idx[actor["mesh"]]
            matrix=multiplication(C,multiplication(numbers(actor["matrix_world"],16),CI))
            slots=actor["effective_slots"]
            fallback=actor["object"][0]
            material={key:rgb(slots[key][1][0] if 0<=key<len(slots) and slots[key][1] else fallback)
                      for key in pack.meshes[mesh][1]}
            pack.actor(mesh,matrix,material); num_actors+=1
        if lod is not None and pack.expanded!=lod["draw_triangle_count"]:
            raise ValueError("LOD triangle receipt did not match actual draws")
        detail={"format":header["schema"],"file":path.name,"scene":header["scene"],"frame":header["frame"],
                "source_sha256":header["source_sha256"],"actor_rows_sha256":header["rows"]["sha256"],
                "exact_actors":num_actors}
        if lod is not None:
            detail["presentation_lod"]=lod
            detail["overlay_sha256"]=hashlib.sha256(overlay_path.read_bytes()).hexdigest()
        return detail


if __name__=="__main__":
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("source",type=Path); args.add_argument("output",type=Path); args.add_argument("--label",required=True)
    args.add_argument("--overlay",type=Path,help="approved camera-bounded R10 triangle delta")
    a=args.parse_args()
    if not 1<=len(a.label)<=140: raise ValueError("label")
    pack=Pack()
    if a.source.suffix.lower()==".glb":
        if a.overlay: raise ValueError("GLB cannot take an R10 topology overlay")
        source=via_glb(a.source,pack)
    else:
        source=via_r10(a.source,pack,a.overlay)
    ready=pack.finish(a.label,source)
    a.output.write_text("window.anuxeveMagnoliaSpecimen="+json.dumps(ready,separators=(",",":"),allow_nan=False)+";\n")
    print(json.dumps(dict(source=source,meshes=len(ready["meshes"]),draws=len(ready["draws"]),
                          triangle_instances=ready["triangle_instances"],bytes=a.output.stat().st_size,
                          sha256=hashlib.sha256(a.output.read_bytes()).hexdigest(),bounds=ready["bounds"]),indent=2))
