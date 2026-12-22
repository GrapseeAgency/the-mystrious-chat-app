"""Offline review conversion of immutable f9825 canonical + published far overlay."""
import sys,json,gzip,hashlib,runpy,struct
from pathlib import Path
base,delta,tool,out=map(Path,sys.argv[1:])
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(base.read_bytes())=='ab3eea6da68bef15e0dde66340800b04938c87976405d41250892fde2ea30351'
assert sha(delta.read_bytes())=='c446a4a995f77ad0ac1da0a25f7939e3edabc74051df48f625c22b9299852117'
s=(tool/'pack-magnolia-specimen.py').read_bytes()
assert sha(s)=='a05525d654bc4f88d16a6ed821db9283eb9b6a6b79855b64a098b4f673ec8b1d'
a=s.decode()
for f,t in [
 ('"fixed-camera-distant-geometry-proxy"','"fixed-camera-autumn-source-sampled-leaf-geometry-v1"'),
 ('lod["device_pixel_ratio_max"]!=3','lod["device_pixel_ratio_max"]!=2'),
 ('lod["source_archive_sha256"]','lod["canonical_archive_sha256"]'),
 ('ids={int(k) for k in lod["prototypes"]}','ids={int(k["i"]) for k in lod["prototypes"]}'),
 ('if not ids or len(ids)>16:','if ids!=set(range(1027,1044)):'),
 ('"height_css":168,"max_dpr":3','"height_css":168,"max_dpr":2')]:
 assert a.count(f)==1;a=a.replace(f,t)
ns={'__name__':'autumn_review'};exec(compile(a,'review-adapter','exec'),ns)
p=ns['Pack']();src=ns['via_r10'](base,p,delta)
assert src['frame']==9825 and src['exact_actors']==29177 and src['actor_rows_sha256']=='802a9f2cf151f706e7cc25b348696eeeb615433d9a6abd7c4172178230962e13'
prepared=p.finish('Magnolia · Autumn canopy (leaf approximation)',src)
assert prepared['triangle_instances']==5879031
u=runpy.run_path(str(tool/'bundle-magnolia-gpu.py'));v=runpy.run_path(str(tool/'batch-magnolia-sapling.py'))
raw,_,_=u['prepare'](u['PREFIX']+json.dumps(prepared,separators=(',',':'))+';\n')
assert raw[:8]==b'ANXMGPU1'
n,k=struct.unpack_from('<II',raw,8);assert 16+n+k==len(raw)
b,m,rows,gpu=v['batch'](json.loads(raw[16:16+n]),memoryview(raw)[16+n:],512)
assert m['source']==src and m['triangle_instances']==5879031 and m['fixed_view']==json.loads(json.dumps(prepared['fixed_view']))
assert len(m['draws'])<=4096 and sum(x['n'] for x in m['draws'])<=200000 and gpu<=64000000
# Compare every source draw range and motion matrix to the repacked output.
old=json.loads(raw[16:16+n]);o=memoryview(raw)[16+n:]
j,k=struct.unpack_from('<II',b,8);q=memoryview(b)[16+j:]
def idx(d,m,s):
 w=m['width'];return struct.unpack_from('<'+str(d['k'])+{2:'H',4:'I'}[w],s,m['i']+w*d['first'])
assert len(rows)==len(old['draws'])
for i,r in enumerate(rows):
 d=old['draws'][i];e=m['draws'][r['output_draw']]; dm=old['meshes'][d['m']];em=m['meshes'][e['m']]
 assert r['source_draw']==i
 if r['mode']=='instanced':
  assert d['n']==e['n'] and idx(d,dm,o)==idx(e,em,q) and dm['n']==em['n'] and d['rgb']==e['rgb']
  assert o[dm['v']:dm['v']+24*dm['n']]==q[em['v']:em['v']+24*em['n']]
  assert o[d['t']:d['t']+64*d['n']]==q[e['t']:e['t']+64*e['n']]
 else:
  assert r['count']==d['k'] and d['n']==e['n']==1 and e['batched']
  tag=struct.pack('<II',r['matrix'],r['paint'])
  bt=m['batch_tables'];mo=bt['matrix_offset']+64*r['matrix'];pp=bt['palette_offset']+16*r['paint']
  assert o[d['t']:d['t']+64]==q[mo:mo+64] and struct.pack('<3f',*d['rgb'])==q[pp:pp+12]
  for ai,bi in zip(idx(d,dm,o),idx(dict(e,first=r['output_first'],k=r['count']),em,q)):
   av=dm['v']+24*ai;bv=em['v']+32*bi
   assert o[av:av+24]==q[bv:bv+24] and q[bv+24:bv+32]==tag
z=gzip.compress(b,compresslevel=6,mtime=0)
assert gzip.decompress(z)==b
with out.open('xb') as x:x.write(z)
print(json.dumps(dict(zip=len(z),zip_sha=sha(z),decoded=len(b),decoded_sha=sha(b),gpu=gpu,draws=len(m['draws']),triangles=m['triangle_instances'],fixed_view=m['fixed_view'])))
