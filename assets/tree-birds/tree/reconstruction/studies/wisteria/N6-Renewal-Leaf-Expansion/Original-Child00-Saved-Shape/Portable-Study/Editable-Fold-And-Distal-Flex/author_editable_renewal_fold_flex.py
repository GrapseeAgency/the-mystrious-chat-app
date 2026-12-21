"""Exact restricted GLB-to-editable-RNA bridge for the published Renewal 00 clip."""
import bisect, hashlib, json, math, os, struct, sys
from pathlib import Path

import bpy

GLB = "dff3ec36df457c8c9cda55d5cc3bd2d1bf17fbcfde089240dec735f310ad07cc"
BIN = "0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
OUT = "Wisteria-Renewal00-Editable-Saved-Fold-and-Distal-Flex.blend"
NAMES = ("Folded primordium (saved)", "Air · distal flex (saved)")
SCOPE = ("Detached saved Renewal 00 geometry with the two published portable weights; no native attachment, "
         "scale, visibility, sky, evaluated scene, shader parity or app claim.")
def need(ok, reason):
    if not ok: raise ValueError(reason)
def sha(b): return hashlib.sha256(b).hexdigest()
def digest(p):
    with p.open("rb") as f: return hashlib.file_digest(f,"sha256").hexdigest()
def f32(x): return struct.unpack("<f",struct.pack("<f",x))[0]
def triple(seq): return tuple(zip(seq[::3],seq[1::3],seq[2::3]))
def zup(v):
    x,y,z=v
    return (x,-z,y)
