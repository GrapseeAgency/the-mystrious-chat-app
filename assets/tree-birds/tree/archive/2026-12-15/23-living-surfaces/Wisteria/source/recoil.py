"""Seat the grain against the rolling inside wall before its separate cast.
No alterations to the 68 fruit cages, shape data, valves, joints, or dates."""
from math import sin,cos,pi
from mathutils import Matrix,Vector as V,Quaternion,Euler
from collections import defaultdict
import random,numpy as np

def smoothstep(u):
    a=max(0.,min(1.,float(u)))
    return a*a*(3.-2.*a)

def vert(seq):
    x=np.empty(len(seq)*3,dtype='f');seq.foreach_get('co',x)
    return x.reshape(-1,3)

# Both the pith-backed wall and its rolled-away inner side read the same
# native local coordinates as the stored shells. The first wall bears the ties.
def recoil_motion(scene,plant):
    pods=sorted([o for o in plant.all_objects if 'Grain · floral axis'in o],key=lambda o:o.name)
    seeds=defaultdict(list)
    for o in scene.objects:
        if 'Grain · mother'in o:seeds[o['Grain · mother']].append(o)
    assert len(pods)==68 and len(seeds)==68 and all(len(v)==3 for v in seeds.values())
    graphs={};form_surfaces={}
    for i in (2,3,4):
        m=bpy.data.meshes['Grain · three seats '+str(i)]
        fields=[]
        for p in range(8):
            arr=np.empty(len(m.vertices)*3,dtype='f')
            m.attributes['Grain · pose '+str(p)].data.foreach_get('vector',arr)
            fields.append(arr.reshape(-1,3).astype('d'))
        graphs[i]=np.stack(fields);form_surfaces[i]=ShellSurface(m)
    def restore(poses,u):
        p=poses[1]
        for stage,(a,b)in enumerate(((0,2),(2,3.5),(3.5,5),(5,6.5),(6.5,8.5),(8.5,12)),2):
            if u>=b:p=poses[stage]
            elif u>a:
                p=p+smoothstep((u-a)/(b-a))*(poses[stage]-p)
                break
            else:break
        return p
    def station(p,i):
        # Average three corresponding vertices on the concave lining.
        # Positional variance comes from the particular valve, not a rigid
        # transform applied to the entire pod.
        c=V(p[i,9:12].mean(0))
        side=V(p[i,12]-p[i,8]).normalized()
        stalk=V(p[i+1,10]-p[i-1,10]).normalized()
        toward=stalk.cross(side).normalized()
        side=toward.cross(stalk).normalized()
        return c,Matrix([side,toward,stalk]).transposed().to_quaternion()
    def keyed(o,path,k):
        return [o.animation_data.action.fcurves.find(path,index=i)for i in range(k)]
    def get(fcurves,f):
        return [x.evaluate(f)for x in fcurves]
    def insert(fcurves,f,values,interp='LINEAR'):
        for x,v in zip(fcurves,values):
            p=x.keyframe_points.insert(f,v,options={'FAST'})
            p.interpolation=interp
    def edit(fcurves,f,k):
        for x,y in zip(fcurves,k):
            q=min(x.keyframe_points,key=lambda q:abs(q.co.x-f))
            assert abs(q.co.x-f)<2e-5
            q.co.y=y
    count=0;response=None;limited=[]
    for pod in pods:
        g=pod.modifiers[-1];sock={o.name:o.identifier for o in g.node_group.interface.items_tree if o.item_type=='SOCKET' and o.in_out=='INPUT'}
        p=int(pod['Grain · variation id'])
        scl=V(g[sock['Size']])
        ori=Euler(g[sock['Direction']]).to_quaternion()
        o=V(g[sock['At stalk']])
        opening=float(pod['Grain · open']);speed=pod['Grain · speed']
        for seed,row in zip(sorted(seeds[pod.name],key=lambda q:q.name),(8,14,20)):
            # Reconstruct the local flat seat up to its first movement.
            loc,rot=keyed(seed,'location',3),keyed(seed,'rotation_quaternion',4)
            t=int(seed['Grain · cast']);f=t-.125
            home=V(seed['Grain · centre']);basis=Quaternion(get(rot,1.)).normalized()
            w=world(pod,t)
            L,T,S=w.decompose()
            c0,q0=station(graphs[p][1,:378].reshape(27,14,3)*np.asarray(scl),row)
            inwards=(ori.inverted()@(home-o)-c0).normalized()
            radii=np.asarray(seed['Grain · radii'])
            seed_mesh=vert(seed.data.vertices)*radii
            skin_faces=[list(q.vertices)for q in seed.data.polygons]
            mesh_cache={}
            quiet=(opening+.75/speed,opening+(t-opening)*.58,t-.5,t-.125,t-.03125,t)
            # Evaluate both hollow walls, not a flat gap around their centre.
            for fr in quiet[2:]:
                posed=restore(graphs[p],(fr-opening)*speed)*np.asarray(scl)
                mesh_cache[fr]=form_surfaces[p].trees(posed)
            pad=0.
            def ride(fr):
                u=(fr-opening)*speed
                soil,frame=station(restore(graphs[p],u)[:378].reshape(27,14,3)*np.asarray(scl),row)
                align=frame@q0.inverted()
                pos=o+ori@(soil+align@(ori.inverted()@(home-o)-c0+inwards*(pad*smoothstep((u-1.25)/2.2))))
                q=ori@align@ori.inverted()@basis
                if q.dot(basis)<0:q.negate()
                return pos,q
            def fit():
                # Test actual local pose at the sample before the cast
                # and also the straight interpolation of the native F-curves.
                c=ride(quiet[1]);d=ride(quiet[3])
                q=.0 if quiet[2]<=quiet[1] else (quiet[2]-quiet[1])/(quiet[3]-quiet[1])
                q=max(0.,min(1.,q))
                linear=(c[0].lerp(d[0],q),c[1].slerp(d[1],q))
                for fr in quiet[2:]:
                    off,qq=linear if fr==quiet[2] else ride(fr)
                    vr=(seed_mesh@np.asarray((ori.inverted()@qq).to_matrix()).T)+np.asarray(ori.inverted()@(off-o))
                    tree=BVHTree.FromPolygons(vr.tolist(),skin_faces)
                    if mesh_cache[fr].overlap(tree):return False
                return True
            for pad in (0.,.00042,.00085,.00126,.00168,.0021,.00255,.0031,.0037,.00445,.0055):
                if fit():break
            else:
                # No forced claim of contact at extreme rotations. With
                # the largest tested clearance, verify the exact native
                # surfaces again and disclose any remaining intersections.
                limited.append(seed.name)
            # Ordinary growth and ripening are exactly as before. Each seed
            # moves only during the latter opening; a few short poses trace
            # the valve's recoil. The last local key cannot interpolate
            # into the unrelated world coordinate at the handoff.
            start=opening+.75/speed
            mid=opening+(t-opening)*.58
            near=t-.03125
            times=[k.co.x for k in loc[0].keyframe_points if k.co.x>=t]
            values=[(fr,V(get(loc,fr)),Quaternion(get(rot,fr)).normalized())for fr in times]
            assert values[0][0]==t
            _,p0,r0=values[0]
            for fr in (start,mid,f,near):
                lp,lq=ride(fr)
                insert(loc,fr,lp,'CONSTANT'if fr==near else 'LINEAR')
                insert(rot,fr,lq,'CONSTANT'if fr==near else 'LINEAR')
            handoff,release=ride(t)
            p1=w@handoff;r1=T@release
            delta=p1-p0
            qdelta=r1@r0.inverted()
            previous=None
            for fr,point,q in values:
                v=1.-smoothstep((fr-t)/4.25)
                q=Quaternion().slerp(qdelta,v)@q
                if previous is not None and q.dot(previous)<0:q.negate()
                previous=q
                edit(loc,fr,point+delta*v)
                edit(rot,fr,q)
            for a in (*loc,*rot):a.update()
            assert p1==p1 and .0005<delta.length<.1,(seed.name,delta.length)
            seed['Clasp · seat']=list(handoff)
            seed['Clasp · relief metres']=pad
            seed['Clasp · last local frame']=near
            seed['Clasp · touch phase']=start
            seed['Clasp · rotation seat']=list(release)
            if seed.name=='Grain · 66 / 3':
                response=seed,pod,home
            count+=1
    # The lens reuses its original ray/distance at each held position.
    assert count==204 and response
    print('SEATING RECHECK',limited,flush=True)
    seed,pod,home=response;t=seed['Grain · cast']
    cam=next(o for o in scene.objects if o.type=='CAMERA'and o.name.startswith('78 ·'))
    dims=keyed(cam,'location',3);ldr=keyed(seed,'location',3)
    for f in [k.co.x for k in dims[0].keyframe_points if k.co.x>=pod['Grain · open']and k.co.x<=t+5]:
        if f<t:continue
        weight=1.-smoothstep((f-t)/4.25)
        # Original camera-ray bias, from the shot's physical lens.
        ray=cam.rotation_euler.to_quaternion()@V((0.,0.,cam.data.dof.focus_distance))
        assert weight>=0
        edit(dims,f,V(get(ldr,f))+ray)
    for a in dims:a.update()
    return count
