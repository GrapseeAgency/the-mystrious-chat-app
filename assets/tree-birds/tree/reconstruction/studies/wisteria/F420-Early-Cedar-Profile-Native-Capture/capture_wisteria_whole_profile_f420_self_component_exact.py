"""Capture one admitted original Wisteria stage as bounded evaluated geometry. Never save or render the master."""
import array,collections,hashlib,json,math,os,re,struct,sys,zipfile
from pathlib import Path
import bpy
from mathutils import Vector

MASTER="89393149a79ca64866d43ec2093e9635107fb79ef039792d911e3398063335a5"
BLENDER="0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4"
SCENE="Ochiba • Japanese wisteria"; SWEEP="Sweep · hide this for transparent film"
STAGES={420:("original early cedar training","Fujidana · matched front")}
CEDAR={f"Fujidana · {role} {x}" for role,seq in {
 "cedar upright":("1.1","1.2","2.1","2.2"),"long mortised header":("1","2"),"upright cross head":("1","2"),
 "upper batten":tuple("123456"),"raised bearing":tuple(f"{i}.{j}" for i in (1,2,3,4,6) for j in (1,2)),
 "seated knee":("1.1.0.1","1.1.1.0","1.2.0.-1","1.2.1.0","2.1.-1.0","2.1.0.1","2.2.-1.0","2.2.0.-1")}.items() for x in seq}
ROOT="A · Wisteria | Root collar"
BRAID={ROOT,"Mature twin · 0","Mature twin · 1"}
EARLY={"A · stem","Fujidana · cedar upright 1.1","Fujidana · cedar upright 2.1",
       "Fujidana · long mortised header 1","Fujidana · long mortised header 2"}
WOOD=("A · stem","A · root","A · arm","Root toe • ","Mature twin · ","Twining stem · ","Cambium · ",
      "Buttress · ","Crevice · ","Raised seam · ","New leader · ","Fujidana · loose young loop ","Fujidana · first split stake")
FOLIAGE=("Nokori · rested leaf ","Unfurling pinna • ","Renewal · ")
PACK=42*1024**2; DECODE=128*1024**2; OBJMAX=12000; VMAX=3600000; TRIMAX=6500000
def need(ok,msg):
    if not ok:raise RuntimeError(msg)
def hf(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()
def js(x):return json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(",",":")).encode()
def original(ob):
    o=ob.original
    need(o.library is None and o.override_library is None,"external owner")
    return o
def label(ob):return original(ob).name_full
def matrix(m):
    a=[float(v) for r in m for v in r]
    need(len(a)==16 and all(math.isfinite(v) for v in a),"invalid source 4x4")
    return a
def lineage(ob):
    p=original(ob).parent;out=[]
    while p:
        n=p.name_full;need(n not in out and len(out)<32,"invalid parent chain")
        out.append(n);p=p.parent
    return out
def kind(n,pp):
    shoulder=next((int(re.fullmatch(r"Shoulder ([0-5]) · support pivot",p)[1]) for p in pp
                   if re.fullmatch(r"Shoulder ([0-5]) · support pivot",p)),None)
    if n==SWEEP:return "studio_only",None
    if n.startswith("Fujidana · Mejiro · "):return "bird",None
    if n in CEDAR:return "cedar",None
    if n in BRAID:return "braid",shoulder
    if "__leaf__" in n or n.startswith(FOLIAGE):return "leaf",shoulder
    if "__raceme__" in n or "__pod__" in n or "__seed__" in n:return "seasonal_organ",shoulder
    if n.startswith(WOOD):return "wood",shoulder
    if shoulder is not None:return "other_source_shoulder",shoulder
    raise RuntimeError("unclassified active surface: "+n)

ROLE_MANIFEST_SHA="085d75ad3a5ae4c7c14f3d1cbcb873aadac4d543adeea7a4c0d7adcd68712342"
def phase(stage, name, **counts):
    print("WISTERIA_PROFILE_PHASE", json.dumps(dict(stage=stage,phase=name,**counts),separators=(",",":")),flush=True)

