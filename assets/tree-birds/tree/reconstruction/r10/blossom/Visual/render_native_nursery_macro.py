"""Matched diagnostic of authentic nursery template meshes, not full-tree footage.

Load the exact published Studio R9 or R10 master with stock Blender 4.3.2.
Each of three native mesh twins is linked into an unsaved, isolated macro scene.
No mesh, authored master, camera or pose is edited, and no .blend is saved.
"""
from hashlib import file_digest,sha256
from pathlib import Path
from struct import pack
import argparse,json,sys
import bpy
from mathutils import Matrix,Vector,Quaternion

PINS={
    "r9":("b8ee1d0b313a1464782108d3d0900dc16a09b67219842f8ba9ce43c6b0b6e25f",65931865,"One-year wood | cinnamon"),
    "r10":("65a8d5cb9feba69f8ed11c8cd3019bae9f7d791fadd524e36570f517f31922c2",79585745,"Yoshino | Cinnamon cork across the grain"),
}
SAMPLE=(("Spur 00",3,-.035,0.),("Spur 12",4,0.,.65),("Spur 25",4,.035,-.9))

def sha(p):
    with p.open("rb") as f:return file_digest(f,"sha256").hexdigest()

def shape(o):
    m=o.data
    pieces=[pack('<I',len(m.vertices)),pack('<I',len(m.edges)),pack('<I',len(m.polygons)),
            b"".join(pack('<3f',*v.co) for v in m.vertices),
            b"".join(pack('<2i',*e.vertices) for e in m.edges),
            b"".join(pack('<i',li.vertex_index) for li in m.loops),
            b"".join(pack('<i',p.loop_start) for p in m.polygons)]
    return sha256(b"".join(pieces)).hexdigest()

def main(raw):
    ap=argparse.ArgumentParser()
    ap.add_argument("--version",choices=PINS,required=True)
    ap.add_argument("--png",type=Path,required=True)
    ap.add_argument("--receipt",type=Path,required=True)
    a=ap.parse_args(raw)
    p=Path(bpy.data.filepath)
    expected,size,material=PINS[a.version]
    assert bpy.app.version==(4,3,2) and p.stat().st_size==size and sha(p)==expected
    assert not a.png.exists() and not a.receipt.exists()
    old=bpy.context.window.scene
    assert old.name=="Fork / Yoshino" and old.camera.name=="Yoshino | from a single bud" and old.frame_current==203
    assert "Yoshino R10 | On the Living Lateral" not in bpy.data.objects
    untouched=(old.camera,old.frame_current,old.frame_subframe)
    bank=bpy.data.collections["A | Flexing spur templates"]
    stage=bpy.data.scenes.new("Temporary neutral nursery material witness")
    bpy.context.window.scene=stage
    witnesses=[]
    for name,j,x,roll in SAMPLE:
        o=bank.objects[name]
        m=o.data
        assert o.type=="MESH" and len(m.vertices)==45 and len(m.polygons)==42 and len(m.materials)==1
        assert o.material_slots[0].link=="DATA" and o.material_slots[0].material.name==material
        assert ("Yoshino_Cinnamon_Tissue" in m.uv_layers)==(a.version=="r10")
        centers=[]
        for ring in range(9):
            coords=[m.vertices[ring*5+k].co.copy() for k in range(5)]
            centers.append(sum(coords[1:],coords[0])/5.)
        t=centers[j+1]-centers[j-1]
        rot=(Quaternion((0.,0.,1.),roll)@t.normalized().rotation_difference(Vector((0.,0.,1.)))).to_matrix().to_4x4()
        twin=bpy.data.objects.new(f"Diagnostic native twin for {name}",m)
        stage.collection.objects.link(twin)
        twin.matrix_world=Matrix.Translation(Vector((x,0.,0.)))@rot@Matrix.Translation(-centers[j])
        assert shape(twin)==shape(o) and twin.data is o.data
        witnesses.append({"native_object":name,"native_geometry_sha256":shape(o),"sample_center_ring":j,
                         "macro_transform":[list(r) for r in twin.matrix_world],
                         "rest_section_center":list(centers[j]),"material":material,"native_mesh_uv_layers":list(m.uv_layers.keys())})
    wd=bpy.data.worlds.new("Temporary neutral gray")
    wd.use_nodes=True
    bg=wd.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value=(.43,.43,.43,1.)
    bg.inputs["Strength"].default_value=.24
    stage.world=wd
    for name,loc,power,size in (("Soft daylight",(-.10,-.18,.13),2.4,.16),("Neutral side bounce",(.12,-.13,-.05),.75,.14),
                                 ("Soft separation",(.02,.14,.10),1.1,.12)):
        ld=bpy.data.lights.new(name,"AREA")
        ld.energy=power;ld.shape="DISK";ld.size=size;ld.color=(1.,1.,1.)
        lo=bpy.data.objects.new(name,ld);stage.collection.objects.link(lo)
        lo.location=loc;lo.rotation_euler=(-Vector(loc)).to_track_quat("-Z","Y").to_euler()
    cd=bpy.data.cameras.new("Temporary bark macro")
    cd.type="ORTHO";cd.ortho_scale=.113;cd.clip_start=.001;cd.clip_end=10.
    cam=bpy.data.objects.new(cd.name,cd)
    stage.collection.objects.link(cam)
    cam.location=(0.,-.72,0.)
    cam.rotation_euler=Vector((0.,1.,0.)).to_track_quat("-Z","Y").to_euler()
    stage.camera=cam
    r=stage.render
    r.engine="CYCLES";r.threads_mode="FIXED";r.threads=2
    r.resolution_x=r.resolution_y=640;r.resolution_percentage=100
    r.use_compositing=False;r.use_sequencer=False;r.use_persistent_data=False;r.use_stamp=False;r.film_transparent=True
    r.image_settings.file_format="PNG";r.image_settings.color_mode="RGBA";r.image_settings.color_depth="8"
    r.filepath=str(a.png.resolve())
    c=stage.cycles
    c.device="CPU";c.use_denoising=False;c.samples=32;c.seed=29;c.use_animated_seed=False;c.use_adaptive_sampling=False
    c.max_bounces=4
    stage.view_settings.view_transform="AgX"
    stage.view_settings.look="None"
    stage.view_settings.exposure=0.
    stage.view_settings.gamma=1.
    assert bpy.ops.render.render(write_still=True)=={"FINISHED"} and a.png.is_file()
    bpy.context.window.scene=old
    assert (old.camera,old.frame_current,old.frame_subframe)==untouched and sha(p)==expected
    result={"scope":"exact Studio template mesh under matched neutral diagnostic lighting, unsaved isolated scene; not a full tree, physical instanced size, animation or app render",
        "version":a.version,"exact_published_source_sha256":expected,"blender":bpy.app.version_string,
        "native_samples":witnesses,"engine":"Cycles CPU","samples_per_pixel":32,"dimensions_px":[640,640],
        "orthographic_width_template_units":cd.ortho_scale,"original_master_and_camera_unchanged":True,
        "png_sha256":sha(a.png),"png_bytes":a.png.stat().st_size}
    with a.receipt.open("x",encoding="utf-8") as f:json.dump(result,f,sort_keys=True,indent=2)
    print("YOSHINO_NATIVE_MACRO_OK",json.dumps(result,sort_keys=True),flush=True)

if __name__=="__main__":main(sys.argv[sys.argv.index("--")+1:])
