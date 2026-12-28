def smooth(x):x=float(np.clip(x,0,1));return x*x*(3-2*x)
def shell_cap(rscale=1.,heightscale=1.,wall=.012):
 N=32;Z=[-.012,.025,.07,.115,.16,.19,.205];R=[.205,.207,.193,.164,.116,.065,.010];V=[];F=[]
 for side in(0,1):
  for j,(z,r)in enumerate(zip(Z,R)):
   rr=r*(1+(rscale-1)*smooth(j/(len(Z)-1)))+(.014*(1-smooth((j-3)/3))if rscale>1 and j>0 else 0)-(wall if side else 0);rr=max(.003,rr);zz=z*heightscale-(wall if side and j>0 else 0)
   for k in range(N):
    t=k*math.tau/N;V.append((rr*math.cos(t),rr*math.sin(t),zz))
 K=len(Z)*N
 for side in(0,1):
  for j in range(len(Z)-1):
   for k in range(N):
    q=(side*K+j*N+k,side*K+j*N+(k+1)%N,side*K+(j+1)*N+(k+1)%N,side*K+(j+1)*N+k);F.append(q if side==0 else q[::-1])
 F.extend((tuple((len(Z)-1)*N+k for k in range(N)),tuple(K+(len(Z)-1)*N+k for k in range(N-1,-1,-1))))
 for k in range(N):F.append(((k+1)%N,k,K+k,K+(k+1)%N))
 return closed(np.array(V),F)[:2]
def stamen_donor(fs,root_profile):
 R=random.Random(561);res={};order=sorted(range(28),key=lambda i:(i*2.39996)%math.tau);rank={i:j for j,i in enumerate(order)};offset=float(np.angle(np.mean([np.exp(1j*(i*2.39996-rank[i]*math.tau/28))for i in range(28)])))
 for i in range(28):
  a=rank[i]*math.tau/28+offset;r=.27*math.sqrt(i/28);L=.41+.34*R.random()
  foot=np.array([r*math.cos(a)*.45,r*math.sin(a)*.45,.06]);tip=np.array([r*math.cos(a)*1.69,r*math.sin(a)*1.69,L]);delta=tip-foot;length=np.linalg.norm(delta)*fs
  side=np.array([math.cos(a),math.sin(a),0]);U=np.array([0.,0.,1.]);rimradius,rimheight,open0=root_profile(i);root=side*rimradius+U*(rimheight-.000035)
  direction=unit(delta);length*=open0
  if length<1e-5:continue
  Q=np.array([root+direction*length*t+side*.085*length*math.sin(math.pi*t)for t in np.linspace(0,1,6)])
  radial=.008*fs;res['filament',i]=tube(Q,np.linspace(radial,radial*.65,6),8)
  end=Q[-1];u=unit(Q[-1]-Q[-2]);C=np.array([end+u*z for z in np.linspace(-.000025,.00018,5)])
  res['anther',i]=tube(C,np.array([.000035,.000075,.000085,.00006,.000012]),10)
 return res
def clocks(r,age,day):
 gate=float(np.clip((age-r['age_gate'])/r['age_ramp'],0,1));values=[]
 for start,rise,end,fall in r['days']:
  values.append(gate*float(np.clip((day-start)/rise,0,1))*float(np.clip((end-day)/fall,0,1)))
 return values
def develop(r,age,day):
 bud,flower,fruit=clocks(r,age,day);bs,fs,ps=r['scales'];b0,br,be,bf0=r['days'][0];f0,fr,fe,ff=r['days'][1];p0,pr,pe,pf=r['days'][2]
 agegate=float(np.clip((age-r['age_gate'])/r['age_ramp'],0,1));growth=agegate*float(np.clip((day-b0)/br,0,1));mature=float(np.clip((day-p0)/pr,0,1))
 if growth<=0:return {},{},[bud,flower,fruit]
 body,F,_=cup();V=body.copy();V[:,:2]*=growth*((1-mature)*.64*bs+mature*ps);V[:,2]=(body[:,2]+.22)*growth*((1-mature)*(.42/.96)*bs+mature*ps)
 C={'cup':(V,F)};detached={}
 for key,rel,rs,hs,w in[('outer_cap',b0+br,1.09,1.09,.008),('inner_cap',f0,1.,1.,.012)]:
  V,F=shell_cap(rs,hs,w);scale=agegate*float(np.clip((min(day,rel)-b0)/br,0,1))*bs;V=(V+np.array([0,0,.42]))*scale
  if day<rel:C[key]=(V,F)
  else:detached[key]=(V,F,rel)
 if day>=f0:
  def root_profile(i):
   rel=fe-ff+ff*i/27;t=min(day,rel);m=float(np.clip((t-p0)/pr,0,1));g=agegate*float(np.clip((t-b0)/br,0,1))
   return .315*g*((1-m)*.64*bs+m*ps),.96*g*((1-m)*(.42/.96)*bs+m*ps),agegate*float(np.clip((t-f0)/fr,0,1))
  st=stamen_donor(fs,root_profile)
  for k,(v,f)in st.items():
   rel=fe-ff+ff*k[1]/27
   if day<rel:C[k]=(v,f)
   else:detached[k]=(v,f,rel)
 if mature>0 and day>=fe:
  for k in range(4):
   angle=60*float(np.clip((day-(p0+pr))/(pe-(p0+pr)),0,1));v,f,_=valve(k,4,angle);v=v.copy();v[:,:2]*=growth*((1-mature)*.64*bs+mature*ps);v[:,2]=(v[:,2]+.22)*growth*((1-mature)*(.42/.96)*bs+mature*ps);C['valve',k]=(v,f)
 if day>=pe:
  detached['capsule']=(*C.pop('cup'),pe)
  for k in range(4):
   if('valve',k)in C:detached['capsule_valve',k]=(*C.pop(('valve',k)),pe)
 return C,detached,[bud,flower,fruit]
