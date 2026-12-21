"""One-shot editable detached Maple slot01 pair with exact native role indices."""
import bpy
from array import array
import hashlib,json,math,struct,sys
from pathlib import Path

BLENDER="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
GLB="1be5bab7b8e5949d579116287055ae38047af8908939d0c260e0115cf51be2c8"
RECIPE="d2591599b5392f11d9bb06af2ee5fa8e80ff0f68b751c1a4ab95b2e82b9320b6"
OUT="Maple-R11-Slot01-Detached-Live-Dry-Editable.blend"
SCOPE="Exact detached live/dry source geometry, original per-face material roles and stored viewport swatches only. No native material shader, scene lighting, mounted leaf, timing, rendered appearance, or app."
def sha(b):return hashlib.sha256(b).hexdigest()
def j(x):return json.dumps(x,separators=(",",":"),ensure_ascii=True,allow_nan=False)
def need(x,msg):
    if not x:raise ValueError(msg)
def source(glb,recipe):
    a=Path(glb).read_bytes();b=Path(recipe).read_bytes()
    need(len(a)==51720 and sha(a)==GLB and len(b)==9582 and sha(b)==RECIPE,"pinned sources")
    r=json.loads(b)
    m,v,size,n,t=struct.unpack_from("<4sIII4s",a)
    need((m,v,size,t)==(b"glTF",2,len(a),b"JSON"),"source GLB")
    ll,lt=struct.unpack_from("<I4s",a,20+n)
    need(lt==b"BIN\0" and 28+n+ll==len(a),"source chunks")
    d=json.loads(a[20:20+n]);raw=memoryview(a)[28+n:]
    def acc(i,fmt,t,component,n):
        q=d["accessors"][i];v=d["bufferViews"][q["bufferView"]]
        w=struct.calcsize(fmt);b0=q.get("byteOffset",0);off=v.get("byteOffset",0)+b0
        need(q["type"]==t and q["componentType"]==component and q["count"]==n and v["buffer"]==0
             and "sparse" not in q and v.get("byteStride",w)==w and 0<=b0<=v["byteLength"]-w*n
             and 0<=off<=len(raw)-w*n,"source accessor")
        return list(struct.iter_unpack(fmt,raw[off:off+w*n]))
    roles=[slot for slot,n in r["shared_portable_triangle_slot_runs_slot_count"] for _ in range(n)]
    need(len(roles)==1139 and [roles.count(i) for i in range(3)]==[945,96,98],"native face role order")
    need([s["nodes"] for s in d["scenes"]]==[[0],[1]],"two detached specimens")
    rows=[]
    for i,p in enumerate(r["prototypes"]):
        node=d["nodes"][i]
        need(set(node)=={"name","mesh","extras"} and p["portable_node"]==i and p["source"]==node["name"],"source identity")
        pp,=d["meshes"][node["mesh"]]["primitives"];at=pp["attributes"]
        need(pp["mode"]==4 and set(at)=={"POSITION","NORMAL","_PALMATE_RAY"},"source geometry")
        xyz=[(x,-z,y) for x,y,z in acc(at["POSITION"],"<3f","VEC3",5126,694)]
        v=[x[0] for x in acc(pp["indices"],"<H","SCALAR",5123,3417)]
        faces=[tuple(v[i:i+3]) for i in range(0,len(v),3)]
        ray=[x[0] for x in acc(at["_PALMATE_RAY"],"<f","SCALAR",5126,694)]
        need(all(math.isfinite(c) for p in xyz for c in p) and max(v)<694,"source data domain")
        rows.append((node["name"],node["extras"],p["native_slots"],xyz,faces,ray))
    need(len(rows)==2 and rows[0][4]==rows[1][4] and rows[0][5]==rows[1][5],"matched source topology")
    swatches={m["original_material"]:m["saved_viewport_rgba"] for m in r["material_graph_dependency_evidence"]}
    need(len(swatches)==5 and set(swatches)=={m for a in rows for m in a[2]},"native display swatches")
    return rows,roles,swatches
def neutralize(sc):
    sc.render.filepath="//"+"m"*1021
    need(sc.render.filepath=="//"+"m"*1021,"scene path capacity")
    sc.render.filepath="//"
    spaces={}
    for screen in bpy.data.screens:
        for area in screen.areas:
            for sp in area.spaces:
                if sp.type=="FILE_BROWSER" and sp.browse_mode=="FILES" and sp.params is not None:
                    spaces[sp.as_pointer()]=sp
                if sp.type=="VIEW_3D":
                    sp.shading.color_type="MATERIAL"
    need(len(spaces)==1,"file browser inventory")
    for sp in spaces.values():
        fill=b"//"+b"m"*1087
        sp.params.directory=fill;need(sp.params.directory==fill,"file browser capacity")
        sp.params.directory=b"//";need(sp.params.directory==b"//","neutral file browser")
    prefs=bpy.context.preferences.filepaths
    prefs.save_version=0;prefs.file_preview_type="NONE";prefs.use_auto_save_temporary_files=False

