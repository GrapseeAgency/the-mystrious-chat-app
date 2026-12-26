#!/usr/bin/env python3
"""Actual exact stock native Scene/RenderData/ImageFormatData raw readback.
No bpy, new render, scene change or private path disclosure.
"""
from pathlib import Path
import hashlib,json,mmap,re,struct
Q=Path(__file__).resolve().parent;D=Q.parent;P=D.parent/'revision-c3-8-deformed-host-continuity'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sdna(d):
 off=0
 def tag(t):
  nonlocal off
  assert d[off:off+4]==t;off+=4
 def count():
  nonlocal off
  n=struct.unpack_from('<I',d,off)[0];off+=4;return n
 def names(t):
  nonlocal off
  tag(t);n=count();r=[]
  for _ in range(n):x=d.index(b'\0',off);r.append(d[off:x].decode());off=x+1
  off=(off+3)//4*4;return r
 tag(b'SDNA');n=names(b'NAME');t=names(b'TYPE');tag(b'TLEN');v=struct.unpack_from('<'+'H'*len(t),d,off);off=(off+2*len(t)+3)//4*4;tag(b'STRC');k=count();r={};by={}
 for i in range(k):
  ti,num=struct.unpack_from('<HH',d,off);off+=4;by[t[ti]]=i;x=[]
  for _ in range(num):a,b=struct.unpack_from('<HH',d,off);off+=4;x.append((t[a],n[b]))
  r[t[ti]]=x
 return dict(zip(t,v)),r,by

def read(p,wanted):
 assert H(p)==wanted
 with p.open('rb') as h:
  with mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
   blocks=[];pos=12;dna=None
   while pos+24<=len(m):
    k,n,ptr,i,nr=struct.unpack_from('<4sIQii',m,pos);a=pos+24;b=a+n;assert b<=len(m);blocks.append((k,a,b,i,nr))
    if k==b'DNA1':dna=bytes(m[a:b])
    if k==b'ENDB':assert n==0 and b==len(m);break
    pos=b
   sizes,forms,by=sdna(dna);cache={}
   def layout(t):
    if t in cache:return cache[t]
    if t not in forms:return min(8,max(1,sizes[t])),{}
    off=0;ma=1;r={}
    for ty,name in forms[t]:
     pointer='*' in name.split('[')[0];n0=1
     for c in re.findall(r'\[(\d+)\]',name):n0*=int(c)
     align=8 if pointer else layout(ty)[0];size=(8 if pointer else sizes[ty])*n0
     off=(off+align-1)//align*align;r[name]=off;off+=size;ma=max(ma,align)
    end=(off+ma-1)//ma*ma;assert end==sizes[t],(t,end,sizes[t]);cache[t]=(ma,r);return cache[t]
   sceneoff=layout('Scene')[1];render=layout('RenderData')[1];im=layout('ImageFormatData')[1];assert sizes['Scene']==6744 and sizes['RenderData']==4376 and sizes['ImageFormatData']==336
   B=[(a,b) for k,a,b,i,nr in blocks if i==by['Scene'] and nr==1 and b-a==6744];assert len(B)==1;a,b=B[0];r0=a+sceneoff['r'];im0=r0+render['im_format']
   def get(struct0,offset,field,fmt):return struct.unpack_from('<'+fmt,m,offset+struct0[field])[0]
   result={'actualRawSHA256':wanted,'nativeStoredRenderWidthPixels':get(render,r0,'xsch','i'),'nativeStoredRenderHeightPixels':get(render,r0,'ysch','i'),'nativeStoredRenderPercentage':get(render,r0,'size','h'),'nativeStoredImageFormatNativeEnum':get(im,im0,'imtype','B'),'nativeStoredImageFormatBitDepthNativeEnum':get(im,im0,'depth','B'),'nativeStoredImageChannelPlanes':get(im,im0,'planes','B'),'nativeRenderPixelAspect':[get(render,r0,'xasp','f'),get(render,r0,'yasp','f')],'nativeRawRenderModeBitfield':get(render,r0,'mode','i'),'nativeRawSceneModeBitfield':get(render,r0,'scemode','i'),'nativeStoredBorderCoordinates':list(struct.unpack_from('<4f',m,r0+render['border'])),'nativeStoredCompositorUseNodes':bool(get(sceneoff,a,'use_nodes','B')),'nativeStoredCompositorTreeExists':bool(get(sceneoff,a,'*nodetree','Q')),'nativeStoredSequenceEditorExists':bool(get(sceneoff,a,'*ed','Q'))}
   return result
B=P/'sanitized-v1/Rising-Sun-Redbud-Cambial-Rootplate-C3-8-Deformed-Host-Continuity.portable.blend';A=D/'sanitized-v1/Rising-Sun-Redbud-Cambial-Rootplate-C3-9-True-Root-Collar-Continuity.portable.blend';BP=P/'native-deformed-stock-v5/NATIVE-DEFORMED-HOST-PINS.json'
if not BP.exists():
 hits=list(P.glob('native-*/NATIVE-*.json'));bp=[x for x in hits if 'neutralRawSHA256' in json.loads(x.read_text())];assert len(bp)==1;BP=bp[0]
z=json.loads(BP.read_text());q=json.loads((D/'native-true-root-stock-v6/NATIVE-TRUE-ROOT-PINS.json').read_text());data={'kind':'Actual prior and current native raw source image format settings; previous failed raw private PNG not retained','before':read(B,z['neutralRawSHA256']),'after':read(A,q['neutralRawSHA256']),'nativeStarted':False,'fatalPreviousCheckerDefect':'PNG >IIBBBBB returns seven values, old equality expected six, necessarily impossible independent of actual output'}
p=Q/'ACTUAL-NATIVE-OLD-MATCHED-OUTPUT-FIELDS.json'
with p.open('x') as h:json.dump(data,h,indent=2,sort_keys=True);h.write('\n')
print(H(p),json.dumps(data,indent=2))
