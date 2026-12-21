"""Source-only author for the exact original f128–136 wood morph. No master load."""
import bpy
from array import array
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

BLENDER_SHA="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
MORPH="08e8b3059b29c30f889e957aeeeeaab9aa7110084f6a8fd218ff38339e423c21"
PAIR="1248ccb3e5842591d09518a22859941f47ad4fc0efa496799be67e4c1e95e03f"
PUB="e853bda26318757c1a1b2a1f5d6b35c76bc0f62c"
OUT="Maple-R11-Upper-Fork-f128-f136-Editable-Wood-Morph.blend"
IDS=["69992a4c7c551935773bc78c","21eb96442b45c2013317a22b","2a5dfea0f101c753481dac3d","2e31c1cfebe2b7ef5cd29819"]
PARENTS=[None,IDS[0],IDS[1],IDS[1]]
SCOPE="Detached f128–136 upper-fork wood trajectory; original authored LINEAR base-shape data only. No native scene, modifiers, surface-normal morph, evaluated junctions, foliage, camera, render, app, or whole tree."

def sha(b):return hashlib.sha256(b).hexdigest()
def f32(f):return struct.unpack("<f",struct.pack("<f",f))[0]
def j(x):return json.dumps(x,ensure_ascii=True,allow_nan=False,separators=(",",":"))
def axis(x):return x[0],-x[2],x[1]
def need(x,msg):
    if not x:raise ValueError(msg)

def input_glb(path,n,digest):
    p=Path(path);need(p.stat().st_size==n,"source size")
    raw=p.read_bytes()
    need(sha(raw)==digest,"source SHA")
    m,v,sz,h,t=struct.unpack_from("<4sIII4s",raw)
    need((m,v,sz,t)==(b"glTF",2,n,b"JSON"),"source GLB header")
    bsz,t=struct.unpack_from("<I4s",raw,20+h)
    need(t==b"BIN\0" and 28+h+bsz==n,"source GLB chunk")
    d=json.loads(raw[20:20+h]);b=memoryview(raw)[28+h:]
    def read(i,typ,fmt,count):
        a=d["accessors"][i];q=d["bufferViews"][a["bufferView"]]
        stride=struct.calcsize(fmt);o=a.get("byteOffset",0);start=q.get("byteOffset",0)+o
        need(a["type"]==typ and a["count"]==count and q["buffer"]==0 and
             a["componentType"]==(5123 if fmt=="<H" else 5126) and
             "sparse" not in a and q.get("byteStride",stride)==stride and
             0<=o<=q["byteLength"]-count*stride and 0<=start<=len(b)-count*stride,"accessor")
        return list(struct.iter_unpack(fmt,b[start:start+count*stride]))
    def geometry(i):
        node=d["nodes"][i];p,=d["meshes"][node["mesh"]]["primitives"]
        need(set(node)=={"name","mesh","extras"} and set(p["attributes"])=={"POSITION","NORMAL"},"mesh scope")
        v=read(p["attributes"]["POSITION"],"VEC3","<3f",192)
        t=[x[0] for x in read(p["indices"],"SCALAR","<H",1140)]
        need(all(math.isfinite(f) for row in v for f in row) and max(t)<192,"mesh domain")
        return node,p,v,t
    return d,read,geometry

def read_rows(morph,pair):
    d,r,g=input_glb(morph,52836,MORPH)
    q,_,gg=input_glb(pair,65544,PAIR)
    a,=d["animations"];sam,=a["samplers"]
    need(sam["interpolation"]=="LINEAR" and len(d["nodes"])==4 and d["asset"]["extras"]["authored_fps"]==18,"morph authority")
    need(a["channels"]==[{"sampler":0,"target":{"node":i,"path":"weights"}} for i in range(4)],"morph routes")
    need(r(sam["input"],"SCALAR","<f",2)==[(0.,),(f32(4/9),)] and
         r(sam["output"],"SCALAR","<f",2)==[(0.,),(1.,)],"morph clock")
    start,end=[s["nodes"] for s in q["scenes"]]
    need(len(start)==len(end)==4,"pair authority")
    rows=[]
    for i,oid in enumerate(IDS):
        n,p,x,t=g(i); u,_,x0,t0=gg(start[i]); v,_,x1,t1=gg(end[i])
        need(n["name"]==u["name"]==v["name"] and n["name"].endswith(oid) and
             n["extras"]["source_object"]==u["extras"]["source_object"]==v["extras"]["source_object"],"actor authority")
        need(x==x0 and t==t0==t1 and d["meshes"][n["mesh"]]["weights"]==[0.],"mesh authority")
        target,=p["targets"]
        need(set(target)=={"POSITION","NORMAL"},"source target channels")
        dv=r(target["POSITION"],"VEC3","<3f",192)
        need(dv==[tuple(f32(b-a) for a,b in zip(k0,k1)) for k0,k1 in zip(x0,x1)] and
             x1==[tuple(f32(a+b) for a,b in zip(k,z)) for k,z in zip(x,dv)],"source exact endpoints")
        rows.append((oid,n["name"],n["extras"]["source_object"],[axis(k) for k in x0],[axis(k) for k in x1],
                     [tuple(t[k:k+3]) for k in range(0,len(t),3)]))
    return rows

