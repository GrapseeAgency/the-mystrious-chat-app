"""Small, unsunned branches just below the collar. No change to the terrain.
All shoots belong to original moving root stations or the base of the cutting.
A daughter root advances only after the parent reaches its fork.
"""
pool=D.collections.new('19  /  Nebari • below the soil line');P.children.link(pool)
below=woodmat.copy();below.name='Nebari • pale growing ends, older rootwood'
sap=next(n for n in below.node_tree.nodes if n.label.startswith('Sap •'))
for e,rgb in zip(sap.color_ramp.elements,[(.654,.507,.271),(.488,.327,.141),(.241,.137,.059),(.131,.069,.034),(.092,.051,.028)]):
 e.color=(*rgb,1)
sap.label='Newly extended tissue to older rootwood'
# Tube centre, station tangent and cross-section basis.
def rectline(v):
 tangent=sides(v)
 # Horizontal preferred normal, parallel-transported to avoid a sudden flip.
 h=normalize(np.cross(tangent[0],np.array((0.,0.,1.))))
 d=[]
 for u in tangent:
  h=normalize(h-u*(h@u));d.append(h)
 d=np.array(d)
 return d,np.cross(tangent,d)
def walk(origin,angle,length,depth,m,phase,bias):
 t=np.linspace(0.,1.,m)
 a=angle+.246*np.sin(8*t+phase)+.117*np.sin(23*t+phase*.27)+bias*t
 v=np.stack([np.cos(a),np.sin(a)],axis=-1)
 p=np.zeros((m,3))
 p[1:,:2]=np.cumsum((v[1:]+v[:-1])*(length/(2.*(m-1))),axis=0)
 p[:,2]=-depth*(.21*t+.79*t**1.46)-.017*t*np.sin(10*t+phase)**2-.008*(1-np.exp(-13*t))
 p[:,2]-=.0032*t*np.sin(24*t+phase)
 return origin+p
def tube(v,n,r0,r1,phase,walk,caliper):
 # Advance length from the growing end. The established stations stay put.
 t=np.linspace(0.,1.,len(v));tip=np.clip(walk,.002,1.)
 x=np.minimum(t,tip)+np.maximum(t-tip,0)*.005
 u=x*(len(v)-1);i=np.minimum(u.astype(int),len(v)-2);a=(u-i)[:,None]
 c=v[i]*(1.-a)+v[i+1]*a
 tangent=sides(c)
 d,b=rectline(c)
 th=np.arange(n)*2*pi/n
 rad=((r0-r1)*(1.-x)**1.045+r1)*(.94+.068*np.cos(10.*x+phase))
 rad=np.minimum(.010,rad*(.105+.895*caliper)*(.068+.932*ramp01((tip-t)*6)))
 # The taper remains nonzero even while an end is dormant.
 rad=np.maximum(2.5e-6,rad)
 r=d[:,None]*np.cos(th)[None,:,None]+b[:,None]*np.sin(th)[None,:,None]*.923
 return c[:,None]+r*rad[:,None,None],c
def faces(m,n,offset):
 p=[]
 for i in range(m-1):
  for j in range(n):
   a=offset+i*n+j;b=offset+i*n+(j+1)%n
   p.append((a,b,b+n,a+n))
 return p+[tuple(reversed(range(offset,offset+n))),tuple(range(offset+(m-1)*n,offset+m*n))]
