"""Shape both ends of the collars and inspect the bud tip along its own axis."""
from pathlib import Path
import bpy,bmesh,sys,math
from mathutils import Vector as V
import numpy as np
sys.dont_write_bytecode=True
src=Path(__file__).resolve().parent
sys.path.insert(0,str(src))
from first_green_utils import *
s=bpy.context.scene
old=Path(D.filepath).resolve();out=Path(sys.argv[-1]).resolve()
assert old!=out and not out.exists() and s['pb_focus_pass'] and s.frame_current==1
assert s['parent_maple_sha256']=='227c525ad42aa8ae96c049576b40e746db4fb2c3ff112e9fd09fccc46602bd23'
bpy.context.preferences.filepaths.save_version=0;bpy.context.preferences.edit.use_global_undo=False
def cap(mesh,ring,last):
    bm=bmesh.new();bm.from_mesh(mesh);bm.verts.ensure_lookup_table()
    bm.faces.new([bm.verts[k]for k in reversed(range(ring))])
    if last:bm.faces.new([bm.verts[k]for k in range(len(bm.verts)-ring,len(bm.verts))])
    assert all(k.is_manifold for k in bm.edges)
    bm.to_mesh(mesh);bm.free();mesh.update()
for apex,name in enumerate(['Haunches around a pair','End of a shoot']):
    o=D.objects['Opposite | '+name]
    m=o.data
    n=len(m.vertices)//24
    for pt in m.vertices:
        i=pt.index//24
        k=1.
        if i<4:k=(.235,.571,.845,.935)[i]
        if not apex and i>=n-5:k=(.981,.941,.823,.559,.241)[i-n+5]
        pt.co.x*=k;pt.co.y*=k
    cap(m,24,not apex)
    print('CLOSED',name,len(m.vertices),len(m.polygons),flush=True)

# Carry the flare far enough down a real stalk for its foot to be seen.
for k in range(15):
    o=D.objects['Opposite | flower stalk shoulder %02d'%k]
    mid=np.array([p.co[:]for p in o.parent.data.vertices]).reshape(-1,5,3)
    A=mid.mean(1);r=np.linalg.norm(mid-A[:,None,:],axis=-1).mean(1)
    m=o.data
    sleeve=np.array([q.co[:]for q in m.vertices]).reshape(-1,18,3)
    gauge=sleeve.mean(1)
    for idx,(t,amp) in enumerate([(-.171,.715),(-.112,1.123),(.086,1.338),(.249,1.39),(.547,1.51),(.92,1.493),(1.18,1.417),(1.48,1.25),(1.81,1.058),(2.07,.589)]):
        i=max(0,int(t));u=t-i
        centre=A[i]+u*(A[i+1]-A[i])
        size=r[i]+u*(r[i+1]-r[i])
        delta=sleeve[idx]-gauge[idx]
        delta*=amp*size/np.linalg.norm(delta,axis=-1).mean()
        for j,x in enumerate(centre+delta):m.vertices[idx*18+j].co=x
    bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table()
    bm.faces.new([bm.verts[i] for i in range(162,180)])
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(m);bm.free();m.update()
# Hairline grain is mapped to the local surface rather than the screen.
twig=D.materials['Opposite | wood folds around the leaf base']
g=twig.node_tree
tex=g.nodes['Irregular green and red']
uv=tex.inputs['Vector'].links[0].from_socket
line=vec(g,'MULTIPLY',uv,(2.73,2.73,.312),'Grain across the taper',-2340,-1364)
a=new(g,'ShaderNodeTexNoise','Broken longitudinal marks',-1860,-1238)
for k,x in [('Vector',line),('Scale',3.21),('Detail',3.68),('Distortion',.103)]:attach(g,a,k,x)
weight=ramp(g,a.outputs[0],.314,.711,.0,.71,'Vary the local grain',-1504,-1568)
bs=g.nodes['Principled BSDF']
oldshade=bs.inputs[0].links[0].from_socket
shade=blend(g,weight,oldshade,(.53,.472,.41,1.),'Creases below a pair',-560,-1176,'MULTIPLY')
attach(g,bs,0,shade)
b=g.nodes['Little spots'];b.inputs['Distance'].default_value=.000048
b.inputs['Strength'].default_value=.29
attach(g,b,'Height',a.outputs[0])
def camera(k):return next(o for o in s.objects if o.name.startswith(k+' ·'))
base=camera('AP');ob=base.copy();ob.data=base.data.copy()
ob.name=ob.data.name='AT · At the uppermost joint'
D.collections['28 | Opposite · field lenses'].objects.link(ob)
front=base.rotation_quaternion@V((0,0,1.))
early=V(base['earlier_direction'])
if early.dot(front)<0:early.negate()
eye=(.504*front+early).normalized()
ob.location=V(base['pb_center'])+eye*.0159
ob.rotation_quaternion=(-eye).to_track_quat('-Z','Y')
ob.data.lens=51.;ob.data.dof.focus_distance=.0159;ob.data.dof.aperture_fstop=113.
D.texts.new('Opposite | tapered_joints.py').from_string(Path(__file__).read_text())
s['pb_rims_closed']=True
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
print('RIMS',out.stat().st_size,flush=True)
