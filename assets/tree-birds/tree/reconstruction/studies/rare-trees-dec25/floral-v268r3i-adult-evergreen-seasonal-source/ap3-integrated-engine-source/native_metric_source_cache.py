"""Pure exact author source precompute, ordinary code and local data only.
The saved .blend has all editable shape keys/actions; no cache dependency.
No native access, no arbitrary serialized code, no network.
"""
import argparse,array,hashlib,json,sys,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
from graph_text_codec import encode_graph,canonical
from native_anatomy import shape_frames
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def jsha(x):return hashlib.sha256(canonical(x)).hexdigest()
def write_json(p,x):p.write_text(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
def produce(slug,manifest,out):
 from plant_graph import graph,validate,source_mounted_tracks
 from vascular_skin_final import Skin
 assert sys.byteorder=='little' and tuple(sys.version_info[:3])==(3,11,9);ref=json.loads(manifest.read_text())['prepared_source_sha256']
 assert all(sha(HERE/n)==h for n,h in ref.items());out.mkdir(exist_ok=False)
 start=time.monotonic();cfg,axes,sites=graph(slug);proof=validate(slug);skin=Skin(cfg,axes,slug)
 doc,gp=encode_graph(cfg,axes,sites);frames=shape_frames()
 write_json(out/'metric-proof.json',proof);write_json(out/'owner-tracks.json',source_mounted_tracks(skin,axes,sites,slug,frames))
 count=len(skin.descriptors);frame_hash={}
 from physical_bark_flakes import FlakePlan
 plan=FlakePlan(skin,skin.rho);bark_frames=sorted(set(frames)|{(x+y)/2 for x,y in zip(frames,frames[1:])if y>=230 and y-x>=2})
 bark_hash={};bark_count=14*len(plan.flakes);previous_pts=None;previous_date=None
 write_json(out/'bark-shell-topology.json',dict(faces=plan.shell_faces,actual_flake_count=len(plan.flakes)))
 def bark_write(b,date,points):
  q,_=plan.positions(points,date);v=array.array('f',(x for t in q for x in t));assert len(v)==3*bark_count
  raw=v.tobytes();b.write(raw);bark_hash[str(date)]=hashlib.sha256(raw).hexdigest()
 with (out/'wood-shape-f32le.bin').open('wb') as f,(out/'bark-shape-f32le.bin').open('wb') as b:
  for date in frames:
   points=skin.positions(date);q=array.array('f',(x for v in points for x in v));assert len(q)==3*count and q.itemsize==4
   raw=q.tobytes();f.write(raw);frame_hash[str(date)]=hashlib.sha256(raw).hexdigest()
   if previous_date is not None:
    mid=(previous_date+date)/2
    if mid in bark_frames and mid!=date and mid!=previous_date:
     avg=[tuple((x+y)*.5 for x,y in zip(u,v))for u,v in zip(previous_pts,points)]
     bark_write(b,mid,avg)
   bark_write(b,date,points);previous_date=date;previous_pts=points
   if len(frame_hash)%10==0:print('SOURCE_CACHE_SHAPE_AND_BARK',slug,len(frame_hash),flush=True)
 names=['metric-proof.json','owner-tracks.json','wood-shape-f32le.bin','bark-shape-f32le.bin','bark-shell-topology.json']
 files={n:dict(bytes=(out/n).stat().st_size,sha256=sha(out/n))for n in names}
 assert all(sha(HERE/n)==h for n,h in ref.items())
 receipt=dict(species=slug,producer_python_version=list(sys.version_info[:3]),producer_python_sha256=sha(Path(sys.executable)),source_manifest_sha256=sha(manifest),source_sha256=ref,source_frames=frames,vertex_count=count,frame_f32_sha256=frame_hash,topology=skin.proof,faces_sha256=jsha(skin.faces),descriptors_sha256=jsha(skin.descriptors),graph_text_proof=gp,bark_source_frames=bark_frames,bark_vertex_count=bark_count,bark_frame_f32_sha256=bark_hash,files=files,scope='Pure source precompute actual full metric graph validation, shape arrays and owner tracks. Native/art separate.')
 write_json(out/'source-cache-manifest.json',receipt)
 print('SOURCE_CACHE_SEALED',slug,sha(out/'source-cache-manifest.json'),round(time.monotonic()-start,3),flush=True)
class Cache:
 def __init__(self,slug,path,expected):
  assert sys.byteorder=='little';self.path=Path(path);m=self.path/'source-cache-manifest.json';assert m.is_file() and not m.is_symlink() and sha(m)==expected
  self.manifest_sha256=expected;self.doc=json.loads(m.read_text());d=self.doc;assert d['species']==slug and d['source_frames']==shape_frames() and d['producer_python_version']==list(sys.version_info[:3])==[3,11,9]
  assert all(sha(HERE/n)==h for n,h in d['source_sha256'].items())
  for n,x in d['files'].items():
   f=self.path/n;assert f.is_file() and not f.is_symlink() and f.stat().st_size==x['bytes'] and sha(f)==x['sha256']
  self.count=d['vertex_count'];self.stride=12*self.count
  assert d['files']['wood-shape-f32le.bin']['bytes']==self.stride*len(d['source_frames'])
  self.bark_count=d['bark_vertex_count'];self.bark_stride=12*self.bark_count
  assert d['files']['bark-shape-f32le.bin']['bytes']==self.bark_stride*len(d['bark_source_frames'])
  self.bark_topology=json.loads((self.path/'bark-shell-topology.json').read_text())
  self.proof=json.loads((self.path/'metric-proof.json').read_text())
  self.owners={int(k):v for k,v in json.loads((self.path/'owner-tracks.json').read_text()).items()}
  assert all([x[0]for x in tr]==shape_frames() for tr in self.owners.values())
 def bind(self,cfg,axes,sites,skin):
  d=self.doc;assert skin.proof==d['topology'] and len(skin.descriptors)==self.count
  assert jsha(skin.faces)==d['faces_sha256'] and jsha(skin.descriptors)==d['descriptors_sha256']
  doc,gp=encode_graph(cfg,axes,sites);assert gp==d['graph_text_proof']
  return doc,gp
 def shape(self,f):
  i=self.doc['source_frames'].index(f)
  with (self.path/'wood-shape-f32le.bin').open('rb')as b:
   b.seek(i*self.stride);raw=b.read(self.stride)
  assert len(raw)==self.stride and hashlib.sha256(raw).hexdigest()==self.doc['frame_f32_sha256'][str(f)]
  q=array.array('f');q.frombytes(raw);return q
 def bark_shape(self,f):
  i=self.doc['bark_source_frames'].index(f);key=str(self.doc['bark_source_frames'][i])
  with (self.path/'bark-shape-f32le.bin').open('rb')as b:
   b.seek(i*self.bark_stride);raw=b.read(self.bark_stride)
  assert len(raw)==self.bark_stride and hashlib.sha256(raw).hexdigest()==self.doc['bark_frame_f32_sha256'][key]
  q=array.array('f');q.frombytes(raw);return q
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--species',required=True);p.add_argument('--manifest',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args();produce(a.species,a.manifest,a.output)
