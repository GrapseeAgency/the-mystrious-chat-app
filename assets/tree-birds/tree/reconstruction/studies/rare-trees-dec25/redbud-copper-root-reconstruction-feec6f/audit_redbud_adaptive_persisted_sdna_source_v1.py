#!/usr/bin/env python3
"""Read actual compressed saved Redbud V3 Blender file's SDNA FCurve
and BezTriple raw binary data without native Blender. Verify all 282
persisted exact source knot coordinates and interpolation codes; native
evaluation remains a separate required diagnostic. No source mutation."""
import argparse,hashlib,json,mmap,re,struct,subprocess,tempfile,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def pad4(n):return (n+3)&~3
def parse_dna(b):
 i=0
 def tag(t):
  nonlocal i;need(b[i:i+4]==t,'SDNA section '+str(t));i+=4
 def u32():
  nonlocal i;v=struct.unpack_from('<I',b,i)[0];i+=4;return v
 def strings(n):
  nonlocal i;out=[]
  for _ in range(n):
   j=b.index(b'\0',i);out.append(b[i:j].decode('ascii'));i=j+1
  i=pad4(i);return out
 tag(b'SDNA');tag(b'NAME');names=strings(u32());tag(b'TYPE');types=strings(u32());tag(b'TLEN');lengths=struct.unpack_from('<'+'H'*len(types),b,i);i=pad4(i+2*len(types));tag(b'STRC');n=u32();defs=[]
 for _ in range(n):
  ty,nf=struct.unpack_from('<HH',b,i);i+=4;fields=[]
  for j in range(nf):
   y,z=struct.unpack_from('<HH',b,i);i+=4;fields.append((types[y],names[z]))
  defs.append((types[ty],fields))
 return names,types,dict(zip(types,lengths)),defs
def layout(size,defs,name):
 db=dict(defs)
 def info(t,n):
  pointer='*' in n or '(*' in n;dims=[int(x) for x in re.findall(r'\[(\d+)\]',n)];count=int(np.prod(dims)) if dims else 1
  if pointer:return 8*count,8
  length=size[t]
  if t in ('char','uchar','int8_t','uint8_t'):align=1
  elif t in ('short','ushort','int16_t','uint16_t'):align=2
  elif t in ('double','int64_t','uint64_t','long','ulong'):align=8
  elif t in db:align=max([info(y,z)[1] for y,z in db[t]] or [1])
  else:align=min(4,max(1,length))
  return length*count,align
 out={};i=0
 for t,n in db[name]:
  length,align=info(t,n);i=(i+align-1)&~(align-1);plain=n.replace('*','').split('[',1)[0].replace('(','').replace(')','');out[plain]=(i,length,t,n);i+=length
 need(i<=size[name],f'actual {name} calculated field extent {i} exceeds SDNA declared struct bytes {size[name]}')
 return out
