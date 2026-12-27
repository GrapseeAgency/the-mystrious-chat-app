"""Compare prior ordinary3.12 cache to exact native Python3.11.9 cache.
Do not claim canonical cross-runtime identity; actual physical differences
quantified and exact source native runtime cache retained for native use."""
import argparse,json,hashlib,math
from pathlib import Path
import numpy as np
p=argparse.ArgumentParser()
for k in ('ordinary','native-python','output'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args()
def sha(f):
 with f.open('rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
def load(d):
 m=json.loads((d/'source-cache-manifest.json').read_text())
 assert all((d/n).stat().st_size==v['bytes'] and sha(d/n)==v['sha256']for n,v in m['files'].items())
 return m
o=load(a.ordinary);n=load(a.native_python)
assert o['species']==n['species'] and o['source_frames']==n['source_frames'] and o['vertex_count']==n['vertex_count'] and o['topology']==n['topology'] and o['faces_sha256']==n['faces_sha256'] and o['descriptors_sha256']==n['descriptors_sha256']
assert n['producer_python_version']==[3,11,9]
xo=np.fromfile(a.ordinary/'wood-shape-f32le.bin',dtype='<f4');xn=np.fromfile(a.native_python/'wood-shape-f32le.bin',dtype='<f4');assert xo.shape==xn.shape
err=float(np.max(np.abs(xo.astype('d')-xn.astype('d'))));neq=int(np.count_nonzero(xo.view('u4')!=xn.view('u4')));assert err<2e-6
t0=json.loads((a.ordinary/'owner-tracks.json').read_text());t1=json.loads((a.native_python/'owner-tracks.json').read_text());assert t0.keys()==t1.keys()
ownerr=0.;samples=0
for k,t in t0.items():
 assert [x[0]for x in t]==[x[0]for x in t1[k]]
 for x,y in zip(t,t1[k]):
  ownerr=max(ownerr,math.dist(x[1],y[1]));samples+=1
assert ownerr<1e-10
a.output.write_text(json.dumps(dict(scope='Actual source ordinary Python3.12 vs exact bundled native3.11.9 cache comparison. Canonical graph digests may differ; exact native runtime cache used. Physical differences measured, topology exact, no native execution.',species=n['species'],old_cache_manifest_sha256=sha(a.ordinary/'source-cache-manifest.json'),exact_native_python_cache_manifest_sha256=sha(a.native_python/'source-cache-manifest.json'),ordinary_graph_sha256=o['graph_text_proof']['canonical_graph_sha256'],native_python_graph_sha256=n['graph_text_proof']['canonical_graph_sha256'],actual_shape_float32_components=len(xn),actual_differing_float32_bits_components=neq,actual_max_physical_shape_difference_m=err,actual_owner_track_samples=samples,actual_max_owner_coordinate_difference_m=ownerr),indent=2,sort_keys=True)+'\n')
print('CACHE_RUNTIME_EQUIVALENCE',neq,err,samples,ownerr,flush=True)
