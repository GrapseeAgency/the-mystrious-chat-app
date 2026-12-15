"""The signed Under Silver Wood tree, with its inherited leaf controls intact."""
from pathlib import Path
import sys,hashlib,json
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H))
from first_green_utils import *
import leaf_flow
NS='Between the Lobes | '
BASE='644c3309c469d44739ba9925482e07e5d878cfb547e596e713a99f4685985db5'
s=bpy.context.scene
def report(*msg):print('BETWEEN',*msg,flush=True)
def safer_camera(d):
    d.clip_start=.00026;d.clip_end=44.
    d.dof.use_dof=True;d.dof.aperture_blades=10
def detail(optics,frame,code,label,identity,anchor_cam):
    s.frame_set(frame)
    dg=bpy.context.evaluated_depsgraph_get()
    old=anchor_cam.evaluated_get(dg)
    forward=old.matrix_world.to_quaternion()@V((0,0,-1.))
    direction=-forward
    if identity is not None:
        pivot=old.matrix_world.translation+forward*old.data.dof.focus_distance
    else:
        pivot=V((0.,0.,.37))
    possibles=[]
    for node in dg.object_instances:
        if not node.is_instance or not node.parent or not node.object.name.startswith('Leaf ·'):continue
        parent=node.parent.original
        if identity is not None and parent.name!=identity:continue
        m=node.matrix_world.copy();p=m.translation
        y=m.col[1].xyz;normal=m.col[2].xyz
        if p.z<.15 or y.length<.010:continue
        aim=p+y*.255
        score=(aim-pivot).length
        if identity is None:score-=.05*abs(normal.normalized().dot(direction))
        possibles.append((score,node.object.name,parent.name,aim,p.copy(),y.length,normal.normalized(),tuple(int(i)for i in node.persistent_id[:2])))
    assert possibles,(frame,anchor_cam.name)
    _,part,host,central,p,scale,n,persist=min(possibles,key=lambda x:x[0])
    d=D.cameras.new(code+' · '+label);safer_camera(d)
    d.lens=83.;d.sensor_fit='HORIZONTAL'
    d.dof.aperture_fstop=159. if frame==1 else 142.
    # All points belong to the rendered leaf cohort, not to a
    # duplicate portrait prop. A larger view keeps the stem/leaf joint.
    span=max(.017,min(.137,1.68*scale))
    if frame==1:span*=1.55
    centre=(p+central)*.5
    d.dof.focus_distance=span*d.lens/36.
    view=(direction*.7+V((0.,0.,1.))*.21+n*.08).normalized()
    eyes=centre+view*d.dof.focus_distance
    o=D.objects.new(d.name,d);optics.objects.link(o)
    o.location=eyes
    o.rotation_mode='QUATERNION';o.rotation_quaternion=(-view).to_track_quat('-Z','Y')
    o['frame']=frame;o['leaf_variant']=part;o['host']=host;o['socket_world']=list(p);o['leaf_instance_id']=list(persist)
    return dict(camera=code,frame=frame,host=host,variant=part,span_m=span,location=list(eyes),world_socket=list(p),instance=list(persist))
def make_optics(optics):
    landscape=s.camera
    assert landscape.name.startswith('F ·')
    # Landscape width and moving aim are retained. A horizontal film
    # gate on a narrow canvas provides a taller view rather than
    # cropping the tree. This is separate from the registered B mask.
    native=landscape.copy();native.data=landscape.data.copy()
    native.name='BD · The whole tree in portrait';native.data.name=native.name
    native.data.sensor_fit='HORIZONTAL'
    native.data.shift_y=.44
    native['usage']='Portrait companion for 390 × 844. Use B for the original fixed profile mask. This carries F’s lens and aim, with a taller vertical view. A vertical offset keeps the bottom edge of the forest floor out of frame.'
    optics.objects.link(native)
    q=D.objects[next(x.name for x in s.objects if x.name.startswith('BB ·'))]
    shots=[detail(optics,1,'BE','The seedling’s first leaf',None,landscape),
           detail(optics,3039,'BF','Past the bud on the same mature branch','Under Silver Wood | Paired leaves after the second winter',q)]
    return shots
def main():
    inp=Path(D.filepath).resolve();dest=Path(sys.argv[-1]).resolve()
    h=hashlib.sha256(inp.read_bytes()).hexdigest()
    assert h==BASE and s.frame_end==3120 and s['sw_revision']==2
    assert not dest.exists() and inp!=dest
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.edit.use_global_undo=False
    s['bl_parent_commit']='f479c7428bfb33fb89425e2a4dfc85285cdbfa8c'
    s['bl_parent_sha256']=h;s['bl_parent_blob']='a5a3542ea759528d10b4de6d5fceaa13a37b3cae'
    s.name='Maple | Between the Lobes'
    s.render.filepath='//frames/Maple-Between-the-Lobes-'
    for k in ('use_stamp_filename','use_stamp_file','use_stamp_hostname'):
        if hasattr(s.render,k):setattr(s.render,k,False)
    private=D.collections.new('35 | Between the Lobes · tissue stencil');private.use_fake_user=True
    optics=D.collections.new('36 | Between the Lobes · additional lenses');s.collection.children.link(optics)
    leaf_flow.make(s,private);report('different tissues on leaves',s['bl_templates'],s['bl_rows'])
    shots=make_optics(optics);report('new lenses',shots)
    D.texts.new(NS+'Optical ledger').from_string(json.dumps(shots,ensure_ascii=False))
    D.texts.new(NS+'Start here').from_string("""This is the same 3,120-frame Japanese maple. The leaf's wind, opening, autumn flight and woody socket come from the signed Under Silver Wood master. Between the Lobes sees the same petiole curve as the parent, but it now has nineteen native rings rather than seven. Both ends are preserved, and only the small tips of the serrations ease. The lamina and leaf hairs remain.
F is the original whole-tree view. B is the fixed 390 × 844 profile mask camera. BD shows the entire tree on a tall canvas, using F's scale and aim, without changing B. BE examines one actual leaf on frame 1. BF examines new leaves on the mature branch at frame 3039. These are Blender views, not live app recordings.
""")
    for file in ('between.py','leaf_flow.py','first_green_utils.py'):
        D.texts.new(NS+file).from_string((H/file).read_text())
    s.frame_set(1);bpy.context.view_layer.update()
    report('saving',len(s.objects),s.frame_end)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True)
    report('saved',dest.stat().st_size)
    # Optional working-directory-only trial: these renders are made
    # after saving and do not become part of the native database.
    request=dest.with_name('preview-request.json')
    if request.is_file():
        import runpy
        settings=json.loads(request.read_text())
        sys.argv=['blender','--','trial',settings['folder'],*settings['shots']]
        runpy.run_path(str(H/'proofs.py'),run_name='__main__')

if __name__=='__main__':main()
