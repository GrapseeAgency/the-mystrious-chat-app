"""Use the existing ring stations, rest angles and dates. Fitting as a
weighted sum of the parent coordinates keeps every seam rooted in the bark
even while the carrier shoots are extending, curving and thickening."""
def ring_hit(r,ang):
 # r: poses x rings x sides x XYZ. ang: rings x destinations.
 n=r.shape[2];a=ang*n/(2*pi);k=np.floor(a).astype(int);frac=(a-k)[None,:,:,None];i=np.arange(len(k))[:,None]
 return r[:,i,k%n,:]*(1-frac)+r[:,i,(k+1)%n,:]*frac
def station_angles(p,c):
 u=p-p.mean(1,keepdims=True);t=np.arange(p.shape[1])*2*pi/p.shape[1]
 x=2*np.einsum('ijk,j->ik',u,np.cos(t))/len(t)
 y=2*np.einsum('ijk,j->ik',u,np.sin(t))/len(t)
 cols=np.stack([x,y],2)
 q=np.einsum('ijk,ik->ij',np.linalg.pinv(cols),c-p.mean(1))
 ang=np.unwrap(np.arctan2(q[:,1],q[:,0]))
 # Smooth station noise without averaging through the 2pi seam.
 ang=np.convolve(np.pad(ang,(2,2),mode='edge'),np.array((1,4,6,4,1))/16,mode='valid')
 return ang
def peel(R,ang,n,style,phase):
 c=R.mean(2,keepdims=True)
 j=np.linspace(0,1,len(ang))
 t=(np.arange(n)*2*pi/n-pi)[None,:];j=j[:,None]
 w=np.sin(j*pi)**.335
 bell=.469*np.cos(23*j+phase)+.397*np.sin(47*j+2*phase)+.111*np.sin(74*j+.12)
 wide,lift=style
 sweep=(wide*(.71+.29*w)+.037*bell)*np.sin(t)
 # The first vertex of every ring lies well inside the real section.
 # The shoulders die back into it on both sides of the exposed ridge.
 rayon=1.-.116+(.093+lift*(1+.336*bell)*w)*np.cos(t)
 p=ring_hit(R,ang[:,None]+sweep)
 return c+(p-c)*rayon[None,:,:,None],rayon[:,0]
def peaks(o):
 sk=o.data.shape_keys
 return [max(fc(sk,k.path_from_id('value')).keyframe_points,key=lambda p:p.co.y).co.x for k in list(sk.key_blocks)[1:]]
def dates(o,n):
 # The first measurable thickness at each physical station starts its cork clock.
 a=stages(o,n);sec=a.mean(2,keepdims=True)
 d=np.linalg.norm(a-sec,axis=3).mean(2)
 active=d[1:]>np.maximum(.000017,d[0]*.011)[None,:]
 vals=np.array(peaks(o));u=vals[active.argmax(0)]
 u[~active.any(0)]=vals[-1]
 return np.maximum.accumulate(u)
def intrinsic_age(o,n,id,fac):
 a=stages(o,n)[0];b=dates(o,n)[:,None];u=intrinsic(a,.61803*id)
 paint(o,u,b,fac);return u,b
def add_seam(host,n,shade_obj,m,id,style,dusk,rest,born):
 # Existing matched key clocks, even the compressed positions beyond the growing tip.
 vset(host,n);vset(shade_obj,m)
 assert timing(host)==timing(shade_obj),shade_obj.name
 r=stages(host,n);b=stages(shade_obj,m);assert r.shape[:2]==b.shape[:2]
 w=station_angles(r[0],b[0].mean(1))
 a,inner=peel(r,w,m,style,id*1.743)
 # Same coordinates on both sides of the seam, preserving one grain as the
 # wood winds around its neighbour. No painted-on shadow detached in space.
 t=np.arange(m)[None,:]*2*pi/m-pi
 uv=ring_hit(rest[None,:,:,:],w[:,None]+np.sin(t)*style[0])[0]
 paint(shade_obj,uv,born,dusk*(.984+.035*np.cos(w[:,None]*2.67)))
 stamp(shade_obj,a)
 shade_obj['Kioku host']=host.name
 shade_obj['Kioku sides']=[n,m]
 shade_obj['Kioku ray radians']=w.tolist()
 shade_obj['Kioku buried fraction']=inner.tolist()
 # A lower bound on visible ring separation before filming; compare the
 # two sets of coordinates along one axis. A positive gap proves separation.
 ctr=r.mean(2);axis=normalize(b.mean(2)-ctr)
 h=np.einsum('pijk,pik->pij',r-ctr[:,:,None,:],axis).max(2)
 prev=np.einsum('pijk,pik->pij',b-ctr[:,:,None,:],axis).min(2)
 gaps=(prev-h)[h>.0004]*1000.
 shade_obj['Old separated rings over 0.5 mm']=int((gaps>.5).sum())
 shade_obj['Old max separation mm']=float(gaps.max())
 log(shade_obj.name,'Before',int((gaps>.5).sum()),float(gaps.max()))
