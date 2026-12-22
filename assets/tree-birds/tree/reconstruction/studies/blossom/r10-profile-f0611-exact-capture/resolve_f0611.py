"""Verify or materialize the exact published Yoshino f611 component sources; stdlib only."""
import argparse
from bisect import bisect_right
from collections import Counter
import ctypes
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
F611='41f22993651676da0fd257025994cff322ab07e88bd71acc4c1fe5af8ea35378'
F611_LOGICAL='3ccb5734b587a8b4c6b6eea2e5a04b7aac15cacc7c603e64746780e6d83a5a5d'
F611_POOL='07ccaadd59c93f7c45ad12f0e07b13354b1d94563f881b883a2dd92675518e4c'
SCHEMA='yoshino-lossless-component-review-v1'
SCOPE=re.compile(r'(?:mesh/[0-9]+/(?:position\.f32|corner_vertex\.i32|corner_normal\.f32|triangle_corner\.i32|triangle_face\.i32|face_material\.i32|uv[0-9]+\.f32)|actors\.ndjson|stage\.json)\Z')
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
       m['authored_phase_anchor'],m['native_sample_not_timeline_marker'])==(
       'yoshino-profile-stage-capture-v1',611,'8261639dea8499390d9a2de2b04109e5b2cb45891a07164632e462376375f203',
       'Fork / Portrait','ViewLayer','VIEWPORT',[606,'Season 07 • bud break'],True),'original stage binding')
 need(m['camera']['name']=='Profile | 390 × 844' and m['camera']['raster_effective']==[390,844],'camera binding')
 roles={'TRUNK','Scion | extending apical tip','Yoshino | first leader integration','Nurse wood | annual extension and release'}
 need(m['positive_evaluated_growth_witnesses'].keys()==roles,'real growth witness closure')
 expected=[m['rows']]
 for p in m['prototype_table']:
  expected.extend(p['streams'].values()); expected.extend(x for _,x in p['uv_layers'])
 return expected
def logical(h,path,body):
 name=path.encode('utf-8')
 h.update(struct.pack('<IQ',len(name),len(body)));h.update(name);h.update(body)
