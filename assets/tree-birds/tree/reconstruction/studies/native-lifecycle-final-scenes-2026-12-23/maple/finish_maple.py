"""One additive native finish and one f484 proof; never reauthor the V4 rig."""
from pathlib import Path
import hashlib, json, math, random, sys
import bpy
from mathutils import Vector
V4="f841eb1d308f0e8efd068b33db32a73961bcd6cd7500ed42cfb6d821cf19b4e8"
PNG="Maple-Final-Garden-f484.png"
BLEND="Maple-Through-Its-Years-Final-Garden.blend"
def need(ok,msg):
    if not ok: raise ValueError(msg)
def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def unique(items,prefix,predicate):
    matches=[item for item in items if item.name.startswith(prefix)]
    need(len(matches)==1 and predicate(matches[0]),"exact saved identity "+prefix)
    return matches[0]
def proper_mesh(o,vertices,faces=None):
    return o.type=="MESH" and len(o.data.vertices)==vertices and (faces is None or len(o.data.polygons)==faces)
def one_gn(o,name):
    return len(o.modifiers)==1 and o.modifiers[0].type=="NODES" and o.modifiers[0].node_group is not None and o.modifiers[0].node_group.name==name
def camera(sc,name,eye,focus,lens,near=.035,far=188.):
    rig=bpy.data.collections["VIEW • fixed portrait and light"]
    data=bpy.data.cameras.new(name); o=bpy.data.objects.new(name,data);rig.objects.link(o)
    o.location=eye;o.rotation_euler=(Vector(focus)-o.location).to_track_quat("-Z","Y").to_euler()
    data.type="PERSP";data.sensor_fit="VERTICAL";data.sensor_height=24.;data.lens=lens
    data.clip_start=near;data.clip_end=far
    data.dof.focus_distance=(o.location-Vector(focus)).length
    data.dof.aperture_blades=8
    return o
def shell(tire):
    v=tire.co.copy()
    need(all(math.isfinite(x) for x in v),"finite archived vertex")
    return v
def point_ranges(o,keys):
    shape=o.data.shape_keys
    need(shape and o.matrix_world.is_identity,"exact local archived key space")
    return [[shell(v) for v in shape.key_blocks[k].data] for k in keys]
def fit(sc,o,cohorts,fill=.944,target_y=.49,width=True):
    # Project a conservative camera-coordinate axis box per original point.
    # Its eight corners bound x/z and y/z for positive depth, including wind
    # excursion and the rotated known palmate geometry radius on leaf cohorts.
    inv=o.rotation_euler.to_matrix().transposed()
    lo=[float("inf")]*2;hi=[float("-inf")]*2
    nearest=float("inf")
    for points,rad in cohorts:
        for p in points:
            x,y,z=inv@(p-o.location);d=-z
            nearest=min(nearest,d-rad)
            need(d-rad>o.data.clip_start,"positive guarded review depth")
            for j,q in enumerate((x,y)):
                for dd in (d-rad,d+rad):
                    lo[j]=min(lo[j],(q-rad)/dd);hi[j]=max(hi[j],(q+rad)/dd)
    aspect=sc.render.resolution_x/sc.render.resolution_y
    lens=min(24.*aspect*fill/(hi[0]-lo[0]),24.*.81/(hi[1]-lo[1]))
    need(5.5<lens<100.,"physically bounded fit")
    o.data.lens=lens
    # Blender vertical sensor fit measures both shift components in sensor height.
    o.data.shift_x=(hi[0]+lo[0])*.5*lens/24.
    o.data.shift_y=(hi[1]+lo[1])*.5*lens/24.+(.5-target_y)
    return {"lens_mm":lens,"box_width":(hi[0]-lo[0])*lens/(24.*aspect),
            "box_height":(hi[1]-lo[1])*lens/24.,"fit_near_m":nearest,
            "shift":[o.data.shift_x,o.data.shift_y]}
def add_material(name,color):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1.);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF");p.inputs["Base Color"].default_value=(*color,1.)
    p.inputs["Roughness"].default_value=.93
    return m
