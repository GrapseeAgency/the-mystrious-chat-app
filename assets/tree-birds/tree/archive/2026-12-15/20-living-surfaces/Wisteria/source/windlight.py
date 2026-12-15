"""Read the original native key curves. Follow one leaflet by its own first,
middle and distal cross-sections, even while the shoot is moving."""
def field(item,path,f,prop):
    a=item.animation_data.action if item.animation_data else None
    return [c.evaluate(f) if a and(c:=a.fcurves.find(path,index=j))else x for j,x in enumerate(prop)]
def world(item,f):
    loc=V(field(item,'location',f,item.location));sc=V(field(item,'scale',f,item.scale))
    if item.rotation_mode=='QUATERNION':q=Quaternion(field(item,'rotation_quaternion',f,item.rotation_quaternion)).normalized()
    else:q=Euler(field(item,'rotation_euler',f,item.rotation_euler),item.rotation_mode).to_quaternion()
    frame=Matrix.LocRotScale(loc,q,sc)
    return world(item.parent,f)@item.matrix_parent_inverse@frame if item.parent else frame
def sections(item):
    keys=item.data.shape_keys
    n=item['Leaflets']
    posed=np.stack([coords(k.data)[-n*61:].reshape(n,61,3)[:,:40,:].reshape(n,8,5,3) for k in keys.key_blocks])
    curves=[keys.animation_data.action.fcurves.find(k.path_from_id('value')) for k in list(keys.key_blocks)[1:]]
    def grid(f):
        p=posed[0]+np.einsum('i,ijklq->jklq',[c.evaluate(f) for c in curves],posed[1:]-posed[0])
        T=np.asarray(world(item,f));return p@T[:3,:3].T+T[:3,3]
    return grid
def eye(i,title,item,windows,focus,reach,index,side):
    grid=sections(item)
    c=D.cameras.new('Sprig · '+title)
    cam=D.objects.new(str(i)+' · '+title,c);stage.objects.link(cam)
    cam['Width']=1232;cam['Height']=1036;cam['Sprig · leaf']=item.name
    cam['Sprig · index']=index;cam['Sprig · windows']=json.dumps(windows)
    c.clip_start=.001;c.clip_end=114.;c.sensor_width=36.;c.lens=113.
    c.dof.use_dof=True;c.dof.aperture_fstop=36.;c.dof.aperture_blades=8
    Q=grid(focus)
    def centre(p):return V(.825*p[index,3,2]+.175*p[index,4,2])
    tangent=V(Q[index,4,2]-Q[index,2,2]).normalized()
    sidewall=V(Q[index,3,4]-Q[index,3,0]).normalized()
    normal=tangent.cross(sidewall).normalized()*side
    step=(centre(Q)-V(Q[index^1,3,2])).normalized()
    offset=(normal*.705+step*.638-tangent*.241).normalized()
    if normal.dot(step)<-.25:offset=(normal*-.755+step*.598-tangent*.219).normalized()
    cam.rotation_euler=(-offset).to_track_quat('-Z','Y').to_euler()
    distance=reach*c.lens/36.
    c.dof.focus_distance=distance
    for low,high in windows:
      for frame in range(low,high+1):
        cam.location=centre(grid(frame))+offset*distance
        cam.keyframe_insert('location',frame=frame)
    for fc in cam.animation_data.action.fcurves:
      for k in fc.keyframe_points:k.interpolation='LINEAR'
      fc.update()
    print('OPTICS',cam.name,item.name,list(offset),flush=True)
