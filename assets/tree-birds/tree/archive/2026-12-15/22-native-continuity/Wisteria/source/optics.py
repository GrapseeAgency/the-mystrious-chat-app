"""Camera 76 follows the fruit that succeeded the same floral axis.
Camera 77 peers along it; 78 follows the lowest seed; 79 watches the floor."""
def lens(code,caption,camray,wide,poses,aperture):
    m=D.cameras.new('Grain · '+caption);cam=D.objects.new(str(code)+' · '+caption,m)
    stage.objects.link(cam);cam['Width']=1240;cam['Height']=1072
    m.clip_start=.001;m.clip_end=118.;m.sensor_width=36.;m.lens=101.
    distance=wide*m.lens/m.sensor_width
    m.dof.use_dof=True;m.dof.aperture_blades=8;m.dof.aperture_fstop=aperture
    m.dof.focus_distance=distance
    ray=V(camray).normalized()
    cam.rotation_euler=(-ray).to_track_quat('-Z','Y').to_euler()
    for frame,center in poses:
        cam.location=V(center)+ray*distance
        if len(poses)>1:cam.keyframe_insert('location',frame=frame)
    if cam.animation_data:
        for fc in cam.animation_data.action.fcurves:
            for k in fc.keyframe_points:k.interpolation='LINEAR'
            fc.update()
    cam['Grain · donor']=hero.name
    print('LENS',cam.name,list(ray),flush=True)
def cameras(leader):
    # A broad, lit face before the seam begins to spring.
    q=world(hero,942);W,M,L,_,_=measure(vertex_matrix(hero.data));v=hero['Grain · variation id']
    vx=V(M[:,0]);vy=V(M[:,1]);vz=V(M[:,2])
    side=(q.to_quaternion()@vy).normalized()
    if side.y>0:side.negate()
    seam=(q.to_quaternion()@vx).normalized()
    if seam.y>0:seam.negate()
    profile=(side*.92+seam*.36+V((0.,0.,-.07))).normalized()
    end=(side*.44+seam*.88+V((0.,0.,.10))).normalized()
    def seat(t):
        return V(W+M@(L*baseline(t,v)))
    def stage1(f):
        return world(hero,f)@seat(.49)
    def stage2(f):
        return world(hero,f)@seat(.695)
    lens(76,'From flower to fruit',profile,.228,[(f,stage1(f))for f in range(770,969,2)],39.)
    lens(77,'Through the seam',end,.102,[(f,stage2(f))for f in range(825,969)],48.)
    held=V(leader['Grain · centre'])
    first=int(leader['Grain · cast']);last=int(leader['Grain · rest'])
    def follow(f):
        if f<first:return world(hero,f)@held
        return world(leader,f).translation
    # The focus sits on the actual body at each frame. A slightly higher
    # view toward touchdown keeps the camera above the studio sweep.
    lens(78,'One seed',(.13,-1.,.43),.097,[(f,follow(f))for f in range(first-4,last+7)],46.)
    lens(79,'The testa',(-.38,-.61,.72),.063,[(last,follow(last))],51.)
    lens(80,'The broad face',side,.125,[(f,world(hero,f)@seat(.538)) for f in range(797,969,2)],41.)
    print('FRAMES',first,last,flush=True)
