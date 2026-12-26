from pathlib import Path
import sys,mmap,struct,collections,json,hashlib,importlib.util
Q=Path(__file__).resolve().parent;B=Q.parents[1]
p=B/'revision-c2-9-persistent-spray-wood-node-leaves/sanitized-v1/Copper-Beech-Cambial-Rootplate-C2-9-Persistent-Spray-Wood-Node-Leaves.portable.blend'
q=B/'revision-c2-10-1-exact-c29-native-node-provenance/proof/read_actual_c29_all_source_fields.py';s=importlib.util.spec_from_file_location('source',q);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert H(p)=='204532b3be4069be6f7569d42686c31b4733b4867b58c7ef5ba271ac1a2a9cac'
d=collections.defaultdict(collections.Counter);mesh=0;blocks=[]
with p.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as z:
 pos=12
 while pos+24<=len(z):
  c,x,ptr,sd,nr=struct.unpack_from('<4sIQii',z,pos);i=pos+24;j=i+x
  if c==b'DNA1':dna=bytes(z[i:j])
  blocks.append((c,i,j,sd,nr))
  if c==b'ENDB':assert j==len(z);break
  pos=j
 F=m.forms(dna);by={n:(i,s,l) for i,(n,s,l) in enumerate(F)}
 for c,i,j,sd,nr in blocks:
  if sd==by[b'Mesh'][0]:mesh+=nr
  if sd==by[b'CustomDataLayer'][0] and j-i==120*nr:
   for a in range(i,j,120):
    code=struct.unpack_from('<i',z,a)[0];name=z[a+32:a+100].split(b'\0',1)[0].decode('utf8');d[code][name]+=1
assert set(d)=={10,11,46,47,48,50}
out={'kind':'Actual original stock C2.9 native raw SDNA source layer roster before future native snapshot; no Blender execution','actualNativeRawParentSHA256':H(p),'actualNativeMeshBlockCount':mesh,'actualNativeCustomDataLayerTypes':{str(k):{'count':sum(v.values()),'names':sorted(v)} for k,v in d.items()},'actualNoUnexpectedCustomDataLayerTypesInCurrentOriginalParent':True,'actualNewSourceInventoryImplementationSHA256':H(Q.parent/'src/parent_scene_source_inventory.py'),'limitations':'Raw SDNA source storage roster, not actual RNA calls. Exact point/edge-pair/face/corner/boolean/colour source families are implemented in current native inventory; execution remains subject to native guard and fail-closed behavior.','nativeStarted':False}
r=Q/'ACTUAL-C29-PARENT-SDNA-INVENTORY-SOURCE-CONTRACT.json'
with r.open('x') as f:json.dump(out,f,sort_keys=True,indent=2);f.write(chr(10))
print(H(r),flush=True)