def sprig(host,ring,n,index,start=False):
 a=stages(host,n);fs=peaks(host)
 stat=a[0,ring].mean(0);dest=a[0,ring]
 j=int(np.argmin(dest[:,2]))if not start else (index*6+2)%24
 portion=.72 if not start else .49
 def seat(sec):return sec.mean(0)*(1.-portion)+portion*sec[j]
 if start:
  debut=1.;angle=index*1.571+.479
 else:
  center=a[1:,ring].mean(axis=1)
  reached=np.flatnonzero((np.linalg.norm(center[:,:2]-stat[:2],axis=1)<.00012)&(np.max(np.linalg.norm(a[1:,ring]-center[:,None],axis=-1),axis=1)>.00027))
  debut=fs[int(reached[0])] if len(reached) else 527.
  ray=stat-origin
  angle=math.atan2(ray[1],ray[0])+(-1 if index%2 else 1)*(.68+.89*abs(sin(7.33*index)))
 rand=rng('Root '+str(index))
 born=debut if start else min(debut+rand.uniform(6.,15.),536.)
 length=rand.uniform(.138,.254)if start else rand.uniform(.081,.169)
 depth=rand.uniform(.129,.201)if start else rand.uniform(.038,.133)
 span=rand.uniform(101.,198.)if start else rand.uniform(69.,132.)
 settle=max(527.,born+span+35.)
 fs=sorted(set([x for x in fs if x>born]+[born,settle]+[born+span*u for u in [.087,.165,.25,.326,.381,.446,.564,.657,.735,.821,.935,1.]]+([527.] if 527>born else [])))
 mats=[];initial=rand.uniform(.19,.34)if start else .003
 direction=angle+rand.uniform(-.22,.22)
 phase=rand.uniform(.14,6.18)
 thick=(rand.uniform(.007,.011)if start else rand.uniform(.002,.0043))
 forks=[(9,-1),(16,1)] if index%3 else [(8,1),(17,-1)]
 branches=[(k,direction+sign*rand.uniform(.73,1.44),rand.uniform(.29,.58)*length,rand.uniform(.28,.56)*depth,phase+k,rand.uniform(-.63,.63))for k,sign in forks]
 for f in fs:
  seat0=seat(pose(host,a,f)[ring])
  path=walk(seat0,direction,length,depth,25,phase,.613*sin(phase))
  progress=initial+(1.-initial)*soft((f-born)/span)
  calibre=soft((f-born)/(settle-born))*.418+.582*soft((f-born)/(span*1.27))
  p,c=tube(path,7,thick,.00026,phase,progress,calibre)
  seq=[p.reshape(-1,3)]
  for k,bearing,L,H,psi,curv in branches:
   fork=walk(c[k],bearing,L,H,13,psi,curv)
   u=(progress-k/24)/(1.-k/24)
   q,center=tube(fork,6,.276*thick,.000139,psi,soft(u),soft(u*.96))
   seq.append(q.reshape(-1,3))
  vs=np.vstack(seq);assert vs[:,2].max()<.01795,(index,f,vs[:,2].max())
  mats.append(vs)
 o=new('Cutting root • %02d'%index if start else 'Side root • %02d'%index,pool)
 o['Nebari parent']=host.name;o['Section']=ring;o['Side']=j;o['Fraction']=portion
 o['First date']=born;o['Full length']=born+span;o['Settled']=settle
 o['Forks']=[int(k)for k,sign in forks]
 m=o.data
 polys=faces(25,7,0)+faces(13,6,175)+faces(13,6,253)
 m.from_pydata(mats[-1].tolist(),[],polys)
 m.polygons.foreach_set('use_smooth',np.ones(len(polys),dtype=bool));m.update()
 m.materials.append(below)
 setatt(o,U,mats[-1])
 age=[np.repeat(np.linspace(0.,1.,25),7)]+[np.repeat(np.linspace(k/24,1.,13),6)for k,d in forks]
 setatt(o,B,np.hstack(age)*span+born)
 setatt(o,T,np.full(len(m.vertices),rand.uniform(.869,1.114)))
 show(o,[(1,True)] if start else [(1,False),(born,True)])
 animate(o,fs,mats,'Root')
for i in range(4):sprig(stem,0,24,i,True)
for i,host in enumerate(A):
 for j,station in enumerate((8,13,19,24,29)):sprig(host,station,24,i*5+j+4)
log('Four early roots and twenty laterals with their own branches')