def read_source_roles(f):
    need(f==420,"only the pinned original early stage is supported")
    p=Path(__file__).with_name("f420-exact-scene-role-manifest.json")
    need(0<p.stat().st_size<2*1024**2 and hf(p)==ROLE_MANIFEST_SHA,"wrong role manifest bytes")
    a=json.loads(p.read_bytes())
    need(a["source_sha256"]==MASTER and a["frame"]==f and a["schema"]==1
         and len(a["rows"])+sum(a["held"].values())==12284,"wrong original stage roster")
    return a

def active_collection(s,vl,names):
    c=s.collection; layer=vl.layer_collection
    need(c.name==names[0] and layer.collection==c,"wrong source scene collection")
    for n in names[1:]:
        c=c.children.get(n);layer=layer.children.get(n)
        need(c is not None and layer is not None and layer.collection==c and not layer.exclude
             and not layer.hide_viewport and not c.hide_render and not c.hide_viewport,
             "authored active collection mismatch: "+n)
    return c


FIBRE_SHA="3e7093e5776e0f56b91c89eb69a8685de38e1a2363b002fdf56be881c36fc9e1"
def read_fibre_witness():
    path=Path(__file__).with_name("f420-exact-fibre-source-witness.json")
    need(0<path.stat().st_size<16*1024 and hf(path)==FIBRE_SHA,"f420 exact fibre witness pin")
    x=json.loads(path.read_bytes())
    ss={r["owner"]:r for r in x["rows"]}
    need(x["source_sha256"]==MASTER and x["frame"]==420 and len(ss)==len(x["rows"])==8,"f420 fibre witness identity")
    return ss


# Blender 4.3.2 object_dupli.cc creates the root mesh component of an
# evaluated legacy Curve as a self-carried native iterator instance.
# Keep both witnessed rows and only one exact-equal surface placement.
FIBRE_COMPONENT_PID=(0,)+(2147483647,)*7
CARRIER_SOURCE_SHA="a6f6d32e8926d4414e96d4568fc6c33d831017183f2054194044f3895e12c980"
def world_f32(m):
    return struct.pack("<16f",*matrix(m))
def rgba_f32(c):
    t=tuple(float(x) for x in c)
    need(len(t)==4 and all(math.isfinite(x) for x in t),"nonfinite original colour")
    return struct.pack("<4f",*t)

def exact_mesh_fingerprint(g, name):
    c=len(g.loops)
    need(0<len(g.vertices)<=10000 and 0<len(g.polygons)<=10000 and 0<c<=40000 and len(g.corner_normals)==c,
         "invalid exact fibre mesh-component domain: "+name)
    g.calc_loop_triangles()
    a=hashlib.sha256()
    a.update(js([len(g.vertices),c,len(g.polygons),len(g.loop_triangles),[u.name for u in g.uv_layers],
                 [label(m) if m is not None else None for m in g.materials]]))
    for m in g.materials:
        need(m is not None,"unbound fibre material identity: "+name)
        a.update(rgba_f32(m.diffuse_color))
    for seq,k,w,dt in ((g.vertices,"co",3,"f"),(g.loops,"vertex_index",1,"i"),(g.corner_normals,"vector",3,"f"),
                       (g.polygons,"loop_start",1,"i"),(g.polygons,"loop_total",1,"i"),(g.polygons,"material_index",1,"i"),
                       (g.loop_triangles,"loops",3,"i"),(g.loop_triangles,"polygon_index",1,"i")):
        a.update(stream(seq,k,w,dt))
    for u in g.uv_layers:
        need(len(u.uv)==c,"fibre Mesh Component UV count differs: "+name)
        a.update(stream(u.uv,"vector",2,"f"))
    return a.hexdigest()