intrinsic_age(stem,24,.0,.91)
groups=[]
for i in range(4):
 host=D.objects['Mature twin · %d'%i]
 uv,u=intrinsic_age(host,17,i+1,(1.072,.817,.912,1.024)[i])
 add_seam(host,17,D.objects['Raised seam · %d'%i],7,i,(.326,.147),1.023,uv,u)
 add_seam(host,17,D.objects['Crevice · %d'%i],6,i+1,(.247,.115),.657,uv,u)
whip=D.objects['New leader · return to post']
uv,u=intrinsic_age(whip,14,5,.943)
add_seam(whip,14,D.objects['New leader · golden ridge'],7,5,(.343,.157),1.076,uv,u)
uv,u=intrinsic_age(extension,18,6,.92)
for i in [1,2]:
 add_seam(extension,18,D.objects['Leader · extension %d'%i],8,6+i,(.388,.121),.909+(.123*i),uv,u)
log('Eleven longitudinal ridges re-rooted')
def pose(o,arr,f):
 sk=o.data.shape_keys
 c=arr[0].copy()
 for i,b in enumerate(list(sk.key_blocks)[1:]):
  w=fc(sk,b.path_from_id('value')).evaluate(f)
  if w:c+=w*(arr[i+1]-arr[0])
 return c
def locate(xyz,line):
 # Closest point along the original mature centreline for each ring.
 steps=np.diff(line,axis=0);z=xyz[:,None,:]-line[None,:-1,:]
 a=np.clip(np.einsum('ijk,jk->ij',z,steps)/np.maximum((steps**2).sum(1)[None,:],1e-14),0,1)
 d=np.sum((z-steps[None,:,:]*a[:,:,None])**2,axis=2)
 i=np.argmin(d,1);return i+a[np.arange(len(i)),i]
def lerp_rings(r,stations):
 l=np.minimum(r.shape[1]-2,stations.astype(int));t=(stations-l)[None,:,None,None]
 return r[:,l]*(1-t)+r[:,l+1]*t
R=stages(stem,24);UV=intrinsic(R[0],0);c0=R[0].mean(1)
for j in range(8):
 o=D.objects['Cambium · %02d'%j]
 vset(o,10)
 v=stages(o,10);base=v[0].mean(1)
 w=locate(base,c0)
 dates0=peaks(o)
 src0=lerp_rings(np.stack([R[0]]+[pose(stem,R,f) for f in dates0]),w)
 a=station_angles(src0[0],base)
 fitted,frac=peel(src0,a,10,(.436,.198),j)
 # Retain the spring of each inherited shallow ridge. While the contact
 # is buried the visible part slowly rises above the cambium.
 for k,f in enumerate(dates0):
  diff=fitted[k+1]-src0[k+1].mean(1)[:,None,:]
  fitted[k+1]=src0[k+1].mean(1)[:,None,:]+diff*(.872+.128*soft((f-dates0[0])/32))
 stamp(o,fitted)
 spread=np.arange(10)[None,:]*2*pi/10-pi
 uv=ring_hit(lerp_rings(UV[None,...],w),a[:,None]+np.sin(spread)*.436)[0]
 paint(o,uv,dates0[0]-85.,.888+.089*sin(j))
 o['Kioku supporting rings']=w.tolist()
 o['Kioku buried fraction']=frac.tolist()
 o['Kioku ray radians']=a.tolist()
 o['Kioku host family']='A · stem'
# Carry the softened grey through the moment the inherited joined root
# mesh becomes visible. Its coordinates are static, not advected by wind.
for j in range(4):
 o=D.objects['A · root%d'%j]
 u=coords(o.data.vertices)
 paint(o,u,-120,.93)
o=D.objects['A · Wisteria | Root collar']
paint(o,coords(o.data.vertices),-120,.909)
for o in list(bark.objects)+list(wood.objects):
 if o.name.startswith(('Buttress','Root toe','Twining stem')):
  paint(o,coords(o.data.vertices),31,.91)
for o in young.objects:
 if not o.name.startswith('Training lateral'):continue
 q=coords(o.data.vertices).reshape(-1,9,3)
 t=o['Emerge'];l=.59*(o['Head back']-t)
 paint(o,intrinsic(q,.5391*t),t+np.linspace(0,min(l,48),len(q))[:,None],.961)
log('Eight spine ribs, collar and juvenile surfaces')
