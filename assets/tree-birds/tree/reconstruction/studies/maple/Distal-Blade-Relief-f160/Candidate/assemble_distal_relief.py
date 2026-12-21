"""Opt-in assembly of an artist variant; never edits or overwrites inputs."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import struct
from tempfile import NamedTemporaryFile

import numpy as np

SOURCE="e8c212d77c370a6b2cd89782438cc9ac79ce55b9a709e8d78392dfd2a18d1bc7"
DELTA="4f7823311ea9a60898c2f0a3139b3c4ec86bc18a59b5b628692bcc5a5a2178bf"
ACTORS=(
    ("Where the Wing Fell | True leaf 04","Leaf · seven lobes · 18",9,10,1540),
    ("Where the Wing Fell | True leaf 05","Leaf · seven lobes · 02",25,26,1707),
)

def digest(raw):
    return sha256(raw).hexdigest()

def need(ok):
    if not ok:
        raise ValueError("input pin, source identity, or protected-channel gate failed")

def assemble(raw,delta):
    need(len(raw)==1361912 and digest(raw)==SOURCE)
    need(len(delta)==31768 and digest(delta)==DELTA)
    sig,src,actors,nverts=struct.unpack_from("<8s32sII",delta)
    need((sig,src.hex(),actors,nverts)==(b"MRLZ01\0\0",SOURCE,2,3965))
    magic,ver,n,jlen,jtype=struct.unpack_from("<4sIII4s",raw)
    need((magic,ver,n,jtype)==(b"glTF",2,len(raw),b"JSON"))
    d=json.loads(raw[20:20+jlen])
    blen,btype=struct.unpack_from("<I4s",raw,20+jlen)
    base=raw[28+jlen:]
    need((blen,btype)==(len(base),b"BIN\0") and len(d["buffers"])==1 and "uri" not in d["buffers"][0])
    changed=bytearray(base)
    allowed=[]
    mutable_accessors={pi for _,_,p,n,_ in ACTORS for pi in (p,n)}

    def packed(j,ct,ty):
        a=d["accessors"][j]
        bv=d["bufferViews"][a["bufferView"]]
        need(a["componentType"]==ct and a["type"]==ty
             and bv["buffer"]==0 and "byteStride" not in bv
             and "sparse" not in a and not a.get("normalized",False))
        dt={5123:np.dtype("<u2"),5126:np.dtype("<f4")}[ct]
        k={"SCALAR":1,"VEC3":3}[ty]
        at=bv.get("byteOffset",0)+a.get("byteOffset",0)
        count=a["count"]*k
        end=at+count*dt.itemsize
        need(at>=0 and end<=len(base) and end<=bv.get("byteOffset",0)+bv["byteLength"])
        return np.frombuffer(base,dtype=dt,count=count,offset=at).reshape(-1,k),at,end

    for slot,(label,variant,pi,ni,expected) in enumerate(ACTORS):
        node,=(o for o in d["nodes"] if o["name"]==label)
        meta=node["extras"]
        need(meta["inherited_variant"]==variant)
        primitives=d["meshes"][node["mesh"]]["primitives"]
        need([p["material"] for p in primitives]==[1,2,3])
        need(all(p["attributes"]["POSITION"]==pi and p["attributes"]["NORMAL"]==ni
                 and p.get("mode",4)==4 for p in primitives))
        xyz,a,b=packed(pi,5126,"VEC3")
        old_norm,c,e=packed(ni,5126,"VEC3")
        need(xyz.shape==old_norm.shape==(nverts,3))
        zs=np.frombuffer(delta,dtype="<f4",count=nverts,offset=48+4*nverts*slot)
        edits=zs!=0
        need(np.isfinite(zs).all() and int(edits.sum())==expected)
        pieces=[packed(p["indices"],5123,"SCALAR")[0].reshape(-1,3) for p in primitives]
        need([len(p) for p in pieces]==[294,6624,88] and max(int(p.max()) for p in pieces)<nverts)
        need(not edits[pieces[0]].any() and not edits[pieces[2]].any())
        need(np.isin(np.flatnonzero(edits),pieces[1]).all())
        T=np.asarray(meta["authored_f160_matrix"],dtype=np.float64)
        need(T.shape==(4,4) and np.isfinite(T).all() and np.array_equal(T[3],[0.,0.,0.,1.]))
        # Prototype +Z maps to authored Blender world, then to glTF (x,z,-y).
        direction=T[:3,2][[0,2,1]]*[1.,1.,-1.]
        new_xyz=xyz.copy()
        new_xyz[edits]=xyz[edits]+zs[edits,None]*direction
        need(new_xyz[~edits].tobytes()==xyz[~edits].tobytes())
        triangles=np.vstack(pieces)
        touching=np.any(edits[triangles],axis=1)
        normal_slots=np.unique(triangles[touching])
        q=new_xyz.astype(np.float64)[triangles]
        area_vectors=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
        need(np.isfinite(area_vectors).all() and (np.linalg.norm(area_vectors,axis=1)>0).all())
        sums=np.zeros((nverts,3),dtype=np.float64)
        for corner in range(3):
            np.add.at(sums,triangles[:,corner],area_vectors)
        s=sums[normal_slots]
        lengths=np.linalg.norm(s,axis=1)
        need((lengths>1e-16).all())
        new_norm=old_norm.copy()
        new_norm[normal_slots]=s/lengths[:,None]
        changed[a:b]=new_xyz.tobytes()
        changed[c:e]=new_norm.tobytes()
        allowed.extend(((a,b),(c,e)))
        d["accessors"][pi]["min"]=new_xyz.min(0).tolist()
        d["accessors"][pi]["max"]=new_xyz.max(0).tolist()

    for i,acc in enumerate(d["accessors"]):
        if i in mutable_accessors:
            continue
        view=d["bufferViews"][acc["bufferView"]]
        start=view.get("byteOffset",0)
        stop=start+view["byteLength"]
        need(all(stop<=a or b<=start for a,b in allowed))

    # All original buffer bytes outside the four precise leaf POSITION/NORMAL
    # spans remain identical, including every custom field, index, and wood byte.
    at=0
    for a,b in sorted(allowed):
        need(at<=a and changed[at:a]==base[at:a])
        at=b
    need(changed[at:]==base[at:] and len(changed)==len(base))
    d["asset"].setdefault("extras",{})["optionalArtistVariant"]={
        "study":"Maple f160 distal blade relief",
        "canonicalSourceSha256":SOURCE,"appliedSidecarSha256":DELTA,
        "claims":"geometry candidate only; no native evaluation, rendering, or renewed mounting proof",
    }
    j=json.dumps(d,ensure_ascii=False,separators=(",",":"),allow_nan=False).encode("utf-8")
    j+=b" "*((-len(j))%4)
    return (struct.pack("<4sII",b"glTF",2,28+len(j)+len(changed))+
            struct.pack("<I4s",len(j),b"JSON")+j+
            struct.pack("<I4s",len(changed),b"BIN\0")+changed)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--apply-optional-artist-variant",action="store_true")
    p.add_argument("--canonical",required=True,type=Path)
    p.add_argument("--delta",required=True,type=Path)
    p.add_argument("--new-output",required=True,type=Path)
    a=p.parse_args()
    if not a.apply_optional_artist_variant:
        p.error("explicit opt-in is required")
    source,sidecar=(x.resolve(strict=True) for x in (a.canonical,a.delta))
    out=a.new_output
    need(out.suffix==".glb" and out.parent.is_dir()
         and out.resolve() not in (source,sidecar) and not os.path.lexists(out))
    artifact=assemble(source.read_bytes(),sidecar.read_bytes())
    need(digest(source.read_bytes())==SOURCE and digest(sidecar.read_bytes())==DELTA)
    tmp=None
    try:
        with NamedTemporaryFile(dir=out.parent,prefix=".candidate-",delete=False) as f:
            tmp=Path(f.name)
            f.write(artifact)
            f.flush()
            os.fsync(f.fileno())
        # Exclusive link avoids destroying any concurrent destination or input.
        os.link(tmp,out)
    finally:
        if tmp is not None:
            tmp.unlink()
    print(f"{digest(artifact)}  {len(artifact)} bytes")

if __name__=="__main__":
    main()
