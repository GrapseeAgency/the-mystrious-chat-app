"""Build or verify two exact raw Magnolia source scenes using only the published PLY pair."""
import argparse
from array import array
import gzip
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector

MATRIX_SHA="c4bb000bdb3e23e42194d7c4690bd05a1132cb19dbbd9621a162d9744f5110df"
PROOF_SHA="7aa82323b60c0609a4b004c1202fb121aa1c561c0524c5457093be8c6938177c"
PIN={
    "2":("Year 02 | Sapling archive","ba6dcfaa2a5c426c5f44e60ffea814b533707e9e80796046d89845c732a7b504",
         "07548c6f06880dd49879299e36d9d7657b8f985b1172746667dc89d736f903ca",12,1380,1218),
    "9":("Year 09 | Juvenile archive","227421fff135e54af9f4f6dc2890f88283830bb202ac1dfdeac5f66e0267f91a",
         "2dcb1426aa4fd933bf494d0092e3cec1ee087fad4d8dcc11de528ed45410d879",124,10596,9634),
}
ROOT="Magnolia • specimen origin"
REFERENCE="Archive world-basis carrier"
BASIS=bytes.fromhex(
    "000080bf2ebdbb330000000000000000"
    "2ebdbbb3000080bf0000000000000000"
    "00000000000000000000803f00000000"
    "0000000000000000000000000000803f")
require_sha=hashlib.sha256(BASIS).hexdigest()
if require_sha!=MATRIX_SHA:
    raise ValueError("literal basis bytes are not the pinned source transform")
IDENT=struct.pack("<16f",1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.)

def require(ok,message):
    if not ok:
        raise ValueError(message)
def h(b): return hashlib.sha256(b).hexdigest()
def matrix(m):return struct.pack("<16f",*(x for row in m for x in row))

