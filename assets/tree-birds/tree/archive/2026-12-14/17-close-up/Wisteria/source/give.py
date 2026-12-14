"""Give the two lower wings a brief, small movement in their own spray's
trailing breeze. This is a one-way sampled response, not a fluid simulation.
Retain all old wilt key positions, the full-open endpoint and the cast panels."""
def give(o,wilt_curve):
 sk=o.data.shape_keys;stem=o.parent.data.shape_keys
 spring=sk.animation_data.action.fcurves.find(sk.key_blocks['In bud'].path_from_id('value'))
 breeze=stem.animation_data.action.fcurves.find(stem.key_blocks['Trailing breeze'].path_from_id('value'))
 assert breeze
 rng=Random('Kasaneiro • light pressure '+o.name)
 delay=rng.uniform(.38,1.29);flex=rng.uniform(.78,1.29)
 row=o['Floret']
 first=[q.co.x for q in wilt_curve.keyframe_points]
 for slot in (0,4):
  a=float(spring.keyframe_points[slot+1].co.x)
  span=first[slot]-a
  if span<2.:continue
  # No path begins before the former open pose. The response dies
  # back to zero before age and pigment loss continue independently.
  for t in (0.,.185,.391,.588,.773):
   now=a+span*t
   pressure=abs(breeze.evaluate(now-delay-.031*row))
   amt=(.027+.133*min(1.,pressure))*flex*sin(pi*t)**.84
   key=wilt_curve.keyframe_points.insert(now,amt,options={'FAST'})
   key.interpolation='BEZIER';key.handle_left_type='AUTO_CLAMPED';key.handle_right_type='AUTO_CLAMPED'
 wilt_curve.update()

