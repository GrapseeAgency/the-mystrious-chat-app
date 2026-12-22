"""Select one of two exact Yoshino Profile samples. Local renderer input, never a tween."""
import argparse
from array import array
from bisect import bisect_right
import hashlib
import json
from pathlib import Path
import sys
import time
import types
import zlib

READER_SHA='04adf26fe5a2156249b1f7785d200269eb9a5806fe409ca2ae8c9bd422aaed45'
POS_SHA={
 'TRUNK':('3c7c9c923f29fd398148bd958330e724be0afac501aa2e4c97771088eb2e927e','79c2867dd04f5f19e7e8c75826212da1b62ac3f112e46a75ffada54968a45d67'),
 'Scion | extending apical tip':('c3f4b7f7338582648b6de659e5537f4cff946579069a1eebd6f71a49b19fb45d','2b08c20e078c75bfb19122e8edeb0ecb62a9988cfb91b3c3f3c130870cea432d'),
 'Yoshino | first leader integration':('7ec86264a79fc14572381daf562a3bc1dadf5b3a8e3fc4e95eb3f90e1f3469f4','3f377fdc63178751581c61e9010cce9d60458751e83ea8726f313a6bc7da706f'),
 'Nurse wood | annual extension and release':('aa6ac3c2ad901a458feb94f1eed8036d66f77ba53b89a13629d0ea9904532ed5','1cf113320da89474fa0997c3d5f83589dc93e79dab198f9a07c6dcca80e008c6'),
}
# Keep role/source authentication separate from eligible display policy.
HELPER_ROLE='original bird/rig named actor; not visibility evidence'
MODES=('original','artist_exclude_named_rig_helper')

def require(ok,why):
 if not ok:raise ValueError(why)

def sha(b): return hashlib.sha256(b).hexdigest()

def source_reader(source):
 raw=Path(source).read_bytes()
 require(sha(raw)==READER_SHA,'portable f611 resolver source not exact')
 mod=types.ModuleType('trusted_yoshino_resolver')
 exec(compile(raw,'<pinned Yoshino portable resolver>','exec'),mod.__dict__)
 return mod

class ComponentMembers:
 """Demand read already-verified exact component spans; never inflate all geometry."""
 def __init__(self,reader,previous,folder,manifest):
  self.reader=reader;self.previous=previous;self.folder=folder
  self.parts=manifest['parts'];self.records=dict(manifest['records']);self.offsets=[0];self.active=(-1,b'')
  for p in self.parts:self.offsets.append(self.offsets[-1]+p['bytes'])
 def packed(self,start,n):
  require(0<=start<start+n<=self.offsets[-1],'compressed stream bounds')
  while n:
   i=bisect_right(self.offsets,start)-1;p=self.parts[i]
   if self.active[0]!=i:
    b=self.reader.read_regular(self.folder/p['file'],p['bytes'])
    require(sha(b)==p['sha256'],'component part changed after admission')
    self.active=(i,b)
   step=min(n,self.offsets[i+1]-start,256*1024)
   lo=start-self.offsets[i]
   yield self.active[1][lo:lo+step]
   start+=step;n-=step
 def get(self,name):
  original=self.records[name];r=original;spec=r['spec']
  if spec[0]=='previous':
   r=self.records[spec[1]];spec=r['spec']
   require(spec[0]!='previous','duplicate-reference chain')
  n=original['bytes'];require(r['bytes']==n and 0<n<=42*1024**2,'component input length')
  if spec[0]=='f1':
   b=self.previous.read(spec[1])
  else:
   require(spec[0]=='novel','unexpected component reference')
   d=zlib.decompressobj(-15);out=bytearray()
   for block in self.packed(*spec[1:]):
    out.extend(d.decompress(block,n-len(out)+1))
    require(len(out)<=n and not d.unconsumed_tail,'component inflate bounds')
   require(d.eof and not d.unused_data,'incomplete component')
   b=bytes(out)
  require(len(b)==n and sha(b)==original['sha256'],'demand logical member SHA')
  return b

