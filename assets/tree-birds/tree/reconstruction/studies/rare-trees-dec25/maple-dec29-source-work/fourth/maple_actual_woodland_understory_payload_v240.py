"""Exact V231 mature current source plus V238 physically qualified woodland
understudy blades. Reconstruct actual accepted blade shape from literal
source ground/tuft parameters; previous all wood/leaves/grade/litter exact.
No native, seasonal grass or art acceptance here."""
import argparse,ast,hashlib,json,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(a):return a/max(1e-14,np.linalg.norm(a))
def main(prior,grass,out):
 p=(prior/'maple-coherent-mature-payload-v231-proof.json').read_bytes();P=json.loads(p);assert H(p)=='24732b3ffc91b67147414556448d6443766f0900b28982d29d574f096a064718';d=(grass/'maple-actual-woodland-understory-v238-source.json').read_bytes();assert H(d)=='e7d6f0632a31e4275b437464700cd9d0a0ab13bd763fd83be31628048d9aa55a';q=(grass/'maple-actual-woodland-understory-v238-proof.json').read_bytes();Q=json.loads(q);assert Q['actual_admitted_blades']==2112 and Q['actual_admitted_tufts']==228;D=json.loads(d);G=np.fromfile(prior/'actual-terrain-vertices.f32','<f4')[:161604*3].reshape(402,402,3).astype('f8');grid=G[0,:,0];path=Path(__file__).resolve().parent/'maple_actual_woodland_understory_v238.py';src=path.read_text();tree=ast.parse(src);fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='main');funs=[x for x in fn.body if isinstance(x,ast.FunctionDef)and x.name in ('terrain','blade')];assert len(funs)==2;ns=dict(globals(),G=G,grid=grid);exec(compile(ast.Module(body=funs,type_ignores=[]),str(path),'exec'),ns);blade=ns['blade'];V=[];F=[];actor=[];height=[];moisture=[];variation=[];off=0;n=0;records=[]
 for r in D:
  xy=np.asarray(r['actual_xy']);m=r['actual_moisture_model'];k=r['id']
  for old in r['actual_admitted_blades']:
   v,f,desc=blade(k,old['id'],xy,m);assert raw(desc)==raw(old);V.append(v);F.extend(tuple(j+off for j in z)for z in f);actor.extend([n]*len(v));height.extend(np.repeat(np.linspace(0,1,8),4).tolist());moisture.extend([m]*len(v));variation.extend([.5+.5*math.sin(k*.39+old['id']*1.27)]*len(v));records.append(dict(id=n,actual_tuft_id=k,actual_source_blade_id=old['id'],actual_seat=old['actual_seat'],actual_geometry_sha256=H(v.astype('<f8').tobytes()+raw(f))));off+=len(v);n+=1
 assert n==2112;V=np.concatenate(V).astype('<f4');assert len(V)==len(actor)==len(height)==len(moisture)==len(variation);out.mkdir(exist_ok=False);files={}
 def put(name,b):f=out/name;f.write_bytes(b);assert H(f.read_bytes())==H(b);files[name]=dict(bytes=len(b),sha256=H(b))
 for name,r in P['source_files'].items():b=(prior/name).read_bytes();assert H(b)==r['sha256'];put(name,b)
 lt=np.asarray([len(k)for k in F],'<i4');ls=np.r_[0,np.cumsum(lt[:-1],dtype='i4')].astype('<i4');li=np.asarray([i for f in F for i in f],'<i4');assert int(lt.sum())==len(li)
 for name,b in [('grass-vertices.f32',V.tobytes()),('grass-loops.i32',li.tobytes()),('grass-polygon-start.i32',ls.tobytes()),('grass-polygon-total.i32',lt.tobytes()),('grass-actor.i32',np.asarray(actor,'<i4').tobytes()),('grass-height.f32',np.asarray(height,'<f4').tobytes()),('grass-moisture.f32',np.asarray(moisture,'<f4').tobytes()),('grass-variation.f32',np.asarray(variation,'<f4').tobytes()),('grass-actor-records.json',raw(records))]:put(name,b)
 q0=dict(P);q0.update(scope='Actual V240 exact V231 mature tree and continuous ground/litter, V238 physically rooted 2112 modeled sedge/grass blades in228 irregular tufts, reconstructed exact original source seat/shape parameters. Previous source arrays byte exact, no native/art/full lifecycle claim.',actual_prior_V231_payload_sha256=H(p),actual_prior_V238_source_sha256=H(d),actual_prior_V238_proof_sha256=H(q),actual_grass_tufts=228,actual_grass_blades=n,actual_grass_vertices=len(V),actual_grass_faces=len(F),actual_existing_all_V231_source_files_exact=True,actual_grass_source_parameters_all_exact=True,source_files=files);(out/'maple-coherent-mature-payload-v240-proof.json').write_bytes(raw(q0));print(json.dumps({k:q0[k]for k in ('actual_grass_tufts','actual_grass_blades','actual_grass_vertices','actual_grass_faces','actual_existing_all_V231_source_files_exact')},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('prior','grass','out')];a=p.parse_args();main(a.prior,a.grass,a.out)
