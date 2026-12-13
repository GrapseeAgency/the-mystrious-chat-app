"""When a visible standard peels free, its donor now actually loses that sheet.
Transfer the evaluated 25-point surface without a jump. The same foliage and
hanging axis remain. No billboard, physics cache or runtime handler."""
grouped=defaultdict(list)
for name,petal in casts.items():grouped[int(petal['Cast frame'])].append(petal)
for frame,falling in sorted(grouped.items()):
 s.frame_set(frame);dep=bpy.context.evaluated_depsgraph_get()
 for petal in falling:
  source=D.objects[petal['Mother']];sk=source.data.shape_keys
  q=source.evaluated_get(dep);assert not q.hide_render
  verts=coords(q.data.vertices)
  actual=verts[27:52]
  world=actual@np.array(q.matrix_world.to_3x3()).T+np.array(q.matrix_world.translation)
  position=world.mean(0);free=world-position
  assert position[2]>2 and max(np.ptp(free,axis=0))>.001
  # The parent is at full form through release. Hide the original at the
  # same fractional frame where its copy, at full size, becomes active.
  assert abs(sk.key_blocks[1].value)<1.e-4,(source.name,frame,sk.key_blocks[1].value)
  key0=coords(sk.reference_key.data);key0[27:52]=key0[29]
  k=source.shape_key_add(name='Standard released',from_mix=False);write(k.data,key0)
  for f,v in ((frame,0.),(frame+.5,1.),(853,0.)):
   k.value=v;k.keyframe_insert(data_path='value',frame=f)
  shape=fc(sk,k.path_from_id('value'))
  for p in shape.keyframe_points:p.interpolation='CONSTANT'
  shape.update()
  write(petal.data.vertices,free);petal.data.update()
  if source.modifiers:smooth(petal,source.modifiers[0].render_levels)
  size=[fc(petal,'scale',k) for k in range(3)]
  for c in size:
   for j,kp in enumerate(c.keyframe_points):
    if j<2:kp.co.y=1.
    kp.handle_left_type='AUTO_CLAMPED';kp.handle_right_type='AUTO_CLAMPED'
   c.update()
  for prop in ('hide_viewport','hide_render'):
   c=fc(petal,prop)
   pk=next(p for p in c.keyframe_points if p.co.y<.5)
   pk.co.x=frame+.5;c.update()
  # Preserve the old glide and turnover; the corrected scale and direction
  # require a fresh origin and exact final landing height.
  from mathutils import Euler
  end=float(petal['Land frame']);dry=float(petal['Dry frame'])
  rot=Euler(tuple(fc(petal,'rotation_euler',i).evaluate(end) for i in range(3)))
  low=float((free@np.asarray(rot.to_matrix()).T)[:,2].min())
  floor=.01876
  for i in range(3):
   c=fc(petal,'location',i)
   k=c.keyframe_points;beg=k[0].co.y;stop=k[-1].co.y
   for key in k:
    a=min(1.,max(0.,(key.co.x-frame)/(end-frame)))
    diff=position[i]-beg
    if i==2:diff=diff*(1-a)+(.01876-low*size[0].evaluate(end)-stop)*a
    key.co.y+=diff;key.handle_left.y+=diff;key.handle_right.y+=diff
   c.update()
  c=fc(petal,'location',2)
  for t in (dry-8,dry):
   c.keyframe_points.insert(t,floor-low*size[0].evaluate(t))
  c.update()
  petal.color=source.color[:]
  petal['Handoff']=frame+.5
log('Standards transferred',len(casts))