def main():
 start=time.monotonic();p=argparse.ArgumentParser()
 for n in ('master','author','out'):p.add_argument('--'+n,type=Path,required=True)
 for n in ('master-sha','author-sha'):p.add_argument('--'+n,required=True)
 a=p.parse_args();need(H(a.master)==a.master_sha and H(a.author)==a.author_sha and not a.out.exists(),'exact saved candidate and fresh diagnostic output')
 proof=HERE/'REDBUD-NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json';need(H(proof)=='7c4a35481777b245fd5aa61c7b1f89e01ddb1adf80a1bcbb4067f08a4207888b','actual original immutable source schedule')
 times=np.asarray(json.loads(proof.read_text())['actualRelativeCorrectionKeyTimes'],dtype='<f4');need(len(times)==282,'exact source relative curve count')
 with tempfile.TemporaryDirectory(prefix='redbud-actual-saved-sdna-') as tmp:
  raw=Path(tmp)/'saved-current-native.raw.blend'
  # Bounded pure zstd decode of the authorized candidate, no Blender.
  with raw.open('wb') as f:subprocess.run(['/usr/bin/zstd','-q','-d','-c',str(a.master)],stdout=f,check=True,timeout=40)
  need(raw.stat().st_size<=512*1024*1024,'actual bounded raw native decode')
  rh=H(raw)
  with raw.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
   need(m[:12]==b'BLENDER-v403','actual native Blender 64-bit little endian source')
   i=12;blocks=[];dna=None;ptr={}
   while i+24<=len(m):
    tag,size,adr,sd,nr=struct.unpack_from('<4sIQii',m,i);p0=i+24;p1=p0+size;need(p1<=len(m),'actual complete SDNA raw block bounds');row=(tag,p0,p1,adr,sd,nr);blocks.append(row)
    if tag==b'DNA1':dna=m[p0:p1]
    if adr:ptr[adr]=row
    if tag==b'ENDB':need(p1==len(m),'actual native raw closure');break
    i=p1
   need(dna is not None,'actual raw SDNA schema found');_,types,sizes,defs=parse_dna(dna);names=[x[0] for x in defs];fi=names.index('FCurve');bi=names.index('BezTriple');fl=layout(sizes,defs,'FCurve');bl=layout(sizes,defs,'BezTriple');need(all(k in fl for k in ('rna_path','bezt','totvert')) and all(k in bl for k in ('vec','ipo')),'actual schema fields visible')
   rows={}
   for tag,p0,p1,adr,sd,nr in blocks:
    if sd!=fi:continue
    need((p1-p0)==nr*sizes['FCurve'],'actual FCurve block size')
    for j in range(nr):
     off=p0+j*sizes['FCurve'];pathptr=struct.unpack_from('<Q',m,off+fl['rna_path'][0])[0];bezptr=struct.unpack_from('<Q',m,off+fl['bezt'][0])[0];count=struct.unpack_from('<i',m,off+fl['totvert'][0])[0]
     if not pathptr or pathptr not in ptr:continue
     _,q0,q1,_,_,_=ptr[pathptr];path=m[q0:q1].split(b'\0',1)[0].decode('utf-8',errors='replace');hit=re.fullmatch(r'key_blocks\["Primary living material station (\d{3})"\]\.value',path)
     if not hit:continue
     z=int(hit.group(1));need(z not in rows and bezptr in ptr,'actual original saved adaptive curve unique and persisted points')
     _,b0,b1,_,bsd,bnr=ptr[bezptr];need(bsd==bi and bnr==count and b1-b0==count*sizes['BezTriple'],'actual exact persisted BezTriple points block')
     coords=[];ipo=[];handles=[]
     for k in range(count):
      q=b0+k*sizes['BezTriple'];v=np.asarray(struct.unpack_from('<9f',m,q+bl['vec'][0])).reshape(3,3);coords.append(v[1,:2].tolist());handles.append([v[0,:2].tolist(),v[2,:2].tolist()]);ipo.append(int(m[q+bl['ipo'][0]]))
     want=([(float(times[z-1]),0.)] if z else [])+[(float(times[z]),1.)]+([(float(times[z+1]),0.)] if z+1<len(times) else [])
     need(np.array_equal(np.asarray(coords,dtype='<f4'),np.asarray(want,dtype='<f4')),'actual persisted raw exact source key positions/values '+str(z))
     rows[z]={'station':z,'actualSourcePoints':coords,'actualPersistedInterpolationCodes':ipo,'actualPersistedHandleCoordinates':handles}
   need(len(rows)==282 and sorted(rows)==list(range(282)),'actual complete stored source 282 FCurve roster')
   codes=sorted({x for r in rows.values() for x in r['actualPersistedInterpolationCodes']});need(len(codes)==1,'actual uniform persisted interpolation code')
   out={'kind':'Actual pure raw SDNA read of authorized saved Redbud V3 master after no-update author; all source curve points byte-exact, uniform persisted interpolation codes, no native evaluation or save','actualSavedMasterSHA256':a.master_sha,'actualSavedAuthorSHA256':a.author_sha,'actualDecodedNativeRawSHA256':rh,'actualDecodedNativeRawBytes':len(m),'actualRawFCurveStructBytes':sizes['FCurve'],'actualRawBezTripleStructBytes':sizes['BezTriple'],'actualFCurveSourceSchemaOffsets':fl,'actualBezTripleSourceSchemaOffsets':bl,'actualAll282PersistedExactSourcePoints':True,'actualPersistedUniformInterpolationCodes':codes,'actualSavedCurveRows':[rows[i] for i in sorted(rows)],'actualNativeEvaluationPending':True,'nativeStarted':False,'wallSeconds':round(time.monotonic()-start,3)}
 need(H(a.master)==a.master_sha and H(a.author)==a.author_sha,'actual original saved source unchanged');a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('ACTUAL_PERSISTED_ADAPTIVE_SDNA',H(a.out),len(rows),codes,flush=True)
if __name__=='__main__':main()
