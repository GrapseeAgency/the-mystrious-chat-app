"""Exact compact V2831 source geometry replay. Only irreducible 12 physical
root fields saved; original IDs/clocks/tone/scale/rest axis positions and
current seasonal actor data reconstructed from exact existing source. Both
full original numeric byte arrays independently verified."""
import argparse,base64,hashlib,json,sys,zlib
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def replay(q,src,clock,season,donors):
 p=clock.read_bytes();assert H(p)=='847676ab53b28d229cd8529c190960624c1e6e0eaf1452799ede84ae11322d09';C=json.loads(p);assert all(H((src/k).read_bytes())==v for k,v in C['source_pins'].items());sys.path.insert(0,str(src));from architecture import build
 P=build('eucalyptus');assert H(json.dumps(P.ledger(),sort_keys=True,separators=(',',':')).encode())=='8093f2a2cb65aa96b3cd549bb6ef9c8687d618c7ddddc95d57a0491a4162f479';b=zlib.decompress(base64.b64decode(q['actual_physical_root_f64_zlib_base64']));assert H(b)==q['actual_physical_root_f64_sha256'];G=np.frombuffer(b,'<f8').reshape(2137,12);Z=[];W=[]
 L=donors.read_bytes();assert H(L)=='2f4e7bf2ec25d2a9e7d9915f76def603c9cbd71ccbbe30cb950d2d9c5fa0cd94';D=json.loads(L);B=season.read_bytes();assert H(B)==q['actual_V743_season_source_sha256'];S={(r['host'],r['index']):r for r in json.loads(B)if r['actual_original_age']==27.5 and r['local_weather_day']==203};leafspan=[np.asarray([np.max(np.linalg.norm(np.asarray(r['vertices'],'f8'),axis=1))for r in D['templates'][v]])for v in (0,1)]
 for r,t in zip(C['sites'],G):
  host=r['host'];idx=r['index'];var=r['variant'];b=P.axes[host];s=r['original'];xyz=np.asarray(P.xyz(host),'f8');Z.append([host,idx,var,*t,b.birth,s['scale'],s['birth'],s['retire'],s['tone'],*xyz])
  if (host,idx)not in S:continue
  thin=t[3:6];full=t[6:9];direction=t[9:12];g=.26+.74*np.clip((27.5-b.birth)/8,0,1);root=thin+(full-thin)*g;world=xyz+root;d=S[(host,idx)];bits=np.unpackbits(np.frombuffer(bytes.fromhex(d['new_leaf_active_bits']),'u1'),bitorder='little')[:1100].astype(bool);old=np.unpackbits(np.frombuffer(bytes.fromhex(d['old_leaf_active_bits']),'u1'),bitorder='little')[:90].astype(bool);maxspan=float(np.max(leafspan[var][bits]))*s['scale']if bits.any()else 0.;W.append([host,idx,var,*world,*direction,s['scale'],int(old.sum()),int(bits.sum()),d['older_full_terminal_generations'],d['current_terminal_generation'],d['current_terminal_extension_fraction'],maxspan])
 A=np.asarray(Z,'<f8').tobytes();B=np.asarray(W,'<f8').tobytes();assert H(A)==q['actual_full_root_f64_sha256']and H(B)==q['actual_current_rest_f64_sha256'];return A,B
def main(mode,inp,src,clock,season,donors,out):
 if mode=='pack':
  b=inp.read_bytes();assert H(b)=='7977f8d51bac8793ae9459876e599954dbd4bee12eb60fd6af8e0b2874c7b3a0';z=json.loads(b);a=zlib.decompress(base64.b64decode(z['actual_root_f64_zlib_base64']));c=zlib.decompress(base64.b64decode(z['actual_current_date_f64_zlib_base64']));A=np.frombuffer(a,'<f8').reshape(2137,23);G=np.ascontiguousarray(A[:,3:15]);p=dict(scope='True source host root geometry compact only, original IDs/times/rest positions/source active state reconstructed exactly from existing immutable source.',actual_full_root_f64_sha256=H(a),actual_current_rest_f64_sha256=H(c),actual_V2831_full_source_sha256=H(b),actual_V743_season_source_sha256=z['actual_prior_V743_source_sha256'],actual_geometry_schema=['ring','sector','axial_fraction','thin_x','thin_y','thin_z','full_x','full_y','full_z','dir_x','dir_y','dir_z'],actual_physical_root_f64_sha256=H(G.tobytes()),actual_physical_root_f64_zlib_base64=base64.b64encode(zlib.compress(G.tobytes(),9)).decode('ascii'));aa,bb=replay(p,src,clock,season,donors);assert aa==a and bb==c;out.write_bytes(raw(p));print(H(out.read_bytes()),len(out.read_bytes()))
 else:
  q=json.loads(inp.read_bytes());A,B=replay(q,src,clock,season,donors);out.mkdir(exist_ok=False);(out/'root.f64').write_bytes(A);(out/'current-rest.f64').write_bytes(B);print(H(A),H(B))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('mode',choices=('pack','replay'));[p.add_argument(x,type=Path)for x in ('inp','src','clock','season','donors','out')];a=p.parse_args();main(a.mode,a.inp,a.src,a.clock,a.season,a.donors,a.out)
