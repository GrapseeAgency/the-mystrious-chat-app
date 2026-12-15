"""Editable Blender scene strips, all linked to the exact same plant scene.
Only the review calendar is repeated. It does not make a second fake owner
or promise freshly simulated growth beyond the original adult timeline."""
def calendar(base):
    r=bpy.data.scenes.new('Hibiki | Cutting and three turns')
    r.render.engine='CYCLES'
    r.render.resolution_x=base.render.resolution_x;r.render.resolution_y=base.render.resolution_y
    r.render.fps=base.render.fps;r.render.fps_base=base.render.fps_base
    r.render.resolution_percentage=base.render.resolution_percentage
    r.render.image_settings.file_format='PNG'
    r.render.image_settings.color_mode='RGB'
    r.render.image_settings.color_depth=base.render.image_settings.color_depth
    for p in ('view_transform','look','exposure','gamma','use_curve_mapping'):
        setattr(r.view_settings,p,getattr(base.view_settings,p))
    r.render.use_sequencer=True;r.render.use_stamp_filename=False
    r.render.filepath='//renders/Hibiki-cycle-'
    ed=r.sequence_editor_create()
    # Expose changes to material or animation immediately; don't silently
    # cache memory-heavy images from a prior session.
    for field in ('use_cache_raw','use_cache_preprocessed','use_cache_composite','use_cache_final'):
        if hasattr(ed,field):setattr(ed,field,False)
    def cut(k,a,b,pos):
        # SceneStrip starts on base.frame_start; an offset trims the handle,
        # it does not change the original Scene's timeline or apply a speed-up.
        z=ed.sequences.new_scene(k,base,len(ed.sequences)+1,pos-(a-base.frame_start))
        z.scene_input='CAMERA';z.scene_camera=base.camera
        z.frame_offset_start=a-base.frame_start
        z.frame_offset_end=base.frame_end-b
        assert z.frame_final_start==pos and z.frame_final_end==pos+(b-a+1),(z.name,z.frame_final_start,z.frame_final_end)
        return z.frame_final_end
    first=1090
    seam=729
    a=cut('01 · Rooted cutting through spring return',1,first,1)
    b=cut('02 · Flowering through another winter',seam,1089,a)
    c=cut('03 · One more turn of the old vine',seam,1092,b)
    r.frame_start=1;r.frame_end=c-1
    assert r.frame_end==1815 and len(r.objects)==0
    for strip in sorted(ed.sequences,key=lambda q:q.channel):
        s0=base.frame_start+strip.frame_offset_start
        s1=base.frame_end-strip.frame_offset_end
        for k,f in [('Roots at their own scale',4),('Slender cane',93),('Training arms',392),('Seasoned canopy',527),('Winter buds',620),('Flowering',729),('Summer',832),('Autumn',886),('Seed leaves the pod',947),('Bare canes',978),('First return',1059)]:
            if s0<=f<=s1:r.timeline_markers.new(k+' · '+str(strip.channel),frame=int(strip.frame_final_start+f-s0))
    r['Hibiki · native source']=base.name
    r['Hibiki · layout']='Three distinct scene strips reading one editable source. Cameras and body meshes live only in the source scene. The two return cuts repeat adult source dates; this is a review sequence, not three separately grown meshes or a biological long-term simulation.'
    r.frame_set(726)
    return r
