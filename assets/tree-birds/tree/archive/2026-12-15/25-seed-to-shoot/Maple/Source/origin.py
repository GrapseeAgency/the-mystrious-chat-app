"""Add the earliest act of the Japanese maple without modifying its signed scene."""
from pathlib import Path
import sys,json,hashlib,math
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import *
from growth import NS,POSES,FINAL,Z,earliest_stems,leaf_parts,root_family,vis,state,transition,hash_points
import substrate as dirt
S=bpy.context.scene
BASE='639726d06d541dad5ee2ec82864881c437ce80727fc21a49852463c74cc5bd6e'
def log(*p):print('ORIGIN',*p,flush=True)
def linked(s,name):
    c=D.collections.new(NS+name);s.collection.children.link(c);return c
def freeze_angle(o,folder,name,d):
    data=o.data.copy()
    if data.animation_data:data.animation_data_clear()
    target=D.objects.new(NS+name,data);folder.objects.link(target)
    q=o.evaluated_get(d);target.matrix_world=q.matrix_world
    return target
def keypose(o,t,where,focus,lens,blur,width=36.):
    o.location=where
    o.rotation_mode='QUATERNION';o.rotation_quaternion=(focus-where).to_track_quat('-Z','Y')
    c=o.data;c.lens=lens;c.sensor_width=width
    c.dof.use_dof=True;c.dof.focus_distance=(focus-where).length;c.dof.aperture_fstop=blur
    for k in ('location','rotation_quaternion'):o.keyframe_insert(data_path=k,frame=t)
    c.keyframe_insert(data_path='lens',frame=t)
    for k in ('focus_distance','aperture_fstop'):
        c.dof.keyframe_insert(data_path=k,frame=t)
def move_camera(o,base,maxh,old):
    lens=o.data
    lens.clip_start=.00009;lens.clip_end=max(51.,old.data.clip_end)
    lens.dof.aperture_blades=9;lens.sensor_fit='AUTO'
    track=[(1,.037,.0020,1.,84.,49.),(17,.038,.0031,.94,84.,53.),(32,.047,.0130,.83,84.,60.),
        (43,.071,.024,.69,84.,63.),(55,.087,.041,.56,84.,64.),(71,.124,.054,.69,82.,63.),
        (84,.195,.072,.68,81.,58.),(96,.279,.104,.61,82.,55.),(109,.365,.151,.51,82.,43.),
        (124,.471,.208,.405,82.,37.),(139,.591,.241,.326,84.,34.)]
    sign=1.
    for f,width,z,h,mm,b in track:
        aim=V(base)+V((.0042 if f<43 else .012,.0,z))
        facing=V((.285+.079*math.sin(f*.034),-.91,h*.59+.029)).normalized()
        eye=aim+facing*((width*mm)/36.)
        keypose(o,f,eye,aim,mm,b,old.data.sensor_width)
    for f in (153,168):
        o.location=old.matrix_world.translation
        o.rotation_mode='QUATERNION';o.rotation_quaternion=old.matrix_world.to_quaternion()
        for k in ('location','rotation_quaternion'):o.keyframe_insert(data_path=k,frame=f)
        lens.lens=old.data.lens;lens.keyframe_insert(data_path='lens',frame=f)
        for k in ('aperture_fstop','focus_distance'):
            setattr(lens.dof,k,getattr(old.data.dof,k));lens.dof.keyframe_insert(data_path=k,frame=f)
    for a in [o.animation_data.action,lens.animation_data.action]:
        for ch in a.fcurves:
            for p in ch.keyframe_points:
                p.interpolation='BEZIER';p.handle_left_type=p.handle_right_type='AUTO_CLAMPED'
    o['handoff_frame']=168;o['inherited_camera']='F · From the first fork'
def layer(root,name):
    if root.collection.name==name:return root
    for c in root.children:
        r=layer(c,name)
        if r:return r
    return None
def cutwall(folder,m,base):
    # Back half of a study section; the living paths never move with it.
    x=base[0]+.012;y=base[1];z=base[2]
    a=[(x,y-.13,z-.002),(x,y+.13,z-.002),(x,y+.13,z-.197),(x,y-.13,z-.197),
       (x+.14,y-.13,z-.002),(x+.14,y+.13,z-.002),(x+.14,y+.13,z-.197),(x+.14,y-.13,z-.197)]
    obj(folder,NS+'Back wall of explanatory soil section',a,[(0,3,2,1),(0,1,5,4),(1,2,6,5),(0,4,7,3)], [m])
