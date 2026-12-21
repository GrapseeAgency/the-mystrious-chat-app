"""Clean-room editable rank5344 donor study from the two published portable sources."""
import argparse
from array import array
import hashlib
import json
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Quaternion, Vector

OBJ_SHA="1eaa5e5dafe72f0ea710a137c0ead1017182fb0e089f4d941f612bc3caf19311"
CLOCK_SHA="379ad93f88ebb73d82696b7a4f40256485f79c44ef0821d02ce37b574f1c5413"
N=343
ACTION="Key.1052Action"
DONOR="Blade flex 01.25.5344 | original tissue"
MESH="Young lamina / trunk-0-0-0-0:n0-leaf"
SCENE="Rank 5344 | Original donor clip"
SHAPES=("Summer spread","Opening blade","Drying margins")
RAW={"Opening blade":"cf7e1b08324145667aba57e6d06885902d82fa3d98e49977b04dfa93aaea081d",
     "Summer spread":"027ac61c754b895d057e17ba383ade5b9a87ab285d8a4855314ba94f0190ec09",
     "Drying margins":"ba632627db639f4fe93ad8fcd7c1e81907fa9b8cf14a40b53c31f26aa115fa3a"}
FILES={"Orchard5344_Opening_Blade":("Opening blade",-.25),
       "Orchard5344_Summer_Spread":("Summer spread",0.),
       "Orchard5344_Drying_Margins":("Drying margins",.25)}
FRAMES=[9635.,9665.599609375,9690.599609375,9822.5,9845.5]
WEIGHTS=[[1.,0.],[1.,0.],[0.,0.],[0.,0.],[0.,1.]]
SLOTS=("Blade 10 • chlorophyll to ochre","Midrib • pale sap","Petioles • olive")
SLOT_MAP=(0,)*72+(1,)*17+(2,)*122
SLOT_MAP_SHA="c2073de02b31e19b62580f9ff1926ceab5f996aa444017262fe5ad95fab5dca6"
CORNERS="2b42a918703d3f0dda6ac1708650e38cd17a353e3eb15115019bb69a2d485911"
OFFSETS="7ad6ddec017f90ef95e4ddb544c19e13b1f3c7f6323257b19fa2637003935a59"
SOURCE_SHA="9f25761bc645c631be460fcfbd079863273f24b2512f6dea591a36654ef557b7"

def need(ok,statement):
    if not ok:
        raise ValueError(statement)
def sha(b): return hashlib.sha256(b).hexdigest()

def source(obj_path,clock_path):
    obj,clock=obj_path.read_bytes(),clock_path.read_bytes()
    need(sha(obj)==OBJ_SHA and sha(clock)==CLOCK_SHA,"exact published inputs")
    gl=json.loads(clock); e=gl["extras"]
    need(e["donor"]==DONOR and e["key_action"]==ACTION and e["raw_shape_key_sha256"]==RAW
         and e["source_sha256"]==SOURCE_SHA and e["sourceFps"]==30 and e["sourceFrames"]==FRAMES
         and e["sourceWeightsOpeningThenDrying"]==WEIGHTS and e["routingGateFrameExclusive"]==[9669.5,9837.5]
         and all(s["interpolation"]=="LINEAR" for s in gl["animations"][0]["samplers"]),
         "exact saved source donor timing")
    groups={}; current=None
    for line in obj.decode("utf-8").splitlines():
        if not line or line.startswith("#"): continue
        op,*tok=line.split()
        if op=="o":
            alias,=tok
            need(alias in FILES and alias not in groups,"source OBJ endpoint")
            current=([],[])
            groups[alias]=current
        elif op=="v":
            need(current is not None and len(tok)==3,"source point format")
            current[0].append(tuple(map(float,tok)))
        elif op=="f":
            need(current is not None and len(tok)>=3,"source n-gon format")
            current[1].append(tuple(i-1 for i in map(int,tok)))
        else:
            raise ValueError("unexpected token in original portable OBJ")
    need(list(groups)==list(FILES),"original endpoint sequence")
    xyz={}; faces=None
    for index,(alias,(v,f)) in enumerate(groups.items()):
        name,delta=FILES[alias]
        b=b"".join(struct.pack("<3f",x,y-delta,z) for x,y,z in v)
        need(len(v)==N and sha(b)==RAW[name],"reverse offset did not recover exact original shape")
        xyz[name]=b
        ff=[tuple(i-N*index for i in p) for p in f]
        need(len(ff)==211 and all(v>=0 and v<N for p in ff for v in p),"local topology ranges")
        if faces is None: faces=ff
        else: need(ff==faces,"shape-key topology mismatch")
    flattened=[i for p in faces for i in p]
    offsets=[0]
    for p in faces: offsets.append(offsets[-1]+len(p))
    need(sha(struct.pack("<"+"i"*len(flattened),*flattened))==CORNERS
         and sha(struct.pack("<"+"i"*len(offsets),*offsets))==OFFSETS,"original polygon buffers")
    need(sha(struct.pack("<211i",*SLOT_MAP))==SLOT_MAP_SHA,"actual saved material assignment")
    return xyz,faces

