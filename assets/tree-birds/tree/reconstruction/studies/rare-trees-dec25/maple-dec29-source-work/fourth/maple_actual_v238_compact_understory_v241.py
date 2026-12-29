"""Exact compact source of original V238 physical grass tufts. Literal actual
source terrain chart and original deterministic per-blade measured geometry
parameters. Preserve admitted blade IDs and held rows; source complete JSON
reconstructed byte-exact, no new physical/native/artist claim."""
import argparse,ast,hashlib,json,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(a):return a/max(1e-14,np.linalg.norm(a))
def main(mode,payload,source,out,proof):
 p=(payload/'maple-coherent-mature-payload-v231-proof.json').read_bytes();assert H(p)=='24732b3ffc91b67147414556448d6443766f0900b28982d29d574f096a064718';P=json.loads(p);b=(payload/'actual-terrain-vertices.f32').read_bytes();assert H(b)==P['source_files']['actual-terrain-vertices.f32']['sha256'];G=np.frombuffer(b,'<f4')[:161604*3].reshape(402,402,3).astype('f8');grid=G[0,:,0];path=Path(__file__).resolve().parent/'maple_actual_woodland_understory_v238.py';s=path.read_bytes();tree=ast.parse(s);fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='main');funs=[x for x in fn.body if isinstance(x,ast.FunctionDef)and x.name in ('terrain','blade')];assert len(funs)==2;ns=dict(globals(),G=G,grid=grid);exec(compile(ast.Module(body=funs,type_ignores=[]),str(path),'exec'),ns);blade=ns['blade'];d=source.read_bytes();A=json.loads(d)
 if mode=='compact':
  assert H(d)=='e7d6f0632a31e4275b437464700cd9d0a0ab13bd763fd83be31628048d9aa55a';rows=[]
  for r in A:rows.append(dict(id=r['id'],xy=r['actual_xy'],m=r['actual_moisture_model'],p=r['actual_patch_model'],admitted=[x['id']for x in r['actual_admitted_blades']],held=r['actual_held_blades'],line=H(raw(r))))
 else:rows=A['tufts'];assert A['actual_recipe_sha256']==H(s)
 rebuilt=[]
 for r in rows:
  a=dict(id=r['id'],actual_xy=r['xy'],actual_moisture_model=r['m'],actual_patch_model=r['p'],actual_admitted_blades=[blade(r['id'],i,np.asarray(r['xy']),r['m'])[2]for i in r['admitted']],actual_held_blades=r['held']);assert H(raw(a))==r['line'];rebuilt.append(a)
 q=raw(rebuilt);assert H(q)=='e7d6f0632a31e4275b437464700cd9d0a0ab13bd763fd83be31628048d9aa55a' and len(rebuilt)==228 and sum(len(x['actual_admitted_blades'])for x in rebuilt)==2112
 if mode=='compact':
  assert q==d;z=raw(dict(scope='Exact V238 actual physically qualified woodland source compact tuple parameters.',actual_recipe_sha256=H(s),actual_original_full_source_sha256=H(d),actual_original_full_source_bytes=len(d),tufts=rows));out.write_bytes(z);proof.write_bytes(raw(dict(scope='Exact V238 compact source all228 original tuft rows and2112 physical blade parameter records reconstructed byte-for-byte. Full older source retained local, no new native/art claim.',actual_original_source_sha256=H(d),actual_original_source_bytes=len(d),actual_compact_source_sha256=H(z),actual_compact_source_bytes=len(z),actual_reconstructed_source_sha256=H(q),actual_exact_tufts=228,actual_exact_blades=2112)));print(H(q),len(z))
 else:out.write_bytes(q);proof.write_bytes(raw(dict(actual_reconstructed_source_sha256=H(q),actual_reconstructed_source_bytes=len(q),actual_exact_tufts=228,actual_exact_blades=2112)));print(H(q))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('compact','reconstruct'));[p.add_argument(x,type=Path)for x in ('payload','source','out','proof')];a=p.parse_args();main(a.mode,a.payload,a.source,a.out,a.proof)
