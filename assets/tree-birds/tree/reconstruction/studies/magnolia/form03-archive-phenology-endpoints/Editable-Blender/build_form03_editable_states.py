"""Two exact detached Form03 archive states, with nine separate editable tepal selections."""
import argparse
from array import array
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

OBJ="7d90653c5c7bead22eca45bb5570f08ea915ed826c5e7ca4d53179f2306d6402"
ANATOMY="8d973c5921d6ab330565828b7e9935536aec990a1ce765ddcd33dabef245bf85"
SEATS="e8a1b3373b2c80f21b000012bd989eef4cb06be5d5398a0ae52203168c906b1b"
CORNERS="169cf9d4ab19da628dc9f10132d788dcc903f9731c4e3004e1f630a017838a98"
OFFSETS="144ba6b4e629d9e41dd0e10bd1a808f01c2d5df81b9d1649f97cde208d701528"
N,F=1620,1518
FORM="Cup 03 • nine tepals"
MESH="Double tepals / trunk-0-0-2:n4-flower"
KEY="Key.1028"
STATES={
 "Cup03_Original_Tightly_Furled":("Tightly furled",-.125,"b3e0aecfce996bd5cc9ea98193fe09cb941ab88bf1dfab45a2042df8da2790d9"),
 "Cup03_Original_Open":("Open",.125,"19290f22d52e3df5cc7b2dcb19c74a48fce57d8ad61c006e750d03e620f3225f"),
}

