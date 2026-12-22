"""Verify or materialize Yoshino f1567 archival winter source; original camera clips geometry."""
import argparse
from bisect import bisect_right
from collections import Counter
import ctypes
from fractions import Fraction
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import stat
import struct
import tempfile
import time
import zipfile
import zlib

PART=1_228_800
BLOCK=256*1024
MIB=1024**2
H='a4a5c87cebc0c3dc6493072483e45ac3e3e8f82d5ad5d9e8cf47de7762fa3eef'
ARCHIVE=H
MANIFEST='f5ee9631a99e1987b93295e782260085db3aec035de1d8a710921f23a380fe1f'
WINTER='3b004c960dc2e33938fcd8d4f72790e96566beba0bd7b5fd9f0275a12d662381'
WINTER_LOGICAL='fb39db9167db4880ce237f0728fe617aa4730683817dd3d39726d4cd9deae4e1'
WINTER_POOL='ec474e8c6b881e617bc31be0c5e7047e71b88884d2edf34ad58c77fa103f99f9'
SCHEMA='yoshino-winter-archival-shards-v1'
MANIFEST_PARTS=(('components-manifest-00.part', 820318, '2425015af17f41a3548eede1519f594b8274d5dca6b7371e45c2ed7bb1bbfe9f'), ('components-manifest-01.part', 820318, '959e7810d4827488f32c6b40afdbda95841edfac791952a460e84d3faa002bba'))
SCOPE=re.compile(r'(?:mesh/[0-9]+/(?:position\.f32|corner_vertex\.i32|corner_normal\.f32|triangle_corner\.i32|triangle_face\.i32|face_material\.i32|uv[0-9]+\.f32)|actors/[0-9]{4}\.ndjson|stage\.json)\Z')
FILE_RE=re.compile(r'[0-9]{2}-[a-f0-9]{64}\.part\Z')

def need(ok,why):
 if not ok: raise ValueError(why)

def sha(data): return hashlib.sha256(data).hexdigest()
def encoded(item): return (json.dumps(item,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode()
def promote(src,dst):
 fn=ctypes.CDLL(None,use_errno=True).renameat2
 fn.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint]
 fn.restype=ctypes.c_int
 if fn(-100,os.fsencode(src),-100,os.fsencode(dst),1):
  raise OSError(ctypes.get_errno(),'atomic no-replace promotion refused')

def stage_binding(m):
 need((m['schema'],m['frame'],m['source_sha256'],m['scene'],m['view_layer'],m['depsgraph'],
       m['authored_winter_markers'],m['native_sample_is_timeline_marker'])==(
       'yoshino-profile-stage-capture-v1',1567,'8261639dea8499390d9a2de2b04109e5b2cb45891a07164632e462376375f203',
       'Fork / Portrait','ViewLayer','VIEWPORT',['Winter / dormant terminal','Winter outline','Young wood retained','The marks stay over winter'],True),'original stage binding')
 need(m['camera']['name']=='Profile | 390 × 844' and m['camera']['raster_effective']==[390,844],'camera binding')
 roles={'TRUNK','B04','Renewal | wood retained over winter'}
 need(m['positive_evaluated_growth_witnesses'].keys()==roles and m['dormant_original_instance_count']>0,'winter witness closure')
 w=m['original_profile_indexed_clip_witness']
 need(m['capture_scope']=='archive-only; original Profile does not contain all verified scoped indexed geometry'
      and w['kind']=='actual positive-area indexed triangle vertex outside original camera clip'
      and w['whole_scope_containment_proven'] is False,'archival original aperture custody')
 actors=m['actor_streams']
 need(actors and len(actors)<=80 and len(actors)==len({r['path'] for r in actors})
      and all(r['path']==f'actors/{j:04d}.ndjson' and 0<r['bytes']<=4*MIB for j,r in enumerate(actors)),
      'segmented winter actor manifest')
 need(sum(r['bytes'] for r in actors)==m['actor_bytes'],'segmented original actor byte closure')
 expected=list(m['actor_streams'])
 for p in m['prototype_table']:
  expected.extend(p['streams'].values()); expected.extend(x for _,x in p['uv_layers'])
 return expected
def logical(h,path,body):
 name=path.encode('utf-8')
 h.update(struct.pack('<IQ',len(name),len(body)));h.update(name);h.update(body)
def exact(x):
    if type(x) is Fraction:return x
    need(type(x) in (int,float) and (type(x) is int or math.isfinite(x)),'finite real scalar required')
    return Fraction(x)

def mat(a):
    need(len(a)==4 and all(len(r)==4 for r in a),'four matrix rows of four')
    return tuple(tuple(exact(x) for x in r) for r in a)

def times(a,b):
    return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(4)) for j in range(4)) for i in range(4))