def decode(p):
    need(not p.is_symlink() and p.stat().st_size==57928,"wrong source asset")
    b=p.read_bytes()
    need(sha(b)==GLB and struct.unpack_from("<4sII",b)==(b"glTF",2,len(b)),"wrong pinned GLB bytes")
    n,jtype=struct.unpack_from("<I4s",b,12); j=json.loads(b[20:20+n])
    m,btype=struct.unpack_from("<I4s",b,20+n); bank=b[28+n:]
    need(jtype==b"JSON" and btype==b"BIN\0" and len(bank)==m and j["buffers"]==[{"byteLength":m}]
         and j["scene"]==0 and j["scenes"]==[{"nodes":[0]}] and j["nodes"]==[{"mesh":0,"name":"Renewal 00 | saved cage study"}]
         and not ({"cameras","images","skins","textures","extensionsRequired"}&set(j)),"unexpected detached source scope")
    need(len(j["meshes"])==len(j["animations"])==1 and len(j["materials"])==2 and len(j["accessors"])==7,
         "wrong source mesh, roles or animation inventory")
    def take(i,count,typ,comp,fmt,width):
        a=j["accessors"][i]; v=j["bufferViews"][a["bufferView"]]; off=v.get("byteOffset",0)
        size=count*width*struct.calcsize("<"+fmt)
        need(a["count"]==count and a["type"]==typ and a["componentType"]==comp and
             not ({"sparse","normalized","byteOffset"}&set(a)) and v["buffer"]==0 and "byteStride" not in v
             and v["byteLength"]==size and 0<=off<=off+size<=len(bank), "non-exact source accessor")
        raw=bank[off:off+size]
        return struct.unpack(f"<{count*width}{fmt}",raw),sha(raw)
    mesh=j["meshes"][0]
    need(mesh["extras"]["targetNames"]==list(NAMES) and mesh["weights"]==[0.,0.] and len(mesh["primitives"])==2,
         "wrong signed shape inventory")
    base,h0=take(0,1102,"VEC3",5126,"f",3)
    t0,h1=take(1,1102,"VEC3",5126,"f",3);t1,h2=take(4,1102,"VEC3",5126,"f",3)
    pos=tuple(map(zup,triple(base)))
    target=tuple(tuple(map(zup,triple([f32(a+b) for a,b in zip(base,delta)]))) for delta in (t0,t1))
    max_round=[]
    for delta,points in zip((t0,t1),target):
        exact=tuple(map(zup,triple([a+b for a,b in zip(base,delta)])))
        max_round.append(max(math.dist(a,b) for a,b in zip(points,exact))*1000.)
    need(max(max_round)<0.00003,"float32 absolute shape endpoints lost too much precision")
    faces=[];roles=[];ih=[]
    for role,(pr,num) in enumerate(zip(mesh["primitives"],(952,772))):
        need(pr=={"mode":4,"attributes":{"POSITION":0},"indices":role+2,"material":role,
                  "targets":[{"POSITION":1},{"POSITION":4}]},"different source partition")
        iv,h=take(role+2,num*3,"SCALAR",5123,"H",1)
        need(all(0<=v<1102 for v in iv),"bad source triangle address")
        faces.extend(triple(iv));roles.extend([role]*num);ih.append(h)
    need(len(set(v for f in faces for v in f))==1102 and len(faces)==1724,"source shared vertex identity lost")
    animation=j["animations"][0]; x=animation["extras"]
    need(animation["channels"]==[{"sampler":0,"target":{"node":0,"path":"weights"}}]
         and animation["samplers"]==[{"input":5,"output":6,"interpolation":"LINEAR"}]
         and x["sourceFps"]==30 and x["authoredFrameInterval"]==[1004.663330078125,1086.19189453125],
         "wrong saved clip clock")
    sec,ht=take(5,383,"SCALAR",5126,"f",1); values,hv=take(6,766,"SCALAR",5126,"f",1)
    frames=tuple(f32(t*30.) for t in sec)
    weights=(values[::2],values[1::2])
    terr=max(abs(x/30.-t) for x,t in zip(frames,sec))
    need(sec[0]==frames[0]==0. and sec[-1]==2.717618703842163 and all(a<b for a,b in zip(frames,frames[1:]))
         and terr<2e-7 and min(weights[0])==0. and max(weights[0])==1.
         and min(weights[1])==-0.5448670387268066 and max(weights[1])==0.999988853931427,
         "positive/negative keys or time identity changed")
    geometry=dict(base=pos,targets=target,faces=tuple(faces),roles=tuple(roles),display=j["materials"])
    proof=dict(source_asset_sha256=GLB,encoded_buffer_sha256=[h0,h1,h2,*ih,ht,hv],
               saved_source_interval=x["authoredFrameInterval"],fps=30,encoded_duration_seconds=sec[-1],
               native_editable_key_frame_interval=[frames[0],frames[-1]],count_keys_per_track=383,
               max_frame_float32_time_error_seconds=terr,max_delta_to_absolute_roundoff_mm=max_round,
               local_weight_ranges=[[min(w),max(w)] for w in weights], source_vertex_count=1102,
               role_triangle_counts=[952,772])
    return geometry,frames,weights,proof

def clear_and_setup():
    need(bpy.data.filepath=="" and len(bpy.data.scenes)==1 and not bpy.data.libraries,"factory-only authoring")
    scene=bpy.context.scene
    for item in list(bpy.data.objects): bpy.data.objects.remove(item,do_unlink=True)
    for item in list(bpy.data.collections): bpy.data.collections.remove(item,do_unlink=True)
    for block in (bpy.data.meshes,bpy.data.cameras,bpy.data.lights,bpy.data.materials,bpy.data.worlds,bpy.data.images):
        for item in list(block): block.remove(item,do_unlink=True)
    scene.name="Renewal 00 · saved fold and signed flex"
    scene.world=None
    scene["Scope"]=SCOPE
    scene["Portable SHA-256"]=GLB
    scene["Original stored time reference"]="f1004.663330078125–1086.19189453125 at 30fps"
    scene.render.fps=30
    scene.render.fps_base=1.
    scene.unit_settings.system="METRIC"
    for sc in bpy.data.screens:
        for area in sc.areas:
            if area.type=="VIEW_3D":
                area.spaces.active.shading.type="SOLID"
                area.spaces.active.shading.color_type="MATERIAL"
    return scene