class Segments(io.RawIOBase):
 # Read the exact global ZIP through its original ordered files. No on-disk ZIP duplicate.
 def __init__(self, directory):
  self.directory=Path(directory)
  raw=read_regular(self.directory/'manifest.json',7151)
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
   p=self.parts[i]; b=read_regular(self.directory/p['file'],p['bytes'])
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
  self.stage=json.loads(self.zip.read('stage.json')); stage=self.stage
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
 folder=Path(folder); raw=read_regular(folder/'components.json',1641706)
 need(len(raw)<=16*MIB and sha(raw)==pinned_sha,'manifest SHA')
 m=json.loads(raw);b=m['bounds']
 need(m['schema']==SCHEMA and m['predecessor_f1_sha256']==H and
      145*MIB<=b['logical']<=192*MIB and 0<b['novel']<=145*MIB and 0<b['packed']<=64*MIB,'global bounds')
 parts=m['parts'];starts=[0]; aggregate=hashlib.sha256()
 need(len(parts)==17,'part count')
 need({p.name for p in folder.iterdir()}=={'components.json'}|{p['file'] for p in parts},'exact file scope')
 active=[-1,b'']
 def readpart(j):
  p=parts[j];need(time.monotonic()<deadline,'readback time guard')
  need(p['file']==f"{j:02d}-{p['sha256']}.part" and re.fullmatch('[a-f0-9]{64}',p['sha256']) and
       0<p['bytes']<=PART and (j==len(parts)-1 or p['bytes']==PART),'part layout')
  fn=folder/p['file'];need(fn.is_file() and not fn.is_symlink(),'part type')
  data=read_regular(fn,p['bytes']);need(len(data)==p['bytes'] and sha(data)==p['sha256'],'part readback')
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
 stage=None; actor_totals=None; direct_records={}; role_counts=Counter(); seen_actors=set(); used_meshes=set()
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
  if path=='actors.ndjson':
   total_actors=instance_actors=0
   for line in body.splitlines():
    actor=json.loads(line)
    owner,lib=actor['object']; carrier=actor['source_carrier']; pid=actor['persistent_id']
    need(lib is None and type(actor['mesh']) is int and actor['mesh']>=0,'actor identity')
    token=(tuple(actor['object']),tuple(carrier or ()),tuple(pid or ()))
    need(token not in seen_actors,'actor occurrence alias')
    seen_actors.add(token);used_meshes.add(actor['mesh'])
    need(len(actor['matrix_world'])==16 and all(math.isfinite(v) for v in actor['matrix_world']),'actor matrix')
    role_counts.update(actor['verified_source_roles'])
    total_actors+=1
    instance_actors+=int(pid is not None)
    if pid is None:direct_records[owner]=actor['mesh']
   need(0<total_actors<=80000,'actor count')
   actor_totals=(total_actors-instance_actors,instance_actors)
  if path=='stage.json':stage=json.loads(body)
  del body
  rows[path]=r
 need(list(rows)[-2:]==['actors.ndjson','stage.json'] and stage is not None,'end of stage sequence')
 expected=stage_binding(stage)
 roster=stage['roster']; prototypes=stage['prototype_table']
 need(actor_totals==(roster['direct_mesh'],roster['native_instance_mesh']) and
      dict(role_counts)==stage['exact_source_role_counts'] and len(prototypes)==roster['unique_geometry']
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
 need((total,novel,cursor,len(rows),m['compressed_pool_sha256'],m['logical_member_sequence_sha256'])==
      (175592430,60656094,20844086,9826,F611_POOL,F611_LOGICAL),'exact published f611 totals')
 return m

def read_regular(path,limit):
 need(0<limit<=16*MIB, 'input member size bound')
 need(st_regular(path.lstat(),limit),'nonregular or oversized file')
 with path.open('rb') as f:
  need(st_regular(os.fstat(f.fileno()),limit),'changed file type/length')
  data=f.read(limit+1)
 need(len(data)==limit,'input length')
 return data

def st_regular(s,n): return stat.S_ISREG(s.st_mode) and s.st_size==n

def main():
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('published_f1_parts',type=Path)
 parser.add_argument('f611_component_parts',type=Path)
 parser.add_argument('--extract',type=Path,help='optional new output directory; atomic no-replace on Linux')
 args=parser.parse_args()
 prev=CanonicalF1(Segments(args.published_f1_parts))
 scan_literals=(b'/workspace/',b'/tmp/',b'/home/',b'/users/',b'github_pat_',b'-----begin private key-----')
 scan_text=re.compile(rb'[A-Z0-9_.+%-]{1,64}@[A-Z0-9.-]{1,128}\.[A-Z]{2,13}|gh[pousr]_[A-Z0-9_]{15,}',re.I)
 found={}; helpers=[]
 def observer(dest):
  def visit(path,body):
   need(not any(p in body.lower() for p in scan_literals),'unexpected private/credential path pattern')
   if path in ('actors.ndjson','stage.json'):
    need(not scan_text.search(body),'unexpected contact/credential pattern')
   if path=='actors.ndjson':
    for line in body.splitlines():
     row=json.loads(line)
     if any('bird/rig' in k for k in row['verified_source_roles']):
      helpers.append({'owner':row['object'][0],'is_instance':row['persistent_id'] is not None})
   if path=='stage.json':
    found.update(json.loads(body))
   if dest is not None:
    p=dest/path
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(body)
  return visit
 def check(dest):
  m=recheck(args.f611_component_parts,prev.read,F611,time.monotonic()+60,observer(dest))
  need(found['camera']==prev.stage['camera'],'f1/f611 original Profile camera divergence')
  return m
 try:
  if args.extract is None:
   m=check(None)
  else:
   target=args.extract.absolute()
   need(not os.path.lexists(target),'new extraction target only')
   with tempfile.TemporaryDirectory(prefix='.f611-unverified-',dir=target.parent) as td:
    trial=Path(td)/'output'; trial.mkdir()
    m=check(trial)
    promote(trial,target)
 finally:
  prev.close()
 print(json.dumps({'camera':found['camera'],'f1_f611_camera_exactly_equal':True,
   'trunk_world_matrix':found['trunk_world_matrix'],'native_coordinates':found['coordinates'],
   'roster':found['roster'],'roles':found['exact_source_role_counts'],'helpers':helpers,
   'positive_evaluated_growth_witnesses':found['positive_evaluated_growth_witnesses'],
   'ordered_logical_sha256':m['logical_member_sequence_sha256'],'packed_pool_sha256':m['compressed_pool_sha256'],
   'logical_bytes':m['logical_bytes'],'new_raw_bytes':m['novel_logical_bytes'],'new_packed_bytes':m['packed_bytes']},
   sort_keys=True,ensure_ascii=False,allow_nan=False))

if __name__=='__main__':
 main()
