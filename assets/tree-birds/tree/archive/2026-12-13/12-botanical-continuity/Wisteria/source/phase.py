"""Separate the two previously paired flowers on their existing axis.
Coordinates are in the sloping, bending stalk's own space; each motion curve
is an affine image of the artist's original wind handles."""
pairs=defaultdict(list)
for ob in flower.objects:pairs[ob.parent].append(ob)
original={o.name:round(float(o.location.z),10) for o in flower.objects}
casts={o['Mother']:o for o in petals.objects}
assert len(casts)==len(petals.objects)
front=sorted(rac.objects,key=lambda o:o.matrix_world.translation.y)
def bind(ob,ax,loc,base,bent):
 v=np.array([np.interp(-loc,-base[:,2],base[:,j])for j in range(3)]);d=np.array([np.interp(-loc,-base[:,2],(bent-base)[:,j])for j in range(3)])
 assert abs(d[1])+abs(d[2])<1e-6
 ob.location=v.tolist()
 x=fc(ob,'location');a=action(ax.data.shape_keys).fcurves[0]
 assert len(a.keyframe_points)==len(x.keyframe_points)
 for first,nxt in zip(a.keyframe_points,x.keyframe_points):
  # Change ordinate and handles, keep artist-authored fractional timing.
  nxt.handle_left_type=nxt.handle_right_type='FREE'
  for k in ('co','handle_left','handle_right'):
   f,y=getattr(first,k);setattr(nxt,k,(f,v[0]+y*d[0]))
 x.update()
def clocks(ax,bunch):
 # Independent stations along the existing shaft. Keep the inherited first
 # and last blooms, redistribute the internal overlap while preserving rhythmic gaps.
 axis=coords(ax.data.shape_keys.key_blocks[0].data)[10:].reshape(11,5,3).mean(1)
 bent=coords(ax.data.shape_keys.key_blocks[1].data)[10:].reshape(11,5,3).mean(1)
 q=np.array([original[o.name]for o in bunch])
 starts=[];ends=[];clocks=[]
 for o in bunch:
  ks=action(o.data.shape_keys).fcurves[0].keyframe_points
  assert len(ks)==8
  a=np.array([k.co.x for k in ks]).reshape(2,4)
  starts.append(a[:,:2].mean(1));ends.append(a[:,2:4].mean(1))
  clocks.append(a)
 starts=np.array(starts);ends=np.array(ends)
 r=rng(ax.name+' • phases');n=len(q)
 weights=np.array([r.uniform(.54,1.36) for i in range(n*2-1)])
 idx=np.linspace(0.,1.,n)
 f=np.r_[0.,np.cumsum(weights)/sum(weights)]
 # Anchor the motion to this raceme's own opening span. A small amount of
 # the original local unevenness remains. Never unzip the whole vine at once.
 tree=starts[0]+(starts[-1]-starts[0])*f[:,None]
 time=tree*.81+np.array([np.interp(f,idx,starts[:,j])for j in (0,1)]).T*.19
 for k in range(1,len(time)):time[k]=np.maximum(time[k],time[k-1]+.205)
 # Ends taper at the original rate; changes here must not outrun the parent.
 h=q[0]-q[-1]
 assert h>.01 and axis[0,2]>=q[0]-1e-4 and axis[-1,2]<=q[-1]+1e-4
 a0=min(axis[0,2]-.001,q[0]+.133*h/n)
 b0=max(axis[-1,2]+.0002,q[-1]-.354*h/n)
 trend=np.linspace(a0,b0,len(q))
 stations=np.clip(trend*.254+q*.746,axis[-1,2]+.00002,axis[0,2]-.00005)
 for k in range(n-2,-1,-1):stations[k]=max(stations[k],stations[k+1]+.579*h/n)
 out=[]
 for j,t in enumerate(stations):
  ob=bunch[j]
  nxt=stations[j+1] if j<n-1 else max(axis[-1,2]+.00005,t-h/n)
  if j==n-1 and t-nxt<.22*h/n:t=nxt+.22*h/n
  for half,qz in enumerate((t,t+(nxt-t)*r.uniform(.421,.581))):
   assert axis[-1,2]<=qz<=axis[0,2]
   out.append((float(qz),time[2*j+half],clocks[j],(2*j+half)/(2*n-1.)))
 return axis,bent,out

