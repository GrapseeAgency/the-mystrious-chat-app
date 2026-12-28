"""Actual Ginkgo .236 targeted correction for 9 held wood actors plus one
existing peer endpoint. Preserve original Ginkgo fan donor, phyllotaxis,
host, growth weight and source clocks. Same real radial ring orientation
method, minimal rigid movement, no arbitrary foliage or native launch."""
import argparse,json,sys,math
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
D=Path(__file__).resolve().parent;ROOT=D.parent
sys.path.insert(0,str(ROOT/'paired-cambial-branch-emergence-v1'))
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import ring_basis,unit,rotate_between,angle,wood_contacts,peer_contacts
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,euler
from screen_ginkgo_dec28_actual_young236_all_fan_crown_source import leafgeom,sha,need,BASE,KEY,STOCK
HELD='f1ba79c2de1e84b759e169e273d0d5c0a23ad99abdcd3c53c940c30c87dafdf3'
TARGET=(0,3,6,7,8,9,59649,59650,59651,59652)
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';hp=D/'Ginkgo-Dec28-Actual-Young236-All-Fan-Crown-Physical-Source-Screen.json';need(not a.out.exists() and sha(mf)==BASE and sha(a.key)==KEY and sha(hp)==HELD and sha(STOCK/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','exact actual current held Ginkgo source')
 h=json.loads(hp.read_bytes());j=json.loads(mf.read_bytes());need(h['held'] and all(set(map(int,r['preserved_prior_patch']['actual_wood_held_actors']))|{59650}==set(TARGET)for r in h['both_diagonal_rows']),'only exact actual held wood and peer target IDs')
 def read(n,t=None):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'actual source member');return np.fromfile(p,dtype=t) if t else json.loads(p.read_bytes())
 sys.path.insert(0,str(STOCK));from botanical_geometry import lamina
 V=np.fromfile(a.key,dtype='<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');md=read('Source-Geometry-Metadata.json');dense=read('Dense-Vertex-Map.i32le','<i4');L,_=read('Original-Organ-Rows.json');rows={x['index']:x for x in h['actual_source_visible_actor_rows']};patch={int(k):v for k,v in h['actual_source_candidate_angle_patch'].items()}
 original_roster={r['index']:r for r in L if r['index']in rows};need(len(rows)==27 and all(all(rows[i][k]==r[k] for k in ('host','branch','age','phase','scale','variant','spur'))for i,r in original_roster.items()),'actual original 27 stable source actors exact')
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);faces={i:f[o[i]:o[i+1]]for i in ids};worlds=[];actors=[]
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag);S,F,T=valid(V,S,F);worlds.append((T,F));actors.append({i:leafgeom(r,V,r['display_weight'],euler(*patch.get(i,[r['tilt'],r['roll'],r['spin']])),lamina,diag) for i,r in rows.items()})
 banks={};meta={}
 for id in TARGET:
  r=rows[id];q=md['axes'][r['branch']];start=md['offset'][r['branch']];ring=dense[start:start+q['rings']*q['sides']].reshape(q['rings'],q['sides']);k0,j0,ax,rad,side=ring_basis(V,ring,r['host']);M=euler(*patch.get(id,[r['tilt'],r['roll'],r['spin']]));d0=M[:,1];tan=d0-np.dot(d0,rad)*rad;tan=unit(tan) if np.linalg.norm(tan)>1e-9 else ax
  dirs=[rad,unit(rad+.45*tan),unit(rad+.65*tan),unit(rad+.45*ax),unit(rad-.45*ax),unit(rad+.5*side),unit(rad-.5*side)]
  matrices=[M]+[rotate_between(d0,d)@M for d in dirs];matrices.extend([Rotation.from_rotvec(rad*math.radians(z)).as_matrix()@matrices[1] for z in (-24.,24.)]);bank=[]
  for k,Q in enumerate(matrices):
   gs=[];hs=[]
   for diag in (0,1):
    x=leafgeom(r,V,r['display_weight'],Q,lamina,diag);T,F=worlds[diag];l=x['t'].min((0,1));u=x['t'].max((0,1));mask=np.all((T.min(1)<=u+1e-9)&(T.max(1)>=l-1e-9),axis=1);hits,e=wood_contacts(x,T[mask],F[mask],faces) if np.any(mask) else (set(),0)
    gs.append(x);hs.append(hits)
   bank.append({'i':k,'M':Q,'gs':gs,'hs':hs,'radial_dot':float(np.dot(Q[:,1],rad)),'rigid_delta':angle(Q,M)})
  banks[id]=bank;meta[id]={'source_branch':r['branch'],'source_host':r['host'],'source_clock':r['age'],'phase':r['phase'],'source_scale':r['scale'],'display_weight':r['display_weight'],'actual_host_ring':k0,'actual_host_side':j0,'actual_radial':rad.tolist(),'prior_radial_dot':float(np.dot(d0,rad))}
  print(id,'old',[len(hh)for hh in bank[0]['hs']],'best outward',min(sum(len(hh)for hh in q['hs'])for q in bank[1:]),flush=True)
 chosen={id:min(banks[id][1:],key=lambda b:(sum(len(x)for x in b['hs']),b['rigid_delta']))for id in TARGET}
 def peers(id,b):
  h=[]
  for diag in (0,1):
   pp={}
   for other,y in actors[diag].items():
    if other==id:continue
    z=chosen[other]['gs'][diag] if other in chosen else y
    q=peer_contacts(b['gs'][diag],z)
    if q:pp[other]=sorted(q)
   h.append(pp)
  return h
 for id in TARGET:
  def objective(b):
   return sum(len(x)for x in b['hs']),sum(len(q)for x in peers(id,b)for q in x.values()),b['rigid_delta']
  chosen[id]=min(banks[id][1:],key=objective)
 results=[]
 for id in TARGET:
  b=chosen[id];x=meta[id];x.update({'id':id,'actual_selected_matrix':b['M'].tolist(),'actual_selected_euler':Rotation.from_matrix(b['M']).as_euler('xyz').tolist(),'actual_selected_radial_dot':b['radial_dot'],'rigid_delta_from_previous_degrees':b['rigid_delta'],'prior_actual_wood_pairs':[len(q)for q in banks[id][0]['hs']],'new_actual_wood_pairs':[sorted(q)for q in b['hs']],'new_actual_peer_pairs':peers(id,b)});results.append(x)
 held=any(any(x['new_actual_wood_pairs']) or any(x['new_actual_peer_pairs']) for x in results)
 # Prior full screen checked untouched 17 and all peers; only these 10 changed.
 # All other source actors preserve exact prior patch and prior physical proof.
 proof={'schema':'anuxeve.ginkgo.dec28.actual_young236_targeted_fan_radial_rest_source_candidate','actual_wood_key_sha256':KEY,'previous_actual_all27_held_proof_sha256':HELD,'actual_target_ids':list(TARGET),'actual_unchanged_actor_ids':sorted(set(rows)-set(TARGET)),'actual_rows':results,'held':held,'actual_all27_static_source_qualified':not held,'scope':'Exact prior all27 source screen; only 10 actual held actor endpoints changed, each rechecked versus all actual active wood and all 26 peers in both diagonals. Original donor, insertion, growth clock and scale fixed; no native or full-life acceptance.'}
 with a.out.open('x')as f:json.dump(proof,f,indent=2,sort_keys=True);f.write('\n')
 print(sha(a.out),held,flush=True)
if __name__=='__main__':main()