def require(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def pint(path,pin):
    b=path.read_bytes();require(sha(b)==pin,"published original input hash");return b
def f32(v):return struct.pack("<3f",*v)
def ints(v):return struct.pack("<"+"i"*len(v),*v)

def extract(obj,anatomy,seats):
    a=json.loads(pint(anatomy,ANATOMY))
    s=json.loads(pint(seats,SEATS))
    require(s["anatomy_sha256"]==ANATOMY,"shared donor atlas provenance")
    c,=[c for c in a["candidates"] if c["candidate"]=="main:50/ledger-1200" and c["form"]==3]
    groups={};v=f=None
    for line in pint(obj,OBJ).decode().splitlines():
        if not line or line.startswith("#"):continue
        op,*val=line.split()
        if op=="o":
            name,=val
            require(name in STATES and name not in groups,"original endpoints only")
            v,f=[],[];groups[name]=(v,f)
        elif op=="v":
            require(v is not None and len(val)==3,"original point row")
            v.append(tuple(map(float,val)))
        elif op=="f":
            require(f is not None and len(val)>=3,"original face row")
            f.append(tuple(int(x)-1 for x in val))
        else:raise ValueError("unexpected original endpoint OBJ token")
    require(list(groups)==list(STATES),"exact original group order")
    poses={};faces=None
    for i,(n,(v,f)) in enumerate(groups.items()):
        name,offset,digest=STATES[n]
        xyz=b"".join(f32((x-offset,y,z)) for x,y,z in v)
        require(len(xyz)==N*12 and sha(xyz)==digest,"exact original source target bits after removing display layout")
        poses[name]=xyz
        fs=[tuple(j-i*N for j in e) for e in f]
        require(len(fs)==F and all(all(0<=v<N for v in e) for e in fs),"original local face range")
        if faces is None:faces=fs
        else:require(faces==fs,"original face order/winding changed between states")
    co=[i for f in faces for i in f];off=[0]
    for f in faces:off.append(off[-1]+len(f))
    require(sha(ints(co))==CORNERS and sha(ints(off))==OFFSETS,"original corners and polygon offsets")
    groups0=[];visited=set();adj=[set() for _ in range(N)]
    for f in faces:
        for x,y in zip(f,f[1:]+f[:1]):adj[x].add(y);adj[y].add(x)
    for x in range(N):
        if x in visited:continue
        todo=[x];vertices={x}
        while todo:
            for y in adj[todo.pop()]-vertices:
                todo.append(y);vertices.add(y)
        groups0.append(sorted(vertices));visited|=vertices
    require([len(g) for g in groups0]==[126]*9+[18,24]+[12]*37,"exact nine tepals, heart pair and 37 filament components")
    pid={v:i for i,g in enumerate(groups0) for v in g}
    fpart=[pid[f[0]] for f in faces]
    require(all(all(pid[v]==i for v in f) for i,f in zip(fpart,faces)),"face ownership is not independent by component")
    A,B=poses["Tightly furled"],poses["Open"]
    require(A[1134*12:]==B[1134*12:],"archived heart and filaments not frozen")
    require(len(c["tepals"])==9,"exact archived Form03 atlas")
    old=list(struct.iter_unpack("<3f",A));new=list(struct.iter_unpack("<3f",B));rows=[]
    for i,v in enumerate(groups0[:9]):
        tag=c["tepals"][i]; donor=f"Tepal 03.{i:02} • attached to ground"
        heel=s["donors"][donor]["vertices"]
        require(v==list(range(i*126,(i+1)*126)) and heel==[3,66]
                and tag["part"]==i and tag["atlas_row"]==27+i,"original tepal-to-archive identity")
        edge=[v[heel[0]],v[heel[1]]]
        m=lambda arr:[sum(arr[j][k] for j in edge)*.5 for k in range(3)]
        require(math.dist(m(new),tag["hinge_local"])<=2.1e-9,"open archive heel correspondence")
        owned=[j for j,rank in enumerate(fpart) if rank==i]
        distances=[math.dist(old[j],new[j]) for j in v]
        rows.append({"rank_zero_based":i,"source_donor":donor,"atlas_row":tag["atlas_row"],
                     "authored_whorl_zero_based":tag["authored_whorl_zero_based"],"first_source_vertex":v[0],
                     "source_vertex_count":len(v),"original_face_count":len(owned),
                     "original_face_ids_sha256":sha(ints(owned)),"archive_heel_vertex_ids":edge,
                     "furled_heel_midpoint_m":m(old),"open_heel_midpoint_m":m(new),
                     "furled_local_xyz_sha256":sha(A[v[0]*12:(v[-1]+1)*12]),
                     "open_local_xyz_sha256":sha(B[v[0]*12:(v[-1]+1)*12]),
                     "max_paired_endpoint_displacement_m":max(distances),
                     "changed_vertices":sum(A[j*12:(j+1)*12]!=B[j*12:(j+1)*12] for j in v)})
    require(sum(r["changed_vertices"] for r in rows)==1116,"only actual archived tepal morphology")
    proof={"schema":"magnolia.form03.detached-editable-state-source.v1","archive_object":FORM,
           "archive_mesh":MESH,"archive_key_id":KEY,"portable_obj_sha256":OBJ,
           "source_anatomy_sha256":ANATOMY,"source_seats_sha256":SEATS,"vertices_per_state":N,"polygons_per_state":F,
           "raw_source_xyz_sha256":{n:sha(b) for n,b in poses.items()},
           "source_corner_sha256":CORNERS,"source_offset_sha256":OFFSETS,
           "face_component_ids_sha256":sha(ints(fpart)), "point_component_ids_sha256":sha(ints([pid[i] for i in range(N)])),
           "component_sizes":[len(g) for g in groups0],"unchanged_heart_and_filament_vertices":486,
           "tracked_tepals":rows,"archive_state_clock":None,"orchard_world_placement":None,"orchard_visibility":None,
           "scope":"Frozen editable source geometries; the correspondence is not an interpolated motion trajectory."}
    return poses,faces,groups0,pid,fpart,proof

def path_hygiene(bpy):
    for scene in bpy.data.scenes:
        fill="//"+"m"*1021
        scene.render.filepath=fill
        require(scene.render.filepath==fill,"render path RNA capacity")
        scene.render.filepath="//"
        require(scene.render.filepath=="//","render path neutral")
    spaces={}
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=="FILE_BROWSER" and space.browse_mode=="FILES" and space.params is not None:
                    spaces[space.as_pointer()]=space
    require(len(spaces)==1,"file browser inventory")
    for x in spaces.values():
        fill=b"//"+b"m"*1087
        x.params.directory=fill
        require(x.params.directory==fill,"file browser path RNA capacity")
        x.params.directory=b"//"
        require(x.params.directory==b"//","file browser path neutral")
    p=bpy.context.preferences.filepaths
    p.save_version=0;p.file_preview_type="NONE";p.use_auto_save_temporary_files=False

def author(source,out):
    # Deliberately unreachable in the default, source-only invocation.
    import bpy
    from mathutils import Quaternion,Vector
    require(tuple(bpy.app.version)==(4,3,2) and sys.byteorder=="little" and not out.exists() and out.suffix==".blend",
            "exact author runtime and new detached destination only")
    poses,faces,groups,pid,fpart,proof=source
    bpy.ops.wm.read_factory_settings(use_empty=True)
    default=bpy.context.scene
    state_scenes=[]
    for i,(n,xyz) in enumerate(poses.items()):
        sn=f"Form03 | {n} archive"
        s=default if i==0 else bpy.data.scenes.new(sn)
        s.name=sn; s.unit_settings.system="METRIC"
        s["scope"]="Untouched isolated archived Form03 pose. No animation, timing, mount or original shader."
        s["source_key_id"]=KEY;s["source_key_target"]=n;s["source_xyz_sha256"]=sha(xyz)
        m=bpy.data.meshes.new(f"Form03 | {n} | Original surface")
        m.from_pydata(list(struct.iter_unpack("<3f",xyz)),[],faces);m.update(calc_edges=True)
        o=bpy.data.objects.new(f"Form03 | {n} | {FORM}",m);s.collection.objects.link(o)
        o["archive_object"]=FORM;o["archive_mesh"]=MESH
        ids0=[pid[j] for j in range(N)]
        for attr,domain,values in (("Archive component ID","POINT",ids0),("Archive face component ID","FACE",fpart),
                                   ("Archive point order","POINT",list(range(N)))):
            m.attributes.new(attr,"INT",domain)
            values=array("i",values)
            m.attributes[attr].data.foreach_set("value",values)
            check=array("i",[0])*len(values)
            m.attributes[attr].data.foreach_get("value",check)
            require(values==check,"exact detachable per-component tag buffer")
        for j,v in enumerate(groups):
            name=f"Tepal {j:02} | atlas {27+j}" if j<9 else (f"Heart component {j-9}" if j<11 else f"Filament {j-11:02}")
            vg=o.vertex_groups.new(name=name);vg.add(v,1.0,"REPLACE")
        native=array("f",[0.])*(3*N)
        m.vertices.foreach_get("co",native)
        require(native.tobytes()==xyz and [tuple(p.vertices) for p in m.polygons]==faces
                and len(o.vertex_groups)==48 and not m.materials and o.parent is None and s.camera is None
                and not o.animation_data and m.shape_keys is None,"exact frozen editable archive coordinates and surfaces")
        state_scenes.append(s)
    require(len(state_scenes)==2 and len(bpy.data.objects)==len(bpy.data.meshes)==2 and not bpy.data.actions
            and not bpy.data.libraries and not bpy.data.texts and not bpy.data.images,"two isolated assets only")
    bpy.context.window.scene=state_scenes[0]
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                sp=area.spaces.active
                sp.region_3d.view_location=Vector((0.,0.,.087))
                sp.region_3d.view_distance=.48
                sp.region_3d.view_rotation=Quaternion((1.,0.,0.),math.radians(67))
                sp.region_3d.view_perspective="ORTHO"
                sp.overlay.show_floor=sp.overlay.show_axis_x=sp.overlay.show_axis_y=False
    path_hygiene(bpy)
    require(bpy.ops.wm.save_as_mainfile(filepath=str(out),check_existing=False,compress=True,relative_remap=False,copy=True)=={"FINISHED"},
            "save new detached source only")
    return {**proof,"new_editable_created":True,"cold_reopened":False,"rendered":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("published_original_endpoints",type=Path)
    p.add_argument("published_original_anatomy",type=Path)
    p.add_argument("published_archived_seats",type=Path)
    p.add_argument("--new-detached-blend",type=Path)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else sys.argv[1:])
    result=extract(a.published_original_endpoints,a.published_original_anatomy,a.published_archived_seats)
    receipt=author(result,a.new_detached_blend) if a.new_detached_blend else result[-1]
    print(json.dumps(receipt,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False))