def main():
    log("START corrected origin from signed 24")
    p=Path(D.filepath).resolve()
    out=Path(sys.argv[-1]).resolve()
    assert S.frame_end==3120 and S['bl_templates']==38 and not out.exists()
    h=hashlib.sha256(p.read_bytes()).hexdigest();assert h==BASE
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.edit.use_global_undo=False
    # Start from the exact published, already settled dry-wing stencil.
    S.frame_set(2955)
    g=bpy.context.evaluated_depsgraph_get()
    s0=D.objects['Windborne | 02 / 05 / 1'];q=s0.evaluated_get(g)
    wing=(np.array([v.co[:]for v in q.data.vertices]),[tuple(f.vertices)for f in q.data.polygons],s0.name)
    S.frame_set(1);g=bpy.context.evaluated_depsgraph_get()
    old=next(o for o in S.objects if o.name.startswith('F ·')).evaluated_get(g)
    phone=next(o for o in S.objects if o.name.startswith('B · Profile 390'))
    new=D.scenes.new('Maple | Where the Wing Fell · origin')
    new.frame_start=1;new.frame_end=FINAL;new.render.engine='CYCLES'
    new.render.fps=18;new.render.resolution_x=960;new.render.resolution_y=720;new.render.resolution_percentage=100
    new.render.filepath='//frames/Maple-Where-the-Wing-Fell-'
    for t in ('view_transform','look','exposure','gamma'):
        try:setattr(new.view_settings,t,getattr(S.view_settings,t))
        except (ValueError,TypeError):pass
    new.world=S.world
    new['origin_parent_sha256']=h;new['origin_parent_commit']='8f0a520293ee1ec8e2d4d78aef0a99b80be8ea32'
    new['origin_parent_blob']='12eac9923a8853970d8976332f953eadb2dfbea6'
    new['origin_handoff']='The origin ends on the seven evaluated frame-1 shafts and ten exact leaf instance seats from the published maple. The original scene is unchanged.'
    new['origin_timing']='A visual compressed sequence, not a calendar prediction or propagation guide.'
    wood=linked(new,'Inherited stem at handoff')
    leaf=linked(new,'First true leaves and cotyledons')
    root=linked(new,'Radicle and laterals')
    seed=linked(new,'One inherited wing')
    soil=linked(new,'Seedbed surface (natural view)')
    meadow=linked(new,'Small meadow at the root')
    litter=linked(new,'Litter and grit')
    far=linked(new,'Published clearing at frame 1')
    lights=linked(new,'Origin lighting, same view')
    cam=linked(new,'Macro, profile and section cameras')
    cut=linked(new,'Only in the explanatory root study')
    base,tags,stems,height,main=earliest_stems(S,new,wood,g)
    found=leaf_parts(S,leaf,tags,stems,g)
    leafdata={o['inherited_variant']:o.data for o in leaf.objects if o.get('inherited_variant')}
    log('exact handoff',len(stems),len(found),[round(y,6)for y in base])
    terra=dirt.mat('Moist loam under litter',(.069,.043,.027),.92,((.019,.012,.008),(.104,.063,.034),167.,.00117))
    rad=dirt.mat('Pale new root with reddish collar',(.426,.331,.177),.57,((.312,.222,.129),(.598,.486,.292),91.,.000084))
    if rad.node_tree.nodes['Principled BSDF'].inputs.get('Subsurface Weight'):rad.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.09
    ground,materials=dirt.grey_nest(soil,base,terra,meadow,litter)
    dirt.paper_litter(litter,ground,base,leafdata,materials)
    wingname,seed0=dirt.wing(seed,base,wing)
    pericarp=dirt.hull(seed,base)
    tap,branches,root_len=root_family(root,base,rad)
    cot=dirt.cotyledons(leaf,base,stems[main])
    triangle=dirt.first_blades(leaf,stems[main])
    # At the end, only the established scene's background is used.
    scenery=['Garden | broken moss in the shade','Acer | blades in the low light','Clearing | low grass between patches of moss',
             'Native distant shaded garden','Unbroken soil, distant woodland blur','Under the keys | moss hummocks','Under the keys | fine grass']
    copied=[]
    for n in scenery:
        q=D.objects.get(n)
        if q is None or q.hide_render:continue
        r=q.copy();r.name=NS+'Scenery reference · '+n;far.objects.link(r)
        r.animation_data_clear();r.matrix_world=q.evaluated_get(g).matrix_world.copy()
        vis(r,150);copied.append(n)
    lit=[]
    for q in S.objects:
        if q.type=='LIGHT' and not q.hide_render:
            freeze_angle(q,lights,q.name,g);lit.append(q.name)
    sun=D.lights.new(NS+'Soft low catchlight','AREA');sun.energy=1.55;sun.shape='DISK';sun.size=.58;sun.color=(1.0,.89,.75)
    fill=D.objects.new(sun.name,sun);lights.objects.link(fill)
    fill.location=(.22,-.19,.42);fill.rotation_euler=(-fill.location+V(base)).to_track_quat('-Z','Y').to_euler()
    vis(fill,1,148)
    o=freeze_angle(S.camera,cam,'OA · Lift from the seedbed',g)
    move_camera(o,base,max(max(x['rest'][:,2])for x in stems.values()),old)
    new.camera=o
    p0=freeze_angle(phone,cam,'OP · Origin in the fixed 390 × 844 profile',g)
    oc=D.cameras.new('OC · Explanatory root section');oc.type='ORTHO';oc.ortho_scale=.095;oc.clip_start=.0002
    sec=D.objects.new(oc.name,oc);cam.objects.link(sec);sec.location=(-.35,-.081,.005)
    aim=V((0.,0.,-.020));sec.rotation_euler=(aim-sec.location).to_track_quat('-Z','Y').to_euler()
    cutwall(cut,terra,base)
    # Switchable native view layers; the regular outdoor camera does not
    # reveal below-ground roots or place the explanatory wall on screen.
    main_layer=new.view_layers[0];main_layer.name='Above the soil'
    expl=new.view_layers.new('Explanatory section');expl.use=False
    layer(main_layer.layer_collection,cut.name).exclude=True
    for group in (soil,meadow,litter,far):
        layer(expl.layer_collection,group.name).exclude=True
    for f,title in [(1,'A settled samara after dormancy'),(13,'The radicle begins'),(38,'The hooked stem rises'),(54,'Two seed leaves emerge'),
                    (74,'Cotyledons in the light'),(81,'The triangular first true pair'),(93,'Later palmate leaves'),(114,'Young true leaves expand'),(137,'The seed leaves dry'),(150,'The inherited clearing'),(168,'Exact first shoot of the established maple')]:
        new.timeline_markers.new(title,frame=f)
    body=dict(parent=h,root_world=list(base),
              axes=[dict(origin=v['o'].name,asset=k,source_sha=v['source_sha'],vertices=v['vertices'],emerges=v['frame0'])for k,v in stems.items()],
              leaf_instances=found,cotyledons=cot,triangular_first_leaves=triangle,radicle=tap,lateral_roots=branches,soil_surface='Natural macro view below the cotyledons; switch to Explanatory section for a visible root.', 
              sampled_root_depths={str(k):root_len(k)for k in POSES},wing=wingname,parent_wing_stencil=s0.name,
              husks=pericarp,scenery=copied,lights=lit,final_frame=168,final_optics=o.name,phone_optics=p0.name)
    D.texts.new(NS+'Native origin ledger').from_string(json.dumps(body,ensure_ascii=False,separators=(',',':')))
    D.texts.new(NS+'Start here').from_string("""Two editable native scenes:
• Maple | Where the Wing Fell · origin, frames 1–168, begins with the settled dry samara. Its light root emerges below a split fruit coat; the hook rises, two elongated seed leaves open, the triangular first true leaves unfold, then the inherited palmate foliage follows. Frame 168 is the exact geometry and stem/leaf placement from frame 1 of Between the Lobes.
• Maple | Between the Lobes, frames 1–3120, is the published seedling-to-mature life and its recurring seasons. F and B are unchanged. At frame 3004 it is bare, then small flowers and paired wings return.
Use OA above the ground and OP for the original fixed phone framing. For an explanatory root section, select OC and enable the named view layer instead of the first. This is a compressed native model, not a field timeline, nursery advice or an app.
""")
    for f in ('origin.py','growth.py','substrate.py','first_green_utils.py'):
        D.texts.new(NS+f).from_string((H/f).read_text())
    new.frame_set(1);S.frame_set(1)
    assert bpy.context.scene==S
    log('saving',len(D.objects),len(new.objects))
    bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
    log('saved',out.stat().st_size)
if __name__=='__main__':main()
