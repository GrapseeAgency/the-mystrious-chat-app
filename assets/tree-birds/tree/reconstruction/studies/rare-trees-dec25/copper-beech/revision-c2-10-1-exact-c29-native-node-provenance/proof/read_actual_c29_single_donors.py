"""Exact actual C2.9 stock-passed editable native single-donor basis, alt,
original physical node pivot receipt independently matched by native graph
and actor point attitude. No Blender/native launch."""
from pathlib import Path
import hashlib,struct,mmap,json,importlib.util
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c2-9-persistent-spray-wood-node-leaves';OLD=D.parent/'revision-c2-8-1-true-host-wind-agefill-lineage-fix'
RAW=P/'sanitized-v1/Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves.portable.blend'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def H32(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
parser=D/'proof/actual_native_source_fields.py'
def read_c29():
 assert H(RAW)=='204532b3be4069be6f7569d42686c31b4733b4867b58c7ef5ba271ac1a2a9cac'
 au=P/'deliver/Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves.author.json';assert H(au)=='343f235ac1c8b068b7be8fa839c99ca57cb109f38fef43ba2128ef3d7b30cd50'
 st=P/'proof-native-persistent-spray-v7/Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves.compact.inspect.json';assert H(st)=='560229e51ff90b3cdf544a1d9501a94a82b1ea0844501233351c8dbec60dac7c'
 A=J(au);S=J(st);assert S['nativeLoaded'] and S['sourceUnchanged'] and S['actualAllNewAnnualSourceFieldsAndNativeGraphVerified'] and not S['nativeRendered']
 expect=A['model']['actualPersistentAnnualSprayWood'];oid={}
 for g,v in expect.items():
  for i,q in enumerate(v['individualBlades']):oid[q['object']]=(g,i,q)
 assert len(oid)==50
 spec=importlib.util.spec_from_file_location('previous_actual_sdna_source',parser);r=importlib.util.module_from_spec(spec);spec.loader.exec_module(r)
 with RAW.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
  assert m[:12]==b'BLENDER-v403';ptrs={};dupes=set();blocks=[];pos=12
  while pos+24<=len(m):
   c,z,p,s,nr=struct.unpack_from('<4sIQii',m,pos);i=pos+24;j=i+z;assert j<=len(m)
   if p:
    if p in ptrs:dupes.add(p)
    else:ptrs[p]=(c,i,j,s,nr)
   blocks.append((c,i,j,s,nr,p))
   if c==b'DNA1':dna=bytes(m[i:j])
   if c==b'ENDB':assert j==len(m);break
   pos=j
  F=r.forms(dna);by={n:(i,s,q) for i,(n,s,q) in enumerate(F)}
  assert by[b'Object'][1]==1160 and by[b'Mesh'][1]==1712 and by[b'Key'][1]==312 and by[b'KeyBlock'][1]==184 and by[b'CustomDataLayer'][1]==120
  assert by[b'Object'][2][19]==(b'void',b'*data') and by[b'Mesh'][2][3]==(b'Key',b'*key') and by[b'Key'][2][6]==(b'ListBase',b'block')
  def ptr(z):return struct.unpack_from('<Q',m,z)[0]
  def get(p,n=None,size=None):
   assert p in ptrs and p not in dupes
   c,i,j,s,nr=ptrs[p]
   if n:assert F[s][0]==n,(F[s][0],n)
   if size is not None:assert j-i==size
   return i,j
  got={};att={};curves={}
  for c,i,j,s,nr,p in blocks:
   if s!=by[b'Object'][0] or j-i!=1160 or nr!=1:continue
   name=m[i+40:i+106].split(b'\0',1)[0][2:].decode('utf8')
   if name in oid:
    g,n,q=oid[name];a,b=get(ptr(i+392),b'Mesh',1712);nv,ne,nf,nc=struct.unpack_from('<4i',m,a+240);assert nv==78 and nf==60
    ka,kz=get(ptr(a+224),b'Key',312);arr=[]
    for ip,x in enumerate((ptr(ka+264),ptr(ka+272))):
     u,v=get(x,b'KeyBlock',184);assert m[u+48:u+112].split(b'\0',1)[0]==(b'Basis' if ip==0 else b'Living lamina release / attached base');p0,q0=get(ptr(u+40),size=nv*12);arr.append(np.frombuffer(m[p0:q0],dtype='<f4').reshape(nv,3).copy())
    real=expect[g]['individualBlades'][n]
    assert H32(arr[0])==real['actualLocalBasisSHA256'] and H32(arr[1])==real['actualLocalAltSHA256']
    got[g,n]=arr
   if name.startswith('Attachment cloud • '):
    g=name[len('Attachment cloud • '):]
    if g not in expect:continue
    a,b=get(ptr(i+392),b'Mesh',1712);n=struct.unpack_from('<i',m,a+240)[0];x,y=get(ptr(a+264),b'CustomDataLayer');assert (y-x)%120==0
    for u in range(x,y,120):
     label=m[u+32:u+100].split(b'\0',1)[0]
     if label==b'Station attitude':
      p0,q0=get(ptr(u+104),size=n*12);att[g]=np.frombuffer(m[p0:q0],dtype='<f4').reshape(n,3).copy()
  assert len(got)==50 and set(att)==set(expect)
 actual={}
 for g,e in expect.items():
  pv=np.asarray(e['originalBladePivots'],dtype='<f4');arr=[got[g,i] for i in range(10)]
  native=S['actualNewAnnualDonors'][g];assert native['actualEveryOriginalSingleBladePivotRotationAndScaleLink'] if 'actualEveryOriginalSingleBladePivotRotationAndScaleLink' in native else any(isinstance(q,dict) and q.get('actualEveryOriginalSingleBladePivotRotationAndScaleLink') for q in native.values())
  actual[g]={'pivots':pv,'basis':np.asarray([q[0] for q in arr],dtype='<f4'),'alternate':np.asarray([q[1] for q in arr],dtype='<f4'),'angles':att[g]}
 return actual,A,S