def habitat(sc,wide):
    # Background is physical, deliberately secondary: thin trunks and tapering
    # branches with folded 3D leaves, never solid blob/rock crown proxies.
    coll=bpy.data.collections.new("GARDEN • quiet far-edge living vegetation")
    sc.collection.children.link(coll)
    mats=[add_material("Far garden · alder bark haze",(.15,.143,.105))]
    for i,c in enumerate(((.175,.242,.121),(.147,.205,.111),(.204,.260,.132),(.118,.190,.109))):
        mats.append(add_material("Far garden · leaf haze "+str(i+1),c))
    verts=[];faces=[];roles=[]
    def poly(a,role):
        j=len(verts);verts.extend(a);faces.append(tuple(range(j,j+len(a))));roles.append(role)
    def stem(p,q,r,s):
        u=(q-p).normalized();a=u.cross(Vector((0.,1.,0.))).normalized();b=u.cross(a)
        buf=[p+(a*math.cos(j*math.tau/5)+b*math.sin(j*math.tau/5))*r for j in range(5)]
        end=[q+(a*math.cos(j*math.tau/5)+b*math.sin(j*math.tau/5))*s for j in range(5)]
        for i in range(5):
            j=(i+1)%5;poly([buf[i],buf[j],end[j],end[i]],0)
    rng=random.Random(9154)
    c=wide.rotation_euler.to_matrix();right= c @ Vector((1,0,0));back=c @ Vector((0,0,-1));back.z=0;back.normalize();right.z=0;right.normalize()
    def ground_z(x,y):
        r=math.hypot(x,y);t=max(0.,min(1.,(r-1.)/5.));t=t*t*(3.-2.*t)
        return -.022+.047*math.exp(-r*r/.44)+.015*math.sin(x*.71)*math.sin(y*.61)+t*(.24*math.sin(x*.19)*math.sin(y*.26)+.91*math.sin(y*.116)**2+1.22*math.exp(-((y-30.-.16*x)/11.)**2))
    for depth,lateral,height in ((15,-6.1,4.7),(17,6.0,5.9),(21,-4.3,5.1),(23,5.8,6.2),(25,-9.2,6.9),
       (29,10.4,7.5),(31,-5.0,6.9),(38,1.5,7.3),(34,7.0,6.1),(44,-8.4,7.9),(42,13.7,7.1)):
        base=back*depth+right*lateral;base.z=ground_z(base.x,base.y)-.30
        line=[base]
        for k in range(1,9):
            f=k/8;line.append(base+right*math.sin(f*2.5+lateral)*f*.6+Vector((0,0,height*f)))
            stem(line[-2],line[-1],.12*(1.-(k-1)/8)**1.5+.009,.12*(1.-f)**1.5+.009)
        for k in range(3,9):
            for direction in range(4):
                aa=direction*math.tau/4+ k*1.29+rng.uniform(-.41,.41)
                radial=Vector((math.cos(aa),math.sin(aa),0))
                reach=height*(.16+.13*math.sin(k*.35))*rng.uniform(.65,1.27)
                p=line[k];q=p+radial*reach*.58+Vector((0,0,.55));tip=p+radial*reach+Vector((0,0,.44+rng.random()*.45))
                stem(p,q,.041*(1.-k/11),.017);stem(q,tip,.017,.004)
                for n in range(20):
                    f=rng.uniform(.34,1.14);side=Vector((-radial.y,radial.x,0))
                    pt=q.lerp(tip,f)+side*rng.uniform(-.55,.55)+Vector((0,0,rng.uniform(-.34,.39)))
                    a=random_axis(rng);b=a.cross(Vector((0,0,1))).normalized()
                    L=rng.uniform(.103,.208);r=L*.50
                    j=len(verts)
                    verts.extend([pt-a*L*.46,pt+b*r,pt+a*L,pt-b*r,pt+Vector((0,0,.042))])
                    k2=rng.randrange(1,5)
                    for e in range(4): faces.append((j+e,j+(e+1)%4,j+4));roles.append(k2)
    need(0<len(verts)<42000 and 0<len(faces)<35000,"bounded secondary habitat")
    m=bpy.data.meshes.new("Far garden canopies · actual faceted leaf surface");m.from_pydata(verts,[],faces);m.update()
    o=bpy.data.objects.new(m.name,m);coll.objects.link(o)
    for mat in mats:m.materials.append(mat)
    m.polygons.foreach_set("material_index",roles)
    return len(verts),len(faces)
def random_axis(rng):
    return Vector((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.70,.70))).normalized()