def verify(xyz,faces):
    need(sys.byteorder=="little" and array("f").itemsize==4,"exact native float32 platform")
    need(list(bpy.data.scenes.keys())==[SCENE] and not bpy.data.images and not bpy.data.libraries and not bpy.data.texts,
         "one donor-only scene, no external or script IDs")
    s=bpy.data.scenes[SCENE]
    o,=s.objects
    m=o.data
    keys=m.shape_keys
    need(o.name==DONOR and m.name==MESH and keys.name=="Key.1052" and o.parent is None
         and len(o.modifiers)==0 and s.camera is None and s.render.fps==30 and s.render.fps_base==1.,
         "native donor identity or scope")
    need(tuple(k.name for k in keys.key_blocks)==SHAPES and keys.use_relative,"natively editable original shape labels")
    for k in keys.key_blocks:
        data=array("f",[0.])*N*3
        k.data.foreach_get("co",data)
        need(data.tobytes()==xyz[k.name] and k.relative_key==keys.key_blocks[0]
             and not k.vertex_group and not k.mute,"exact original shape coordinates or flags")
    base=array("f",[0.])*N*3
    m.vertices.foreach_get("co",base)
    need(base.tobytes()==xyz[SHAPES[0]] and [tuple(p.vertices) for p in m.polygons]==faces,"exact base and n-gons")
    need(tuple(p.material_index for p in m.polygons)==SLOT_MAP and len(m.materials)==len(SLOTS)
         and all(q.get("original_material_id")==n and not q.use_nodes and
                 q.get("scope")=="Neutral slot stand-in; no original shader closure." for q,n in zip(m.materials,SLOTS)),
         "archived material slot designations with neutral placeholders")
    ad=keys.animation_data; act=ad.action
    need(act.name==ACTION and not ad.drivers and not ad.nla_tracks and len(act.fcurves)==2
         and len(bpy.data.actions)==1,"one detached donor-owned action")
    for i,n in enumerate(SHAPES[1:]):
        c=act.fcurves.find(f'key_blocks["{n}"].value',index=0)
        need(c is not None and not c.modifiers and c.extrapolation=="CONSTANT" and
             all(k.interpolation=="LINEAR" for k in c.keyframe_points)
             and [(float(k.co[0]),float(k.co[1])) for k in c.keyframe_points]==[(f,w[i]) for f,w in zip(FRAMES,WEIGHTS)],
             "source-frame LINEAR knot identity")
    return {"scene":SCENE,"vertices_exact":N,"faces_exact":len(faces),"source_key":keys.name,
            "source_action":ACTION,"shape_arrays_exact":True,"original_source_frames":FRAMES,
            "material_ancestry_faces_exact":True,"original_shaders_included":False,"orchard_placement":False}

