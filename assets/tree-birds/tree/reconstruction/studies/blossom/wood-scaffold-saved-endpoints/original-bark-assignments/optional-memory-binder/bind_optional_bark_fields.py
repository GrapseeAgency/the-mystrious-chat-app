"""Optional in-memory Yoshino bark-field binding to a fully independent scene copy.

Open the exact published mature endpoint derivative, then invoke
bind_optional_bark_fields(wood_ply_gz, bark_sidecar_gz) from an external script.
No save, render, display switch, original edits, or material/shader assignment.
"""
from array import array
import gzip
import hashlib
import json
from pathlib import Path
import struct
import sys

import bpy

BLEND="73e70229e725fa5e8b99528a5483be16b8530114406280e5f8d3ada35a1cddd7"
WOOD_PACK="7f3a909530c2396caabe59625ead38d14ae0d7520f9a2b48c5ac5c63a40c685a"
WOOD_RAW="45b48925ac520e703c5589b9c5a746fd8d46e094130ea0ec729d5303133d0aa4"
BARK_PACK="47db183ef9fbc02d25484a94647f57ec564644a367218af8370653ea687e231f"
BARK_RAW="d7c0f3da5f898ce4fed740073408ece316470b38293cb193d42ca83a3af05434"
MASTER="ebbbd3144909c9a2e656c332afa1f09de75bb9e6333f2da1fbd646edb5fd5053"
SCENE="Yoshino R11 | mature stored wood endpoints"
COPY="Yoshino R11 | temporary cork data copy"
FAMILY={"TRUNK":1,"B01":209,"B02":287,"B03":332,"B04":186,"B05":129,"B06":236,"B07":57,"B08":66}
NAMES=["Stem | scars of the first shoots","Cherry warm gray bark","Fine reddish cherry branchlet"]
FIELDS=("yd_cork_chart","yd_cork_tissue")
ATTR_ROLE="original_bark_role_name_index"
ATTR_SLOT="original_bark_material_slot"

def need(ok,reason):
    if not ok: raise ValueError(reason)
def sha(data):return hashlib.sha256(data).hexdigest()
def decoded(file,compressed,pin):
    b=Path(file).read_bytes()
    need(sha(b)==compressed,"wrong published compressed bytes")
    d=gzip.decompress(b)
    need(sha(d)==pin,"wrong published decoded bytes")
    return d
def f32_array(data):
    a=array("f");a.frombytes(data);return a
def role_ranges(wood, header):
    nv,nf=116419,108157
    delimiter=wood.index(b"end_header\n")+len(b"end_header\n")
    all_points=memoryview(wood)[delimiter:delimiter+12*nv]
    p=delimiter+12*nv
    rows=header["per_original_source_part"]
    need(len(rows)==1503,"missing source ownership")
    point_start=face_start=0
    for idx,r in enumerate(rows):
        v,f=r["vertex_count"],r["face_count"]
        need(r["source_part"]==idx and (r["vertex_start"],r["face_start"])==(point_start,face_start)
             and v>0 and f>0,"wrong endpoint spans")
        xyz=bytes(all_points[12*point_start:12*(point_start+v)])
        loops=[]
        for _ in range(f):
            n=wood[p];need(n>=3,"wrong polygon source size")
            q=struct.unpack_from("<"+"i"*n+"H",wood,p+1)
            need(q[-1]==idx and all(point_start<=x<point_start+v for x in q[:-1]),"original face owner/order changed")
            loops.append(tuple(x-point_start for x in q[:-1])); p+=1+4*n+2
        yield r,xyz,loops
        point_start+=v;face_start+=f
    need((point_start,face_start,p)==(nv,nf,len(wood)),"incomplete original endpoint ranges")

