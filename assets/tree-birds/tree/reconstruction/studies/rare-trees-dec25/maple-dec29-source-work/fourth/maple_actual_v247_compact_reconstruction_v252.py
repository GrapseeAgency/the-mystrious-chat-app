"""Exact compact reconstruction of all50 real V247 fine axillary wood
branchlets. Source original V210 geometry, literal original whole source
lookup and selected actual branch tilt; reconstruct original complete source
JSON, full wood float64 positions and face order byte-for-byte. No new
contact solve or native/art claim; original held source rows retained."""
import argparse,ast,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def setup(src,original,prior):
 root=Path(__file__).resolve().parent.parent;here=Path(__file__).resolve().parent;sys.path[:0]=[str(src),str(root/'third'),str(root),str(here)];from maple_source_live_closed_growth_front_v14 import lookup;from maple_source_age_pose_and_organ_clock_v14 import ordered_polar_rows;from maple_actual_interstitial_secondary_renewal_v247 import rotate
 b=(original/'source-geometry-plan.json').read_bytes();assert H(b)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(b);AX=D['axis_records'];L=lookup(D);w=(prior/'maple-v210-wood.f64').read_bytes();f=(prior/'maple-v210-wood-faces.json').read_bytes();assert H(w)=='f9227f77f6e94bce66c1aee622475d89dcca67b8f705650f6b26b43dac890997'and H(f)=='94cd334881a5b71c1b39ee03c70415d959eb5d19d8453de5e54e03dd997e8cd4';V=np.frombuffer(w,'<f8').reshape(-1,3);F=[tuple(x)for x in json.loads(f)];byface={frozenset(f):i for i,f in enumerate(F)};used=set();p=here/'maple_actual_interstitial_secondary_renewal_v247.py';s=p.read_bytes();tree=ast.parse(s);a=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='main');make=next(x for x in a.body if isinstance(x,ast.FunctionDef)and x.name=='make');ns=dict(globals(),V=V,F=F,AX=AX,L=L,byface=byface,used=used,ordered_polar_rows=ordered_polar_rows,rotate=rotate);exec(compile(ast.Module(body=[make],type_ignores=[]),str(p),'exec'),ns);return V,F,used,ns['make'],H(s)

def row(c,Vlist,make,used):
 host,station,side,tilt,id,birth=c['h'],c['n'],c['s'],c['t'],c['i'],c['b'];q=make(host,station,side,tilt);assert q is not None;oldface,ids,v,f,rr,radius,length,uv=q;used.add(oldface);r=dict(id=id,host=host,actual_source_node=station,actual_new_axil_side=side,actual_old_parent_face_removed=oldface,actual_shared_parent_original_corner_ids=ids,actual_source_aperture_uv=uv,actual_source_shoot_radius_m=radius,actual_source_shoot_length_m=length,actual_vertices=v.tolist(),actual_faces=f,actual_new_leaf_nodes=[],actual_birth_age=birth)
 for k,j in enumerate((6,8,10)):
  for z in (1,5)if k%2==0 else (3,7):
   idx=4+j*8+z;pos=v[idx];r['actual_new_leaf_nodes'].append(dict(local_vertex=idx,row=j,side=z,source_root=pos.tolist(),source_radial=unit(pos-rr[j].mean(0)).tolist()))
 I=ids+list(range(len(Vlist),len(Vlist)+len(v)-4));assert np.array_equal(np.asarray(Vlist)[ids],v[:4]);Vlist.extend(v[4:].tolist());r['actual_global_vertex_ids']=I;assert H(raw(r))==c['line'];return r

def main(mode,src,original,prior,data,out,proof):
 V,F,used,make,recipe=setup(src,original,prior);D=data.read_bytes();Vlist=V.tolist();rows=[];newfaces=[];params=[]
 if mode=='compact':
  assert H(D)=='fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644';A=json.loads(D);assert len(A['actual_fine_branchlets'])==50 and len(A['actual_held_nodes'])==35;source_rows=A['actual_fine_branchlets'];held=A['actual_held_nodes'];compact=None
 else:
  compact=json.loads(D);assert compact['actual_original_V247_recipe_sha256']==recipe;source_rows=compact['actors'];held=compact['actual_held_nodes']
 for r in source_rows:
  if mode=='compact':
   v=np.asarray(r['actual_vertices'],'f8');chosen=None
   for t in (.38,.68):
    x=make(r['host'],r['actual_source_node'],r['actual_new_axil_side'],t)
    if x is not None and np.array_equal(x[2],v):chosen=t;break
   assert chosen is not None;c=dict(i=r['id'],h=r['host'],n=r['actual_source_node'],s=r['actual_new_axil_side'],t=chosen,b=r['actual_birth_age'],line=H(raw(r)));params.append(c)
  else:c=r
  rr=row(c,Vlist,make,used);I=rr['actual_global_vertex_ids'];newfaces.extend(tuple(I[k]for k in f)for f in rr['actual_faces']);rows.append(rr)
 rebuilt=raw(dict(actual_fine_branchlets=rows,actual_held_nodes=held));w=np.asarray(Vlist,'<f8').tobytes();f=raw([z for i,z in enumerate(F)if i not in used]+newfaces);assert H(rebuilt)=='fcbc9eb63c38c6043a7feb801c15817f00ec55d4bae58ba65819423e6080f644'and H(w)=='ca8269dde59691b8db099e386ba9b2938ce229f9cee91fb81357da92c6d3e03b'and H(f)=='1f1ddc5d95dac264175f81ca9d34a572d731d1aa99ad8d8e8f3f0207158c0a28'
 if mode=='compact':
  assert rebuilt==D;d=raw(dict(scope='Exact V247 actual compact source with all original held rows and selected physical node tilt. Reconstruct full source and actual wood bytes without rerunning source contact search.',actual_original_V247_recipe_sha256=recipe,actual_original_source_sha256=H(D),actual_original_wood_sha256=H(w),actual_original_faces_sha256=H(f),actual_held_nodes=held,actors=params));out.write_bytes(d);q=dict(scope='Exact V247 compact source all50 actual branchlets, original node IDs/tilt and35 original physical held rows preserved. Entire source bytes and full actual wood/face bytes reconstructed unchanged; no new physical/native/art claim.',actual_original_source_sha256=H(D),actual_original_source_bytes=len(D),actual_compact_source_sha256=H(d),actual_compact_source_bytes=len(d),actual_reconstructed_source_sha256=H(rebuilt),actual_reconstructed_wood_sha256=H(w),actual_reconstructed_faces_sha256=H(f),actual_exact_branchlets=50,actual_original_held_nodes=35);proof.write_bytes(raw(q));print(json.dumps(q,indent=2))
 else:out.mkdir(exist_ok=False);(out/'maple-actual-interstitial-secondary-renewal-v247-source.json').write_bytes(rebuilt);(out/'maple-v247-wood.f64').write_bytes(w);(out/'maple-v247-wood-faces.json').write_bytes(f);proof.write_bytes(raw(dict(actual_reconstructed_source_sha256=H(rebuilt),actual_reconstructed_wood_sha256=H(w),actual_reconstructed_faces_sha256=H(f))))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('compact','reconstruct'));[p.add_argument(k,type=Path)for k in ('src','original','prior','data','out','proof')];a=p.parse_args();main(a.mode,a.src,a.original,a.prior,a.data,a.out,a.proof)
