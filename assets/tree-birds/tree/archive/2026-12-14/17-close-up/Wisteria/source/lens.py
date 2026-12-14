"""Two close views with the same attachment as Fuji. Focus follows
the turning petals, not the back of the pedicel. No new plant objects."""
stage=next(k for k in D.collections if k.name.startswith('02  /  Photography'))
hero=D.objects[cam(60)['Focus flower']]
def new_lens(n,label,old,ratio,ap):
 proto=cam(old)
 c=proto.copy();c.data=proto.data.copy()
 c.name=str(n)+' · '+label;c.data.name='Kasaneiro • '+label
 c.data.lens=proto.data.lens*ratio;c.data.dof.aperture_fstop=ap
 c.data.dof.focus_object=None;c.data.dof.use_dof=True
 stage.objects.link(c)
 return c
watch=new_lens(64,'From a closed bud',60,1.065,26.)
sidewatch=new_lens(65,'Two wings',61,1.22,27.)
for f in (675,680,683,686,689,692,695,698,702,706,720,733,741,746,1037,1047,1058,1064):
 s.frame_set(f);dep=bpy.context.evaluated_depsgraph_get()
 o=hero.evaluated_get(dep)
 pts=[o.matrix_world@o.data.vertices[i].co for i in (29,34,39,39,64,89,69,94)]
 center=sum(pts,V())/len(pts)
 for c in (watch,sidewatch):
  dist=-(c.matrix_world.inverted()@center).z
  assert .14<dist<.38
  c.data.dof.focus_distance=dist
  c.data.keyframe_insert(data_path='dof.focus_distance',frame=f)
for c in (watch,sidewatch):
 for fc in c.data.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
log('Follow focus',watch.name,sidewatch.name)

