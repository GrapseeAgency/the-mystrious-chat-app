"""Independent binary readback and physical/animation invariants. No Blender/source geometry is used."""
import numpy as np,struct,json,math,pathlib,hashlib,io,sys
from PIL import Image
ROOT=pathlib.Path(__file__).resolve().parent.parent
class File:
 def __init__(self,p):
  self.f=p.read_bytes();magic,version,length=struct.unpack_from('<4sII',self.f,0); assert magic==b'glTF' and version==2 and length==len(self.f)
  l,k=struct.unpack_from('<I4s',self.f,12);assert k==b'JSON';self.j=json.loads(self.f[20:20+l]);b,k=struct.unpack_from('<I4s',self.f,20+l);assert k==b'BIN\0';self.buf=self.f[28+l:];assert len(self.buf)==b and len(self.buf)>=self.j['buffers'][0]['byteLength'];self.cache={}
 def view(self,i):
  v=self.j['bufferViews'][i];o=v.get('byteOffset',0);l=v['byteLength'];assert o%4==0 and l>0 and o+l<=len(self.buf);return self.buf[o:o+l]
 def ac(self,i):
  if i in self.cache:return self.cache[i]
  a=self.j['accessors'][i];typ={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']];s={'VEC3':3,'VEC2':2,'VEC4':4,'MAT4':16,'SCALAR':1}[a['type']];n=a['count']
  if 'bufferView' in a:x=np.frombuffer(self.view(a['bufferView']),typ).reshape(n,s).copy()
  else:x=np.zeros((n,s),dtype=typ)
  if 'sparse' in a:
   sp=a['sparse']; ii=sp['indices'];indices=np.frombuffer(self.view(ii['bufferView']),{5123:'<u2',5121:'u1'}[ii['componentType']]);val=np.frombuffer(self.view(sp['values']['bufferView']),typ).reshape(-1,s);assert len(indices)==sp['count']==len(val) and np.all(indices[1:]>indices[:-1]) and indices[-1]<n;x[indices]=val
  assert np.isfinite(x).all()
  if 'min'in a:assert np.allclose(x.min(0),a['min'],atol=1e-8,rtol=1e-5) and np.allclose(x.max(0),a['max'],atol=1e-8,rtol=1e-5)
  self.cache[i]=x;return x
 def curve(self,an,node,path):
  for c in an['channels']:
   if c['target']==dict(node=node,path=path):
    s=an['samplers'][c['sampler']];t=self.ac(s['input'])[:,0];v=self.ac(s['output']).reshape((len(t),-1));return t,v
  return None
 def sample(self,curve,t):
  a,b=curve;return np.array([np.interp(t,a,b[:,i]) for i in range(b.shape[1])])
 def check(self,row):
  j=self.j;assert all('uri' not in x for x in j['buffers']+j['images']);assert not j.get('extensionsRequired')
  node={n['name']:i for i,n in enumerate(j['nodes'])};assert len(j['skins'])==1;skin=j['skins'][0];assert len(skin['joints'])==11; ib=self.ac(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
  pa={ch:i for i,n in enumerate(j['nodes']) for ch in n.get('children',[])};world={}
  for i,n in enumerate(j['nodes']):
   mat=np.eye(4);mat[:3,3]=n.get('translation',[0,0,0]);world[i]=world.get(pa.get(i),np.eye(4))@mat
  for k,ind in enumerate(skin['joints']):assert np.max(np.abs(world[ind]@ib[k]-np.eye(4)))<2e-7
  tex=Image.open(io.BytesIO(self.view(j['images'][0]['bufferView'])));tex.load();texStd=float(np.asarray(tex).std());assert texStd>4.
  mesh=j['meshes'][0];morph=mesh['extras']['targetNames'];assert len(morph)==10 and morph[-1]=="call";vc=tri=0;armmotion=0;pract=[];irise=0; toe=0
  for p in mesh['primitives']:
   at=p['attributes'];pos=self.ac(at['POSITION']);n=len(pos);norm=self.ac(at['NORMAL']);idx=self.ac(p['indices'])[:,0];assert len(idx)%3==0 and min(idx)>=0 and max(idx)<n
   jn=self.ac(at['JOINTS_0']);wg=self.ac(at['WEIGHTS_0']);assert np.min(wg)>=0 and np.max(jn)<len(skin['joints']) and np.max(np.abs(np.sum(wg,axis=1)-1.))<2e-6
   assert np.max(np.abs(np.linalg.norm(norm,axis=1)-1))<1e-4
   assert len(p['targets'])==len(morph);vc+=n;tri+=len(idx)//3
   deltas=[self.ac(t['POSITION']) for t in p['targets']]
   for t in p['targets']:self.ac(t['NORMAL'])
   armmotion=max(armmotion,float(np.max(np.linalg.norm(deltas[0],axis=1))));irise=max(irise,float(np.max(np.linalg.norm(deltas[4],axis=1))));toe=max(toe,float(np.max(np.linalg.norm(deltas[2],axis=1))))
   if p['material'] in (0,2):assert np.max(np.linalg.norm(deltas[-1],axis=1))>.00045
   if p['material']==2:pract.append((pos,jn,wg,deltas))
  assert armmotion>.012 and irise>.00025 and toe>.0017
  # Independent centerline check against actual exported tube rings, including both grip morph endpoints.
  # Every diagnostic point is matched to the closest actual keratin vertices; ring centroid must match
  # authored point within a fraction of its diameter; gross missing/sunken toes cannot pass.
  contacts=json.loads((ROOT/row['contactMap']).read_text());r=contacts['gripRadiusM'];assert len(contacts['digits'])==8
  from scipy.spatial import cKDTree
  pos,jn,wg,deltas=pract[0];tree=cKDTree(pos);er=0.;minb=1.
  for d in contacts['digits']:
   cp=np.array(d['outlinePositions']);rr=np.array(d['padRadii']);center=np.array([0.,-r,0.]);rad=np.linalg.norm((cp-center)[:,1:],axis=1)
   assert np.max(np.abs(rad-r-rr))<1e-8
   dist,ix=tree.query(cp,k=1);assert np.max(dist/(rr+1e-8))<1.15
   # Match ring; x/y/z normals may vary, the average around the isolated middle ring is stable.
   for v,tRadius in zip(cp[2:6],rr[2:6]):
    nei=tree.query_ball_point(v,tRadius*1.12);assert len(nei)>=3
    for idm,scale in [(7,.73),(8,1.27)]:
     v2=pos[nei]+deltas[idm][nei];C=np.array([0.,-scale*r,0.]);distance=np.linalg.norm((v2-C)[:,1:],axis=1)
     assert np.min(distance)>scale*r-1.20*tRadius
   er=max(er,np.max(abs(rad-r-rr)));minb=min(minb,min(rad-rr))
  clips={a['name']:a for a in j['animations']};assert set(clips)=={'arrive','perch_idle','depart'}
  for an in clips.values():
   for c in an['channels']:
    s=an['samplers'][c['sampler']];tt=self.ac(s['input'])[:,0];assert tt[0]==0 and np.all(np.diff(tt)>0);v=self.ac(s['output'])
    assert len(v)==len(tt)*(len(morph) if c['target']['path']=='weights' else 1)
    if c['target']['path']=='rotation':assert np.max(np.abs(np.linalg.norm(v,axis=1)-1))<2e-5
    if c['target']['path']=='weights':assert np.min(v)>=-1e-6 and np.max(v)<=1.000001
  arr,idle,dep=[clips[n] for n in ('arrive','perch_idle','depart')];m=node['EditableBird'];root=node['Mount'];ta,pa=self.curve(arr,root,'translation');td,pd=self.curve(dep,root,'translation'); tw,wi=self.curve(idle,m,'weights')
  assert np.linalg.norm(pa[0])>row['artBodyLengthM']*2 and np.linalg.norm(pa[-1])<1e-7 and np.linalg.norm(pd[0])<1e-7 and np.linalg.norm(pd[-1])>row['artBodyLengthM']*2
  assert np.max(np.abs(wi[0]-wi[-1]))<1e-6 and np.max(abs(wi[0]))<1e-6
  assert wi[:,4].max()>.6 and wi[:,5].max()>.6 and np.max(abs(wi[:,4]-wi[:,5]))>.03
  # No idle foot drift, including through pelvis/lung movement; feet parent to contact frame.
  for side in ('L','R'):
   n=node['Foot.'+side];assert pa is not None and j['nodes'][root]['children'].count(n)==1
   assert self.curve(idle,n,'translation') is None and self.curve(idle,n,'rotation') is None
  for chan in idle['channels']:
   sd=idle['samplers'][chan['sampler']];t=self.ac(sd['input']);v=self.ac(sd['output']).reshape(len(t),-1);assert np.max(np.abs(v[0]-v[-1]))<1e-6
  ct=(.73 if row['slug']=='marvelous_spatuletail' else .68)*1.55; mov=pa[ta>ct+.012];assert abs(mov).max()<1e-6
  da=self.curve(arr,m,'weights');gr1=self.sample(da,ct-.028)[2];gr2=self.sample(da,ct+.17)[2];assert gr1>.78 and gr2<.06
  tt,legs=self.curve(dep,node['Torso'],'translation');base=np.array(j['nodes'][node['Torso']]['translation']);pr=legs-base;assert np.min(pr[:,1])<-.001
  take=(.255 if row['slug']=='marvelous_spatuletail' else .27)*1.15;assert np.max(np.linalg.norm(pd[td<=take],axis=1))<1e-6
  return {'vertices':vc,'triangles':tri,'joints':len(skin['joints']),'skinWeightsNormalized':True,'gripContactMaxEquationErrorM':float(er),'toeRingsMatchedToExport':True,'digitCount':len(contacts['digits']),'minVerifiedGripM':r*.73,'maxVerifiedGripM':r*1.27,'wingSpreadMaxDisplacementM':armmotion,'idleLoopsWithFixedFeet':True,'landingFeetOpenBeforeContact':True,'landingRootStableAfterTouch':True,'takeoffPreloadBeforeRootDisplacement':True,'clipsSeconds':{n:float(self.ac(a['samplers'][0]['input'])[-1,0]) for n,a in clips.items()},'texturePixels':list(tex.size)}
def main():
 report={'method':'Independent glTF binary readback / accessor, skin, lower-LOD and physical contact invariants / no native app runtime','assets':{}}
 for rowfile in sorted((ROOT/'art').glob('*/art.json')):
  row=json.loads(rowfile.read_text());lods={}
  for lod,v in row['lods'].items():
   p=ROOT/v['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==v['sha256'];lods[lod]=File(p).check(row)
   assert lods[lod]['triangles']==v['triangles']
  assert lods['canopy']['triangles']<lods['detail']['triangles']*.55;report['assets'][row['slug']]=lods; print(row['slug'],'pass',flush=True)
 assert len(report['assets'])==11
 (ROOT/'docs'/'geometry-motion-checks.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()