def configure_hygiene(scene):
    render_fill="//"+"m"*1021
    scene.render.filepath=render_fill
    need(scene.render.filepath==render_fill,"render filepath width")
    scene.render.filepath="//"
    need(scene.render.filepath=="//","render path not relative")
    browser={}
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=="FILE_BROWSER" and space.browse_mode=="FILES" and space.params is not None:
                    browser[space.as_pointer()]=space
    need(len(browser)==1,"unknown factory file-browser inventory")
    for space in browser.values():
        fill=b"//"+b"m"*1087
        space.params.directory=fill
        need(space.params.directory==fill,"file-browser path width")
        space.params.directory=b"//"
        need(space.params.directory==b"//","file-browser path not relative")
    bpy.context.preferences.filepaths.file_preview_type="NONE"
    bpy.context.preferences.filepaths.use_auto_save_temporary_files=False
    bpy.context.preferences.filepaths.save_version=0

def build(scene, geo, frames, weights):
    m=bpy.data.meshes.new("Renewal 00 · exact portable shared cage")
    m.from_pydata(geo["base"],[],geo["faces"])
    for material in geo["display"]:
        need(material["extensions"]=={"KHR_materials_unlit":{}},"source neutral material differs")
        r=bpy.data.materials.new(material["name"])
        c=material["pbrMetallicRoughness"]["baseColorFactor"]
        r.diffuse_color=c
        r.use_backface_culling=not material["doubleSided"]
        r.use_nodes=True
        r.node_tree.nodes.clear()
        emit=r.node_tree.nodes.new("ShaderNodeEmission"); emit.inputs["Color"].default_value=c
        out=r.node_tree.nodes.new("ShaderNodeOutputMaterial");r.node_tree.links.new(emit.outputs[0],out.inputs["Surface"])
        m.materials.append(r)
    for p,i in zip(m.polygons,geo["roles"]): p.material_index=i
    m.update()
    ob=bpy.data.objects.new("Renewal 00 · detached portable leaf",m)
    scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    basis=ob.shape_key_add(name="Full form (saved basis)",from_mix=False)
    kbs=[]
    for i,(name,xyz) in enumerate(zip(NAMES,geo["targets"])):
        kb=ob.shape_key_add(name=name,from_mix=False)
        kb.relative_key=basis
        kb.slider_min=-1. if i==1 else 0.
        kb.slider_max=1.
        kb.data.foreach_set("co",[v for row in xyz for v in row])
        kbs.append(kb)
    keys=m.shape_keys
    need(keys.use_relative and len(keys.key_blocks)==3 and keys.reference_key==basis
         and all(kb.relative_key==basis and not kb.mute and not kb.vertex_group for kb in kbs)
         and [(kb.slider_min,kb.slider_max) for kb in kbs]==[(0.,1.),(-1.,1.)],"lost signed shape-key binding")
    need(tuple(tuple(v.co) for v in m.vertices)==geo["base"]
         and tuple(tuple(v.co) for v in basis.data)==geo["base"]
         and tuple(tuple(p.vertices) for p in m.polygons)==geo["faces"]
         and tuple(p.material_index for p in m.polygons)==geo["roles"]
         and all(tuple(tuple(v.co) for v in kb.data)==points for kb,points in zip(kbs,geo["targets"])),
         "editable geometry or role changed")
    act=bpy.data.actions.new("Renewal 00 | saved fold + signed distal flex")
    act.id_root="KEY"
    anim=keys.animation_data_create()
    anim.action=act
    curves=[]
    for kb,ws in zip(kbs,weights):
        f=act.fcurves.new(kb.path_from_id("value"),index=0,action_group="Published saved shape weights")
        # Blender's extrapolation setter also invokes the combined deduplicating update.
        # It is applied on the empty curve only, before any valid portable samples exist.
        f.extrapolation="CONSTANT"
        f.keyframe_points.add(len(frames))
        f.keyframe_points.foreach_set("co",[v for pair in zip(frames,ws) for v in pair])
        for k in f.keyframe_points: k.interpolation="LINEAR"
        # The separate RNA callbacks sort and calculate handles without deduplication.
        f.keyframe_points.sort()
        f.keyframe_points.handles_recalc()
        need(tuple(tuple(k.co) for k in f.keyframe_points)==tuple(zip(frames,ws))
             and all(k.interpolation=="LINEAR" for k in f.keyframe_points),"key values/times changed on edit path")
        curves.append(f)
    need(len(act.fcurves)==2 and anim.action==act and len(anim.nla_tracks)==len(anim.drivers)==0
         and ob.parent is None and not ob.animation_data and len(bpy.data.actions)==1
         and len(scene.objects)==len(bpy.data.objects)==len(bpy.data.meshes)==1
         and len(bpy.data.libraries)==len(bpy.data.images)==len(bpy.data.texts)==0,
         "unexpected animation owner, attachment or external ID")
    scene.frame_start=0
    scene.frame_end=math.ceil(frames[-1])
    # Check actual local values at initial, positive and negative keys, and a negative off-key sample.
    negative=weights[1].index(min(weights[1]));positive=weights[1].index(max(weights[1]))
    a=next(i for i in range(len(frames)-1) if weights[1][i]<-.1 and weights[1][i+1]<-.1)
    mids=f32((frames[a]+frames[a+1])*.5)
    # Probe the endpoints and interior of the closest portable pair separately.
    # This does not approximate or combine those closely spaced original samples.
    least=min(range(len(frames)-1),key=lambda i:frames[i+1]-frames[i])
    close_left,close_right=frames[least:least+2]
    gap=close_right-close_left
    need(0.0002 < gap < 0.001 and least==54,"wrong close-pair identity")
    closest_mid=f32((close_left+close_right)*.5)
    def linear_input(time, values):
        i=bisect.bisect_right(frames,time)-1
        if i<0: return values[0]
        if i>=len(frames)-1: return values[-1]
        r=(time-frames[i])/(frames[i+1]-frames[i])
        return values[i]+r*(values[i+1]-values[i])
    witness=[]
    for f in (frames[0],frames[negative],frames[positive],frames[-1],mids,close_left,closest_mid,close_right):
        scene.frame_set(math.floor(f),subframe=f-math.floor(f))
        want=[linear_input(f,row) for row in weights]
        curve_values=[curve.evaluate(f) for curve in curves]
        got=[k.value for k in kbs]
        need(all(abs(x-y)<=1e-6 for x,y in zip(curve_values,want))
             and all(abs(x-y)<=1e-6 for x,y in zip(got,want)) and (want[1]>=0. or got[1]<0.),
             "local action mismatch against independent LINEAR interpolation, or negative value clamped")
        witness.append(dict(frame=f,expected_portable_linear=want,curve_values=curve_values,local_key_values=got))
    scene.frame_set(0)
    return witness