def hardware_component(dg,it,orig,expected):
    n=expected["owner"]
    canon=orig.evaluated_get(dg)
    pid=tuple(int(x) for x in it.persistent_id)
    parent=it.parent
    carri=label(parent) if parent is not None else None
    io=it.instance_object
    iotype=it.object.type
    row=dict(owner=n,carrier=carri,persistent_id=pid,iterator_type=iotype)
    phase(420,"fibre_component_candidate",**row)
    need(it.is_instance and iotype=="MESH" and it.particle_system is None,"fibre row is not a native surface-only Mesh component: "+n)
    need(canon is not None and canon.is_evaluated and canon.type=="CURVE" and
         canon.original.as_pointer()==orig.as_pointer(),"fibre component canonical Curve owner: "+n)
    need(parent is not None and parent.as_pointer()==canon.as_pointer() and
         orig.as_pointer()==original(parent).as_pointer() and io is not None and io.as_pointer()==canon.as_pointer()
         and original(it.object).as_pointer()==orig.as_pointer(),"fibre component carrier not exact self: "+n+" actual="+str(carri))
    need(pid==FIBRE_COMPONENT_PID,"fibre component does not have root Mesh component PID: "+n+" actual="+str(pid))
    world=matrix(it.matrix_world)
    raw_world=world_f32(it.matrix_world)
    need(raw_world==world_f32(canon.matrix_world)==world_f32(parent.matrix_world),
         "fibre component relocation, not canonical same-placement: "+n)
    mesh=it.object.data
    need(isinstance(mesh,bpy.types.Mesh) and mesh.library is None,"fibre instance lacks real native Mesh: "+n)
    material=[label(m) if m is not None else None for m in mesh.materials]
    need(material==expected["curve_materials"] and all(q.material_index==0 for q in mesh.polygons),
         "fibre instance mesh material differs from source: "+n)
    need(rgba_f32(it.object.color)==rgba_f32(canon.color),"self-carried fibre object color differs: "+n)
    row.update(matrix_world=world,world_matrix_f32_sha256=hashlib.sha256(raw_world).hexdigest(),geometry_sha256=exact_mesh_fingerprint(mesh,n),source_representation="self-carried Mesh component, same candidate placement")
    return row

def original_fields(s,orig,n,par,r):
    data,parents,action,bmod,bcon,scope,k,shoulder,slots,_static_visibility=r
    direct=s.objects.get(n)
    need(direct is not None and direct.as_pointer()==orig.as_pointer(),"original source scene pointer: "+n)
    otype={"Mesh":"MESH","Curve":"CURVE"}.get(data[0])
    need(otype is not None and orig.type==otype,"original Object type: "+n+" expected="+str(otype)+" actual="+orig.type)
    need(orig.data is not None,"original Object missing data: "+n)
    need(orig.data.library is None,"original geometry externally linked: "+n)
    need(orig.data.name_full==data[1],"original geometry ID: "+n+" expected="+data[1]+" actual="+orig.data.name_full)
    need(list(par)==parents,"original parent chain: "+n+" expected="+str(parents)+" actual="+str(par))
    need((len(orig.modifiers)>0)==bool(bmod),"original modifier presence: "+n+" count="+str(len(orig.modifiers)))
    need((len(orig.constraints)>0)==bool(bcon),"original constraint presence: "+n+" count="+str(len(orig.constraints)))
    return otype