class Review:
 def __init__(self,f1_folder,f611_folder,pinned_resolver):
  q=source_reader(pinned_resolver)
  self.q=q;self.previous=q.CanonicalF1(q.Segments(Path(f1_folder)))
  try:
   folder=Path(f611_folder)
   require(folder.is_dir() and (folder/'components.json').is_file(),
           'f611 package missing; no f1 substitute is allowed')
   found={}
   def visit(path,body):
    if path=='stage.json':found['stage']=json.loads(body)
    if path=='actors.ndjson':found['actors']=tuple(json.loads(line) for line in body.splitlines())
   m=q.recheck(folder,self.previous.read,q.F611,time.monotonic()+60,visit)
   self.later=ComponentMembers(q,self.previous,folder,m)
   first=self.previous.stage
   actor_bytes=self.previous.zip.read(first['rows']['path'])
   require(sha(actor_bytes)==first['rows']['sha256'],'f1 exact actor roster SHA')
   self.stages={1:(first,tuple(json.loads(line) for line in actor_bytes.splitlines())),
                611:(found['stage'],found['actors'])}
   require(first['camera']==found['stage']['camera'] and
           first['trunk_world_matrix']==found['stage']['trunk_world_matrix'],'same original camera/root basis required')
   require(tuple(len(self.stages[frame][1]) for frame in (1,611))==(2049,2426),'full source rosters')
   require(tuple(len(self.stages[frame][0]['prototype_table']) for frame in (1,611))==(1612,1632),'prototype rosters')
   require(found['stage']['positive_evaluated_growth_witnesses'].keys()==POS_SHA.keys(),'growth witness identities')
   self.helper={}
   for frame in (1,611):
    _,actors=self.stages[frame]
    matches=[i for i,row in enumerate(actors) if row['object']==['Icosphere',None]
             and row['persistent_id'] is None and row['source_carrier'] is None and HELPER_ROLE in row['verified_source_roles']]
    require(len(matches)==1,'ambiguous optional rig display')
    self.helper[frame]=matches[0]
   self.changes={}
   for owner,expected in POS_SHA.items():
    a0,p0=self.direct(1,owner); a1,p1=self.direct(611,owner)
    hashes=tuple(p['streams']['xyz_f32']['sha256'] for p in (p0,p1))
    require(hashes==expected and hashes[0]!=hashes[1]
            and a0['matrix_world']==a1['matrix_world'],'same-owner exact changed mesh witness')
    require(found['stage']['positive_evaluated_growth_witnesses'][owner]['mesh']==a1['mesh'],'growth witness prototype')
    self.changes[owner]={'f1_vertices':p0['counts']['vertex'],'f611_vertices':p1['counts']['vertex'],
                         'original_affine_unchanged':True,'source_xyz_sha256':list(hashes)}
  except BaseException:
   self.previous.close()
   raise
 def close(self):self.previous.close()
 def frames(self):return (1,611)
 def select(self,frame,mode='original'):
  require(type(frame) is int and frame in self.stages and mode in MODES,'only original frame 1 or 611; no interpolation')
  stage,actors=self.stages[frame]
  return {'frame':frame,'camera':stage['camera'],'coordinates':stage['coordinates'],
          'trunk_world_matrix':stage['trunk_world_matrix'],
          'mode':mode,'actors':actors if mode=='original' else tuple(r for i,r in enumerate(actors) if i!=self.helper[frame])}
 def direct(self,frame,owner):
  stage,actors=self.stages[frame]
  matches=[a for a in actors if a['object']==[owner,None] and a['persistent_id'] is None and a['source_carrier'] is None]
  require(len(matches)==1,'direct original owner not unique')
  a=matches[0];return a,stage['prototype_table'][a['mesh']]
 def member(self,frame,m):
  require(frame in self.stages,'unknown source sample')
  if frame==611:b=self.later.get(m['path'])
  else:b=self.previous.read(m['path'])
  require(len(b)==m['bytes'] and sha(b)==m['sha256'],'exact renderer member')
  return b
 def draw(self,frame,prototype):
  """World transform stays on the exact actor row; only neutral local buffers here."""
  stage,_=self.stages[frame]
  require(type(prototype) is int and 0<=prototype<len(stage['prototype_table']),'prototype index')
  p=stage['prototype_table'][prototype]; s=p['streams']; c=p['counts']
  source=array('f'); source.frombytes(self.member(frame,s['xyz_f32']))
  corners=array('i'); corners.frombytes(self.member(frame,s['corner_vertex_i32']))
  tri=self.member(frame,s['triangle_corner_i32'])
  normals=self.member(frame,s['corner_normal_f32'])
  if sys.byteorder!='little':source.byteswap();corners.byteswap()
  require(source.itemsize==corners.itemsize==4 and len(source)==3*c['vertex']
          and len(corners)==c['corner'] and len(tri)==12*c['triangle'] and len(normals)==12*c['corner'],
          'native source indexed draw layout')
  positions=array('f')
  for j in corners:
   require(0<=j<c['vertex'],'corner source vertex out of range')
   positions.extend(source[3*j:3*j+3])
  if sys.byteorder!='little':positions.byteswap()
  return {'corner_positions_f32le':positions.tobytes(),'corner_normals_f32le':normals,
          'triangle_corner_u32le':tri,'source_material_slots_on_actor':True}

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('f1_parts',type=Path);parser.add_argument('f611_parts',type=Path);parser.add_argument('pinned_f611_resolver',type=Path)
 parser.add_argument('--frame',type=int,choices=(1,611),required=True);parser.add_argument('--mode',choices=MODES,default='original')
 args=parser.parse_args()
 review=Review(args.f1_parts,args.f611_parts,args.pinned_f611_resolver)
 try:
  selected=review.select(args.frame,args.mode)
  print(json.dumps({'selected_frame':args.frame,'mode':args.mode,'actor_rows':len(selected['actors']),
                    'camera':selected['camera']['name'],'direct_growth_comparison':review.changes},sort_keys=True,ensure_ascii=False))
 finally:review.close()
