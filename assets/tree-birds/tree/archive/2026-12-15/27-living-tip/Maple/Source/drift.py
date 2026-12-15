"""Detach the same four early leaves, carry their litter past the real handoff."""
from pathlib import Path
import math,hashlib
from first_green_utils import *
from growth import vis,keys_shape
from mathutils import Quaternion
NS='The Living Tip | '
Z=V((0.,0.,1.));X=V((1.,0.,0.));Y=V((0.,1.,0.))
def positions(o,g):
    q=o.evaluated_get(g);D0=q.data
    a=np.empty(len(D0.vertices)*3,'f');D0.vertices.foreach_get('co',a)
    M=np.asarray(q.matrix_world,dtype=float)
    return a.reshape(-1,3).astype(float)@M[:3,:3].T+M[:3,3]
def hashv(p):return hashlib.sha256(np.asarray(p,dtype='<f4').tobytes()).hexdigest()
def floor(scene,x,y,t):
    scene.frame_set(t)
    g=bpy.context.evaluated_depsgraph_get()
    o=next(p for p in scene.objects if p.type=='MESH' and 'Scenery reference · Unbroken soil' in p.name)
    O=o.evaluated_get(g);C=O.matrix_world;A=C.inverted()
    v=A@V((x,y,.30));w=A.to_3x3()@V((0.,0.,-1.))
    hit,loc,n,i=O.ray_cast(v,w)
    if hit:
        p=C@loc
        if -.029<p.z<.018:return float(p.z),'native soil ray'
    return -.006,'local soil datum; the background is not a collision solver'
def obj_frame(o,location,rotation,t):
    o.location=tuple(location)
    o.rotation_mode='QUATERNION';o.rotation_quaternion=rotation
    for name in ('location','rotation_quaternion'):o.keyframe_insert(data_path=name,frame=t)