def author(rows,roles,swatches):
    need(bpy.app.version==(4,3,2) and bpy.app.background and not bpy.data.filepath and
         sha(Path(bpy.app.binary_path).read_bytes())==BLENDER,"pinned runtime")
    out=Path.cwd()/OUT
    need(not out.exists() and not out.is_symlink(),"refuse overwrite")
    need(bpy.ops.wm.read_factory_settings(use_empty=True)=={"FINISHED"} and not bpy.data.objects and not bpy.data.libraries,
         "empty factory context")
    sc=bpy.context.scene;sc.name="Maple Slot01 | detached | viewport swatches only"
    sc.world=None;sc.camera=None
    sc["source_scope"]=SCOPE;sc["source_glb_sha256"]=GLB;sc["source_recipe_sha256"]=RECIPE
    sc["source_pose_note"]="Live main f2897; dry Windrow fold_pose 2612 is metadata only. No matching instance claim."
    material={}
    for name,rgba in swatches.items():
        m=bpy.data.materials.new(name)
        m.use_nodes=False;m.diffuse_color=rgba;m.use_backface_culling=False
        m["original_material_name"]=name;m["source_display_only"]=True
        need(m.name==name and tuple(m.diffuse_color)==tuple(rgba),"original named viewport swatch")
        material[name]=m
    groups=[]
    for i,(name,meta,slots,xyz,faces,ray) in enumerate(rows):
        coll=bpy.data.collections.new(("Live prototype" if i==0 else "Dry prototype")+" | exact detached local pose")
        sc.collection.children.link(coll);groups.append(coll)
        mesh=bpy.data.meshes.new("Slot01 live surface" if i==0 else "Slot01 dry surface")
        mesh.from_pydata(xyz,[],faces,shade_flat=True)
        o=bpy.data.objects.new(name,mesh);coll.objects.link(o)
        o["portable_source_node"]=i;o["original_prototype_json"]=j(meta)
        o["source_slots_json"]=j(slots)
        need(o.name==name and o.parent is None and tuple(o.location)==(0.,0.,0.),"editable detached identity")
        for slot in slots:mesh.materials.append(material[slot])
        for poly,r in zip(mesh.polygons,roles):poly.material_index=r
        vv=array("f",[0.])*2082;mesh.vertices.foreach_get("co",vv)
        need(vv==array("f",(c for p in xyz for c in p)),"exact positions")
        need(len(mesh.polygons)==1139 and all(tuple(p.vertices)==f and p.material_index==s and not p.use_smooth
             for p,f,s in zip(mesh.polygons,faces,roles)),"exact topology and face material")
        attr=mesh.attributes.new(name="palmate_ray",type="FLOAT",domain="POINT")
        attr.data.foreach_set("value",array("f",ray))
        chk=array("f",[0.])*694;attr.data.foreach_get("value",chk)
        need(chk==array("f",ray),"original palmate ray")
    live=sc.view_layers[0];live.name="Live | viewport swatches only"
    dry=sc.view_layers.new("Dry | viewport swatches only")
    live.layer_collection.children[groups[1].name].exclude=True
    dry.layer_collection.children[groups[0].name].exclude=True
    need(len(sc.objects)==2 and len(bpy.data.materials)==5 and not bpy.data.lights and not bpy.data.actions,"distinct study boundary")
    neutralize(sc)
    need(bpy.ops.wm.save_as_mainfile(filepath=OUT,check_existing=False,compress=True,relative_remap=False,copy=True)=={"FINISHED"}
         and out.is_file() and 0<out.stat().st_size<2_000_000,"bounded save")
    return {"scope":SCOPE,"source_glb_sha256":GLB,"source_recipe_sha256":RECIPE,
            "blend_bytes":out.stat().st_size,"blend_sha256":sha(out.read_bytes()),"meshes":2,
            "viewport_swatches_only":True,"distinct_original_roles":5,"triangles_per_material_slot_each_pose":[945,96,98],
            "vertices_per_pose":694,"triangles_per_pose":1139,"cold_reopened":False,"rendered":False}

if __name__=="__main__":
    args=sys.argv[sys.argv.index("--")+1:]
    need(len(args)==2,"two exact input files")
    print("MAPLE_SLOT01_RECEIPT "+j(author(*source(*args))),flush=True)