def exact_hardware_curve(s,dg,it,orig,expected):
    n=expected["owner"]
    # Original support identity was independently decoded from the same saved bytes.
    # No conversion or replacement of any original ID; the existing canonical evaluated
    # object is the historical extractor's source of the temporary mesh representation.
    need(not it.is_instance,"unowned f420 hardware instance: "+n)
    C=orig.data
    need(isinstance(C,bpy.types.Curve) and C.name_full==expected["curve"] and not bool(C.bevel_object) and not bool(C.taper_object),
         "original fibre Curve ID/dependencies: "+n)
    need(C.dimensions=="3D" and C.bevel_mode=="ROUND" and C.bevel_depth==expected["bevel_depth"] and
         C.bevel_resolution==expected["bevel_resolution"] and C.extrude==expected["extrusion"] and
         C.resolution_u==expected["resolution_u"],"original fibre bevel/dimension anchor: "+n)
    needle=expected["spline_rows"]
    need(len(C.splines)==len(needle)==1,"original fibre spline count: "+n)
    G=C.splines[0];c=needle[0]
    need(c["type"]==0 and G.type=="POLY" and len(G.points)==c["points"] and not G.use_cyclic_u,"original fibre Poly spline: "+n)
    need(all(tuple(pt.co)==tuple(row[0]) and pt.radius==row[1] and pt.tilt==row[2]
             for pt,row in zip(G.points,c["point_data"])),"original fibre point/radius/tilt fingerprint: "+n)
    chain=[]; cursor=orig.parent
    while cursor is not None:
        chain.append([cursor.name_full,{"EMPTY":0,"MESH":1,"CURVE":2}.get(cursor.type),cursor.library is not None])
        cursor=cursor.parent
        need(len(chain)<32,"invalid original fibre ancestry")
    need(chain==expected["original_parent_chain"],"original fibre parent types: "+n)
    hooks=list(orig.modifiers);mh=expected["object_modifiers"]
    need(not orig.constraints and len(hooks)==len(mh),"original fibre Hook/constraint count: "+n)
    for h,m in zip(hooks,mh):
        z=m[4]
        need(h.name==m[0] and h.type=="HOOK" and h.show_viewport and h.show_render and h.object is not None
             and h.object.library is None and h.object.name_full==z["target"] and h.subtarget==z["subtarget"]
             and h.strength==z["force"] and list(h.vertex_indices)==z["point_indices"],"original tether Hook ownership: "+n)
    A=orig.animation_data
    need(A is not None and A.action is None and not A.nla_tracks
         and sorted(x.data_path for x in A.drivers)==sorted(expected["driver_paths"]),
         "original fibre hide drivers: "+n)
    E=orig.evaluated_get(dg)
    need(E is not None and E.is_evaluated and E.original.as_pointer()==orig.as_pointer() and E.type=="CURVE",
         "canonical f420 curve owner not evaluated: "+n)
    need(not E.hide_viewport and not E.hide_render and matrix(E.matrix_world)==matrix(it.matrix_world),
         "canonical fibre evaluated visibility/world: "+n)
    it_type=it.object.type
    need(it_type in {"CURVE","MESH"},"unsupported f420 fibre iterator geometry "+n+" "+it_type)
    # In the unusual direct alternate materialization, compare the two actual
    # complete mesh representations before anything can enter the roster.
    if it_type=="CURVE":
        need(it.object.as_pointer()==E.as_pointer(),"noncanonical direct fibre iterator: "+n)
    else:
        need(isinstance(it.object.data,bpy.types.Mesh) and it.object.original.as_pointer()==orig.as_pointer(),
             "unowned alternate fibre evaluated Mesh: "+n)
    need(len(expected["curve_materials"])==1 and
         [[x.link,label(x.material) if x.material is not None else None] for x in orig.material_slots]==[["DATA",expected["curve_materials"][0]]],
         "original fibre Material ID: "+n)
    return E,it_type

def verify_fibre_evaluated_mesh(g,iterator_o,iterator_type,expected):
    n=expected["owner"]
    need(g is not None and len(g.vertices)>0 and len(g.polygons)>0,"no evaluated original curve surface: "+n)
    need([label(m) if m is not None else None for m in g.materials]==expected["curve_materials"] and
         all(p.material_index==0 for p in g.polygons),"evaluated original fibre Material slot: "+n)
    if iterator_type=="MESH":
        alt=iterator_o.data
        need(len(g.vertices)==len(alt.vertices) and len(g.polygons)==len(alt.polygons) and len(g.loops)==len(alt.loops)
             and stream(g.vertices,"co",3,"f")==stream(alt.vertices,"co",3,"f")
             and stream(g.loops,"vertex_index",1,"i")==stream(alt.loops,"vertex_index",1,"i")
             and stream(g.polygons,"loop_start",1,"i")==stream(alt.polygons,"loop_start",1,"i")
             and stream(g.polygons,"loop_total",1,"i")==stream(alt.polygons,"loop_total",1,"i"),
             "direct iterator/canonical fibre surface mismatch: "+n)

def exact_role(s,vl,it,orig,evaluated,n,par,mat,fibres):
    r=mat["rows"].get(n)
    need(r is not None,"active owner lacking exact source closure: "+n)
    data,parents,action,bmod,bcon,scope,k,shoulder,slots,_static_visibility=r
    otype=original_fields(s,orig,n,par,r)
    if n not in fibres:
        need(otype==evaluated.type,"iterator evaluated Object type: "+n+" expected="+otype+" actual="+evaluated.type)
    else:
        need(otype=="CURVE","exact fibre cohort is not legacy Curve: "+n)
    ad=orig.animation_data
    source_action=ad.action if ad is not None else None
    need((source_action is None and action is None) or
         (source_action is not None and source_action.library is None and source_action.name_full==action),
         "original Object action identity disagreement: "+n)
    coll=active_collection(s,vl,mat["paths"][scope])
    need(coll in orig.users_collection and coll.objects.get(orig.name)==orig,"wrong original direct owner: "+n)
    if it.is_instance and n not in fibres:
        # A native instance also needs an identifiable direct native carrier. Do not
        # allow the new detached-role cohorts to acquire an inferred instance family.
        need(slots is None and k not in NEW_STAGE_ROLES and it.parent is not None
             and original(it.parent).name_full in mat["rows"],"unbound instance provenance: "+n)
    if slots is not None:
        actual=[[x.link,label(x.material) if x.material is not None else None] for x in evaluated.material_slots]
        need(not evaluated.hide_viewport and actual==slots,"authored tip visibility or material disagreement: "+n)
    return k,shoulder

