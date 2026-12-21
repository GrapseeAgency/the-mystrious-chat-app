"""Artist variation for exact original f160 palmate *blade* positions; no Blender or rendering."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
import numpy as np

SOURCE="e8c212d77c370a6b2cd89782438cc9ac79ce55b9a709e8d78392dfd2a18d1bc7"
ORGANS=[("Where the Wing Fell | True leaf 04","Leaf · seven lobes · 18",.57,.054,-1),
        ("Where the Wing Fell | True leaf 05","Leaf · seven lobes · 02",.43,.045,1)]
def need(p):
    if not p: raise ValueError("pinned source or artist geometry gate failed")
def digest(b): return sha256(b).hexdigest()
def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3.-2.*t)

def run(file):
    raw=Path(file).read_bytes()
    need(len(raw)==1361912 and digest(raw)==SOURCE)
    magic,ver,size,n,j=struct.unpack_from("<4sIII4s",raw)
    need((magic,ver,size,j)==(b"glTF",2,len(raw),b"JSON"))
    doc=json.loads(raw[20:20+n])
    length,ty=struct.unpack_from("<I4s",raw,20+n)
    buf=raw[28+n:]
    need((length,ty)==(len(buf),b"BIN\0"))
    def arr(i,ct,tag):
        a=doc["accessors"][i]; v=doc["bufferViews"][a["bufferView"]]
        need(a["componentType"]==ct and a["type"]==tag and v.get("buffer")==0
             and "byteStride" not in v and "sparse" not in a)
        k={"VEC3":3,"SCALAR":1}[tag]
        return np.frombuffer(buf,dtype={5123:"<u2",5126:"<f4"}[ct],count=a["count"]*k,
                             offset=v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(-1,k)
    data=bytearray(b"MRLZ01\0\0"+bytes.fromhex(SOURCE)+struct.pack("<II",2,3965))
    rpt=[]
    for label,variant,start,amp,side in ORGANS:
        node,=(x for x in doc["nodes"] if x["name"]==label)
        ex=node["extras"];need(ex["inherited_variant"]==variant)
        p=doc["meshes"][node["mesh"]]["primitives"]
        need(len(p)==3 and [x["material"] for x in p]==[1,2,3])
        posid=p[0]["attributes"]["POSITION"]
        need(all(x["attributes"]["POSITION"]==posid for x in p))
        world=arr(posid,5126,"VEC3")
        tri=[arr(x["indices"],5123,"SCALAR").reshape(-1,3) for x in p]
        need(world.shape==(3965,3) and [len(x) for x in tri]==[294,6624,88])
        P=world.astype(float)[:,[0,2,1]]*[1,-1,1]
        M=np.array(ex["authored_f160_matrix"],float)
        need(M.shape==(4,4) and np.array_equal(M[3],[0.,0.,0.,1.]))
        v=np.round(np.linalg.solve(M[:3,:3],(P-M[:3,3]).T).T,7)
        pet_hair=np.unique(np.r_[tri[0].ravel(),tri[2].ravel()])
        # Guard all petiole and hair vertices plus the whole proximal blade band.
        need(float(v[pet_hair,1].max())+.11 < start)
        protected=(v[:,1]<=start);protected[pet_hair]=True
        tip=float(v[:,1].max())
        t=smooth((v[:,1]-start)/(tip-start))
        asym=0.88+0.12*np.clip(side*v[:,0]/.65,-1.,1.)
        z=np.asarray(-amp*t*asym,dtype="<f4")
        z[protected]=0
        changed=z!=0
        need(800<changed.sum()<3000 and np.all(np.isin(np.flatnonzero(changed),tri[1])))
        # Delta local prototype Z, mapped to canonical authored world then GLB axes.
        wdir=M[:3,2][[0,2,1]]*[1,1,-1]
        Q=world.copy();Q[changed]=world[changed]+z[changed,None]*wdir
        need(Q[protected].tobytes()==world[protected].tobytes())
        alltri=np.vstack(tri)
        def normals(a):
            f=a.astype(float)[alltri]
            return np.cross(f[:,1]-f[:,0],f[:,2]-f[:,0])
        N,T=normals(world),normals(Q)
        d1,d2=np.linalg.norm(N,axis=1),np.linalg.norm(T,axis=1)
        need(d1.min()>0 and d2.min()>0)
        ratio=d2/d1
        dot=np.sum(N*T,axis=1)/(d1*d2)
        maxmm=float(np.linalg.norm(Q.astype(float)-world,axis=1).max()*1000)
        need(2.<maxmm<5.25 and .88<ratio.min()<=ratio.max()<1.12 and dot.min()>.97)
        record={"actor":label,"source_variant":variant,"position_accessor":posid,
                "source_position_sha256":digest(world.tobytes()),"protected_vertices":int(protected.sum()),
                "changed_vertices":int(changed.sum()),"petiole_and_hair_vertices":len(pet_hair),
                "authored_matrix":M.tolist(),"local_blend_start_y":start,"local_amplitude_z":amp,
                "unchanged_index_sha256":[digest(t.tobytes()) for t in tri],
                "max_world_move_mm":round(maxmm,5),"triangle_area_ratio_range":[round(float(ratio.min()),8),round(float(ratio.max()),8)],
                "minimum_triangle_normal_dot":round(float(dot.min()),8)}
        rpt.append(record);data.extend(z.tobytes())
    packet=bytes(data)
    return packet,{"schema":"maple-f160-distal-lamina-artist-variant/1","source_glb_sha256":SOURCE,
                   "delta_sha256":digest(packet),"delta_bytes":len(packet),"actors":rpt}
if __name__=="__main__":
    delta,receipt=run(sys.argv[1])
    sys.stdout.buffer.write(delta)
    print(json.dumps(receipt,indent=2,sort_keys=True,allow_nan=False),file=sys.stderr)