def inverse(a):
    work=[list(r)+[Fraction(i==j) for j in range(4)] for i,r in enumerate(a)]
    for j in range(4):
        i=next((i for i in range(j,4) if work[i][j]),None)
        need(i is not None,'singular camera matrix')
        work[j],work[i]=work[i],work[j]
        w=work[j][j];work[j]=[x/w for x in work[j]]
        for i in range(4):
            if i==j:continue
            u=work[i][j]
            if u:work[i]=[x-u*y for x,y in zip(work[i],work[j])]
    return tuple(tuple(r[4:]) for r in work)

def affine(a):
    return a[3][:3]==(0,0,0) and a[3][3]==1

class Segments(io.RawIOBase):
 # Read the exact global ZIP through its original ordered files. No on-disk ZIP duplicate.
 def __init__(self, directory):
  self.directory=Path(directory)
  raw=regular(self.directory/'manifest.json',7151)
  need(sha(raw)==MANIFEST,'wrong canonical segments manifest')
  self.doc=json.loads(raw); self.parts=self.doc['parts']; self.ends=[0]; self.pos=0
  self.active=(-1,b'')
  for i,p in enumerate(self.parts):
   need(FILE_RE.fullmatch(p['file']) and p['file']==f"{i:02d}-{p['sha256']}.part",'original part identity')
   self.ends.append(self.ends[-1]+p['bytes'])
  need(self.ends[-1]==44773807 and self.doc['archive_sha256']==ARCHIVE and len(self.parts)==37,'canonical lengths')
 def readable(self):return True
 def seekable(self):return True
 def tell(self):return self.pos
 def seek(self,n,whence=0):
  need(whence in (0,1,2),'seek whence')
  p=n if whence==0 else self.pos+n if whence==1 else self.ends[-1]+n
  need(0<=p<=self.ends[-1],'seek outside canonical archive')
  self.pos=p
  return p
 def _part(self,i):
  if self.active[0]!=i:
   p=self.parts[i]; b=regular(self.directory/p['file'],p['bytes'])
   need(len(b)==p['bytes'] and sha(b)==p['sha256'],'archive part integrity')
   self.active=(i,b)
  return self.active[1]
 def range(self,offset,count):
  need(0<=offset<=offset+count<=self.ends[-1],'stream outside canonical archive')
  saved=self.pos
  try:
   self.pos=offset
   return self.read(count)
  finally:
   self.pos=saved
 def read(self,n=-1):
  n=self.ends[-1]-self.pos if n<0 else min(n,self.ends[-1]-self.pos)
  parts=[]
  while n:
   i=bisect_right(self.ends,self.pos)-1
   j=self.pos-self.ends[i]; k=min(n,self.ends[i+1]-self.pos)
   parts.append(self._part(i)[j:j+k]); n-=k; self.pos+=k
  return b''.join(parts)
 def verify_aggregate(self):
  h=hashlib.sha256()
  for i in range(len(self.parts)):h.update(self._part(i))
  need(h.hexdigest()==ARCHIVE,'ordered source SHA')

