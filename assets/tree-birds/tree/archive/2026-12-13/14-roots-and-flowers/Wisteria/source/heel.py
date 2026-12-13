"""Keep the young heel from forming a detached sleeve below the ground.
Reuse all five shapes; shelter both ends of the swelling within the stem,
preserve the directions of the four short roots and leave them in earth.
Round the cut face where the deep roots first arose, before radial growth.
"""
fs=[f for f in peaks(stem) if f<=194.]
axis=np.r_[np.linspace(.50,1.,10),np.linspace(2.,2.49,8)]
i0=np.floor(axis).astype(int);s0=(axis-i0)[:,None,None]
j0=np.arange(11)*24./11.;a0=j0.astype(int);b0=(j0-a0)[None,:,None]
def sections(data):
 a=(1.-s0)*data[i0]+s0*data[i0+1]
 return (1.-b0)*a[:,a0]+b0*a[:,(a0+1)%24]
t=np.linspace(0.,1.,18)
theta=np.arange(11)[None,:]*2*pi/11.
for index in range(5):
 o=D.objects['Heel • %02d'%index];assert not o.parent and not o.data.shape_keys
 loc=np.asarray(o.location)
 v=coords(o.data.vertices).reshape(18,11,3).astype('d')
 path=v.mean(1)
 delta=v-path[:,None,:]
 orig=fc(o,'scale')
 mats=[]
 for f in fs:
  host=pose(stem,newR,f)
  r=sections(host);c=r.mean(1)
  if not index:
   # Both ends taper inside the moving cambium. The old heel is swallowed
   # by the wood as it broadens instead of shrinking in open space.
   u=1.-soft((f-82.)/89.)
   m=(.824+np.sin(pi*t[:,None])**2*(.44+.082*np.cos(3*theta+t[:,None]*2)+.045*np.sin(5*theta)))*(.67+.33*u)
   q=c[:,None]+(r-c[:,None])*m[...,None]
  else:
   u=orig.evaluate(f)
   # Seat each of the four roots close to the centre of the moving core.
   # Their short first turns now lead down instead of nearly horizontally.
   w=.73+.27*soft((f-8.)/65.)
   rise=host[2].mean(0)*.831+host[3].mean(0)*.169
   raw=(path-path[0])*u
   spine=rise+raw
   spine[:,2]-=.0095*u*t**1.43
   spine[:,:2]-=.002*u*np.column_stack([np.sin(2.8*t+index)*t,t*np.sin(5.1*t+3*index)])
   q=spine[:,None]+rotate(sides(path),sides(spine))(delta)*u*(.94+.06*w)
  mats.append(q-loc)
 clear(o,('scale',));o.scale=(1.,)*3
 animate(o,fs,mats,'Cutting heel')
 o.data.materials[0]=woodmat
 uv=sections(attr(stem,U).reshape(-1,24,3)) if not index else mats[15]+loc
 setatt(o,U,uv);setatt(o,B,np.repeat(-6.+.67*t,11))
 setatt(o,T,np.repeat(.683+.064*t,11))
 smooth(o,1)
# The underside of an established cutting is not a sawn cylinder.
# Build a thin irregular cushion with an upper edge against the buried stem.
fns=peaks(stem)+[527.]
zs=np.array([-.426,-.391,-.337,-.286,-.221,-.146,-.082,-.022,.036,.095,.177,.249,.319])
rs=np.array([.066,.283,.518,.693,.855,.962,1.01,1.035,1.041,1.022,.961,.835,.573])
th=np.arange(24)*2*pi/24.
forms=[]
for f in fns:
 h=pose(stem,newR,f)[:2]
 p0=h[0].mean(0);p1=h[1].mean(0)
 size=np.linalg.norm(h[0]-p0,axis=1).mean()
 scale=size*(.68+.32*soft(f/184.))
 # The buried section turns back in before meeting the stem's axis.
 z=zs[:,None]*scale*(1.+(.074*np.sin(th*5.03)+.116*np.cos(th*3.0))*(1.-rs[:,None]))
 v=z/(p1-p0)[2]
 a=h[0]+v[...,None]*(h[1]-h[0])
 c=p0+v[...,None]*(p1-p0)
 pos=c+(a-c)*(rs[:,None]*(1.+.027*np.cos(4.*th+.65)*np.sin(np.linspace(.3,pi,len(rs)))[:,None]))[...,None]
 assert pos[...,2].max()<.008
 forms.append(pos.reshape(-1,3))
heal=new('Healed face • the base of the cutting',pool)
heal.data.from_pydata(forms[-1].tolist(),[],faces(len(zs),24,0))
heal.data.polygons.foreach_set('use_smooth',np.ones(len(heal.data.polygons),bool))
heal.data.materials.append(below);heal.data.update()
setatt(heal,U,forms[-1])
setatt(heal,B,np.repeat(2.-15*rs,24))
setatt(heal,T,np.repeat(.89+.04*rs,24))
animate(heal,fns,forms,'Heel closes')
smooth(heal,1)
log('Buried early heel and soft cut closure')
