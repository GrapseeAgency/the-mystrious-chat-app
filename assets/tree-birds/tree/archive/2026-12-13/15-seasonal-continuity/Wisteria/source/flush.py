"""Preserve dormancy, leaflet meshes, species counts and the joint clocks.
The branch can still sway above an already landed leaf without carrying it."""
def parentq(wh,f):
 return Euler(tuple(fc(wh,'rotation_euler',k).evaluate(f) for k in range(3)),'XYZ').to_quaternion()
def signed(seq):
 qprev=None
 for f,q in sorted(seq.items()):
  if qprev is not None and qprev.dot(q)<0.:q.negate()
  qprev=q
  yield f,q
for i,(wh,dst,times,stems) in carriers.items():
 for j in range(6):
  o=D.objects['Unfurling pinna • %02d.%02d'%(i,j)]
  assert o.parent==wh and np.allclose(np.array(o.matrix_parent_inverse),np.eye(4))
  assert o.rotation_mode=='XYZ' and not o.constraints
  n=o['Leaflets'];raw=coords(o.data.vertices)
  basis=local_frame(raw,n);all_poses=stages(o,1)
  scale=max(p.co.y for p in fc(o,'scale').keyframe_points)
  vis=fc(o,'hide_render').keyframe_points
  birth=[p.co.x for p in vis if p.co.y<.5]
  end=[math.ceil(p.co.x)-1 for p in vis if p.co.y>.5 and p.co.x>1]
  assert len(birth)==3 and len(end)==2
  green=tuple(fc(o,'color',k).evaluate(527) for k in range(4))
  clear(o,{'location','rotation_euler','rotation_quaternion','scale','color'})
  o.rotation_mode='QUATERNION'
  anchors=[(f,tuple(joint(r.mean(1),j))) for f,r in zip(times,stems)]
  axil(i,j,wh,dst,anchors,birth)
  home=V(joint(dst,j));locations=dict(anchors)
  twist={};spans=[];tints=[];landmarks=[]
  seed=rng((i,j,'pigment'))
  bronze=(.29+seed.random()*.085,.107+seed.random()*.036,.041,1.)
  expanding=(.169,.317+seed.random()*.033,.048,1.)
  turning=(.382+seed.random()*.109,.321,.043,1.)
  ochre=(.564+seed.random()*.124,.272+seed.random()*.114,.036,1.)
  russet=(.281+seed.random()*.078,.114+seed.random()*.063,.016,1.)
  for season,start in enumerate(birth):
   last=end[season] if season<2 else 1110
   drop=last-16 if season<2 else last
   opening=23.+.82*j if season==0 else 48.+1.3*j
   # Distinct opening order on each shoot. A blade occupies full area
   # through abscission, instead of shrinking just as it lands.
   spans.extend([(start,.001),(start+opening*.37,scale*.297),(start+opening,scale)])
   tints.extend([(start,bronze),(start+.27*opening,bronze),(start+.8*opening,expanding),(start+1.61*opening,green)])
   if season<2:
    spans.extend([(last,scale),(last+2,.001)])
    tints.extend([(drop-39.,green),(drop-16.,turning),(drop-2.,ochre),(last,russet)])
   for f in sorted(set([start,drop]+list(range(math.ceil(start)+3,drop,5)))):
    twist[f]=Matrix(attitude(i,j,f,start)@basis.T).to_quaternion()
   if season==2:break
   origin=wh.location.copy();rot0=parentq(wh,drop)
   startq=rot0@twist[drop];startp=origin+rot0@home
   # Wind pushes into the clear side of this runner. Each leaf coasts and
   # settles against the studio soil plane, not the parent's local floor.
   side=1 if i==11 else -1
   land=last-3
   way=(1 if j%2 else -1)*(-1 if season else 1)
   a,b,r=layout[i][2][j]
   flat=view_frame(a+way*(23.+3.*j),-.4,1.4*way)
   settle=Matrix(flat@basis.T).to_quaternion()
   spread=(.56 if i==13 else 1.)
   drift=V((way*(.049+.01*j)*(.43 if i==11 and way>0 else 1.),side*(.138+.019*j),0.))*spread
   locations[drop]=tuple(home)
   for f in range(drop+1,last+1):
    u=min(1.,(f-drop)/(land-drop))
    angle=sin(pi*u)*(.54*sin(2*pi*u)*way+.74*way)
    q=Q(V(flat[:,0]),angle)@startq.slerp(settle,soft(u))
    points=pose(o,all_poses,f).reshape(-1,3)
    bottom=.01821-float((points@np.array(q.to_matrix()[2])).min())*scale
    p=startp+drift*u+V((.066*sin(1.62*pi*u)*sin(pi*u)*way,.022*sin(pi*u),0.))*spread
    # This distal leaf rides a small outward gust in its second autumn.
    # Clear the profile's tab lettering without moving either end of its arc.
    if i==10 and j==5 and season==1:p.x+=.087*sin(pi*u)
    p.z=max(bottom,startp.z+(bottom-startp.z)*(u**1.57))
    inv=parentq(wh,f).inverted();locations[f]=tuple(inv@(p-origin));twist[f]=inv@q
   locations[last+1]=tuple(home)
   landmarks.extend((drop,land,last))
  key(o,'location',sorted(locations.items()))
  key(o,'rotation_quaternion',list(signed(twist)))
  linear(o,{'location','rotation_quaternion'})
  each(o,'scale',[(f,(v,)*3) for f,v in spans]);each(o,'color',tints)
  o['Hikari node']=.092+.147*j;o['Hikari departure contact end']=landmarks
 log('Leaves and axils',i)