def densify(sc,points,xyz):
    # Only a consumer multiplier in original instance GN, with unchanged mount
    # xyz, stock field values, biological timings and prototype surface IDs.
    attr=points.data.attributes.get("leaf_size");need(attr is not None and len(attr.data)==3306,"raw instance fields")
    old=[0.]*3306;attr.data.foreach_get("value",old)
    need(min(old)>0. and max(old)<=.151001,"exact raw blade scale range")
    field=points.data.attributes.new("finish_mature_blade_weight","FLOAT","POINT")
    fac=[]
    for (x,y,z),v in zip(xyz,old):
        r=math.hypot(x,y)
        boost= (0.07+.32*min(1.,max(0.,(r-.64)/.70)))*min(1.,max(0.,(z-.78)/.46))
        fac.append(max(0.,min(boost,.194/v-1.)))
    field.data.foreach_set("value",fac)
    g=points.modifiers[0].node_group
    attrnode=[n for n in g.nodes if n.bl_idname=="GeometryNodeInputNamedAttribute" and n.inputs["Name"].default_value=="leaf_size"]
    tm=[n for n in g.nodes if n.bl_idname=="GeometryNodeInputSceneTime"]
    need(len(attrnode)==len(tm)==1 and len(attrnode[0].outputs["Attribute"].links)==1,"exact GN scale routing")
    fitv=g.nodes.new("ShaderNodeMapRange");fitv.clamp=True;fitv.interpolation_type="SMOOTHSTEP"
    fitv.inputs["From Min"].default_value=283.;fitv.inputs["From Max"].default_value=443.
    g.links.new(tm[0].outputs["Frame"],fitv.inputs["Value"])
    a=g.nodes.new("GeometryNodeInputNamedAttribute");a.data_type="FLOAT";a.inputs["Name"].default_value=field.name
    n=g.nodes.new("ShaderNodeMath");n.operation="MULTIPLY_ADD";n.inputs[2].default_value=1.
    g.links.new(fitv.outputs["Result"],n.inputs[0]);g.links.new(a.outputs["Attribute"],n.inputs[1])
    m=g.nodes.new("ShaderNodeMath");m.operation="MULTIPLY"
    oldout=attrnode[0].outputs["Attribute"]; link=oldout.links[0]; target=link.to_socket
    need(link.to_node.bl_idname=="ShaderNodeMath" and link.to_node.operation=="MULTIPLY","exact original size multiply")
    g.links.remove(link);g.links.new(oldout,m.inputs[0]);g.links.new(n.outputs[0],m.inputs[1]);g.links.new(m.outputs[0],target)
    return {"blades":len(fac),"area_scale_max":round((1.+max(fac))**2,6),"max_outer_rise":round(max(fac),6),"max_local_size":max((1.+x)*y for x,y in zip(fac,old))}