class CanonicalF1:
 def __init__(self, stream):
  stream.verify_aggregate()
  need(stream.doc['archive_sha256']==H,'wrong published predecessor')
  self.zip=zipfile.ZipFile(stream)
  stage=json.loads(self.zip.read('stage.json'));self.stage=stage
  need(stage['frame']==1 and stage['camera']['name']=='Profile | 390 × 844','wrong predecessor scene')
  self.by_content={}; self.by_member={}
  for proto in stage['prototype_table']:
   for m in list(proto['streams'].values())+[x for _,x in proto['uv_layers']]:
    name=m['path']; n=m['bytes']; h=m['sha256']
    need(name.startswith('mesh/') and SCOPE.fullmatch(name) and name not in self.by_member and
         0<n<=42*MIB and self.zip.getinfo(name).file_size==n,'predecessor stream identity')
    self.by_member[name]=(h,n)
    self.by_content.setdefault((h,n),name)
  need(len(self.by_member)==9704 and len(self.by_content)==1927,'published predecessor roster')
 def find(self,digest,length):return self.by_content.get((digest,length))
 def read(self,name):
  digest,length=self.by_member[name]
  with self.zip.open(name) as f:data=f.read(length+1)
  need(len(data)==length and hashlib.sha256(data).hexdigest()==digest,'predecessor member SHA/CRC')
  return data
 def close(self):self.zip.close()