def main():
    args=sys.argv[sys.argv.index("--")+1:]
    need(len(args)==1 and os.getcwd()==os.environ["HOME"] and not Path(OUT).exists(),"fresh dedicated scratch only")
    need(bpy.app.version==(4,3,2) and digest(Path(bpy.app.binary_path))==BIN,"wrong pinned Blender runtime")
    geo,frames,ws,proof=decode(Path(args[0]))
    scene=clear_and_setup()
    proof["signed_local_presave_witness"]=build(scene,geo,frames,ws)
    configure_hygiene(scene)
    need(bpy.ops.wm.save_as_mainfile(filepath=OUT,check_existing=False,compress=False,relative_remap=False,copy=True)=={"FINISHED"}
         and 0<Path(OUT).stat().st_size<8_000_000,"editable save failed or exceeded bound")
    proof.update(blend_basename=OUT,blend_sha256=digest(Path(OUT)),blend_bytes=Path(OUT).stat().st_size,
                 author_blender_executable_sha256=BIN,source_master_opened=False,rendered=False,cold_reopened=False,scope=SCOPE)
    print("WISTERIA_RENEWAL_AUTHOR_RECEIPT",json.dumps(proof,ensure_ascii=False,allow_nan=False),flush=True)

if __name__=="__main__": main()
