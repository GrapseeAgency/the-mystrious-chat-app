"""A cup of pale tissue surrounds the lower keel. An intact four-point
socket remains at the head of each stalk. Only the blades closest to the
keel tuck in; the outer shoulders keep their original reach."""
import numpy as np
def shoulder(a,held,k=1.):
 p=a[:,:,27:52].reshape(len(a),4,5,5,3)
 axis=p[:,:,4,2]-p[:,:,0,2]
 # Raised rounded shoulders either side of a shallower mid-fold.
 # Arcs are in each banner's own frame. The lips displace less in
 # the folded bud. Already released standards remain in register.
 t=np.asarray([[0]*5,[0]*5,[.029,.021,-.006,.021,.029],
     [.121,.108,-.047,.108,.121],[.157,.17,-.096,.17,.157]])
 weight=t[None,None,:,:,None]*np.array([0.,.64,1.,.93])[None,:,None,None,None]
 rng=np.random.default_rng(63852)
 spread=rng.uniform(.84,1.073,(len(a),1,1,1,1))
 offset=rng.uniform(-.127,.127,(len(a),1,1,1,1))*np.array([-1.,-.9,.0,.9,1.])[None,None,None,:,None]
 dis=axis[:,:,None,None,:]*weight*spread*(1.+offset)
 p[~held]+=k*dis[~held]
 return a

def tuck(a):
 v=a[:,2]
 axis=v[:,8:12].mean(1)*[1.,1.,0.]
 axis/=np.linalg.norm(axis,axis=1)[:,None]
 y=v[:,30]-v[:,28]
 y-=np.sum(y*axis,axis=1)[:,None]*axis
 y/=np.linalg.norm(y,axis=1)[:,None]
 # A shared monotone cross-section for two wings and two folded
 # keel panels. The lower seam and asymmetry of the cup remain.
 W=a[:,:,52:152]-a[:,:,29:30]
 across=np.sum(W*y[:,None,None],axis=-1)
 factor=(.00175/np.maximum(.00175,abs(across)))**1.66
 a[:,:,52:152]-=(.361*across*factor)[:,:,:,None]*y[:,None,None]
 return a
def pedicel(a,names):
 # The two calyx-contact rings and each four-point proximal attachment
 # stay anchored. Let the intervening bend carry the mass of the flower.
 rng=np.random.default_rng(1711845)
 wake=rng.uniform(-1.,1.,len(names))
 cast=rng.uniform(-1.,1.,len(names))
 y=a[:,:,:12].reshape(len(a),4,3,4,3)
 c=y.mean(axis=3)
 line=c[:,:,2]-c[:,:,0];reach=np.linalg.norm(line,axis=-1,keepdims=True)
 tangent=unit(line)
 across=unit(np.cross(tangent,[0.,0.,1.]))
 normal=unit(np.cross(tangent,across))
 offset=c[:,:,1]-c[:,:,0]
 weight=np.sum(tangent*offset,axis=-1,keepdims=True)/reach.clip(1.e-9)
 arch=offset-line*weight
 # Consistent rim roundness on every morph, not simply shading
 # a larger cone onto a narrower end. The axis still enters the cup.
 travel=(.025*wake[:,None]+np.array([-.007,.005,.025,.042]))[:,:,None]
 flex=reach*(normal*travel+across*(.019*cast[:,None,None]))
 y[:,:,1]+=(c[:,:,0]+line*(.79*weight+.21*.475)+.875*arch+flex-c[:,:,1])[:,:,None,:]
 y[:,:,2]+= .58*(y[:,:,2]-c[:,:,2,None,:])
 return a
def finish_flowers():
 stages=[];locks=[]
 for o in guides:
  bk=o.data.shape_keys.key_blocks
  v=coords(bk[0].data);b=coords(bk['In bud'].data)
  m=coords(bk['Fuji • unfurling turn'].data)+.5*(b-v)
  f=coords(bk['Fuji • tired silk'].data)
  locks.append('Standard released'in bk)
  stages.append(np.stack([b,m,v,f]))
 assert sum(locks)==8
 relaxed=relax(tuck(shoulder(np.stack(stages),np.asarray(locks))),np.asarray(locks))
 stages=pedicel(relaxed,[o.name for o in guides])
 for o,(b,m,v,f),locked in zip(guides,stages,locks):
  mesh=o.data;bk=mesh.shape_keys.key_blocks
  if locked:
   orig=coords(bk[0].data)
   assert np.array_equal(v[27:52],orig[27:52])
   q=v.copy();q[27:52]=orig[29]
   write(bk['Standard released'].data,q)
  write(mesh.vertices,v);write(bk[0].data,v);write(bk['In bud'].data,b)
  write(bk['Fuji • unfurling turn'].data,m+.5*(v-b))
  write(bk['Fuji • tired silk'].data,f)
  # A long Catmull-Clark cap pulls inward by a visible fraction
  # of the final internode. Keep the two tiny closure rings seated
  # while letting the entire wet stalk soften between its ends.
  crease=mesh.attributes.get('crease_edge') or mesh.attributes.new('crease_edge','FLOAT','EDGE')
  idx=[e.index for e in mesh.edges if max(e.vertices)<4 or (min(e.vertices)>=8 and max(e.vertices)<12)]
  assert len(idx)==8
  for edge in idx:crease.data[edge].value=1.
  mesh.update()
 # The tiny hinge where the individual stalks meet the raceme is not
 # smoothed away. Bias colour toward the original cup at those sites.
 for o in sorted({o.parent for o in guides},key=lambda h:h.name):
  axis=o.data
  uv=axis.attributes.get('Aoba · axis') or axis.attributes.new('Aoba · axis','FLOAT_VECTOR','POINT')
  assert len(uv.data)==65
  for i,v in enumerate(uv.data):
   theta=i%5*math.tau/5.
   v.vector=(math.sin(theta),math.cos(theta),max(0.,(i//5-2)/10.))
  axis.update()
