"""Settle the existing root network through the same studio soil line.
All positions in metres. The smooth vertical shear preserves xy exactly
and is strictly increasing in z at fixed xy. It vanishes below the
measuring station (z >= 62 mm). The plane and the crown do not move.
"""
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
R=stages(stem,24)
origin=R[0,2].mean(0)
G=.018
def sink(x):
 d=x.copy();u=np.linalg.norm((x-origin)[...,:2],axis=-1)
 d[...,2]-=.02175*(1.-np.exp(-u/.033))*(1.-ramp01((x[...,2]-.032)/.030))
 return d
def exposure(pos):
 x,y,z=pos.T
 m=1.-ramp01((z+.018)/.172)
 return (1.-m*(.33+.068*np.cos(71.*x+121.*y)+.045*np.sin(119.*y-116.*z)))[:,None]
# Owner coordinates in the original Kioku unaltered coordinate system.
xyz=[];faces=[];aa=[];owner=[]
for j,o in enumerate([stem,*A]):
 m=o.data;m.calc_loop_triangles()
 start=len(xyz)
 v=coords(m.vertices).astype('d')
 xyz.extend(v.tolist())
 faces.extend([tuple(start+i for i in f.vertices)for f in m.loop_triangles])
 owner.extend([j]*len(m.loop_triangles))
 setatt(o,T,attr(o,T)*exposure(sink(v)))
 aa.append(np.hstack((attr(o,U),attr(o,B),attr(o,T))))
tree=BVHTree.FromPolygons(xyz,faces,all_triangles=True)
# Inherit the grain, formation date and exposure instead of switching to a flat
# world mapping on the first frame of the welded collar. No new Boolean.
data=np.vstack(aa)
arr=[];errors=[];labels=[]
for v in shell.data.vertices:
 pt,normal,face,err=tree.find_nearest(v.co)
 i,j,k=faces[face]
 weights=barycentric_transform(pt,V(xyz[i]),V(xyz[j]),V(xyz[k]),X,Y,Z)
 weights=np.clip(np.asarray(weights),0.,1.);weights/=max(weights.sum(),1e-8)
 arr.append(weights@data[[i,j,k]])
 labels.append(owner[face]);errors.append(err)
arr=np.asarray(arr);assert np.isfinite(arr).all()
setatt(shell,U,arr[:,:3]);setatt(shell,B,arr[:,3]);setatt(shell,T,arr[:,4])
log('Shell correspondence, worst prewarp distance mm',1000*max(errors))
shell['Nebari • source distance mm']=float(max(errors)*1000)
shell['Nebari • owner counts']=[int(i)for i in np.bincount(labels)]
shell['Nebari • register']='Kioku source triangle transfers grain, station date and tone. Positions use the same local soil field as the five growth carriers.'
v0=coords(shell.data.vertices).astype('d');write(shell.data.vertices,sink(v0));shell.data.update()
newR=sink(R)
assert np.array_equal(newR[:,4:],R[:,4:])
stamp(stem,newR)
for o in A:
 p=stages(o,24);v=sink(p)
 stamp(o,v)
 o['Nebari • axis']='The four paths and clocks from Kioku; only z changes, near the soil.'
# Reanchor Kioku's short ribs at their own exact stations and poses. The first
# edge remains buried in the same anatomical location within the flaring stem.
for o in [ob for ob in s.objects if 'Kioku supporting rings' in ob]:
 z=np.asarray(o['Kioku supporting rings']);a=np.asarray(o['Kioku ray radians'])
 b=np.asarray(o['Kioku buried fraction'])
 t=peaks(o);r=stages(o,10);w=sink(r)
 A0=a*24/(2*pi);J=np.floor(A0).astype(int);a0=(A0-J)[:,None]
 j=np.minimum(z.astype(int),len(R[0])-2);u=(z-j)[:,None,None]
 for i,f in enumerate([527]+t):
  v=pose(stem,newR,f)
  h=v[j]*(1.-u)+v[j+1]*u
  c=h.mean(1)
  ray=(1-a0)*h[np.arange(len(a)),J%24]+a0*h[np.arange(len(a)),(J+1)%24]-c
  q=c+ray*(b*(.872+.128*soft((f-t[0])/32)))[:,None]
  w[i]+=(q-w[i,:,0])[:,None]
 stamp(o,w)
 setatt(o,T,attr(o,T)*exposure(w[0].reshape(-1,3)))
# The inherited buttresses already drop into earth. Preserve their bifurcations
# but taper their last short fingers into the earth, not across the surface.
for j in range(4):
 o=D.objects['Buttress · %02d'%j]
 loc=np.asarray(o.location)
 q=coords(o.data.vertices).astype('d')
 q[:324,2]-=.009*ramp01(np.repeat(np.linspace(0,1,27),12))**1.5
 q[324:,2]-=.006+.009*np.tile(np.repeat([0,.54,1],7),2)
 write(o.data.vertices,q)
 o.data.update()
 setatt(o,T,attr(o,T)*exposure(q+loc))
log('Near-ground shear and inherited collar')
# An old uniform scale track from halfway up the trunk left five ends
# hanging for much of training. Read its dates and blend actual seated roots.
# The buried ends start first, with less lift and exposure than old wood.
trunk=newR[0].mean(1)
for j in range(5):
 o=D.objects['Root toe • %02d'%j]
 assert not o.parent and not o.data.shape_keys
 u=np.asarray(o.location)
 q=coords(o.data.vertices).reshape(39,13,3).astype('d')+u
 c=q.mean(axis=1);delta=q-c[:,None,:];D0=sides(c)
 t=np.linspace(0.,1.,len(c))
 fcurve=fc(o,'scale')
 fs=sorted(set([float(k.co.x) for k in fcurve.keyframe_points]+[float(f) for f in range(int(fcurve.keyframe_points[0].co.x)+10,521,15)]))
 mats=[];coefs=[]
 for f in fs:
  w=fcurve.evaluate(f)/fcurve.evaluate(fs[-1])
  coefs.append(float(w))
  # Preserve the exact old upper insertion. First the downward path goes
  # into soil, then its shoulder rises and the base becomes load bearing.
  Z0=(.009+(c[0,2]-.009)*(1-t)**7-.032*t**2.2)
  Z1=c[:,2]-(.012+.0025*sin(j))*(ramp01(t/.46))
  z=Z0+(Z1-Z0)*(w**.87)
  follow=np.column_stack([np.interp(z,trunk[:,2],trunk[:,a])for a in range(2)])
  follow+=(c[0,:2]-follow[0])*(1.-t[:,None])**4
  length=.092+.908*(1-np.maximum(0.,1.-w)**(.89+.82*t))
  span=(c[:,:2]-follow)*length[:,None]
  spine=np.column_stack((follow+span,z))
  strength=.038+.962*(w**(.87+.14*t))
  newvec=rotate(D0,sides(spine))(delta)*strength[:,None,None]
  # Soften a broad root's lower edge while leaving the irregular upper
  # surface from the parent. Keep the original centre of every section.
  newvec[...,2]*=(1.+.107*ramp01(t/.42))[:,None]
  mats.append(spine[:,None]+newvec-u)
 clear(o,('scale',));o.scale=(1.,)*3
 animate(o,fs,mats,'Flare')
 o['Nebari • retained dates']=fs;o['Nebari • retained vigour']=coefs
 o['Nebari • branch station']=c[0].tolist()
 setatt(o,T,attr(o,T)*exposure(mats[-1].reshape(-1,3)+u))
 smooth(o,1)
log('All five old shoulder roots seated')
