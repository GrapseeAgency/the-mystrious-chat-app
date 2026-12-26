"""Read exact actual parent native SDNA source data, no bpy/native launch.
Explicit stock 4.3.2 little-endian 64-bit structure fields; locate actual
Mesh CustomData layers by mesh ID and data pointer, not guessed raw offsets.
"""
import hashlib,struct,mmap,importlib.util
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1];PARENT=D.parent/'revision-c3-9-true-root-collar-continuity';RAW=PARENT/'sanitized-v1/Rising-Sun-Redbud-Cambial-Rootplate-C3-9-True-Root-Collar-Continuity.portable.blend'

def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
# Native raw SDNA table reader extracted from the exact prior reviewed codec's
# pure structural description (no native runtime, file write or external IO).
def forms(d):
 o=0
 def tag(t):
  nonlocal o
  assert d[o:o+4]==t;o+=4
 def count():
  nonlocal o
  n=struct.unpack_from('<I',d,o)[0];o+=4;assert n<16384;return n
 def names(t):
  nonlocal o
  tag(t);n=count();xs=[]
  for _ in range(n):e=d.index(b'\0',o);xs.append(d[o:e]);o=e+1
  o=(o+3)//4*4;return xs
 tag(b'SDNA');f=names(b'NAME');t=names(b'TYPE');tag(b'TLEN');sizes=struct.unpack_from('<'+'H'*len(t),d,o);o=(o+2*len(t)+3)//4*4;tag(b'STRC');n=count();out=[]
 for _ in range(n):
  k,num=struct.unpack_from('<HH',d,o);o+=4;assert num<800;rows=[]
  for _ in range(num):ti,fi=struct.unpack_from('<HH',d,o);o+=4;rows.append((t[ti],f[fi]))
  out.append((t[k],sizes[k],rows))
 return out