def build(xyz,faces,dest):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.name=SCENE
    s["scope"]="Detached donor only; not on-tree or date visibility. No original shader closure."
    s["source_clock_scope"]="Only authored five-knot donor clip, not routing/visibility."
    s["original_routing_gate_frame_exclusive"]=(9669.5,9837.5)
    s.render.fps=30
    s.render.fps_base=1.
    s.frame_start=9635
    s.frame_end=9846
    m=bpy.data.meshes.new(MESH)
    m.from_pydata(list(struct.iter_unpack("<3f",xyz[SHAPES[0]])),[],faces)
    m.update(calc_edges=True)
    o=bpy.data.objects.new(DONOR,m)
    s.collection.objects.link(o)
    for i,n in enumerate(SLOTS):
        p=bpy.data.materials.new(f"Neutral slot {i} | {n}")
        p["original_material_id"]=n
        p["scope"]="Neutral slot stand-in; no original shader closure."
        p.diffuse_color=(.58,.58,.58,1.)
        m.materials.append(p)
    for p,i in zip(m.polygons,SLOT_MAP): p.material_index=i
    for n in SHAPES:
        q=o.shape_key_add(name=n,from_mix=False)
        data=array("f");data.frombytes(xyz[n]);q.data.foreach_set("co",data)
    keys=m.shape_keys
    keys.name="Key.1052"
    keys.use_relative=True
    a=bpy.data.actions.new(ACTION)
    for i,n in enumerate(SHAPES[1:]):
        c=a.fcurves.new(f'key_blocks["{n}"].value',index=0)
        c.extrapolation="CONSTANT"
        for f,w in zip(FRAMES,WEIGHTS):
            q=c.keyframe_points.insert(f,w[i])
            q.interpolation="LINEAR"
        c.update()
    keys.animation_data_create().action=a
    s.frame_set(9635)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                sp=area.spaces.active
                sp.region_3d.view_location=Vector((.09,0.,0.))
                sp.region_3d.view_distance=.29
                sp.region_3d.view_rotation=Quaternion((1.,0.,0.,0.))
                sp.region_3d.view_perspective="ORTHO"
                sp.overlay.show_floor=False
                sp.overlay.show_axis_x=False
                sp.overlay.show_axis_y=False
    proof=verify(xyz,faces)
    neutralize_path_metadata()
    need(bpy.ops.wm.save_as_mainfile(filepath=str(dest),check_existing=False,
                                     compress=True,relative_remap=False,copy=True)=={"FINISHED"},"save only new candidate")
    return proof
def neutralize_path_metadata():
    # Fill the supported full RNA capacity with benign bytes before assigning
    # the neutral relative value, so C strings cannot retain a private NUL tail.
    for sc in bpy.data.scenes:
        render_fill = "//"+"m"*1021
        sc.render.filepath=render_fill
        need(sc.render.filepath==render_fill,"render filepath capacity changed")
        sc.render.filepath="//"
        need(sc.render.filepath=="//","render filepath not neutral")
    file_spaces={}
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=="FILE_BROWSER" and space.browse_mode=="FILES" and space.params is not None:
                    file_spaces[space.as_pointer()]=space
    need(len(file_spaces)==1,"unexpected factory file-browser inventory")
    for space in file_spaces.values():
        directory_fill=b"//"+b"m"*1087
        space.params.directory=directory_fill
        need(space.params.directory==directory_fill,"file-browser directory capacity changed")
        space.params.directory=b"//"
        need(space.params.directory==b"//","file-browser directory not neutral")
    # Avoid inherited metadata in the file browser thumbnail or any prior-save backup.
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type="NONE"
    bpy.context.preferences.filepaths.use_auto_save_temporary_files=False


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("build","verify"))
    p.add_argument("published_original_endpoints",type=Path)
    p.add_argument("published_original_clock",type=Path)
    p.add_argument("candidate",type=Path)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    need(tuple(bpy.app.version)==(4,3,2),"signed author runtime version")
    xyz,faces=source(a.published_original_endpoints,a.published_original_clock)
    if a.mode=="build":
        need(not a.candidate.exists() and a.candidate.suffix==".blend","never overwrite an asset")
        proof=build(xyz,faces,a.candidate)
    else:
        need(Path(bpy.data.filepath).resolve()==a.candidate.resolve(),"cold-open new candidate only")
        proof=verify(xyz,faces)
        need(bpy.context.scene.render.filepath=="//","neutral render path after reopen")
    print("MAGNOLIA_RANK5344_EDITABLE "+json.dumps({"mode":a.mode,**proof},ensure_ascii=False,sort_keys=True))