NEW_STAGE_ROLES=('aerial_runner', 'callused_spur', 'cedar_tether', 'extension_callus', 'extension_leader', 'extension_terminal_leaf', 'extension_tip_midrib', 'extension_tip_spur', 'fieldstone_support', 'nebari_healed_cut', 'nebari_root', 'return_cane', 'return_cane_pinna', 'runner_axillary_bud', 'shed_petal', 'spent_corolla', 'stem_axil', 'training_cut_mark','young_training_lateral')

def stream(seq,attr,w,fmt):
    n=len(seq)*w;need(n>0 and n*4<DECODE,"missing or oversized array")
    a=array.array(fmt,[0])*n;need(a.itemsize==4,"unexpected float/int width")
    seq.foreach_get(attr,a)
    if fmt=="f":need(all(math.isfinite(x) for x in a),"nonfinite array "+attr)
    if sys.byteorder!="little":a.byteswap()
    return a.tobytes()
def material(slot):
    ob=slot.material
    if ob is None:return dict(link=slot.link,original=None,linear_preview_rgba=None)
    return dict(link=slot.link,original=label(ob),linear_preview_rgba=list(map(float,ob.diffuse_color)))
def main(args):
    p,f0,out=args; p=Path(p).resolve(strict=True);f=int(f0);out=Path(out)
    part=out.with_suffix(out.suffix+".partial")
    need(f in STAGES and p.stat().st_size==104719949 and hf(p)==MASTER and not out.exists() and not part.exists(),"wrong approved source/stage/output")
    need(bpy.app.version==(4,3,2) and hf(Path(bpy.app.binary_path))==BLENDER and not bpy.data.filepath,
         "wrong authenticated factory runtime")
    source_roles=read_source_roles(f);fibres=read_fibre_witness()
    phase(f,"load_begin")
    need(bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=True,use_scripts=False)=={"FINISHED"} and Path(bpy.data.filepath).resolve()==p,
         "wrong exact original opened")
    s=bpy.data.scenes[SCENE];bpy.context.window.scene=s
    need((s.frame_start,s.frame_end,s.render.fps,s.render.fps_base,s.unit_settings.scale_length)==(1,1092,30,1.,1.)
         and SWEEP in s.objects,"wrong original scene")
    phase(f,"frame_eval_begin");s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get();phase(f,"frame_eval_ready")
    vl=bpy.context.view_layer
    need(s.frame_current==f and s.frame_subframe==0 and dg.mode=="VIEWPORT","not the authorized evaluated stage")
    role,cn=STAGES[f];c0=s.objects.get(cn);need(c0 is not None and c0.type=="CAMERA","missing source camera");cam=c0.evaluated_get(dg)
    witness=[0.9987073540687561,-0.0032943824771791697,0.05072273313999176,-0.25,
      0.050829604268074036,0.06472843885421753,-0.9966075420379639,-10.5,
      3.1406823808310946e-9,0.9978975057601929,0.06481221318244934,3.119999885559082,0.,0.,0.,1.]
    cd=cam.data
    need(cd.name==cn and s.camera is not None and s.camera.name=="20 · Wisteria | full specimen"
         and (cd.type,cd.sensor_fit,cd.shift_x,cd.shift_y)==("ORTHO","AUTO",0.,0.)
         and abs(cd.ortho_scale-6.519999980926514)<1.e-6 and abs(cd.clip_start-.10000000149011612)<1.e-7
         and cd.clip_end==80. and max(abs(x-y) for x,y in zip(witness,matrix(cam.matrix_world)))<1.e-6,
         "original f420 matched-front optics disagree")
    rxy=(390,640);co=cam.calc_matrix_camera(dg,x=390,y=640,scale_x=1.,scale_y=1.)
    need(abs(co[0][0]-2*640/(390*cd.ortho_scale))<1.e-6 and abs(co[1][1]-2/cd.ortho_scale)<1.e-6,
         "f420 camera projection does not match the published 390×640 station")
    V=co@cam.matrix_world.inverted();Vinv=V.inverted()
    required=CEDAR|EARLY|{"A · arm4"}
    young={"Fujidana · first split stake",*(f"Fujidana · loose young loop {n}" for n in range(1,4))}
    fibre_receipt={};fibre_components={}
    gap=source_roles["contact_provenance"]; gap_geometry={}; weights=collections.Counter()
    leaf_roles={"leaf","extension_terminal_leaf","return_cane_pinna"}
    decoded=0; seen=set(); owners={}; share={}; roster=[]; banks=[]; bbox=[1.,1.,-1.,-1.]; tris=verts=0
    try:
        with zipfile.ZipFile(part,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
            def put(n,b):
                nonlocal decoded
                decoded+=len(b);need(decoded<=DECODE,"decoded byte cap")
                z.writestr(n,b);need(z.fp.tell()<=PACK,"ZIP packed cap")
                return dict(path=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
            for it in dg.object_instances:
                o=it.object
                if not it.show_self or not o.visible_camera or o.hide_render or o.type not in {"MESH","CURVE","SURFACE","FONT","META","VOLUME","CURVES","POINTCLOUD"}:continue
                orig=original(o); n=orig.name_full; par=lineage(o)
                carri=label(it.parent) if it.is_instance else None
                pid=tuple(int(a) for a in it.persistent_id) if it.is_instance else None
                key=(n,carri,pid);need(key not in seen,"duplicate native evaluated owner row")
                k,sh=exact_role(s,vl,it,orig,o,n,par,source_roles,fibres) if source_roles is not None else kind(n,par)
                seen.add(key)
                if k=="studio_only":continue
                need(o.type in {"MESH","CURVE"},"unreviewed non-mesh visible plant geometry: "+n)
                if n in fibres and it.is_instance:
                    need(n not in fibre_components,"additional hardware Mesh component row: "+n)
                    fibre_components[n]=hardware_component(dg,it,orig,fibres[n])
                    continue  # pending explicit one-to-one proof below; never omit an unpaired row
                iterator_o=o; variant=None
                if n in fibres:
                    o,variant=exact_hardware_curve(s,dg,it,orig,fibres[n])
                    phase(f,"fibre_canonical",owner=n,iterator_type=variant,original_type="CURVE")
                temporary=o.type=="CURVE";g=o.to_mesh(preserve_all_data_layers=True,depsgraph=dg) if temporary else o.data
                need(g is not None and len(g.vertices)>0 and len(g.polygons)>0,"unresolved visible source surface "+n)
                try:
                    if variant is not None:
                        verify_fibre_evaluated_mesh(g,iterator_o,variant,fibres[n])
                        fibre_receipt[n]={"iterator_type":variant,"canonical_type":o.type,"evaluated_surface_vertices":len(g.vertices),"evaluated_surface_faces":len(g.polygons),
                                          "geometry_sha256":exact_mesh_fingerprint(g,n),"matrix_world":matrix(it.matrix_world),
                                          "world_matrix_f32_sha256":hashlib.sha256(world_f32(it.matrix_world)).hexdigest()}
                    P=it.matrix_world.copy();Q=V@P
                    proof=hashlib.sha256() if n in gap["geometry_f32"] and not it.is_instance else None
                    for v in g.vertices:
                        if proof is not None:proof.update(struct.pack("<3f",*(P@v.co)))
                        a=Q@Vector((v.co.x,v.co.y,v.co.z,1.0))
                        need(a.w>0 and -a.w<a.z<a.w,"native surface outside verified camera depth: "+n)
                        x,y=.5+.5*a.x/a.w,.5+.5*a.y/a.w
                        bbox[0]=min(bbox[0],x);bbox[1]=min(bbox[1],y);bbox[2]=max(bbox[2],x);bbox[3]=max(bbox[3],y)
                    if proof is not None:
                        for q in g.polygons:
                            proof.update(struct.pack(f"<{len(q.vertices)+1}I",len(q.vertices),*q.vertices))
                        gap_geometry[n]=proof.hexdigest()
                        need(gap_geometry[n]==gap["geometry_f32"][n],"archived f420 arm/rail geometry differs: "+n)
                    ptr=None if temporary else g.as_pointer()
                    if ptr not in share or ptr is None:
                        ix=len(banks);g.calc_loop_triangles()
                        vcnt,ccnt,fcnt,tcnt=len(g.vertices),len(g.loops),len(g.polygons),len(g.loop_triangles)
                        need(len(g.corner_normals)==ccnt and tcnt==ccnt-2*fcnt and all(len(u.uv)==ccnt for u in g.uv_layers),
                             "active corner/triangle/UV closure: "+n)
                        exact_bytes=12*vcnt+16*ccnt+16*tcnt+4*fcnt+8*ccnt*len(g.uv_layers)
                        weights[k]+=exact_bytes
                        need(exact_bytes+decoded<=DECODE,"measured evaluated mesh arrays exceed decoded archive cap before allocation")
                        verts+=vcnt;tris+=tcnt;need(verts<=VMAX and tris<=TRIMAX,"native geometry cap")
                        root=f"mesh/{ix}/"; ss=lambda suffix,seq,a,w,h:put(root+suffix,stream(seq,a,w,h))
                        bank=dict(index=ix,original_geometry_data=orig.data.name_full,
                                  count=dict(v=len(g.vertices),c=len(g.loops),f=len(g.polygons),t=len(g.loop_triangles)),
                                  arrays=dict(pos=ss("position.f32",g.vertices,"co",3,"f"),
                                   corner=ss("corner_vertex.i32",g.loops,"vertex_index",1,"i"),
                                   normal=ss("corner_normal.f32",g.corner_normals,"vector",3,"f"),
                                   tri=ss("triangle_corner.i32",g.loop_triangles,"loops",3,"i"),
                                   owner_face=ss("triangle_face.i32",g.loop_triangles,"polygon_index",1,"i"),
                                   slots=ss("face_slot.i32",g.polygons,"material_index",1,"i")),
                                  uv=[(u.name,ss(f"uv{i}.f32",u.uv,"vector",2,"f")) for i,u in enumerate(g.uv_layers)])
                        need(sum(a["bytes"] for a in bank["arrays"].values())+sum(a[1]["bytes"] for a in bank["uv"])==exact_bytes,"serialized size mismatch")
                        banks.append(bank)
                        if ptr is not None:share[ptr]=ix
                    else:ix=share[ptr]
                    need(len(o.material_slots)>0 and len(g.polygons)>0,"unbound visible source materials "+n)
                    materials=[material(x) for x in o.material_slots]
                    need(all(0<=q.material_index<len(materials) and materials[q.material_index]["original"] is not None for q in g.polygons),
                         "unbound active polygon material slot: "+n)
                    need(all(x["linear_preview_rgba"] is None or
                         len(x["linear_preview_rgba"])==4 and all(math.isfinite(y) for y in x["linear_preview_rgba"])
                         for x in materials) and all(math.isfinite(float(y)) for y in o.color),
                         "nonfinite original material or object color: "+n)
                    roster.append(dict(original_owner=n,instance_carrier=carri,persistent_id=pid,original_parent_chain=par,category=k,
                                       shoulder=sh,prototype=ix,matrix_world=matrix(P),object_color=list(o.color),effective_slots=materials))
                    if n in fibre_receipt:fibre_receipt[n]["prototype"]=ix
                    owners[n]=(k,sh);need(len(seen)<=OBJMAX and len(roster)<=OBJMAX,"source object cap")
                finally:
                    if temporary:o.to_mesh_clear()
                if len(roster)%128==0:phase(f,"surfaces",rows=len(roster),bytes=decoded)
            need(set(fibre_receipt)==set(fibre_components) and "Fujidana · measured fibre seat 1" in fibre_receipt,
                 "exact fibre canonical/component pairing is incomplete: direct="+str(sorted(fibre_receipt))+" component="+str(sorted(fibre_components)))
            for n,row in sorted(fibre_components.items()):
                direct=fibre_receipt[n]
                need(row["geometry_sha256"]==direct["geometry_sha256"] and row["world_matrix_f32_sha256"]==direct["world_matrix_f32_sha256"],
                     "fibre component is not identical to direct surface: "+n)
                row["prototype"]=direct["prototype"]
                row["shared_placement_verified"]=True
                phase(f,"fibre_component_paired",owner=n,carrier=row["carrier"],persistent_id=list(row["persistent_id"]))
            phase(f,"surfaces_done",rows=len(roster),bytes=decoded)
            need(required<=set(owners),"missing original supports: "+str(sorted(required-set(owners))))
            margin=[bbox[0]*rxy[0],bbox[1]*rxy[1],(1-bbox[2])*rxy[0],(1-bbox[3])*rxy[1]]
            need(min(margin)>=12,"whole camera actual inset hold: "+str(margin))
            need(not (young & set(owners)) and gap_geometry==gap["geometry_f32"],"wrong f420 original support handoff or missing complete arm/rail fingerprint")
            need(any(k in leaf_roles for k,_ in owners.values()),"no original living compound foliage in source stage")
            phase(f,"camera_inset_admitted");hits=collections.Counter(); support=collections.Counter()
            for j in range(112):
                for i in range(92):
                    x=2*(i+.5)/92-1;y=2*(j+.5)/112-1
                    a=Vinv@Vector((x,y,-1.,1.));bb=Vinv@Vector((x,y,1.,1.))
                    a=a.xyz/a.w;bb=bb.xyz/bb.w;ray=bb-a
                    ok,_,_,_,ob,_=s.ray_cast(dg,a,ray.normalized(),distance=ray.length)
                    if not ok:continue
                    n=label(ob);hits[n]+=1
                    k,i0=owners.get(n,("other",None))
                    if k=="leaf" and i0 is not None:support[i0]+=1
            need(hits[SWEEP]>=12,"missing studio sweep first hits")
            need(all(hits[n]>0 for n in EARLY) and hits["A · arm4"]>0 and sum(hits[n] for n,(k,_) in owners.items() if k in leaf_roles)>0,
                 "whole early original stem/wood/compound foliage or cedar visibility hold")
            rows=put("actors.ndjson",b"".join(js(a)+b"\n" for a in roster))
            mf=dict(stage=role,source_sha256=MASTER,frame=f,scene=SCENE,mode=dg.mode,coordinates="source Z-up metres; column-vector positions & row-major matrices",
                    camera=dict(owning_scene_camera=s.camera.name,inspection_camera=cn,world=matrix(cam.matrix_world),projection=matrix(co),raster=rxy),
                    archive_scope="original early living vine and cedar plus original eligible context; studio sweep is ray-only, no soil/substitute guide/render parity",
                    actual_extent_uv=bbox,margin_px=margin,visible_native_object_counts=dict(collections.Counter(a["category"] for a in roster)),
                    studio_firsthits=hits[SWEEP],wood_and_cedar_firsthits={n:hits[n] for n in sorted(required)},leaf_firsthits_per_shoulder=support,
                    actual_unique_evaluated_geometry_bytes_by_role=dict(weights),
                    archived_air_gap_witness=gap,
                    authored_fibre_source_sha256=FIBRE_SHA,actual_fibre_rows=fibre_receipt,
                    exact_authored_carrier_evidence_sha256=CARRIER_SOURCE_SHA,native_fibre_component_rows=fibre_components,exact_fibre_component_policy="Both evaluated representations retained as evidence; one rendered/exported placement only after full geometry/material/world equality.",
                    exact_source_role_manifest_sha256=ROLE_MANIFEST_SHA if source_roles is not None else None,
                    pools=banks,rows=rows)
            put("stage.json",js(mf))
        need(part.stat().st_size<=PACK and hf(p)==MASTER,"packed cap or original changed")
        with zipfile.ZipFile(part) as z:need(z.testzip() is None and sum(x.file_size for x in z.infolist())<=DECODE,"archive readback")
        os.link(part,out)
        print("EXACT_WISTERIA_WHOLE_STAGE",f,out.stat().st_size,hf(out),len(roster),len(banks),margin,flush=True)
    finally:
        part.unlink(missing_ok=True)
if __name__=="__main__":
    main(sys.argv[sys.argv.index("--")+1:])