def film_fall(origin,main,FL,carried,sockets,source):
    C=bpy.context.window;C.scene=origin;C.view_layer=origin.view_layers['Above the soil']
    plan=[]
    sources=[]
    for n,e in enumerate(source['cotyledons']):
        sources.append((e,'cotyledon',n))
    for n,e in enumerate(source['triangular_first_leaves']):
        sources.append((e,'first true blade',n+2))
    for e,role,i in sources:
        f0=e['last'];leaf=D.objects[e['name']]
        names=[leaf.name]+([e['stalk']]if 'stalk'in e else [])
        O=[D.objects[k]for k in names]
        origin.frame_set(f0-2);g=bpy.context.evaluated_depsgraph_get()
        past=np.concatenate([positions(o,g)for o in O]).mean(0)
        origin.frame_set(f0);g=bpy.context.evaluated_depsgraph_get()
        base=[positions(o,g)for o in O];P=np.concatenate(base)
        center=P.mean(0)
        v=(center-past)/2.
        # Save the exact evaluated membrane and, where present, its
        # existing stalk. Their local topology and visible color are inherited.
        ctrl=D.objects.new(NS+('First leaf release %02d'%i),None);FL.objects.link(ctrl);ctrl.empty_display_size=.004
        clones=[];rest_clones=[]
        for k,(o,p) in enumerate(zip(O,base)):
            kin='blade with its base'if k==0 else 'original stalk'
            q=o.evaluated_get(g)
            mesh=D.meshes.new_from_object(q,preserve_all_data_layers=True,depsgraph=g)
            mesh.name=NS+('%02d released %s'%(i,kin))
            mesh.vertices.foreach_set('co',np.asarray(p-center,dtype='f').reshape(-1))
            n=D.objects.new(mesh.name,mesh);FL.objects.link(n);n.parent=ctrl;n.location=(0.,0.,0.)
            n['same_original_organ']=o.name;n['actual_separation_frame']=f0
            vis(n,f0+1,168);clones.append(n)
        # Small drifting blades stay close to the individual seedling,
        # with distinct glides and rotations rather than identical sprites.
        leaf_along=V(center);leaf_along.z=0.
        if leaf_along.length<.001:leaf_along=V((1.,.4,0.))
        leaf_along.normalize()
        curl_axis=V((-.22 if i%2 else .62,.87 if i%2 else -.63,.34)).normalized()
        slow=((-.007,-.005),(.008,.013),(-.013,.016),(.013,-.013))[i]
        span=(.024,.031,.039,.043)[i];life=(9,8,10,9)[i];end=f0+life
        destination=V((float(center[0]),float(center[1]),0.))+leaf_along*span+V((*slow,0.))
        z,note=floor(origin,destination.x,destination.y,end)
        goal=Quaternion(curl_axis,(.93,-1.09,1.26,-1.34)[i])
        R=np.array(goal.to_matrix(),dtype=float)
        rest_z=z+.00042-float(((P-center)@R.T)[:,2].min())
        destination.z=rest_z
        duration=end-f0;shadow=[]
        for f in range(f0,169):
            u=max(0.,min((f-f0)/duration,1.))
            shape=u*u*(3-2.*u);drag=(1.-u)**2
            q=Quaternion(curl_axis,float((.93,-1.09,1.26,-1.34)[i])*shape+.30*math.sin(math.tau*1.7*u)*math.sin(math.pi*u))
            offset=V(center)*(1.-shape)+destination*shape
            # The first step holds the parent's measured velocity for
            # a short onset and then glides. Terminal pose rests exactly
            # on the sampled low soil without a last-frame teleport.
            offset+=V(v)*duration*.67*u*drag
            offset+=V((.006,-.003,.0))*math.sin(1.50*math.pi*u)*math.sin(math.pi*u)
            rotated=np.asarray(q.to_matrix(),dtype=float)
            low=float(((P-center)@rotated.T)[:,2].min()+offset.z)
            if low<z+.00042:
                offset.z+=z+.00042-low
            if f==f0:
                offset=V(center);q=Quaternion()
            obj_frame(ctrl,offset,q,f)
            if f<=end or f==168:
                shadow.append(dict(frame=f,centre=list(offset),low_mm=1000.*float(((P-center)@np.asarray(q.to_matrix(),dtype=float).T)[:,2].min()+offset.z)))
        for fc in ctrl.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
        # Use exactly the same visible blades and pose on the other side
        # of the established first-frame boundary. The old tree assembly
        # and every inherited geometry remain untouched; only this little
        # foreground cohort settles under the subsequent moss.
        rest=C.scene
        origin.frame_set(168);g=bpy.context.evaluated_depsgraph_get();r=ctrl.evaluated_get(g)
        for n in clones:
            o=n.copy();o.animation_data_clear();o.parent=None;o.name=n.name+' · carried';carried.objects.link(o)
            o.matrix_world=n.evaluated_get(g).matrix_world.copy()
            loc=o.location.copy()
            for t,delta,k in [(1,0.,1.),(15,0.,1.),(31,-.0017,1.),(49,-.0067,.98),(73,-.024,.90)]:
                o.location=loc+Z*delta;o.scale=(k,k,k);o.keyframe_insert(data_path='location',frame=t);o.keyframe_insert(data_path='scale',frame=t)
            vis(o,1,74);rest_clones.append(o)
        rec=dict(index=i,kind=role,parent_organ=e['name'],visible_start=f0+1,release=f0,land=end,floor_method=note,soil_world_z=z,
                 shaft=sockets['main'],cortex_ring=sockets['seed_ring']if i<2 else sockets['true_ring'],
                 inherited_parts=[dict(source=x.name,part=n.name,carry=y.name,vertices=len(p0),world_sha256=hashv(p0))
                                  for x,n,y,p0 in zip(O,clones,rest_clones,base)],
                 old_velocity_m_per_frame=v.tolist(),hinge=ctrl.name,movement=shadow)
        plan.append(rec)
        print('TIP RELEASE',i,f0,end,round(z,5),[len(x)for x in base],note,flush=True)
    return plan
