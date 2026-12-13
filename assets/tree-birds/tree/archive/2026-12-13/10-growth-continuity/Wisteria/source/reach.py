"""Work the original growing sections. Move a whole ring at once, never its radius."""
for host in [A,E]+armatures:
 assert host.parent is None
 for k in host.data.shape_keys.key_blocks:assert k.relative_key==host.data.shape_keys.reference_key
def peaks(o):
 sk=o.data.shape_keys
 for k in list(sk.key_blocks)[1:]:
  fc=ch(sk,k.path_from_id('value'))
  yield k,max(fc.keyframe_points,key=lambda p:p.co.y).co.x
def impulse(f):
 return .42*sin(.127*f+.11)+.21*cos(.115*f-.48)+.09*sin(.354*f+1.65)+.47*bell((f-49)/9)-.32*bell((f-86)/6)+.47*bell((f-190)/9)
def circle(f,z,h):
 # Younger free end sweeps an uneven, tapering ellipse. The first few
 # internodes are fixed; searches subside when the stem has set for winter.
 a=(1.-soft((f-90.)/29.))*soft((f+4.)/29.)
 b=soft((f-183.)/28.)*(1.-soft((f-211.)/27.))
 span=min(.66,max(.18,h*.507))
 tip=np.clip(1-(h-z)/span,0,1)
 base=np.clip((z-.112)/.134,0,1)**2
 stiffness=np.clip(1.-(h-z)/(1.65*span),0,1)
 g=1.9*tip**2-.9*tip**3
 phase=2.11-f*.187+.38*sin(.16*f)-.47*tip
 angle=(.019+.049*soft((h-.4)/1.06))*a+.063*b
 dx=angle*g*np.cos(phase)+.027*impulse(f)*stiffness**2*(a+b)
 dy=.777*angle*g*np.sin(phase)+.005*impulse(f-.2)*stiffness*(a+b)
 return np.column_stack((base*dx,base*dy,np.zeros_like(z)))
for host,n in [(A,24),(E,18),(D.objects['Leader · extension 1'],8),(D.objects['Leader · extension 2'],8)]:
 for k,f in peaks(host):
  if (host==A and f>119) or (host!=A and not 183<f<238):continue
  arr=coords(k.data).reshape(-1,n,3)
  z=arr[:,:,2].mean(1) if host==A else coords(E.data.shape_keys.key_blocks[k.name].data).reshape(-1,18,3)[:,:,2].mean(1)
  delta=circle(f,z,float(max(z)))
  if host!=A:delta*=np.clip((z-2.3306)/.224,0,1)[:,None]**2
  arr+=delta[:,None,:]
  write(k.data,arr)
 host.data.update()
# Gradual recoil before heading back. The heavy part nearest the bud stays
# behind the moving tip instead of revolving the entire cane as a rigid rod.
for i,o in enumerate(armatures):
 t0=int(o['Emerge']);t1=int(o['Head back'])
 q=rng(o.name);lag=q.uniform(-3.1,3.7)
 a=coords(o.data.vertices).reshape(-1,9,3).mean(1);T=V(a[-1]).normalized()
 sideways=Z.cross(T).normalized();normal=T.cross(sideways).normalized()
 # An asymmetric cantilever deflects with the load of newly expanded leaves.
 for k,f in peaks(o):
  if k.name.startswith('Dormant'):continue
  v=coords(k.data).reshape(-1,9,3)
  h=max(.001,np.linalg.norm(v[-1].mean(0))/np.linalg.norm(a[-1]))
  u=np.minimum(np.arange(len(a))/(len(a)-1),h)
  amount=(.014*sin(.243*f+lag)*np.clip(1.-(h-u)/.42,0,1)**2+.011*impulse(f-3)*u)
  v+=(amount*np.clip(u/.09,0,1)**2)[:,None,None]*np.array(sideways)[None,None,:]*soft(h/.24)*(1.-soft((h-.81)/.19))
  write(k.data,v)
 # A nearby shoot responds a little later to the same patch of moving air.
 pathkeys=[]
 for f in sorted(set(list(range(t0,t1,3))+[t1-1,t1+4])):
  t=f+lag;gust=impulse(t)
  follow=.17*(1-soft((f-t0)/48))-.066*bell((f-99)/19)-.038*bell((f-211-i*7)/28)
  if f>=t1:follow=0
  q=Q(sideways,(-follow+.069*gust+.011*cos(.178*t))*soft((t1-f+2)/7))@Q(normal,.12*impulse(t+2.33)+.021*sin(.313*t+lag))
  pathkeys.append((f,unwind(q,pathkeys[-1][1] if pathkeys else None)))
 path(o,'rotation_euler',pathkeys)
# Cache evaluated ring centres. All attachment keys are in the original space.
lc=axiscurves(A,24);ec=axiscurves(E,18)
arms=[axiscurves(o,9) for o in armatures]
from functools import lru_cache
@lru_cache(None)
def line(f):
 full=axispos(lc,f)
 if at(E,'hide_render',f)<.5:
  ext=axispos(ec,f)
  full=np.concatenate([full,ext[1:]])
 return full
def along(z,f):
 co=line(f)
 # First intersection of the ascending leader with the node plane.
 i=np.nonzero(co[:,2]>=z-1.e-6)[0]
 if not len(i):return V(co[-1])
 j=int(i[0])
 if j==0:return V(co[0])
 return V(co[j-1]).lerp(V(co[j]),max(0,min(1,(z-co[j-1,2])/max(1.e-8,co[j,2]-co[j-1,2]))))
for i,o in enumerate(armatures):
 path(o,'location',[(f,along(o['Attachment height (m)'],f)) for f in range(int(o['Emerge']),int(o['Head back'])+2)])
def station(i,u,f):
 o=armatures[i]
 return at(o,'location',f)+rot(o,f)@sample(axispos(arms[i],f),u)
for o in young.objects:
 if not o.name.startswith('Hooked apex'):continue
 pts=[];rr=[]
 for f in range(1,255):
  v=line(f);p=V(v[-1]);ix=np.nonzero(np.linalg.norm(v-v[-1],axis=1)>.036)[0]
  t=(p-V(v[ix[-1]])).normalized() if len(ix) else Z
  pts.append((f,p));bend=Z.rotation_difference((.70*t+.30*Z).normalized())
  rr.append((f,unwind(bend@Q(Z,-.117*f),rr[-1][1] if rr else None)))
 path(o,'location',pts);path(o,'rotation_euler',rr)
log('Leader and side shoots',len(armatures))
# Existing axial stipules and the following-season buds. Do not move adult wood.
for j,b in enumerate(primary):
 for side in [-1,1]:
  bud=D.objects['Bud scale • node %02d / %d'%(j,side)];z=bud.location.z
  f0=int(next(pk.co.x for pk in ch(bud,'hide_render').keyframe_points if pk.co.y<.5))
  if f0<=128:path(bud,'location',[(f,along(z,f)) for f in range(f0,130)])
for bud in [D.objects['Axil · stem/n4']]+[o for o in extra.objects if o.name.startswith('Tip ·')]:
 f0=int(next(pk.co.x for pk in ch(bud,'hide_render').keyframe_points if pk.co.y<.5))
 if f0>238:continue
 old=bud.location.copy();h=old.z
 if bud in list(extra.objects) and h>3.15:continue
 path(bud,'location',[(f,along(h,f)) for f in range(f0,239)]+[(241,old)])
