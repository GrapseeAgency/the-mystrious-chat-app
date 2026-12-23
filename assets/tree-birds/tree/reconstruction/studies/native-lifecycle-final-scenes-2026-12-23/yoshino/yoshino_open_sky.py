#!/usr/bin/env python3
"""Garden Light final optics revision. Additive to the exact V2b native editable."""
import argparse,hashlib,json,math,random,struct,sys,time
from pathlib import Path
PARENT_BYTES=13_835_426
PARENT_SHA="04e5c04c32d94966ad3c625e76d1721eca5401344bffda96653df6a5fa4eeb0f"
OLD_NAME="Yoshino-One-Root-Many-Springs-Garden-Light.blend"
NAME="Yoshino-One-Root-Many-Springs-Open-Sky.blend"
SCENE="Yoshino | Open Sky"
FULL="Yoshino II | Rooted garden perspective"
DETAIL="Yoshino III | A living corymb"
TREE="Y | Continuous original woody scaffold · 1503 stored cages"
LIB="00 | Artist provenance and review gate"
RECORD="01 | Open Sky optics delta"
OFFICIAL_TAG="blender-4.3.2-linux-x64"
W,H=384,682
PROOF_FRAME=510
FRAMES=tuple(f for n,lo,hi in ((72,1,400),(36,401,508),(18,509,526),(42,527,658),(48,659,793),(36,794,865),(36,866,960))
             for f in (lo+round((hi-lo)*i/(n-1)) for i in range(n)))
assert len(FRAMES)==288 and all(a<b for a,b in zip(FRAMES,FRAMES[1:]))
GEO_NAMES=("YL2 | Distant orchard stems (new background only)",
           "YL2 | Layered orchard vegetation and neutral deep air",
           "YL2 | Soft garden-edge shrubbery")
def need(x,m):
    if not x:raise RuntimeError(m)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def c(rgb):
    def l(q):
        q=q/255
        return q/12.92 if q<=.04045 else ((q+.055)/1.055)**2.4
    return tuple(l(n) for n in rgb)+(1.,)
def ramp(nt,points):
    n=nt.nodes.new("ShaderNodeValToRGB");r=n.color_ramp;r.interpolation="EASE"
    for i,(t,col) in enumerate(points):
        e=r.elements[i] if i<2 else r.elements.new(t)
        e.position=t;e.color=c(col)
    return n
def skies(sc):
    import bpy
    w=bpy.data.worlds.new("YS | Pale blue open air and apricot horizon")
    sc.world=w;w.use_nodes=True;nt=w.node_tree;nt.nodes.clear();n=nt.nodes;l=nt.links
    co=n.new("ShaderNodeTexCoord");xyz=n.new("ShaderNodeSeparateXYZ");l.new(co.outputs["Normal"],xyz.inputs[0])
    z=n.new("ShaderNodeMath");z.operation="ABSOLUTE";l.new(xyz.outputs["Z"],z.inputs[0])
    rr=ramp(nt,[(0.,(226,222,202)),(.36,(126,174,214)),(.095,(193,208,220)),(.20,(150,189,219)),(.7,(96,151,203))]);l.new(z.outputs[0],rr.inputs[0])
    tex=n.new("ShaderNodeTexNoise");tex.inputs["Scale"].default_value=4.6;tex.inputs["Detail"].default_value=2.1
    tex.inputs["Roughness"].default_value=.53;l.new(co.outputs["Normal"],tex.inputs["Vector"])
    cloud=n.new("ShaderNodeMapRange");cloud.clamp=True;cloud.inputs["From Min"].default_value=.55
    cloud.inputs["From Max"].default_value=.82;cloud.inputs["To Max"].default_value=.23
    l.new(tex.outputs["Fac"],cloud.inputs["Value"])
    mix=n.new("ShaderNodeMixRGB");mix.blend_type="MIX";l.new(cloud.outputs[0],mix.inputs[0]);l.new(rr.outputs[0],mix.inputs[1])
    mix.inputs[2].default_value=c((239,231,218))
    sky=n.new("ShaderNodeBackground");l.new(mix.outputs[0],sky.inputs["Color"]);sky.inputs["Strength"].default_value=.90
    amb=n.new("ShaderNodeBackground");amb.inputs["Color"].default_value=c((196,219,244));amb.inputs["Strength"].default_value=.74
    rays=n.new("ShaderNodeLightPath");m=n.new("ShaderNodeMixShader");l.new(rays.outputs["Is Camera Ray"],m.inputs[0])
    l.new(amb.outputs[0],m.inputs[1]);l.new(sky.outputs[0],m.inputs[2]);out=n.new("ShaderNodeOutputWorld");l.new(m.outputs[0],out.inputs["Surface"])