def existing_roles():
    need(sys.byteorder=="little" and bpy.app.version==(4,3,2),"requires Blender 4.3.2 little endian")
    need(bpy.data.filepath and not bpy.data.is_dirty,"requires unmodified published editable derivative")
    with Path(bpy.data.filepath).open("rb") as f:
        need(hashlib.file_digest(f,"sha256").hexdigest()==BLEND,"wrong earlier editable adult .blend")
    need(len(bpy.data.scenes)==1 and len(bpy.data.objects)==len(bpy.data.meshes)==1503
         and not bpy.data.libraries and not bpy.data.actions and not bpy.data.materials,"unexpected source graph")
    sc=bpy.data.scenes.get(SCENE)
    need(sc is not None and not sc.camera and not sc.world and not sc.animation_data and
         not sc.collection.objects and len(sc.collection.children)==len(FAMILY),"unexpected source scene/collection graph")
    got={}
    for col in sc.collection.children:
        group=col.name.removesuffix(" | Original wood name family")
        need(col.name==group+" | Original wood name family" and group in FAMILY and
             len(col.objects)==FAMILY[group] and not col.children,"changed source collection inventory")
        for obj in col.objects:
            role=obj.get("original_source_part")
            name=obj.get("original_source_object")
            need(isinstance(role,int) and role not in got and obj.type=="MESH" and obj.library is None and
                 obj.data.library is None and obj.data.users==1 and len(obj.users_collection)==1 and
                 obj.users_collection[0]==col and isinstance(name,str) and name.split(".",1)[0]==group,
                 "source object/mesh ownership changed")
            need(not obj.parent and not obj.animation_data and not obj.constraints and not obj.modifiers and
                 not obj.data.shape_keys and not obj.data.materials and not obj.material_slots and
                 tuple(obj.location)==(0.,0.,0.) and tuple(obj.rotation_euler)==(0.,0.,0.) and tuple(obj.scale)==(1.,1.,1.) and
                 tuple(obj.delta_location)==(0.,0.,0.) and tuple(obj.delta_rotation_euler)==(0.,0.,0.) and tuple(obj.delta_scale)==(1.,1.,1.),
                 "source graph is not a neutral original endpoint derivative")
            need(all(obj.data.attributes.get(n) is None for n in (*FIELDS,ATTR_ROLE,ATTR_SLOT)),"source already carries unexpected fields")
            got[role]=(group,obj)
    need(set(got)==set(range(1503)),"missing original source role")
    return got
def exact_mesh(mesh,role,xyz,loops):
    need(len(mesh.vertices)*12==len(xyz) and len(mesh.polygons)==len(loops),"endpoint mesh counts changed")
    verts=array("f",[0.])*len(mesh.vertices)*3
    mesh.vertices.foreach_get("co",verts)
    need(verts.tobytes()==xyz and all(tuple(p.vertices)==loops[i] for i,p in enumerate(mesh.polygons)),
         "original endpoint coordinates or polygon loops differ")
    attr=mesh.attributes.get("source_part")
    need(attr is not None and (attr.data_type,attr.domain)==("INT","FACE"),"missing original face provenance")
    a=array("i",[0])*len(loops);attr.data.foreach_get("value",a)
    need(all(x==role for x in a),"face ownership changed")
def tag_values(mesh,field,values,typ,domain,key):
    attr=mesh.attributes.new(field,typ,domain)
    need(attr.name==field,"field collision")
    attr.data.foreach_set(key,values)
    got=array(values.typecode,[0])*len(values)
    attr.data.foreach_get(key,got)
    need(got.tobytes()==values.tobytes(),"written bark provenance differs")
