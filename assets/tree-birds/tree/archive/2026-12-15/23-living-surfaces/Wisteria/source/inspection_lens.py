"""Name a whole compound leaf with an unblocked native close-up at two dates.
Tracking is optical only; it follows the existing evaluated leaflet controls."""
from mathutils import Vector as V
import numpy as np
def inspect_leaf(plant,scene):
    s=scene
    candidates=[o for o in sorted(plant.all_objects,key=lambda x:x.name)
                if o.name.startswith('A · arm') and o.modifiers.get('Clasp · Veins held, lamina rounded')]
    candidates=candidates[::3]
    assert candidates
    frame0=820
    s.frame_set(frame0)
    dep=bpy.context.evaluated_depsgraph_get()
    def subject(o):
        n=o['Leaflets'];m=o.evaluated_get(dep).data
        if o.hide_render or o.hide_viewport:return None
        # Keep the whole leaf, its last three pinnae and the point of entry in view.
        tip=m.vertices[len(m.vertices)-61].co.copy()
        lo=m.vertices[len(m.vertices)-n*61+22].co.copy()
        hi=m.vertices[len(m.vertices)-61+29].co.copy()
        q=o.evaluated_get(dep).matrix_world
        center=q@((tip+lo+hi)/3)
        if center.z<3.:return None
        cp=[q@p for p in (tip,lo,hi)]
        normal=(cp[1]-cp[0]).cross(cp[2]-cp[0]).normalized()
        return center,cp,normal
    def cover(pts,org,n):
        score=0
        for point in pts:
            direction=point-org
            hit,l,a,i,o,mat=s.ray_cast(dep,org,direction.normalized(),distance=max(.02,direction.length-.0018))
            if not hit or o==n:score+=1
        return score
    picks=[];partial=[]
    directions=[V((a,-1.,z)).normalized()for a in (-.5,0,.5)for z in (.04,.55,.92)]
    for o in candidates:
        f=subject(o)
        if f is None:continue
        center,pts,normal=f
        for r in directions:
            face=abs(r.dot(normal))
            if face<.4:continue
            org=center+r*.8
            hits=cover(pts,org,o)
            partial.append((hits*2+face+center.z*.025,o.name,r.copy()))
            if hits==3:picks.append((face+center.z*.025,o.name,r.copy()))
    if not picks:picks=partial
    assert picks,'No visible broad blade in summer'
    # Reject a good summer lens if it hides the same leaf in autumn.
    picks.sort(key=lambda x:(-x[0],x[1]))
    s.frame_set(902);dep=bpy.context.evaluated_depsgraph_get()
    for score,name,r in picks[:110]:
        o=bpy.data.objects[name]
        f=subject(o)
        if f is not None and cover(f[1],f[0]+r*.8,o)==3:
            leaf=o;ray=r
            break
    else:
        _,name,ray=picks[0]
        leaf=bpy.data.objects[name]
    stage=next(k for k in bpy.data.collections if k.name.startswith('02  /  Photography'))
    camdat=bpy.data.cameras.new('Clasp · Pinna margin')
    cam=bpy.data.objects.new('81 · One leaf loses its green',camdat);stage.objects.link(cam)
    cam['Width']=1000;cam['Height']=880;cam['Clasp · blade donor']=leaf.name
    camdat.lens=94.;camdat.sensor_width=36.;camdat.dof.use_dof=True
    camdat.dof.focus_distance=.8;camdat.dof.aperture_fstop=27.;camdat.clip_start=.002
    cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
    for f in [795,820,850,875,889,902,909]:
        s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
        v=subject(leaf)
        if v:
            cam.location=v[0]+ray*.8;cam.keyframe_insert(data_path='location',frame=f)
    for fc in cam.animation_data.action.fcurves:
        for k in fc.keyframe_points:k.interpolation='LINEAR'
        fc.update()
    print('LEAF LENS',leaf.name,leaf['Autumn release'],list(ray),flush=True)
