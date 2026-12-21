"""Create only portable cedar clones and their two original source-derived shader graphs."""
import collections, hashlib, importlib.util, json, math, os, struct, sys
from pathlib import Path
import bpy

GLB="d8c6724f261f56ef753c5298222eb9464b8823bb26dc243b106e75d8f5e4e1f6"
LEDGER="222e7d8e3ee4ec00507b9ade889e699826ec35f8f49cb01950de431f1e35575f"
CONTROLS="4af62a1890ab158d2fc2625ac192a4633b45d26922bd391e8e89018c22cfbfe4"
CAGE_AUTHOR="9780736134a01cf2cd5ac00c40344cdfc764b2940b4cd328d9a51de1c57c2978"
PATH_HELPER="efc1f42d391dd2686dd27736914bdffd1675cd13bbaec8107e15c0589a2f0003"
BLENDER="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
OUT="Wisteria-Mature-Cedar-Original-Shader-Graphs-On-Portable-Cages.blend"
SCOPE=("Two exact source-derived cedar graphs on 32 standalone portable cedar cages only. "
       "No vine, native cedar modifiers, evaluated texture-coordinate/material parity, original shader scene, render or app.")
def need(ok,msg):
    if not ok:raise ValueError(msg)
def file(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def take(p,sha):
    need(not p.is_symlink() and file(p)==sha,"wrong pinned source")
    return json.loads(p.read_bytes())
def mod(p,sha):
    need(not p.is_symlink() and file(p)==sha,"wrong pinned author helper")
    s=importlib.util.spec_from_file_location(p.stem,p);a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
    return a
def bits(v):return int.from_bytes(bytes.fromhex(v),"little")
def fbits(v):
    b=bytes.fromhex(v);q=struct.unpack(f"<{len(b)//4}f",b)
    return q[0] if len(q)==1 else q
def f32(x):return struct.unpack("<f",struct.pack("<f",x))[0]
def val(x):
    return tuple(x) if not isinstance(x,(str,int,float,bool)) else x
def exact(o,k,v):
    need(hasattr(o,k),"missing supported Blender RNA control "+k)
    current=val(getattr(o,k))
    if current!=v:setattr(o,k,v)
    need(val(getattr(o,k))==v,"Blender changed authored control "+k)
def sock(s,identifier):
    q=[o for o in s if o.identifier==identifier]
    need(len(q)==1,"saved socket unavailable or ambiguous: "+identifier)
    return q[0]
def controls(nodes,saved):
    # Exact enum values map to these labels in Blender v4.3.2 DNA_node_types.h,
    # DNA_texture_types.h and their RNA definitions; any different raw value aborts.
    raw=saved["nodes"]
    p=nodes["Principled BSDF"]; po=raw[p.bl_idname]
    need((bits(po["custom1"]),bits(po["custom2"]))==(4,4),"unmapped original Principled enum")
    exact(p,"distribution","MULTI_GGX");exact(p,"subsurface_method","RANDOM_WALK")
    b=nodes["Bump"]; invert=bits(raw[b.bl_idname]["custom1"])
    need(invert==0,"unmapped cedar Bump type")
    exact(b,"invert",False)
    t=nodes["Texture Coordinate"];need(bits(raw[t.bl_idname]["custom1"])==0 and t.object is None,"unknown texture coordinate owner")
    exact(t,"from_instancer",False)
    v=nodes["Vector Math"];need(bits(raw[v.bl_idname]["custom1"])==2,"unmapped vector operation")
    exact(v,"operation","MULTIPLY")
    o=nodes["Material Output"];old=raw[o.bl_idname]
    need(bits(old["custom1"])==0 and bits(old["flag"])&64,"unexpected material output state")
    exact(o,"target","ALL"); exact(o,"is_active_output",True)
    tex=nodes["Noise Texture"];fields=saved["noise_control_bits"]
    need({k:bits(b) for k,b in fields.items()}=={"dimensions":3,"type":1,"normalize":1},"unmapped noise control")
    exact(tex,"noise_dimensions","3D");exact(tex,"noise_type","FBM");exact(tex,"normalize",True)
    m=tex.texture_mapping; orig=saved["noise_mapping_bits"]
    need({k:bits(orig[k]) for k in ("flag","projx","projy","projz","mapping","type")}==
         {"flag":0,"projx":1,"projy":2,"projz":3,"mapping":0,"type":0}
         and fbits(orig["mat"])==tuple(float(k%5==0) for k in range(16)),"unsupported source texture map")
    for f,k in (("loc","translation"),("rot","rotation"),("size","scale"),("min","min"),("max","max")):exact(m,k,fbits(orig[f]))
    for k,v in (("mapping_x","X"),("mapping_y","Y"),("mapping_z","Z"),("mapping","FLAT"),("vector_type","POINT"),
                ("use_min",False),("use_max",False)):exact(m,k,v)
    # The archived unit mapping has no active clipping. Do not set an internal matrix cache directly.
    cm=saved["noise_legacy_color_mapping_bits"]; need(bits(cm["flag"])==0,"unsupported enabled legacy color map")
    cr=tex.color_mapping
    exact(cr,"use_color_ramp",False)
    for f,k in (("bright","brightness"),("contrast","contrast"),("saturation","saturation"),("blend_color","blend_color"),
                ("blend_factor","blend_factor")):exact(cr,k,fbits(cm[f]))
    need(bits(cm["blend_type"])==0,"unsupported legacy blend mode")
    exact(cr,"blend_type","MIX")
    for n in nodes.values():need(not n.mute,"muted source-derived graph")
def graph(role,j,bits_record):
    m=bpy.data.materials.new(role);m.use_nodes=True
    tr=m.node_tree;tr.nodes.clear();nodes={}
    for name,param in j["saved_nodes"].items():
        n=tr.nodes.new(param["type"]);n.name=name;n.label=name;nodes[name]=n
    controls(nodes,bits_record)
    ramp_data=j["saved_nodes"]["Color Ramp"]["saved_ramp"]
    need(ramp_data["enum_fields"]=={"ipotype":0,"ipotype_hue":0,"color_mode":0},"unmapped stored cedar ramp")
    ramp=nodes["Color Ramp"].color_ramp
    exact(ramp,"color_mode","RGB");exact(ramp,"interpolation","LINEAR");exact(ramp,"hue_interpolation","NEAR")
    rows=ramp_data["stops"];need(len(rows)==3 and len(ramp.elements)==2,"wrong cedar ramp topology")
    ramp.elements.new(rows[1]["pos"])
    for el,r in zip(ramp.elements,rows):
        exact(el,"position",r["pos"]);exact(el,"color",tuple(r[k] for k in ("r","g","b","a")))
    for n,config in j["saved_nodes"].items():
        for sid,entry in config["authored_defaults"].items():
            s=sock(nodes[n].inputs,sid)
            v=entry["stored_value"]
            if isinstance(v,list):v=tuple(v)
            elif s.type=="BOOLEAN":v=bool(v)
            exact(s,"default_value",v)
    links=[]
    for n1,s1,n2,s2,flag in j["saved_links_with_raw_flags"]:
        need(flag==2,"unsupported original link state")
        tr.links.new(sock(nodes[n1].outputs,s1),sock(nodes[n2].inputs,s2))
        links.append((n1,s1,n2,s2))
    actual={(k.from_node.name,k.from_socket.identifier,k.to_node.name,k.to_socket.identifier) for k in tr.links}
    need(len(tr.nodes)==len(tr.links)==7 and actual==set(links),"native rebuilt graph differs")
    for n,config in j["saved_nodes"].items():
        for sid,entry in config["authored_defaults"].items():
            s=sock(nodes[n].inputs,sid)
            need(s.is_linked==entry["connected"],"source socket binding differs")
    return m
def main():
    sys.dont_write_bytecode=True
    inputs=sys.argv[sys.argv.index("--")+1:]
    need(len(inputs)==5 and bpy.data.filepath=="" and len(bpy.data.scenes)==1 and not bpy.data.libraries
         and not Path(OUT).exists() and os.getcwd()==os.environ["HOME"],"fresh factory scratch only")
    need(bpy.app.version==(4,3,2) and file(Path(bpy.app.binary_path))==BLENDER,"wrong authenticated runtime")
    p,le,ctrl,c,h=map(Path,inputs);j=take(le,LEDGER);supp=take(ctrl,CONTROLS)
    maker=mod(c,CAGE_AUTHOR);hyg=mod(h,PATH_HELPER)
    disp,records=maker.grab(p,("cedar source",336104,GLB,35,"", (12924,25708)))
    roles=j["exact_saved_shader_controls"]; entries=j["original_mesh_material_bindings"]
    need(len(roles)==2 and len(entries)==32 and j["published_cage_glb_sha256"]==GLB and supp["exact_public_ledger_sha256"]==LEDGER,
         "wrong exact source closure")
    for item in list(bpy.data.objects):bpy.data.objects.remove(item,do_unlink=True)
    for item in list(bpy.data.collections):bpy.data.collections.remove(item,do_unlink=True)
    for group in (bpy.data.meshes,bpy.data.images,bpy.data.materials,bpy.data.lights,bpy.data.cameras,bpy.data.worlds):
        for item in list(group):group.remove(item,do_unlink=True)
    mat={r:graph(r,roles[r],supp["cedar_non_socket_original_le_bits"][r]) for r in roles}
    sc=bpy.context.scene;sc.world=None;sc.name="Fujidana · original cedar shader controls on cages";sc["Scope"]=SCOPE
    sc.unit_settings.system="METRIC"
    s=[]
    for name,meshname,loc,q,(vs,faces,i) in records:
        if name not in entries:continue
        row=entries[name];r=row["material"]
        need(r in mat and row["mesh_slot_index"]==0 and len(vs)==8 and len(faces)==12 and meshname.startswith(row["saved_mesh"])
             and disp[i]["name"].startswith(r),"portable cage does not match original source binding")
        mesh=bpy.data.meshes.new(row["saved_mesh"]);mesh.from_pydata(vs,[],faces);mesh.materials.append(mat[r]);mesh.update()
        o=bpy.data.objects.new(name,mesh);sc.collection.objects.link(o);o.location=loc;o.rotation_mode="QUATERNION";o.rotation_quaternion=q
        need(tuple(tuple(v.co) for v in mesh.vertices)==vs and tuple(tuple(p.vertices) for p in mesh.polygons)==faces
             and all(p.material_index==0 for p in mesh.polygons) and mesh.materials[0]==mat[r]
             and o.parent is None and not o.modifiers and math.dist(tuple(o.location),loc)<2e-7
             and math.dist(tuple(o.rotation_quaternion),q)<1e-7 and tuple(o.scale)==(1.,1.,1.),"native cedar clone changed")
        s.append(r)
    need(collections.Counter(s)==j["role_counts"] and len(bpy.data.objects)==len(bpy.data.meshes)==32 and not bpy.data.libraries
         and not bpy.data.images and not bpy.data.texts and not bpy.data.actions,"wrong selected cedar-only closure")
    hyg.configure_hygiene(sc)
    need(bpy.ops.wm.save_as_mainfile(filepath=OUT,check_existing=False,compress=False,relative_remap=False,copy=True)=={"FINISHED"}
         and 0<Path(OUT).stat().st_size<8_000_000,"editable shader output save failed")
    print("WISTERIA_CEDAR_SHADER_AUTHOR_RECEIPT",json.dumps(dict(asset=OUT,sha256=file(Path(OUT)),bytes=Path(OUT).stat().st_size,
          source_portable_sha256=GLB,ledger_sha256=LEDGER,controls_sha256=CONTROLS,scope=SCOPE,
          original_master_opened=False,rendered=False,cold_reopened=False,role_counts=dict(collections.Counter(s))),ensure_ascii=False),flush=True)
if __name__=="__main__":main()
