"""A native live scene-strip reading; both source scenes stay on their old dates."""
from first_green_utils import *
NS='The Living Tip | '
def build(O,S):
    s=D.scenes.new('Maple | One continuous life')
    s.frame_start=1;s.frame_end=3287
    s.render.resolution_x=960;s.render.resolution_y=720;s.render.resolution_percentage=100
    s.render.fps=18;s.render.use_sequencer=True
    s.render.engine='CYCLES';s.render.filepath='//films/Maple-One-Life-'
    s.view_settings.view_transform=S.view_settings.view_transform
    try:s.view_settings.look=S.view_settings.look
    except ValueError:pass
    s.view_settings.exposure=0.;s.view_settings.gamma=1.
    e=s.sequence_editor_create();e.use_prefetch=False
    a=e.sequences.new_scene('01 · From the samara to the living tip',O,1,1)
    a.scene_input='CAMERA';a.scene_camera=O.camera
    # The last origin pose is the same tree as the first inherited pose.
    # Keep only one of the duplicate samples at the handoff.
    a.frame_final_end=168
    b=e.sequences.new_scene('02 · Same seedling across the years',S,1,168)
    b.scene_input='CAMERA';b.scene_camera=S.camera
    assert a.frame_final_start==1 and a.frame_final_end==168 and b.frame_final_start==168 and b.frame_final_end==3288
    for q in (a,b):
        q.blend_type='REPLACE';q.blend_alpha=1.
        q.use_cache_raw=False;q.use_cache_preprocessed=False;q.use_cache_composite=False;q.override_cache_settings=True
    for t,n in [(1,'The samara in the clearing'),(66,'The seed-leaf node no longer moves down'),(82,'First true leaves'),
                (133,'The first small leaf releases'),(154,'The first triangular pair comes off'),(168,'Same first shoot and same settled litter'),
                (927,'Young branches in their seasons'),(1968,'Maturing wood'),(2991,'The first sampled winter return'),
                (3139,'Late autumn'),(3171,'Bare winter'),(3193,'Small flowers returning'),(3231,'Attached wings'),(3265,'Green mature clearing')]:
        s.timeline_markers.new(n,frame=t)
    s.frame_set(1)
    return dict(scene=s.name,frames=s.frame_end,fps=18,render=[960,720],trim_duplicate_origin_handoff=168,
        strip=[dict(name=q.name,source=q.scene.name,camera=q.scene_camera.name,start=q.frame_final_start,end_exclusive=q.frame_final_end,
                    source_start=q.scene.frame_start,mode=q.scene_input)for q in (a,b)])