def exact_numeric_matrix(actual, expected, label):
    """Reject every nonzero float32 delta. IEEE -0/+0 is the only representational equivalence."""
    a=struct.unpack("<16I",actual)
    b=struct.unpack("<16I",expected)
    differences=[{"row":i//4,"column":i%4,"actual_f32_hex":f"{x:08x}","expected_f32_hex":f"{y:08x}"}
                 for i,(x,y) in enumerate(zip(a,b))
                 if x!=y and not (x & 0x7fffffff == y & 0x7fffffff == 0)]
    require(not differences, f"{label}: nonzero matrix-bit differences {json.dumps(differences)}")
    return sum(x!=y for x,y in zip(a,b))

def matrix_value(raw):
    ar=struct.unpack("<16f",raw)
    return Matrix(tuple(ar[i:i+4] for i in range(0,16,4)))

def input_data(folder):
    raw=(folder/"Orchard-Raw-Early-Pose-Pair.provenance.json").read_bytes()
    require(h(raw)==PROOF_SHA,"exact archive provenance required")
    proof=json.loads(raw)
    require(struct.pack("<16f",*proof["common_specimen_to_world_f32_row_major"])==BASIS,
            "original specimen transform")
    results={}
    for yr,(name,gsha,psha,n,nv,nf) in PIN.items():
        p=proof["endpoints"][yr]
        require((p["owners"],p["vertex_count"],p["face_count"])==(n,nv,nf),"endpoint inventory")
        compressed=(folder/p["asset"]).read_bytes()
        require(h(compressed)==gsha,"original compressed archive bytes")
        b=gzip.decompress(compressed)
        require(h(b)==psha,"original decoded PLY bytes")
        header,sep,tail=b.partition(b"end_header\n")
        rows=header.splitlines()
        require(sep and [r for r in rows if not r.startswith(b"comment ")]==[
            b"ply",b"format binary_little_endian 1.0",f"element vertex {nv}".encode(),
            b"property float x",b"property float y",b"property float z",f"element face {nf}".encode(),
            b"property list uchar int vertex_indices",b"property ushort wood_object"],"unexpected PLY schema")
        xyz=tail[:nv*12]
        pos=nv*12; records={}; fv=ff=0
        for r in p["members"]:
            no=r["wood_object"]; nv0=r["vertex_count"]; nf0=r["face_count"]
            require(r["first_vertex"]==fv and r["first_face"]==ff and r["object"] not in records,"owner range")
            vertices=xyz[fv*12:(fv+nv0)*12]
            require(len(vertices)==nv0*12 and h(vertices)==r["xyz_sha256"],"archive per-owner positions")
            faces=[]
            for _ in range(nf0):
                a=tail[pos];pos+=1
                require(3<=a<=255,"archive face size")
                *indices,who=struct.unpack_from("<"+"i"*a+"H",tail,pos)
                pos+=4*a+2
                require(who==no and all(fv<=j<fv+nv0 for j in indices),"archive per-face owner/index")
                faces.append(tuple(j-fv for j in indices))
            records[r["object"]]=(r,vertices,faces)
            fv+=nv0;ff+=nf0
        require(pos==len(tail) and (fv,ff)==(nv,nf) and len(records)==n,"archive closure")
        require(all(r[0]["parent"] in records or r[0]["parent"]==ROOT for r in records.values()),"archive owner tree")
        results[yr]=(name,p,records)
    return results

def activate(scene):
    require(bpy.context.window is not None,"cannot set normal-opening active scene")
    bpy.context.window.scene=scene
    scene.view_layers[0].update()

def scene_build(results):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    first=bpy.context.scene
    for yr,(name,source,records) in results.items():
        scene=first if yr=="2" else bpy.data.scenes.new(name)
        scene.name=name
        scene.unit_settings.system="METRIC"
        scene["scope"]="Original Year keyblock cages only. Not an evaluated scene, render, or season."
        scene["archived_key_block"]=f"Year {int(yr):02}"
        scene["author_comparison_clock_knot"]=source["author_clock_knot_frame"]
        scene["original_decoded_ply_sha256"]=source["decoded_sha256"]
        scene["shared_original_basis_sha256"]=MATRIX_SHA
        scene.camera=None
        group=bpy.data.collections.new(f"Year {int(yr):02} | Editable wood")
        scene.collection.children.link(group)
        carrier=bpy.data.objects.new(f"Y{int(yr):02} | {REFERENCE}",None)
        carrier["study_internal_role"]=REFERENCE
        carrier["scope"]="Technical identity wrapper only; not an archived object."
        carrier.empty_display_size=0.025
        group.objects.link(carrier)
        root=bpy.data.objects.new(f"Y{int(yr):02} | {ROOT}",None)
        root["source_object"]=ROOT
        root["source_root_parent"]="none"
        root["original_specimen_to_world_le_f32_hex"]=BASIS.hex()
        root["original_specimen_to_world_le_f32_sha256"]=MATRIX_SHA
        root.empty_display_size=0.04
        group.objects.link(root)
        root.parent=carrier
        root.matrix_parent_inverse=matrix_value(BASIS)
        objects={ROOT:root}
        for key,(r,v,f) in records.items():
            m=bpy.data.meshes.new(f"Y{int(yr):02} | {r['mesh']}")
            m["source_mesh"]=r["mesh"]
            m["source_key"]=r["key"]
            m.from_pydata(list(struct.iter_unpack("<3f",v)),[],f)
            m.update(calc_edges=True)
            obj=bpy.data.objects.new(f"Y{int(yr):02} | {key}",m)
            obj["source_object"]=key
            obj["source_parent"]=r["parent"]
            obj["source_wood_object"]=r["wood_object"]
            group.objects.link(obj)
            objects[key]=obj
        for key,(r,v,f) in records.items():
            objects[key].parent=objects[r["parent"]]
        activate(scene)
    activate(first)
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=="VIEW_3D":
                space=area.spaces.active
                space.region_3d.view_location=Vector((0.01,0.02,0.21))
                space.region_3d.view_rotation=Quaternion((1.0,0.0,0.0),math.radians(76.0))
                space.region_3d.view_distance=0.92
                space.region_3d.view_perspective="ORTHO"
                space.overlay.show_floor=False
                space.overlay.show_axis_x=False
                space.overlay.show_axis_y=False

def verify(results):
    require(sys.byteorder=="little" and array("f").itemsize==4,"exact float32 platform")
    require(set(bpy.data.scenes.keys())=={p[0] for p in results.values()},"unexpected extra blend scene")
    require(bpy.context.window.scene.name==PIN["2"][0],"file did not open to sapling scene")
    summary={}
    for yr,(name,source,records) in results.items():
        s=bpy.data.scenes[name];activate(s)
        dep=bpy.context.evaluated_depsgraph_get()
        basis_nodes=[o for o in s.objects if o.get("study_internal_role")==REFERENCE]
        require(len(basis_nodes)==1,"exactly one synthetic basis helper")
        carrier,=basis_nodes
        objs={o.get("source_object"):o for o in s.objects if o!=carrier}
        require(len(s.objects)==len(records)+2 and len(objs)==len(records)+1 and set(objs)==set(records)|{ROOT}
                and s.camera is None and len(s.collection.children)==1,"scene ownership or unexpected content")
        root=objs[ROOT]
        require(root.type==carrier.type=="EMPTY" and root.parent==carrier and carrier.parent is None
                and root.get("source_root_parent")=="none"
                and root.get("original_specimen_to_world_le_f32_hex")==BASIS.hex()
                and root.get("original_specimen_to_world_le_f32_sha256")==MATRIX_SHA
                and matrix(root.matrix_parent_inverse)==BASIS,"exact original root float32 storage and metadata")
        zeros=exact_numeric_matrix(matrix(carrier.evaluated_get(dep).matrix_world),IDENT,"technical identity wrapper")
        zeros+=exact_numeric_matrix(matrix(root.matrix_basis),IDENT,"root local identity")
        zeros+=exact_numeric_matrix(matrix(root.evaluated_get(dep).matrix_world),BASIS,"original root world basis")
        vtotal=ftotal=0
        for key,(r,xyz,faces) in records.items():
            o=objs[key];m=o.data
            require(o.type=="MESH" and o.get("source_wood_object")==r["wood_object"] and
                    o.get("source_parent")==r["parent"] and o.parent==objs[r["parent"]] and
                    m.get("source_mesh")==r["mesh"] and m.get("source_key")==r["key"] and
                    len(o.modifiers)==0 and o.animation_data is None and len(m.materials)==0,
                    "original mesh/wood owner metadata")
            zeros+=exact_numeric_matrix(matrix(o.matrix_basis),IDENT,key+" local identity")
            zeros+=exact_numeric_matrix(matrix(o.matrix_parent_inverse),IDENT,key+" parent inverse identity")
            zeros+=exact_numeric_matrix(matrix(o.evaluated_get(dep).matrix_world),BASIS,key+" world basis")
            stores=array("f",[0.])*len(m.vertices)*3
            m.vertices.foreach_get("co",stores)
            require(stores.tobytes()==xyz,"source float32 vertex order or bits changed")
            require([tuple(p.vertices) for p in m.polygons]==faces,"source polygon order or winding changed")
            vtotal+=len(m.vertices);ftotal+=len(m.polygons)
        require((vtotal,ftotal)==(PIN[yr][4],PIN[yr][5]),"native endpoint totals")
        summary[yr]={"scene":name,"editables":len(records),"vertices_f32_exact":vtotal,
                     "polygons_exact":ftotal,"pinned_matrix_storage_sha256":MATRIX_SHA,
                     "evaluated_world_nonzero_f32_bits_exact":True,"zero_sign_only_count":zeros,
                     "original_owner_parent_ids_exact":True,"technical_basis_helpers":1}
    activate(bpy.data.scenes[PIN["2"][0]])
    return summary

def neutralize_path_metadata():
    # Fill the supported full RNA capacity with benign bytes before assigning
    # the neutral relative value, so C strings cannot retain a private NUL tail.
    for sc in bpy.data.scenes:
        render_fill = "//"+"m"*1021
        sc.render.filepath=render_fill
        require(sc.render.filepath==render_fill,"render filepath capacity changed")
        sc.render.filepath="//"
        require(sc.render.filepath=="//","render filepath not neutral")
    file_spaces={}
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=="FILE_BROWSER" and space.browse_mode=="FILES" and space.params is not None:
                    file_spaces[space.as_pointer()]=space
    require(len(file_spaces)==1,"unexpected factory file-browser inventory")
    for space in file_spaces.values():
        directory_fill=b"//"+b"m"*1087
        space.params.directory=directory_fill
        require(space.params.directory==directory_fill,"file-browser directory capacity changed")
        space.params.directory=b"//"
        require(space.params.directory==b"//","file-browser directory not neutral")
    # Avoid inherited metadata in the file browser thumbnail or any prior-save backup.
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type="NONE"
    bpy.context.preferences.filepaths.use_auto_save_temporary_files=False

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("mode",choices=("build","verify"))
    p.add_argument("original_portable_source",type=Path)
    p.add_argument("candidate",type=Path)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:])
    results=input_data(a.original_portable_source)
    require(tuple(bpy.app.version)==(4,3,2),"signed Blender version")
    if a.mode=="build":
        require(not a.candidate.exists() and a.candidate.suffix==".blend","never overwrite a blend")
        scene_build(results)
        summary=verify(results)
        require(not bpy.data.actions and not bpy.data.texts and not bpy.data.images and not bpy.data.libraries,
                "unexpected external or executable asset closure")
        neutralize_path_metadata()
        require(bpy.ops.wm.save_as_mainfile(filepath=str(a.candidate),check_existing=False,
                                             compress=True,relative_remap=False,copy=True)=={"FINISHED"},
                "candidate write failed")
    else:
        require(Path(bpy.data.filepath).resolve()==a.candidate.resolve(),"wrong cold-open file")
        summary=verify(results)
        require(all(s.render.filepath=="//" for s in bpy.data.scenes),"cold-open render paths")
    print("ORCHARD_ARCHIVE_SCENES "+json.dumps({"phase":a.mode,"scenes":summary,"no_original_master":True},sort_keys=True))