def recheck(folder,read_f1,pinned_sha,deadline,visit):
 """Second phase reads every committed part, resolves all member SHA and order.
 No second resolved archive, raw stream cache, or partial deliverable on disk.
 """
 folder=Path(folder); pieces=[]
 for filename,n,h in MANIFEST_PARTS:
  b=regular(folder/filename,n)
  need(sha(b)==h,'ordered manifest shard SHA')
  pieces.append(b)
 raw=b''.join(pieces)
 need(len(raw)==1640636,'original manifest length after rejoin')
 need(len(raw)<=16*MIB and sha(raw)==pinned_sha,'manifest SHA')
 m=json.loads(raw);b=m['bounds']
 need(m['schema']==SCHEMA and m['predecessor_f1_sha256']==H and
      145*MIB<=b['logical']<=192*MIB and 0<b['novel']<=145*MIB and 0<b['packed']<=64*MIB,'global bounds')
 parts=m['parts'];starts=[0]; aggregate=hashlib.sha256()
 need(len(parts)==13,'part count')
 need({p.name for p in folder.iterdir()}=={f for f,_,_ in MANIFEST_PARTS}|{p['file'] for p in parts},'exact file scope')
 active=[-1,b'']
 def readpart(j):
  p=parts[j];need(time.monotonic()<deadline,'readback time guard')
  need(p['file']==f"{j:02d}-{p['sha256']}.part" and re.fullmatch('[a-f0-9]{64}',p['sha256']) and
       0<p['bytes']<=PART and (j==len(parts)-1 or p['bytes']==PART),'part layout')
  fn=folder/p['file'];need(fn.is_file() and not fn.is_symlink(),'part type')
  data=regular(fn,p['bytes']);need(len(data)==p['bytes'] and sha(data)==p['sha256'],'part readback')
  return data
 for j,p in enumerate(parts):
  data=readpart(j);aggregate.update(data);starts.append(starts[-1]+len(data));del data
 need(starts[-1]==m['packed_bytes']<=b['packed'] and aggregate.hexdigest()==m['compressed_pool_sha256'],'transport reassembly')
 def pool(offset,count):
  from bisect import bisect_right
  need(0<=offset<offset+count<=starts[-1],'compressed range')
  while count:
   j=bisect_right(starts,offset)-1
   if active[0]!=j:active[:]=[j,readpart(j)]
   k=min(count,starts[j+1]-offset,BLOCK)
   yield active[1][offset-starts[j]:offset-starts[j]+k]
   offset+=k;count-=k
 rows={};logical_hash=hashlib.sha256();total=novel=cursor=0
 def resolve(r):
  origin=r['spec'];n=r['bytes']
  if origin[0]=='previous':
   prev=rows[origin[1]]
   need(prev['spec'][0]!='previous' and prev['bytes']==n and prev['sha256']==r['sha256'],'duplicate pointer')
   return resolve(prev)
  if origin[0]=='f1':
   need(SCOPE.fullmatch(origin[1]) and origin[1].startswith('mesh/'),'canonical member scope')
   return read_f1(origin[1])
  need(origin[0]=='novel','unknown origin')
  d=zlib.decompressobj(-15); out=bytearray()
  for c in pool(origin[1],origin[2]):
   out.extend(d.decompress(c,n-len(out)+1))
   need(not d.unconsumed_tail and len(out)<=n,'bounded component inflate')
  need(d.eof and not d.unused_data,'complete deflate range')
  return out
 stage=None; actor_totals=[0,0]; dormant=0; direct_records={}; role_counts=Counter(); seen_actors=set(); used_meshes=set()
 actor_paths=[]; exact_actor_bytes=0; all_geometry_bytes=0; witness_rows={}
 for path,r in m['records']:
  need(time.monotonic()<deadline and SCOPE.fullmatch(path) and path not in rows and len(rows)<100000,'logical path/order')
  n=r['bytes'];need(0<n<=42*MIB,'per-member cap');total+=n
  if r['spec'][0]=='novel':
   start,length=r['spec'][1:];need(start==cursor,'novel packed range order')
   cursor+=length;novel+=n
  need(total<=b['logical'] and novel<=b['novel'],'readback cumulative bound')
  body=resolve(r);need(len(body)==n and sha(body)==r['sha256'],'logical member SHA')
  logical(logical_hash,path,body)
  visit(path,body)
  if path.startswith('mesh/'):all_geometry_bytes+=n
  if path.startswith('actors/'):
   need(path==f'actors/{len(actor_paths):04d}.ndjson' and n<=4*MIB,'actor shard physical order/bound')
   actor_paths.append(path);exact_actor_bytes+=n
   total_actors=instance_actors=0
   for line in body.splitlines():
    actor=json.loads(line)
    owner,lib=actor['object']; carrier=actor['source_carrier']; pid=actor['persistent_id']
    need(lib is None and type(actor['mesh']) is int and actor['mesh']>=0,'actor identity')
    token=(tuple(actor['object']),tuple(carrier or ()),tuple(pid or ()))
    need(token not in seen_actors,'actor occurrence alias')
    seen_actors.add(token);used_meshes.add(actor['mesh'])
    if 'original dormant bud instance' in actor['verified_source_roles'] or 'original woody collection' in actor['verified_source_roles'] or owner in {
          'TRUNK','B04','Renewal | wood retained over winter'}:
     witness_rows[token]=(actor['mesh'],tuple(actor['matrix_world']))
    need(len(actor['matrix_world'])==16 and all(math.isfinite(v) for v in actor['matrix_world']),'actor matrix')
    role_counts.update(actor['verified_source_roles'])
    dormant+=int('original dormant bud instance' in actor['verified_source_roles'])
    total_actors+=1
    instance_actors+=int(pid is not None)
    if pid is None:direct_records[owner]=actor['mesh']
   need(0<total_actors<=80000,'actor count')
   actor_totals[0]+=total_actors-instance_actors;actor_totals[1]+=instance_actors
  if path=='stage.json':stage=json.loads(body)
  del body
  rows[path]=r
 need(list(rows)[-1:]==['stage.json'] and stage is not None and actor_paths,'end of stage sequence')
 expected=stage_binding(stage)
 w=stage['original_profile_indexed_clip_witness']; pidx=w['prototype']
 wtoken=(tuple(w['object']),tuple(w['source_carrier'] or ()),tuple(w['persistent_id'] or ()))
 need(witness_rows.get(wtoken)==(pidx,tuple(w['actor_world'])) and 0<=pidx<len(stage['prototype_table']),
      'indexed outside witness original occurrence')
 pm=stage['prototype_table'][pidx]
 v,q,c=w['prototype_vertex'],w['triangle_index'],w['corner_index']
 counts=pm['counts']
 need(0<=v<counts['vertex'] and 0<=q<counts['triangle'] and 0<=c<counts['corner'],'indexed witness bounds')
 by=pm['streams']
 def pick(key):
  item=by[key]
  data=resolve(rows[item['path']])
  need(len(data)==item['bytes'] and sha(data)==item['sha256'],'witness source stream bytes')
  return data
 need(c in struct.unpack_from('<3i',pick('triangle_corner_i32'),q*12)
      and struct.unpack_from('<i',pick('corner_vertex_i32'),c*4)[0]==v,'indexed evidence corner closure')
 corners=struct.unpack_from('<3i',pick('triangle_corner_i32'),q*12)
 cornerbuf=pick('corner_vertex_i32'); xyzbuf=pick('xyz_f32')
 vints=[struct.unpack_from('<i',cornerbuf,k*4)[0] for k in corners]
 need(all(0<=k<counts['vertex'] for k in vints),'triangle witness index bounds')
 points=[tuple(exact(x) for x in struct.unpack_from('<3f',xyzbuf,k*12)) for k in vints]
 u=tuple(points[1][j]-points[0][j] for j in range(3))
 vv=tuple(points[2][j]-points[0][j] for j in range(3))
 need(any(u[j]*vv[(j+1)%3]!=u[(j+1)%3]*vv[j] for j in range(3)),'exact witness triangle degeneracy')
 xyz=tuple(exact(x) for x in struct.unpack_from('<3f',xyzbuf,v*12))
 def matrix4(flat):return tuple(tuple(flat[i:i+4]) for i in range(0,16,4))
 cp=times(times(mat(matrix4(stage['camera']['projection_matrix'])),inverse(mat(matrix4(stage['camera']['world_matrix'])))),
          mat(matrix4(w['actor_world'])))
 ndc=tuple(sum(row[k]*xyz[k] for k in range(3))+row[3] for row in cp[:3])
 need(affine(cp) and [str(u) for u in xyz]==w['position_local_exact'] and [str(u) for u in ndc]==w['ndc_exact']
      and any(x < -1 or x > 1 for x in ndc), 'independent exact original-camera outside witness')
 del cornerbuf, xyzbuf

 roster=stage['roster']; prototypes=stage['prototype_table']
 need(tuple(actor_totals)==(roster['direct_mesh'],roster['native_instance_mesh']) and sum(actor_totals)==37597
      and exact_actor_bytes==stage['actor_bytes'] and actor_paths==[x['path'] for x in stage['actor_streams']]
      and all_geometry_bytes==127628716 and len(prototypes)==1656 and
      dormant==stage['dormant_original_instance_count'] and dict(role_counts)==stage['exact_source_role_counts'] and len(prototypes)==roster['unique_geometry']
      and used_meshes==set(range(len(prototypes))),'actor/role/prototype closure')
 for owner,w in stage['positive_evaluated_growth_witnesses'].items():
  n=w['mesh']; area=w['positive_local_polygon_area']
  need(direct_records.get(owner)==n and 0<=n<len(prototypes) and
       0<=w['positive_local_polygon_index']<prototypes[n]['counts']['face'] and
       math.isfinite(area) and area>1e-12,'direct native witness closure')
 need(len(expected)==len(rows)-1 and len({x['path'] for x in expected})==len(expected),'stage manifest closure')
 for x in expected:
  known=rows[x['path']];need((known['bytes'],known['sha256'])==(x['bytes'],x['sha256']),'stage/member mismatch')
 need((total,novel,cursor,logical_hash.hexdigest())==(m['logical_bytes'],m['novel_logical_bytes'],
      m['packed_bytes'],m['logical_member_sequence_sha256']),'whole logical reassembly')
 need((total,novel,cursor,len(rows),exact_actor_bytes,len(actor_paths),dormant,m['compressed_pool_sha256'],m['logical_member_sequence_sha256'])==
      (160759241,61638849,14874610,10006,30813346,8,24497,WINTER_POOL,WINTER_LOGICAL),'exact pinned winter closure')
 return m