def bind_optional_bark_fields(wood_ply_gz,bark_sidecar_gz):
    owned=existing_roles()
    wood=decoded(wood_ply_gz,WOOD_PACK,WOOD_RAW)
    raw=decoded(bark_sidecar_gz,BARK_PACK,BARK_RAW)
    n,=struct.unpack_from("<Q",raw)
    need(8+n<len(raw),"bad bark data envelope")
    h=json.loads(raw[8:8+n]);data=memoryview(raw)[8+n:]
    need(h["schema"]=="yoshino.r11.edited-endpoint-bark-input-sidecar.v1" and h["source_master_sha256"]==MASTER and
         h["material_names_in_index_order"]==NAMES,"invalid original bark assignment legend")
    records=[]
    counts=[0,0,0]
    for row,xyz,loops in role_ranges(wood,h):
        role=row["source_part"];group,obj=owned[role]
        need(obj["original_source_object"]==row["source_object"] and obj["original_key_xyz_f32le_sha256"]==sha(xyz),
             "source object or key changed")
        exact_mesh(obj.data,role,xyz,loops)
        m=row["material_name_index"]
        need(0<=m<3 and row["material_slot"]==0 and row["face_index_storage"]==("explicit slot 0" if role==0 else "implicit slot 0"),
             "wrong original bark face assignment")
        counts[m]+=1
        channels={}
        for field in FIELDS:
            need(h["field_types"][field]=={"domain":"POINT","components":3,"scalar":"float32 little endian"},"wrong stored cork type")
            spec=row["fields"][field]
            off,n=spec["payload_byte_offset"],spec["scalar_count"]
            need(n==len(obj.data.vertices)*3 and 0<=off<=len(data)-4*n,"invalid cork payload span")
            payload=data[off:off+4*n]
            need(sha(payload)==spec["sha256"],"original cork field bytes differ")
            channels[field]=f32_array(payload)
        records.append((role,row,group,obj,xyz,loops,channels))
    need(counts==[1,214,1288] and len(records)==1503 and bpy.data.scenes.get(COPY) is None,"wrong original bark inventory or copy already exists")
    scene=None
    created_cols=[];created_objects=[];created_meshes=[]
    try:
        scene=bpy.data.scenes.new(COPY)
        scene["scope"]="Optional unsaved detached original bark inputs only. No native GN fields, shader or render parity."
        scene["original_bark_role_legend"]=json.dumps(NAMES,ensure_ascii=False)
        scene["canonical_bark_sidecar_decoded_sha256"]=BARK_RAW
        cols={}
        for group in FAMILY:
            col=bpy.data.collections.new("Temporary bark | "+group)
            created_cols.append(col);cols[group]=col;scene.collection.children.link(col)
        for role,row,group,original,xyz,loops,channels in records:
            mesh=original.data.copy();created_meshes.append(mesh)
            obj=bpy.data.objects.new("Bark input | "+original.name,mesh);created_objects.append(obj)
            cols[group].objects.link(obj)
            need(mesh!=original.data and original.data.users==1 and mesh.users==1 and obj.users_collection[0]==cols[group],
                 "copy is not independent")
            obj["original_source_part"]=role
            obj["original_source_object"]=row["source_object"]
            obj["original_bark_role_name"]=NAMES[row["material_name_index"]]
            obj["original_bark_face_index_storage"]=row["face_index_storage"]
            for attr in FIELDS:
                tag_values(mesh,attr,channels[attr],"FLOAT_VECTOR","POINT","vector")
            # Preserve semantic role/slot as face integer data, never apply a fake material.
            tag_values(mesh,ATTR_ROLE,array("i",[row["material_name_index"]])*len(loops),"INT","FACE","value")
            tag_values(mesh,ATTR_SLOT,array("i",[row["material_slot"]])*len(loops),"INT","FACE","value")
            exact_mesh(mesh,role,xyz,loops)
            need(not mesh.materials and not obj.material_slots,"unexpected material")
        need(len(scene.objects)==1503 and all(not obj.data.attributes.get(FIELDS[0]) and obj.data.users==1
                                               for _,obj in owned.values()),"source closure changed")
        return scene
    except BaseException:
        for obj in reversed(created_objects):bpy.data.objects.remove(obj,do_unlink=True)
        for mesh in reversed(created_meshes):bpy.data.meshes.remove(mesh,do_unlink=True)
        for col in reversed(created_cols):bpy.data.collections.remove(col,do_unlink=True)
        if scene is not None:bpy.data.scenes.remove(scene)
        raise