def read_native(groups,lookup,db):
 """groups: actual source mesh name → native point count. lookup maps
 exact length/known SHA to named stored block role(s). db gives source fold
 key clocks; actual old open and alternate leaf source arrays are exact.
 """
 assert H(RAW)=='4e6c928fae3ebedbfd0aca5444241862cd1de6ddb3037966ad0611a649ee7e73'
 with RAW.open('rb') as h:
  with mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
   assert m[:12]==b'BLENDER-v403';ptrs={};duplicate_ptrs=set();blocks=[];pos=12;dna=None;got={};wanted=set(n for n,x in lookup)
   while pos+24<=len(m):
    code,n,ptr,sd,nr=struct.unpack_from('<4sIQii',m,pos);p=pos+24;end=p+n;assert end<=len(m)
    if ptr:
     if ptr in ptrs:duplicate_ptrs.add(ptr)
     else:ptrs[ptr]=(code,p,end,sd,nr)
    blocks.append((code,p,end,sd,nr,ptr))
    if code==b'DNA1':assert dna is None;dna=bytes(m[p:end])
    if code==b'DATA' and n in wanted:
     v=m[p:end];k=(n,hashlib.sha256(v).hexdigest())
     if k in lookup:
      x=np.frombuffer(v,dtype='<f4').copy()
      for q in lookup[k]:
       if q in got:assert np.array_equal(got[q],x)
       else:got[q]=x
    if code==b'ENDB':assert n==0 and end==len(m);break
    pos=end
   assert set(got)==set(q for v in lookup.values() for q in v)
   F=forms(dna);by={n:(i,s,ls) for i,(n,s,ls) in enumerate(F)}
   mid,ms,mf=by[b'Mesh'];iid,isize,il=by[b'ID'];cid,cs,cl=by[b'CustomData'];lid,ls,ll=by[b'CustomDataLayer'];bid,bs,bl=by[b'BezTriple']
   assert ms==1712 and isize==208 and cs==248 and ls==120 and mf[:11]==[(b'ID',b'id'),(b'AnimData',b'*adt'),(b'Ipo',b'*ipo'),(b'Key',b'*key'),(b'Material',b'**mat'),(b'int',b'totvert'),(b'int',b'totedge'),(b'int',b'totpoly'),(b'int',b'totloop'),(b'int',b'*poly_offset_indices'),(b'CustomData',b'vdata')] and il[5]==(b'char',b'name[66]') and cl[0]==(b'CustomDataLayer',b'*layers') and ll[8:11]==[(b'char',b'name[68]'),(b'char',b'_pad1[4]'),(b'void',b'*data')] and bl[0]==(b'float',b'vec[3][3]')
   custom={};curves={};native_mesh={};donors={};kid,ks,kf=by[b'Key'];kbid,kbs,kbf=by[b'KeyBlock'];assert ks==312 and kbs==184 and kf[6]==(b'ListBase',b'block') and kbf[10]==(b'void',b'*data') and kbf[11]==(b'char',b'name[64]')
   for code,p,end,sd,nr,ptr in blocks:
    if sd==mid and nr==1 and end-p==ms:
     name=bytes(m[p+40:p+106]).split(b'\0',1)[0].decode('utf8');name=name[2:]
     if name.startswith('Continuous garden valley to horizon; dense rooted foreground'):
      count,edges,faces,corners=struct.unpack_from('<4i',m,p+240);assert (count,edges,faces,corners)==(14743,29484,14742,58842)
      op=struct.unpack_from('<Q',m,p+256)[0];assert op not in duplicate_ptrs;_,a,z,_,_=ptrs[op];offset=np.frombuffer(m[a:z],dtype='<i4').copy();assert len(offset)==faces+1
      custom['terrain','face offsets']=offset
      for off,lab,dtype,length in ((264,'position','<f4',count*3),(1008,'.corner_vert','<i4',corners)):
       ptr0=struct.unpack_from('<Q',m,p+off)[0];assert ptr0 not in duplicate_ptrs;_,a,z,sd0,n0=ptrs[ptr0];assert sd0==lid and z-a==n0*ls
       for j in range(n0):
        a0=a+j*ls;label=bytes(m[a0+32:a0+100]).split(b'\0',1)[0].decode('utf8')
        if label!=lab:continue
        ptr1=struct.unpack_from('<Q',m,a0+104)[0];assert ptr1 not in duplicate_ptrs;_,u,v,_,_=ptrs[ptr1];arr=np.frombuffer(m[u:v],dtype=dtype).copy();assert len(arr)==length;custom['terrain',lab]=arr.reshape(count,3) if lab=='position' else arr
      continue
     if name.startswith(('Mature lamina donor ','Nursery true leaf','Upper leader true young lamina')):
      n=struct.unpack_from('<i',m,p+240)[0];assert n==290;key_ptr=struct.unpack_from('<Q',m,p+224)[0];assert key_ptr not in duplicate_ptrs;_,a,b,sd0,n0=ptrs[key_ptr];assert sd0==kid and n0==1 and b-a==ks
      ptr0,ptr1=struct.unpack_from('<QQ',m,a+264);assert ptr0 not in duplicate_ptrs and ptr1 not in duplicate_ptrs and ptr0!=ptr1;vals=[]
      for ip,key in enumerate((ptr0,ptr1)):
       _,z,y,sd0,n0=ptrs[key];assert sd0==kbid and n0==1 and y-z==kbs
       name0=bytes(m[z+48:z+112]).split(b'\0',1)[0];assert name0== (b'Basis' if ip==0 else b'Living lamina release / attached base')
       dp=struct.unpack_from('<Q',m,z+40)[0];assert dp not in duplicate_ptrs;_,u,v,_,_=ptrs[dp];arr=np.frombuffer(m[u:v],dtype='<f4').copy();assert len(arr)==n*3 and np.isfinite(arr).all();vals.append(arr.reshape(n,3))
      donors[name]=vals
      continue
     if not name.startswith('Attachment cloud • '):continue
     g=name[len('Attachment cloud • '):].removesuffix(' · mesh')
     if g not in groups:continue
     count=struct.unpack_from('<i',m,p+240)[0];assert count==groups[g]
     layerptr=struct.unpack_from('<Q',m,p+264)[0];assert layerptr not in duplicate_ptrs;lc,lp,le,li,ln=ptrs[layerptr];assert li==lid and le-lp==ln*ls
     native_mesh[g]=name
     for j in range(ln):
      a=lp+j*ls;label=bytes(m[a+32:a+100]).split(b'\0',1)[0].decode('utf8')
      if label not in ('Station attitude','Drift and true grade','Actual release attachment','Natural ground resting attitude'):continue
      dataptr=struct.unpack_from('<Q',m,a+104)[0];assert dataptr not in duplicate_ptrs;dc,dp,de,di,dn=ptrs[dataptr];v=np.frombuffer(m[dp:de],dtype='<f4').copy();need=count if label.endswith('route') else count*3;assert len(v)==need and np.isfinite(v).all();custom[g,label]=v.reshape(count,-1) if need==count*3 else v
    if sd==bid and nr>=2 and end-p==bs*nr:
     v=np.asarray([struct.unpack_from('<9f',m,p+j*bs) for j in range(nr)],dtype='<f4').reshape(nr,3,3)
     if not np.isfinite(v).all():continue
     key=v[:,1,:2]
     for g,w in db.items():
      if key.shape==np.shape(w) and np.array_equal(key,np.asarray(w,dtype='<f4')):
       if g in curves:assert np.array_equal(curves[g],v)
       else:curves[g]=v
   assert set(native_mesh)==set(groups) and all((g,'Station attitude') in custom for g in groups) and all((g,'Drift and true grade') in custom for g in groups) and set(curves)==set(db),(set(native_mesh),set(groups),set(curves),set(db))
 return got,custom,curves,donors