def neutralize(sc):
    sc.render.filepath="//"+"m"*1021
    need(sc.render.filepath=="//"+"m"*1021,"scene path capacity")
    sc.render.filepath="//"
    spaces={}
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=="FILE_BROWSER" and space.browse_mode=="FILES" and space.params is not None:
                    spaces[space.as_pointer()]=space
    need(len(spaces)==1,"file browser inventory")
    for s in spaces.values():
        fill=b"//"+b"m"*1087
        s.params.directory=fill
        need(s.params.directory==fill,"file browser capacity")
        s.params.directory=b"//"
        need(s.params.directory==b"//","neutral file browser")
    need(sc.render.filepath=="//","neutral scene path")
    prefs=bpy.context.preferences.filepaths
    prefs.save_version=0; prefs.file_preview_type="NONE";prefs.use_auto_save_temporary_files=False

def flatten_coords(data,v):
    a=array("f",[0.])*3*len(v)
    data.foreach_get("co",a)
    return a==array("f",(x for k in v for x in k))

def author(rows):
    need(bpy.app.version==(4,3,2) and bpy.app.background and not bpy.data.filepath and
         sha(Path(bpy.app.binary_path).read_bytes())==BLENDER_SHA,"pinned empty-session context")
    out=Path.cwd()/OUT;need(not out.exists() and not out.is_symlink(),"refuse overwrite")
    need(bpy.ops.wm.read_factory_settings(use_empty=True)=={"FINISHED"} and not bpy.data.objects and
         not bpy.data.libraries,"empty factory")
    sc=bpy.context.scene
    sc.name="Maple | Detached original upper fork f128–136"
    sc.world=None;sc.camera=None;sc.frame_start=128;sc.frame_end=136
    sc.render.fps=18;sc.render.fps_base=1.
    sc.unit_settings.system="METRIC"
    sc["source_scope"]=SCOPE;sc["source_morph_sha256"]=MORPH
    sc["source_morph_commit"]=PUB;sc["exact_clock"]="f128 to f136 at 18 fps; duration 4/9 s"
    group=bpy.data.collections.new("Maple | Four original upper-fork shafts")
    sc.collection.children.link(group)
    mat=bpy.data.materials.new("Neutral wood surfaces")
    mat.diffuse_color=(.34,.25,.17,1.);mat.roughness=.9;mat.metallic=0.
    for i,(oid,name,orig,va,vb,faces) in enumerate(rows):
        mesh=bpy.data.meshes.new("Wood "+oid)
        mesh.from_pydata(va,[],faces,shade_flat=True)
        mesh.materials.append(mat)
        o=bpy.data.objects.new(name,mesh);group.objects.link(o)
        o["source_organ_id"]=oid;o["source_object"]=orig
        o["included_parent_organ_id"]=PARENTS[i] or ""
        b=o.shape_key_add(name="Original open f128",from_mix=False)
        k=o.shape_key_add(name="Original open f136",from_mix=False)
        for pp,p in zip(k.data,vb):pp.co=p
        need(flatten_coords(mesh.vertices,va) and flatten_coords(b.data,va) and flatten_coords(k.data,vb),
             "editable geometry preservation")
        need(all(tuple(f.vertices)==want and not f.use_smooth for f,want in zip(mesh.polygons,faces)) and
             len(mesh.polygons)==380 and o.name==name and o.parent is None and
             tuple(o.location)==(0.,0.,0.),"editable identity/topology")
        need(mesh.shape_keys.use_relative and k.relative_key==b,"relative morph")
        for f,w in [(128,0.),(136,1.)]:
            k.value=w
            need(k.keyframe_insert("value",frame=f),"shape key authoring")
        z,=mesh.shape_keys.animation_data.action.fcurves
        z.extrapolation="CONSTANT"
        for x in z.keyframe_points:x.interpolation="LINEAR"
        need(z.data_path==k.path_from_id("value") and
             [tuple(q.co) for q in z.keyframe_points]==[(128.,0.),(136.,1.)] and
             all(q.interpolation=="LINEAR" for q in z.keyframe_points),"authored curve")
    sc.frame_set(128)
    need(len(sc.objects)==4 and len(bpy.data.actions)==4 and not bpy.data.libraries and not bpy.data.texts,"editable scope")
    neutralize(sc)
    need(bpy.ops.wm.save_as_mainfile(filepath=OUT,check_existing=False,compress=True,relative_remap=False,copy=True)=={"FINISHED"}
         and out.is_file() and 0<out.stat().st_size<2_000_000,"saved derivative")
    return {"scope":SCOPE,"source_morph_commit":PUB,"source_morph_sha256":MORPH,"source_pair_sha256":PAIR,
            "blend_sha256":sha(out.read_bytes()),"blend_bytes":out.stat().st_size,"fps":18,"frames":[128,136],
            "duration_s_rational":"4/9","meshes":4,"vertices":768,"triangles":1520,
            "relative_shape_key_curves_linear":4,"cold_reopened":False,"rendered":False}

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    need(len(args)==2,"two exact input GLBs required")
    print("MAPLE_EDITABLE_MORPH_RECEIPT "+j(author(read_rows(*args))),flush=True)