def earth():
    import bpy
    m=bpy.data.materials["YL2 | Warm earth and short-meadow cover"];nt=m.node_tree;n=nt.nodes;l=nt.links
    q=next(a for a in n if a.bl_idname=="ShaderNodeOutputMaterial")
    source=q.inputs["Surface"].links[0].from_socket
    at=n.new("ShaderNodeEmission");at.inputs["Color"].default_value=c((177,190,168));at.inputs["Strength"].default_value=.88
    d=n.new("ShaderNodeCameraData");scale=n.new("ShaderNodeMapRange");scale.clamp=True
    scale.interpolation_type="SMOOTHERSTEP";scale.inputs["From Min"].default_value=16.;scale.inputs["From Max"].default_value=110.
    l.new(d.outputs["View Distance"],scale.inputs["Value"])
    mix=n.new("ShaderNodeMixShader");l.new(scale.outputs[0],mix.inputs[0]);l.new(source,mix.inputs[1]);l.new(at.outputs[0],mix.inputs[2]);l.new(mix.outputs[0],q.inputs["Surface"])
def grove(where):
    """Distant native mesh silhouettes, not canopy-shaped rocks or backdrop image cards."""
    import bpy
    r=random.Random(0xA4C219);v=[];faces=[];slots=[]
    # Match V2 camera azimuth. Sheltered 2–3.5m windbreak stands 62–111m behind specimen.
    right=(.65079,.75925);front=(.75925,-.65079)
    colors=((162,179,162),(169,183,168),(179,190,176),(185,195,182))
    mats=[]
    for i,col in enumerate(colors):
        m=bpy.data.materials.new("YS | Quiet distant windbreak "+str(i));m.use_nodes=True;t=m.node_tree;t.nodes.clear()
        e=t.nodes.new("ShaderNodeEmission");e.inputs["Color"].default_value=c(col);e.inputs["Strength"].default_value=.90
        p=t.nodes.new("ShaderNodeOutputMaterial");t.links.new(e.outputs[0],p.inputs["Surface"]);mats.append(m)
    def pos(x,d,z):
        return (right[0]*x-front[0]*d,right[1]*x-front[1]*d,z)
    for k in range(43):
        band=(k%2);d=62.+42.*band+r.uniform(-4,6);x=(k//2-10)*(3.1+1.1*band)+r.uniform(-1.05,1.05)
        h=r.uniform(1.8,3.4);z0=-.54
        # Branchlines remain small behind the stippled leaf hull, whose airy edges break up light.
        x2=x+r.uniform(-.21,.22)
        a=len(v);v.extend([pos(x-.11,d,z0),pos(x+.10,d,z0),pos(x2+.045,d,z0+h*.86),pos(x2-.055,d,z0+h*.86)])
        faces.append((a,a+1,a+2,a+3));slots.append(1+band)
        for i in range(r.randint(70,110)):
            t=r.random();an=r.uniform(0,2*math.pi);u=math.sqrt(t)
            xx=x2+math.cos(an)*u*r.uniform(.65,1.19);zz=z0+h*(.61+.36*math.sin(an)*u)
            radius=r.uniform(.07,.22)*(1.+band*.22);k0=len(v)
            v.extend(pos(xx+radius*math.cos(j*math.pi/3),d+r.uniform(-.11,.11),zz+radius*.83*math.sin(j*math.pi/3)) for j in range(6))
            faces.append(tuple(range(k0,k0+6)));slots.append(min(3,band+int(r.random()<.38)+int(r.random()<.10)))
    need(len(faces)<5400,"far native silhouette face cap")
    me=bpy.data.meshes.new("YS | Small distant windbreak mesh");me.from_pydata(v,[],faces);me.update()
    for x in mats:me.materials.append(x)
    for i,p in enumerate(me.polygons):p.material_index=slots[i]
    ob=bpy.data.objects.new("YS | Stippled far hedgerow · 62–111 metres",me);where.objects.link(ob)
    ob.visible_shadow=False
    return {"faces":len(faces),"metric_depth_m":[58,111],"tree_height_m":[1.8,3.4]}
def lighting(sc):
    import bpy
    for name,en,color in (("YL2 | Low warm light through spring air",2.12,(1.,.887,.735)),
                          ("YL2 | Cool broad canopy fill",310.,(.75,.88,1.)),
                          ("YL2 | Warm side separation",380.,(1.,.90,.77))):
        l=bpy.data.lights[name];l.energy=en;l.color=color
        if l.type=="SUN":l.angle=.17
    sc.view_settings.exposure=.08
    try:sc.view_settings.look="AgX - Medium High Contrast"
    except TypeError:raise RuntimeError("Exact 4.3.2 AgX look is absent")
def rig_digest(sc):
    import numpy as np
    tree=sc.objects[TREE];coh=sorted((o for o in sc.objects if o.name.startswith("Y | ") and " cohort " in o.name),key=lambda o:o.name)
    need(len(tree.data.vertices)==116419 and len(coh)>=14,"required V2b wood/cohorts absent")
    h=hashlib.sha256();block=np.empty(len(tree.data.vertices)*3,dtype=np.float32)
    for b in tree.data.shape_keys.key_blocks:
        h.update(b.name.encode()+b"\0");b.data.foreach_get("co",block);h.update(block.tobytes())
    for o in [tree,*coh]:
        h.update(o.name.encode()+b"\0");h.update(o.data.name.encode()+b"\0")
        a=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get("co",a);h.update(a.tobytes())
        h.update(str(len(o.data.polygons)).encode())
        for m in o.modifiers:
            h.update(m.name.encode()+b"\0"+m.type.encode()+b"\0")
            if m.type=="NODES":h.update(m.node_group.name.encode()+b"\0")
    return h.hexdigest(),len(coh)
def portrait(sc,orig):
    import bpy
    from mathutils import Vector
    sc.camera=orig;orig.data.lens=46.
    # Compute actual attached corymb center from the native dependency graph, not a proxy/prediction.
    sc.frame_set(518);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
    front=orig.location.copy();front.z=0.;front.normalize()
    right=Vector((-front.y,front.x,0.))
    crowd=[]
    for row in dg.object_instances:
        if not row.is_instance or row.parent is None or not row.parent.original.name.startswith("Y | flower cohort "):continue
        p=row.matrix_world.translation.copy();x=right.dot(p);d=front.dot(p)
        if 3.7<p.z<6.10 and .32<x<2.52:crowd.append((p,x,d))
    need(len(crowd)>90,"no original bloom corymbs in spring-detail domain")
    # Favor one dense forward spray. Grounded side of the scene, not a generic detached blossom.
    choices=[]
    for x in (.64,.94,1.24,1.54,1.84,2.14):
        for z in (4.15,4.45,4.75,5.05,5.35,5.65):
            a=[p for p,u,d in crowd if abs(u-x)<.46 and abs(p.z-z)<.38]
            if len(a)>=18:
                b=sorted(a,key=lambda p:front.dot(p),reverse=True)[:max(15,len(a)*3//5)]
                choices.append((len(a)+8.*sum(front.dot(p) for p in b)/len(b),b))
    need(choices,"sufficient original detailed spring cluster not found")
    leafs=max(choices,key=lambda kv:kv[0])[1];q=sum(leafs,Vector((0,0,0)))/len(leafs)
    data=bpy.data.cameras.new(DETAIL);data.sensor_fit="VERTICAL";data.sensor_height=24.;data.lens=62.
    data.clip_start=.035;data.clip_end=280.;data.dof.use_dof=True;data.dof.aperture_fstop=4.0
    ob=bpy.data.objects.new(DETAIL,data);orig.users_collection[0].objects.link(ob)
    # Very slow native slide through an actual spring spray. No shift in the tree/season clock.
    for f,k in ((509,-.075),(518,0.),(526,.092)):
        p=q+front*5.15+right*k+Vector((0.,0.,.08))
        ob.location=p;ob.rotation_euler=(q-p).to_track_quat("-Z","Y").to_euler()
        data.dof.focus_distance=(q-p).length
        ob.keyframe_insert("location",frame=f);ob.keyframe_insert("rotation_euler",frame=f)
    sc.camera=orig
    return {"center_m":list(q),"count_source_focus_corymbs":len(leafs),"window":[509,526],"lens_mm":62}
def settings(sc,n):
    r=sc.render;r.engine="CYCLES";r.resolution_x=W;r.resolution_y=H;r.resolution_percentage=100
    r.threads_mode="FIXED";r.threads=2;r.use_persistent_data=False;r.use_stamp=False;r.film_transparent=False
    r.image_settings.file_format="PNG";r.image_settings.color_mode="RGB";r.image_settings.color_depth="8";r.image_settings.compression=35
    s=sc.cycles;s.device="CPU";s.samples=n;s.use_denoising=True;s.denoiser="OPENIMAGEDENOISE"
    s.denoising_prefilter="ACCURATE";s.denoising_use_gpu=False;s.denoising_input_passes="RGB_ALBEDO_NORMAL"
    s.use_adaptive_sampling=True;s.adaptive_min_samples=8;s.adaptive_threshold=.042
    # Fixed sample seed across source times avoids avoidable sample-noise shimmer in the denoised sequence.
    s.seed=355;s.use_animated_seed=False
def identity(sc):
    import bpy
    need(bpy.app.version==(4,3,2) and sc.frame_start==1 and sc.frame_end==960 and sc.render.fps==24,"wrong native source identity")
    old=json.loads(bpy.data.texts[LIB].as_string())
    need(old["edition"]=="Garden Light | native art revision 2" and old["source_wood_vertices"]==116419,"unrecognized V2b native source")
def author(sc,src,out):
    import bpy
    identity(sc);need(src.name==OLD_NAME and src.stat().st_size==PARENT_BYTES and sha(src)==PARENT_SHA and sc.name=="Yoshino | One Root, Many Springs II","wrong exact V2b provenance")
    before=rig_digest(sc)
    for k in GEO_NAMES:
        ob=sc.objects.get(k);need(ob is not None and ob.type=="MESH","V2b proxy backdrop identity differs")
        mesh=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
        if mesh.users==0:bpy.data.meshes.remove(mesh)
    near=sc.objects["YL2 | Continuous garden earth to atmospheric horizon"]
    far=grove(near.users_collection[0]);skies(sc);earth();lighting(sc)
    detail=portrait(sc,sc.objects[FULL]);settings(sc,16);sc.name=SCENE
    need(rig_digest(sc)==before,"tree geometry data or growth/season collections unexpectedly changed")
    # Leave default editable camera full and at starting frame. Detail is only taken in the film cut.
    sc.camera=sc.objects[FULL];sc.frame_set(1);sc.render.filepath="//Render/"
    bpy.data.texts.new(RECORD).write(json.dumps({"parent_sha256":PARENT_SHA,"unchanged_growth_and_organ_geometry_sha256":before[0],
       "cohorts":before[1],"removed_background_only":GEO_NAMES,"far":far,"spring_detail":detail,
       "scope":"New atmospheric garden, visible spring insert and official native Cycles OIDN output path. No plant, seasonal rig, archive or predecessor change."},indent=2))
    p=out/NAME;need(not p.exists(),"fresh additive output only")
    bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
    need(p.is_file() and 1_000_000<p.stat().st_size<90_000_000 and sha(src)==PARENT_SHA,"editable/source changed")
    print("YOSHINO_NATIVE_EDITABLE_SAVED",p.stat().st_size,sha(p),flush=True)
def draw(sc,src,out,mode,start,count,expected):
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    identity(sc)
    note=json.loads(bpy.data.texts[RECORD].as_string())
    need(sc.name==SCENE and note["parent_sha256"]==PARENT_SHA and rig_digest(sc)[0]==note["unchanged_growth_and_organ_geometry_sha256"],"wrong current editable rig")
    need(src.name==NAME and sha(src)==expected,"independent editable pin does not match")
    items=[(-1,PROOF_FRAME)] if mode=="proof" else [(n,FRAMES[n]) for n in range(start,start+count)]
    settings(sc,16)
    rows=[]
    for i,f in items:
        t=time.monotonic();sc.camera=sc.objects[DETAIL if i>=0 and 509<=f<=526 else FULL];sc.frame_set(f)
        if i<0:
            dg=bpy.context.evaluated_depsgraph_get();cam=sc.camera.evaluated_get(dg)
            root=world_to_camera_view(sc,cam,Vector((0,0,0)))
            need(abs(root.x-.5)<.017 and .060<=root.y<=.332,"full portrait lost the original root")
            bloom=sum(x.is_instance and x.parent is not None and x.parent.original.name.startswith("Y | flower cohort ") for x in dg.object_instances)
            need(bloom>=1800,"current original-derived corymb bank did not evaluate")
        p=out/(f"Yoshino-Open-Sky-Proof-f{f:04d}.png" if i<0 else f"Yoshino-Open-Sky-{i:04d}.png")
        need(not p.exists(),"native output can't overwrite")
        sc.render.filepath=str(p)
        need(bpy.ops.render.render(write_still=True)=={"FINISHED"} and 1024<p.stat().st_size<4_000_000,"missing bounded official render")
        with p.open("rb") as file:head=file.read(24)
        need(head[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack_from(">II",head,16)==(W,H),"native frame dimensions")
        r={"frame":f,"film_index":i,"camera":sc.camera.name,"file":p.name,"bytes":p.stat().st_size,"sha256":sha(p),"wall_s":round(time.monotonic()-t,3)}
        print("YOSHINO_NATIVE_NEW_VARIANT_BEAUTY",json.dumps(r,separators=(",",":")),flush=True);rows.append(r)
    need(sha(src)==expected,"film/proof must not save its source")
    with (out/"Yoshino-Open-Sky-Native-Frames.json").open("x") as f:
        json.dump({"schema":"anuxeve.yoshino.open-sky-frames.v3","mode":mode,"editable_sha256":expected,"owner_source_unchanged":True,
        "frame_rate":16,"width":W,"height":H,"samples":16,"denoiser":"OPENIMAGEDENOISE","frames":rows},f,sort_keys=True,indent=2)
def main():
    import bpy
    p=argparse.ArgumentParser();p.add_argument("--mode",choices=("author","proof","film"),required=True)
    p.add_argument("--out",type=Path,required=True);p.add_argument("--sha",required=True)
    p.add_argument("--start",type=int,default=0);p.add_argument("--count",type=int,default=0)
    a=p.parse_args(sys.argv[sys.argv.index("--")+1:]);src=Path(bpy.data.filepath).resolve()
    need(a.out.is_dir() and not a.out.is_symlink() and not list(a.out.iterdir()),"native fresh output")
    need(a.mode!="film" or (0<=a.start<len(FRAMES) and 1<=a.count<=8 and a.start+a.count<=len(FRAMES)),"native film fixed batch")
    sc=bpy.context.scene
    if a.mode=="author":
        need(a.sha==PARENT_SHA,"author is V2b optics only");author(sc,src,a.out)
    else:draw(sc,src,a.out,a.mode,a.start,a.count,a.sha)
if __name__=="__main__":main()
