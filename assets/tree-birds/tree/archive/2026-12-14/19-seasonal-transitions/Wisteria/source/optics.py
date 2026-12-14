"""Portraits of the same sockets, never a separate branch.
Camera anchors are evaluated from the stored joint controls. No tracking scripts.
"""
def native(o,f):
    def get(name,n):
        return [c.evaluate(f) if (c:=fc(o,name,i))else getattr(o,name)[i] for i in range(n)]
    assert o.rotation_mode=='XYZ'
    local=Matrix.LocRotScale(V(get('location',3)),Euler(get('rotation_euler',3)).to_quaternion(),V((1.,1.,1.)))
    return native(o.parent,f)@o.matrix_parent_inverse@local if o.parent else local
def lens(number,title,o,start,stop,anchor,aim,direction,span,relief,travel,step=2):
    w=1120;h=1008
    c=D.cameras.new('Fuyume • '+title);camera=D.objects.new(str(number)+' · '+title,c);stage.objects.link(camera)
    camera['Width']=w;camera['Height']=h;camera['Node']=o.name;camera['Leaf']=o['Fuyume • leaf']
    camera['Window']=[start,stop];camera['Anchor date']=anchor
    c.clip_start=.001;c.clip_end=135.;c.sensor_width=36.;c.lens=123.
    c.dof.use_dof=True;c.dof.aperture_fstop=relief;c.dof.aperture_blades=9
    M=native(o,anchor);normal=(M.to_3x3()@V(direction)).normalized()
    camera.rotation_euler=(-normal).to_track_quat('-Z','Y').to_euler()
    c.lens=143.
    C0=M@V(aim);distance=span*c.lens/36.
    for f in sorted({*range(start,stop+1,step),stop,anchor}):
        C=native(o,f)@V(aim)
        target=C0.lerp(C,travel)
        camera.location=target+distance*normal
        c.dof.focus_distance=distance+normal.dot(target-C)
        camera.keyframe_insert('location',frame=f);c.keyframe_insert('dof.focus_distance',frame=f)
    for item in (camera,c):
        for ch in item.animation_data.action.fcurves:
            for pt in ch.keyframe_points:pt.interpolation='LINEAR'
            ch.update()
    log(number,title,o.name,'origin',list(M.translation),'normal',list(normal))
lens(70,'The vacant place',hero1,90,206,151,(.0028,.0001,.00365),(1.,-.58,.24),.0257,49.,.971)
lens(71,'Under the unfolding leaf',hero1,90,206,182,(.005,0,.0103),(.54,.824,.082),.051,41.,.874)
lens(72,'Winter on the lower cane',hero2,500,1092,620,(.0034,0,.0025),(1.,.533,.115),.0294,48.,.982)
lens(73,'The new stalk',hero2,500,1092,684,(.0076,-.0016,.0026),(.712,1.21,.306),.054,39.,.90)
for index in (hero1,hero2):
    for f in json.loads(index['Fuyume • drops']):
        s.timeline_markers.new('Vascular trace • '+index['Fuyume • leaf'],frame=int(f+1))
    for f in json.loads(index['Fuyume • starts'])[1:]:
        s.timeline_markers.new('Scale separation • '+index['Fuyume • leaf'],frame=int(f-3))
