"""Ground source material fields from actual grade, previous-year litter and
physical rooted sedge clusters. Modelled pore moisture/moss/organic cover,
not observed real specimen; exact geometry and previous source untouched."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(prior,grass,out):
 p=(prior/'maple-coherent-mature-payload-v2491-proof.json').read_bytes();assert H(p)=='786d5c9cf00bdebf1a2cea3d7dacb92b0ef1204ac6a9259cfca38a14bab120f9';P=json.loads(p)
 def ar(n,t):b=(prior/n).read_bytes();assert H(b)==P['source_files'][n]['sha256'];return np.frombuffer(b,t)
 V=ar('actual-terrain-vertices.f32','<f4').reshape(-1,3).astype('f8');L=ar('litter-vertices.f32','<f4').reshape(-1,3);x,y,z=V.T;xy=V[:,:2];g=grass.read_bytes();assert H(g)=='e7d6f0632a31e4275b437464700cd9d0a0ab13bd763fd83be31628048d9aa55a';G=json.loads(g);assert len(G)==228;gxy=np.asarray([r['actual_xy']for r in G]);gd,_=cKDTree(gxy).query(xy,k=1);ld,_=cKDTree(L[:,:2]).query(xy,k=1);_,idx=cKDTree(xy).query(xy,k=7);delta=V[idx[:,1:]]-V[:,None];slope=np.median(np.abs(delta[:,:,2])/np.maximum(1e-12,np.linalg.norm(delta[:,:,:2],axis=2)),axis=1)
 # Independent spatial frequencies use actual metric positions; actual shade
 # neighborhood, slope, low microtopography and rooted/litter distances.
 radial=np.linalg.norm(xy,axis=1);shade=np.exp(-(radial/2.6)**2);patch=.50+.21*np.sin(x*.72+y*.43)*np.cos(y*.67-x*.31)+.16*np.sin(x*1.91-y*1.47)+.09*np.sin(x*4.2+y*3.1)*np.cos(y*3.7-x*2.2);litter=np.exp(-(ld/.45)**2);sedge=np.exp(-(gd/.62)**2);wet=np.clip(.32+.24*patch+.17*shade+.16*sedge-.20*np.tanh(slope*3)-.08*np.tanh(z),0,1)
 organic=np.clip(.13+.31*patch+.30*litter+.16*shade+.08*sedge-.09*np.tanh(slope*3),0,1);moss=np.clip((wet-.30)*1.3+(.56-patch)*.24+.19*sedge-.12*np.tanh(slope*3)-.28*litter,0,1);mineral=np.clip(1-organic*.76-moss*.37,0,1)
 vals=np.stack((wet,organic,moss,mineral,np.clip(slope,0,1)),axis=1).astype('<f4');assert len(vals)==277092 and np.all(np.isfinite(vals))and np.min(vals)>=0 and np.max(vals)<=1
 out.mkdir(exist_ok=False);files={}
 for name,r in P['source_files'].items():b=(prior/name).read_bytes();assert H(b)==r['sha256'];(out/name).write_bytes(b);files[name]=r
 b=vals.tobytes();name='terrain-edaphic-fields.f32';(out/name).write_bytes(b);files[name]=dict(bytes=len(b),sha256=H(b));q=dict(P);q.update(scope='Exact V2491 physical tree and habitat plus new actual-coordinate ground edaphic material fields. Modelled moisture/humus/moss/mineral and slope based actual root vicinity, physically seated previous-year litter, sedge locations and real terrain source. No new geometric or artistic claim.',actual_prior_V2491_payload_sha256=H(p),actual_edaphic_grass_source_sha256=H(g),actual_edaphic_source_geometry_exact=True,actual_edaphic_fields=['moisture','organic_cover','moss_cover','mineral_exposure','slope'],actual_edaphic_count=len(vals),actual_edaphic_fields_sha256=H(b),actual_edaphic_quantiles=np.quantile(vals,[0,.1,.5,.9,1],axis=0).tolist(),source_files=files);(out/'maple-coherent-mature-payload-v254-proof.json').write_bytes(raw(q));print(q['actual_edaphic_quantiles'])
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('prior','grass','out')];a=p.parse_args();main(a.prior,a.grass,a.out)