def regular(path,size):
 need(0<size<=16*MIB,'component read size')
 st=path.lstat()
 need(stat.S_ISREG(st.st_mode) and st.st_size==size,'component regular file size/kind')
 with path.open('rb') as f:
  opened=os.fstat(f.fileno())
  need((opened.st_dev,opened.st_ino,opened.st_size)==(st.st_dev,st.st_ino,st.st_size),'component path switched')
  b=f.read(size+1)
 need(len(b)==size,'component length')
 return b

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('published_f1_parts',type=Path)
 parser.add_argument('f1567_archival_components',type=Path)
 parser.add_argument('--extract',type=Path,help='optional new Linux extraction directory, atomic no-replace')
 args=parser.parse_args()
 end={}
 private=(b'/workspace/',b'/tmp/',b'/home/',b'/users/',b'github_pat_',b'-----begin private key-----')
 contacts=re.compile(rb'[A-Z0-9_.+%-]{1,64}@[A-Z0-9.-]{1,128}\.[A-Z]{2,13}|gh[pousr]_[A-Z0-9_]{15,}',re.I)
 prev=CanonicalF1(Segments(args.published_f1_parts))
 def check(dest):
  def visit(path,body):
   need(not any(x in body.lower() for x in private),'unexpected private textual marker')
   if path.startswith('actors/') or path=='stage.json':
    markers=(b'@',b'ghp_',b'gho_',b'ghu_',b'ghs_',b'ghr_')
    if any(x in body for x in markers):need(not contacts.search(body),'unexpected contact or credential marker')
   if path=='stage.json':end.update(json.loads(body))
   if dest is not None:
    file=dest/path
    file.parent.mkdir(parents=True,exist_ok=True)
    with file.open('xb') as f:f.write(body)
  m=recheck(args.f1567_archival_components,prev.read,WINTER,time.monotonic()+60,visit)
  need(end['camera']==prev.stage['camera'] and end['trunk_world_matrix']==prev.stage['trunk_world_matrix'],
       'winter original camera/root diverge from published earlier source')
  return m
 try:
  if args.extract is None:m=check(None)
  else:
   target=args.extract.absolute();need(not os.path.lexists(target),'new extraction target only')
   with tempfile.TemporaryDirectory(prefix='.winter-unverified-',dir=target.parent) as td:
    path=Path(td)/'output';path.mkdir();m=check(path)
    promote(path,target)
 finally:
  prev.close()
 print(json.dumps({'frame':1567,'scope':end['capture_scope'],'same_original_camera_and_root_exact':True,
   'roster':end['roster'],'roles':end['exact_source_role_counts'],
   'positive_named_sources':end['positive_evaluated_growth_witnesses'],
   'indexed_original_camera_clip':end['original_profile_indexed_clip_witness'],
   'dormant_original_instance_count':end['dormant_original_instance_count'],
   'actor_shards':len(end['actor_streams']),'actor_bytes':end['actor_bytes'],
   'geometry_stream_bytes':127628716,'logical_members':len(m['records']),
   'resolved_bytes':m['logical_bytes'],'novel_decoded_bytes':m['novel_logical_bytes'],
   'new_packed_bytes':m['packed_bytes'],'ordered_logical_sha256':WINTER_LOGICAL,'pool_sha256':WINTER_POOL},
   sort_keys=True,ensure_ascii=False,allow_nan=False))

if __name__=='__main__':
 main()
