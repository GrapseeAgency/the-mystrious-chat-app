"""Respect the existing petiole roots, paired sockets, shape keys and autumn poses.
Fit short petiolules, an asymmetric base and drawn-out leaf apex in every native pose."""
def unit(v):return v/np.maximum(1.e-9,np.linalg.norm(v,axis=-1,keepdims=True))
def parts(a,n):
 t=len(a)-n*61
 assert t==5*(5+n//2)
 r=a[:t].reshape(-1,5,3);pin=a[t:].reshape(-1,61,3)
 return r,pin[:,:40].reshape(n,8,5,3),pin[:,40:].reshape(n,7,3,3)
T=np.array([0.,.094,.235,.417,.598,.766,.909,1.])
U=np.array([-1.,-.515,0.,.515,1.])
def dress(o):
 m=o.data;n=o['Leaflets'];young='Ibuki attachment intervals' in o
 sk=m.shape_keys
 q=np.random.default_rng(int.from_bytes(hashlib.sha256(m.name.encode()).digest()[:8],'little'))
 bk=sk.reference_key;fold=sk.key_blocks['Folded primordium']
 orig=coords(bk.data);r,b,v=parts(orig,n);st=r.mean(1);mid=b[:,:,2,:].copy()
 # Express posture in each existing leaflet's own local plane.
 forward=unit(mid[:,-1]-mid[:,0]);along=unit(st[-2]-st[0])
 side=unit(b[:,3,-1]-b[:,3,0]);up=unit(np.cross(forward,side))
 side=unit(np.cross(up,forward))
 canopy=unit(np.mean(up,axis=0))
 L=np.linalg.norm(mid[:,-1]-mid[:,0],axis=1)
 width=np.linalg.norm(b[:,3,-1]-b[:,3,0],axis=1)*.5
 # A close pair is still opposite. The short naked part of each midrib
 # separates the blade itself from the rachis, even in a folded primordium.
 stride=q.uniform(.00315,.00585,n)
 tap=q.uniform(.78,1.16,n)
 W=q.uniform(.891,1.055,n)
 local=q.uniform(-.34,.34,n)
 sidebow=q.uniform(-.074,.074,n)
 sweep=q.uniform(-.045,.035,n)
 edge=q.uniform(.026,.079,n)
 wind=q.uniform(-.087,.074,n)
 twist=q.uniform(-.47,.51,n)
 brown=q.uniform(.26,.74,n)
 stemid=np.arange(n)//2+3
 t=T[None,:,None];s=U[None,None,:];ripple=np.sin(pi*t)
 # Offset the first junction toward the vine. A low arc replaces the
 # old corner between the first two straight petiole segments.
 base=st[0];dist=np.linalg.norm(st[3]-base)
 z=unit(np.cross(along,canopy))
 ran=q.uniform(-.024,.024)
 fixed=st.copy()
 if young:
  delta=-min(.039,dist*.259)*along
  curve=dist*q.uniform(.035,.136)*canopy+z*ran
  fixed[3:-1]+=np.linspace(1.,.034,len(st)-4)[:,None]*delta
  fixed[3:-1]+=np.sin(np.linspace(.35,pi,len(st)-4))[:,None]*curve
  # Move the two internal rings onto the same arc and preserve a soft tangent.
  a=fixed[3]-base;bend=(fixed[4]-fixed[3]);bend=unit(bend)
  for j,x in [(1,.316),(2,.701)]:
   fixed[j]=base+a*x+((a-bend*np.linalg.norm(a))*.87+curve*.71)*x*(1-x)
 else:
  a=st[3]-base;db=unit(st[4]-st[3])*dist
  for j,x in [(1,.315),(2,.713)]:fixed[j]=base+a*x+(a-db)*x*(1-x)
 down=canopy
 # Use differing proximal droop, twist, terminal reach, undulation and
 # age marks; retain each blade's own old longitudinal centreline.
 t0=np.array([0.,.115,.277,.46,.645,.79,.924,1.])[None,:,None]
 alongpad=(stride[:,None,None]*(1-t)+L[:,None,None]*(t-t0))
 alongpad+=L[:,None,None]*(.086*t**5+(.032-.069*brown[:,None,None])*t)
 base_curve=(up[:,None,:]*(L*(.053+local*.162))[:,None,None]+side[:,None,:]*(L*sidebow)[:,None,None])*np.sin(pi*t)
 biased=base_curve+forward[:,None,:]*alongpad
 biased+=up[:,None,:]*(L*sweep)[:,None,None]*t*t
 skew=1.+s*local[:,None,None]*.19+(1.-2*t)*s*.064
 w=width[:,None,None]*W[:,None,None]*(np.maximum(0.,ripple)**.737)*(1.199-.389*t)
 # Avoid a clipped fan profile. The last 10% narrows into a long point.
 w[:,6,:]*=.557;w[:,5,:]*=.90
 w+=.000046
 dx=s*skew*w
 dy=w*((.184*abs(s)-.39*s*s)*tap[:,None,None]+s*twist[:,None,None]*(t-.31))
 dy+=w*edge[:,None,None]*np.sin(9.21*t+brown[:,None,None]*11.7+1.14*s)*s*s
 dy+=w*wind[:,None,None]*s*np.cos(4.11*t+tap[:,None,None])
 dh=w*(.131*s*np.sin(t*pi+local[:,None,None])+.03*s**2*np.sin(2*pi*(t+tap[:,None,None])))
 offset=side[:,None,None,:]*dx[:,:,:,None]+up[:,None,None,:]*dy[:,:,:,None]+forward[:,None,None,:]*dh[:,:,:,None]
 old=orig.copy()
 for k in sk.key_blocks:
  a=coords(k.data);r,b,v=parts(a,n)
  # The separate ground key already has a compliant flattened shape. Work
  # in its own tangent plane, not the original branch orientation.
  delta=fixed-st
  landed=k.name=='Ibuki • fallen leaf'
  if landed:
   dd=at(o,'rotation_euler',int(o['Ibuki contact']))
   vup=np.array(Euler(dd).to_matrix())[2,:]
   def plane(VV):return VV-np.expand_dims(VV@vup,-1)*vup
   delta=plane(delta);dz=plane(biased)
  elif k==fold:
   # Even a closed fan keeps the short first stalk.
   way=unit(b[:,7,2]-b[:,0,2])
   dz=way[:,None,:]*(stride[:,None,None]*(1-t)+L[:,None,None]*(t-t0))
  else:dz=biased
  r+=delta[:,None,:]
  P=r.mean(1)
  socket=P[stemid]
  # Carry the existing air flex into the new tip, never into the socket.
  c=b[:,:,2].copy()+delta[stemid,None,:]+dz
  if k==fold:
   b[:]=c[:,:,None,:]+side[:,None,None,:]*(dx*.139)[:,:,:,None]+up[:,None,None,:]*(abs(dx)*.61)[:,:,:,None]
  elif landed:
   b+=delta[stemid,None,None,:]+dz[:,:,None,:]
  else:
   b[:]=c[:,:,None,:]+offset
  # Continue the triangular midrib to the end of the petiolule; the initial
  # ring remains on the actual stalk. No disconnected line is drawn on top.
  prior=v.mean(2);d=prior.copy()
  d[:,0]=socket
  d[:,1:]=c[:,1:7]
  b[:,0]+=((d[:,0]+stride[:,None]*unit(d[:,1]-d[:,0]))-c[:,0])[:,None,:] if not landed else 0
  v+=((d-prior)[:,:,None,:])
  if not landed:
   for j,swell in enumerate((2.16,1.61,1.265)):
    v[:,j]=d[:,j,None,:]+swell*(v[:,j]-d[:,j,None,:])
   if young:
    # Restore the thin stem width lost when Catmull-Clark rounds a five-gon.
    r[:-1]=P[:-1,None,:]+1.256*(r[:-1]-P[:-1,None,:])
  # End the naked spike inside the terminal leaflet, rather than past it.
  if not landed:r[-1]=r[-1].mean(0)+.211*(r[-1]-r[-1].mean(0))+d[-1,0]+.0021*unit(d[-1,1]-d[-1,0])-P[-1]
  assert np.isfinite(a).all()
  write(k.data,a)
 write(m.vertices,coords(bk.data))
 # All mature and juvenile leaves receive stable coordinates in lamina
 # space. Keep the previous layer to document the ancestral layout.
 uv=np.empty_like(orig);uv[:]=[0.,0.,1.]
 _,face,rib=parts(uv,n)
 face[:,:,:,0]=t
 face[:,:,:,1]=s
 face[:,:,:,2]=q.uniform(.687,1.164,n)[:,None,None]
 attr=m.attributes.new('Mizue · blade','FLOAT_VECTOR','POINT');attr.data.foreach_set('vector',uv.ravel())
 m.update()
 if young:
  # A temporary differential of the original folded and unfurled shapes
  # makes the two leaflet ranks open unevenly, without any new joint.
  lag=o.shape_key_add(name='Mizue • opening pairs',from_mix=False)
  a=coords(bk.data);delta=coords(fold.data)-a
  rr,pp,vv=parts(delta,n)
  gain=.24*np.linspace(-.85,.96,n)+q.uniform(-.101,.099,n)
  rr[:]=0.;pp*=gain[:,None,None,None];vv*=gain[:,None,None,None]
  write(lag.data,a+delta)
  fc=ch(sk,fold.path_from_id('value'))
  frames=sorted(set([int(min(k.co.x for k in fc.keyframe_points))-1]+[int(round(k.co.x)) for k in fc.keyframe_points]))
  samples=set(frames)
  for e,f in zip(frames,frames[1:]):
   if 1<f-e<=23:samples.update(range(e,f+1,2))
  for f in sorted(samples):
   fac=fc.evaluate(f);lag.value=4*fac*(1-fac);lag.keyframe_insert('value',frame=f)
  mod=o.modifiers.new(name='Mizue • blade edges',type='SUBSURF');mod.show_viewport=False
  mod.render_levels=2 if o.name.startswith(('A · stem','Juvenile ·')) else 1
  mod.boundary_smooth='PRESERVE_CORNERS'
 return n
leaves=[o for o in P.all_objects if 'Leaflets' in o]
unique={o.data:o for o in leaves}
log('Editable blades',len(leaves),len(unique),sum(dress(o) for o in unique.values()))