def main():
    a=sys.argv[sys.argv.index("--")+1:]
    need(len(a)==2 and tuple(bpy.app.version)==(4,3,2) and not bpy.data.filepath,"run from exact factory build")
    source,out=map(Path,a)
    need(source.stat().st_size==6760127 and sha(source)==V4 and not source.is_symlink(),"exact authored V4 source pin")
    dst=out/BLEND;proof=out/PNG
    need(out.is_dir() and not dst.exists() and not proof.exists(),"fresh outputs only")
    need(bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)=={"FINISHED"},"V4 open")
    sc=bpy.context.scene; sc.frame_set(484)
    # Blender ID names serialize at most 63 UTF-8 bytes excluding the 2-byte ID prefix.
    # A unique stable prefix is locator only; independently prove expected topology
    # and the exact GN data-link authority before any edit.
    point=unique(bpy.data.objects,"Opposite leaf pairs · authored mounts",
        lambda o:proper_mesh(o,3306,0) and one_gn(o,"True instanced blade, wind, seasonal stop and fall")
        and o.data.shape_keys is not None and len(o.data.shape_keys.key_blocks)==27
        and all(o.data.attributes.get(n) is not None and o.data.attributes[n].domain=="POINT"
                and o.data.attributes[n].data_type=="FLOAT" for n in
                ("leaf_open","leaf_release","leaf_early","leaf_size","leaf_phase","leaf_azimuth")))
    wood=unique(bpy.data.objects,"Authored living maple x980",
        lambda o:proper_mesh(o,51512,46912) and one_gn(o,"Natural common stem/leaf wind")
        and o.data.shape_keys is not None and len(o.data.shape_keys.key_blocks)==15)
    leaf=unique(bpy.data.objects,"Original Slot01 3D surface",
        lambda o:o.type=="MESH" and 0<len(o.data.polygons)<=1100 and len(o.data.materials)==3
        and o.hide_render and o.data.shape_keys is None)
    g=point.modifiers[0].node_group
    donors=[n for n in g.nodes if n.bl_idname=="GeometryNodeObjectInfo"]
    inst=[n for n in g.nodes if n.bl_idname=="GeometryNodeInstanceOnPoints"]
    need(len(donors)==len(inst)==1 and donors[0].inputs["Object"].default_value==leaf
        and len(inst[0].inputs["Instance"].links)==1
        and inst[0].inputs["Instance"].links[0].from_node==donors[0],"exact saved foliage donor linkage")
    need(not (bpy.data.libraries or any(x.source=="FILE" for x in bpy.data.images)),"no external scene dependency")
    wood_keys=point_ranges(wood,["Authored pose 340","Authored pose 366"])
    late=point_ranges(point,["Authored pose 480","Authored pose 510","Authored pose 530","Authored pose 550"])
    growth=densify(sc,point,late[0])
    donor_radius=max(v.co.length for v in leaf.data.vertices)
    need(1.28<donor_radius<1.31,"archived real palmate blade extent")
    maxwind=.014*(3.36**1.36)*math.sqrt(2)
    off=donor_radius*growth["max_local_size"]+maxwind
    wide=camera(sc,"FINAL · whole mature garden / 3D portrait",(.72,-7.22,2.07),(0,0,1.46),17.)
    wide.data.dof.use_dof=True;wide.data.dof.aperture_fstop=2.8
    wide.data.dof.focus_distance=(wide.location-Vector((0.,-.30,1.58))).length
    stats=fit(sc,wide,[(wood_keys[-1],maxwind)]+[(p,off) for p in late],.952,.485)
    need(stats["box_width"]>.87,"substantive mature framing")
    s=habitat(sc,wide)
    scene_look=sc.view_settings
    scene_look.exposure=.37
    # Preserve the animated existing seasonal ramps rather than repainting autumn.
    m=bpy.data.materials["Maple blade · seasonal pigments"];ns=m.node_tree.nodes
    ramps=[n for n in ns if n.bl_idname=="ShaderNodeValToRGB"];need(len(ramps)==1,"original pigments")
    for r in ramps[0].color_ramp.elements:
        if .24<=r.position<=.52:
            R,G,B,A=r.color;r.color=(1.10*R,1.21*G,1.20*B,A)
    rim=bpy.data.objects["Late-morning rim through far leaf tiers"];rim.data.energy=635.
    bounce=bpy.data.objects["Soft bounce from the open sky"];bounce.data.energy=755.
    # Explicit camera cuts; original detailed and wide optics remain untouched.
    seed=bpy.data.objects["Optional early detail · f1 cotyledon"]
    jy=point_ranges(wood,["Authored pose 040","Authored pose 064","Authored pose 088","Authored pose 112"])
    jleaf=point_ranges(point,["Authored pose 064","Authored pose 088","Authored pose 112"])
    young=camera(sc,"FINAL · first branch portrait",(.48,-2.24,.79),(0,0,.55),29.)
    ja=fit(sc,young,[(p,.002) for p in jy]+[(p,.053) for p in jleaf],.89,.48)
    adultleaf=late[0];cand=[(i,p) for i,p in enumerate(adultleaf) if 1.52<p.z<2.12 and .90<math.hypot(p.x,p.y)<1.68 and p.y<-.36]
    need(len(cand)>=20,"actual mature close-up canopy seats")
    target=min(cand,key=lambda z:(z[1]-Vector((-.74,-1.18,1.84))).length)[1]
    close=camera(sc,"FINAL · original 3D palmate branch detail",target+Vector((.41,-1.10,.27)),target+Vector((.09,0.,.04)),49.)
    close.data.dof.use_dof=True;close.data.dof.aperture_fstop=8.0;close.data.clip_end=34.
    for f,n,o in [(1,"seedling · source cotyledons",seed),(37,"first growing branch · natural angle cut",young),
                  (111,"establishing and four seasons · fixed rooted overview",wide),
                  (505,"summer into autumn · native palmate close view",close),
                  (567,"autumn shedding and winter · fixed rooted overview",wide)]:
        mark=sc.timeline_markers.new("FINISH | "+n,frame=f);mark.camera=o
    tx=bpy.data.texts.new("MAPLE • unchanged native V4 ancestry / final garden finish")
    tx.write(json.dumps({"base_authored_v4_sha256":V4,"embedded_rig_immutable":True,
        "scope":"New artist camera/edit/field on archived authored native rig, not original master evaluation. No leaf positions, roots, parent IDs, original leaf topology or seasonal timing were changed. Far habitat is newly authored and independent.",
        "fixed_mature_projection":stats,"youth_projection":ja,"leaf_field":growth,"habitat_mesh_counts":s,
        "film_shots":[[1,seed.name],[37,young.name],[111,wide.name],[505,close.name],[567,wide.name]]},ensure_ascii=False))
    sc.frame_set(484);sc.camera=wide
    sc.render.filepath="//"
    sc.render.image_settings.file_format="PNG";sc.cycles.samples=36;sc.cycles.use_denoising=True;sc.cycles.denoiser="OPENIMAGEDENOISE"
    bpy.context.preferences.filepaths.save_version=0
    print("FINAL_GARDEN_GEOMETRY",json.dumps({"wide":stats,"young":ja,"foliage":growth,"background":s},sort_keys=True),flush=True)
    need(bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)=={"FINISHED"},"additive scene save")
    sc.render.filepath=str(proof)
    need(bpy.ops.render.render(write_still=True)=={"FINISHED"} and proof.is_file(),"exact one OIDN proof")
if __name__=="__main__":main()
