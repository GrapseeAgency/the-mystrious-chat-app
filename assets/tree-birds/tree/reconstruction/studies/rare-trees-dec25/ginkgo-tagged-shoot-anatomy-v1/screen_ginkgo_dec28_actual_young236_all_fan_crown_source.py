"""One actual recovered Ginkgo .236 summer rest screen, existing 16 prior
radial-rest candidate transforms. Every active original leaf and both
source triangulations. No full-date or native launch."""
import argparse,json,sys
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'paired-cambial-branch-emergence-v1'))
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import triangulate,valid,idx,broad,hit_pairs,euler
from derive_sweetgum_dec28_targeted_actual_radial_rest_correction import peer_contacts
D=Path(__file__).resolve().parent
BASE='def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'
KEY='b9c06678c79266de182119521f91cfb738feb783ce64b1cdae55eeb590d2e9d0'
ROOT_PROOF='8f996edfd190ca4344583b3df9678bbf79a34baa83e2796210f3827f53a9e539'
SPIN='a19d5a81b2f3e7ddb8a9746eef7cea99d2f512ebb8d400e1f0d7044edcfd0123'
MIN3='5ba0035291733ff455e9b44820d86dc8e49d7a2172835fe16c204ddae4e9e8ae'
STOCK=ROOT/'autumn-gold-ginkgo-v51-cambial-crown'
def sha(p):
 import hashlib
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def smooth(x):
 t=np.clip(x,0,1);return t*t*(3-2*t)
def leafgeom(row,V,scale,M,lamina,diag):
 v,f,r=lamina('ginkgo',row['variant']);vv=np.asarray(v,float)*scale@M.T+V[row['host']]
 S,F=triangulate(f,range(len(f)),diag);S,F,T=valid(vv,S,F)
 return {'t':T,'f':F,'role':np.asarray(r)[F],'seat':V[row['host']].astype(float),'host':row['host'],'row':row}
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','key','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();mf=a.cache/'Reconstructed-Cambial-Source-Cache.json';need(not a.out.exists()and sha(mf)==BASE and sha(a.key)==KEY and sha(ROOT/'ginkgo-visible-root-taper-v4/Ginkgo-Dec28-Actual-Young236-Rounded-Root-Shoulder-Local-Clearance.json')==ROOT_PROOF,'exact actual root source')
 j=json.loads(mf.read_bytes())
 def read(n,t=None):
  p=a.cache/n;need(sha(p)==j['members'][n]['sha256'],'exact cache member');return np.fromfile(p,dtype=t)if t else json.loads(p.read_bytes())
 p0=D/'Ginkgo-Dec28-Actual-Juvenile-Radial-Leaf-Display-Source-Candidate.json';p1=D/'Ginkgo-Dec28-Actual-Juvenile-Leaf-Minimal-3D-Rest-Source-Candidate.json';need(sha(p0)==SPIN and sha(p1)==MIN3 and sha(STOCK/'botanical_geometry.py')=='28a00283b473f557006f3e994c641035f9fd81fb9d8f79e711765611333d0dc4','exact prior source leaf rest and original fan donor')
 sys.path.insert(0,str(STOCK));from botanical_geometry import lamina;from botanical_presets import SPEC
 p0=json.loads(p0.read_bytes());p1=json.loads(p1.read_bytes());patch={}
 for q in p0['candidate_rows']:
  if q['candidate_spin']!=q['original_spin']:patch[q['index']]=[q['original_tilt'],q['original_roll'],q['candidate_spin']]
 for q in p1['new_3d_candidates']:patch[q['index']]=q['candidate_angles']
 need(len(patch)==16,'exact preserved prior source rest actors')
 V=np.fromfile(a.key,dtype='<f4').reshape(-1,3);o=read('Face-Offsets.i32le','<i4');f=read('Face-Indices.i32le','<i4');L,_=read('Original-Organ-Rows.json');c=SPEC['ginkgo'];born=[]
 for row in L:
  if row['age']>.236 and row['spur']!=-1:continue
  gate=1.-float(smooth((.236-.30)/.20))if row['spur']==-1 else float(smooth((.236-row['age'])/.071)*smooth((V[row['host'],2]-.055)/.120))
  bud=c['flush']+row['phase']*c['flush_spread'];weight=row['scale']*gate*float(smooth((.5-bud)/.068))
  if weight>.018:born.append((row,weight))
 lo=np.minimum.reduceat(V[f],o[:-1],axis=0);hi=np.maximum.reduceat(V[f],o[:-1],axis=0);ids=np.flatnonzero(np.sum(hi-lo>1e-9,axis=1)>=2);faces={i:f[o[i]:o[i+1]]for i in ids}
 rows=[]
 for diag in (0,1):
  S,F=triangulate([faces[i]for i in ids],ids,diag);S,F,T=valid(V,S,F);r={'diag':diag,'actual_active_wood_triangles':len(T)}
  for mode in ('old','preserved_prior_patch'):
   actors={};hwood={};hpeer={};exempt=0
   for row,w in born:
    ang=patch.get(row['index'],[row['tilt'],row['roll'],row['spin']]) if mode!='old' else [row['tilt'],row['roll'],row['spin']]
    x=leafgeom(row,V,w,euler(*ang),lamina,diag);actors[row['index']]=x;t=x['t'];l=t.min((0,1));h=t.max((0,1));mask=np.all((T.min(1)<=h+1e-9)&(T.max(1)>=l-1e-9),axis=1);T0=T[mask];F0=F[mask];pp=broad(t,T0,idx(T0)) if len(T0)else np.empty((0,2),np.int32)
    hits,e=hit_pairs(t,T0,pp,prox=x['seat'],faceA=x['f'],faceB=F0,roleA=x['role'],host=x['host'],woodfaces=faces);exempt+=e
    if hits:hwood[row['index']]=sorted(hits)
   ids0=sorted(actors)
   for i,id in enumerate(ids0):
    for other in ids0[i+1:]:
     h=peer_contacts(actors[id],actors[other])
     if h:hpeer[f'{id}:{other}']=sorted(h)
   r[mode]={'active_leaf_ids':ids0,'actual_wood_held_actors':hwood,'actual_peer_held_pairs':hpeer,'own_proximal_2mm_hits':exempt}
  rows.append(r)
  print(diag,len(born),len(r['old']['actual_wood_held_actors']),len(r['preserved_prior_patch']['actual_wood_held_actors']),len(r['old']['actual_peer_held_pairs']),len(r['preserved_prior_patch']['actual_peer_held_pairs']),flush=True)
 held=any(r['preserved_prior_patch']['actual_wood_held_actors'] or r['preserved_prior_patch']['actual_peer_held_pairs'] for r in rows)
 j={'schema':'anuxeve.ginkgo.dec28.actual_young236_fan_crown_physical_source_screen','actual_root_source_key_sha256':KEY,'preserved_prior_spin_sha256':SPIN,'preserved_prior_3d_sha256':MIN3,'actual_source_visible_actor_rows':[{**r,'display_weight':w}for r,w in born],'actual_source_candidate_angle_patch':patch,'both_diagonal_rows':rows,'held':bool(held),'scope':'Static summer .236 only, all exact original active fan leaf donors including nursery morphology. Strict contacts with actual recovered source wood and every overlapping leaf; no native, wind, continuous or optic.'}
 with a.out.open('x')as f:json.dump(j,f,indent=2,sort_keys=True);f.write('\n')
 print(sha(a.out),held,flush=True)
if __name__=='__main__':main()
