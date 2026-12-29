"""Actual local old/new fine Acer spring physiology at same global date.
V225/V236 remaining held new pairs tested against contemporaneous real
neighbor body growth (original local day offsets), not a falsely full grown
old canopy. Exact mature donor/root preserved. Current local wood and old/new
physical neighbors checked; global earlier spring/continuous/native/art held."""
import argparse,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def smooth(x):x=np.clip(x,0,1);return float(x*x*(3-2*x))
def inv(f):
 a,b=0.,1.
 for _ in range(50):
  m=(a+b)*.5
  if smooth(m)<f:a=m
  else:b=m
 return(a+b)*.5

def shape(W,seat,f,stalk=.58):
 if f>=1:return W.copy()
 assert 0<f<1;P=W[:24].reshape(4,6,3);C=P.mean(1);tip=C[-1];axis=unit(tip-seat);h=(len(W)-24)//2;lam=W[24:24+h];btm=W[24+h:];assert len(lam)==len(btm)==h;n=unit((lam-btm).mean(0));u=unit(axis-n*(axis@n));side=unit(np.cross(n,u));M=np.stack((u,side,n),1);mid=((lam+btm)*.5-tip)@M;thick=((lam-btm)*.5)@M;growth=f;spread=f*(.55+.45*f);thickness=.5+.5*f;pet=seat+(C-seat)*(stalk+(1-stalk)*f);PP=pet[:,None,:]+(P-C[:,None,:])*(.55+.45*f);Q=mid*np.array([growth,spread,1.]);D=thick*thickness;fold=math.radians(28)*(1-f)**1.25;scale=max(1e-8,np.max(np.abs(Q[:,1]))*.22);angle=fold*np.tanh(Q[:,1]/scale);c=np.cos(angle);s=np.sin(angle)
 def rot(A):
  B=A.copy();B[:,1]=A[:,1]*c-A[:,2]*s;B[:,2]=A[:,1]*s+A[:,2]*c;return B
 Q=rot(Q);D=rot(D);top=pet[-1]+(Q+D)@M.T;btm=pet[-1]+(Q-D)@M.T;v=np.concatenate((PP.reshape(-1,3),top,btm));assert np.linalg.norm(v[:6].mean(0)-seat)<1e-6;return v

def main(prior,stage,snapshot,unfold,posture,samedate,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query,around;from spruce_actual_linked_needle_surface_r577 import tri_hits
 p=(prior/'maple-coherent-mature-payload-v208-proof.json').read_bytes();P=json.loads(p);assert H(p)=='899615ec14003e2ec8d36af33650b662e8e5b39e3a9d8925acf1f3386db29f40';b=(stage/'maple-actual-fine-axillary-branchlets-v210-source.json').read_bytes();assert H(b)=='d5992f9914ecf24e0201808e4ed0f16787d48123b13da9b9f6c692b4e0a8b14b';B={x['id']:x for x in json.loads(b)['actual_fine_branchlets']};V=np.fromfile(stage/'maple-v210-wood.f64','<f8').reshape(-1,3);F=[tuple(k)for k in json.loads((stage/'maple-v210-wood-faces.json').read_bytes())];owners=np.full(len(F),-1,'i4');nr=sum(len(x['actual_faces'])for x in B.values());owners[-nr:]=[x['id']for x in B.values()for _ in x['actual_faces']];wood=mesh(V,F)
 b=snapshot.read_bytes();assert H(b)=='9492a3357c940497b18442caef0d55d9d9823ac34dbe52adc01c1c4bfc5d03a7';D={r['id']:r for r in [json.loads(x)for x in b.splitlines()]};p0=json.loads((unfold/'maple-actual-fine-leaf-unfolding-v225-proof.json').read_bytes());q=(posture/'maple-actual-unfolding-paired-posture-v236-proof.json').read_bytes();R=json.loads(q);assert R['actual_admitted_pairs']==3;remaining=[tuple(x['ids'])for x in R['actual_held_pairs']];assert remaining==[(3418,3419),(3424,3425),(3470,3471)];prev=(samedate/'maple-actual-local-same-date-spring-v239-proof.json').read_bytes();PR=json.loads(prev);assert len(PR['actual_held_states'])==4 and {x['id']for x in PR['actual_held_states']}=={3419,3425};s=(posture/'maple-actual-unfolding-paired-posture-v236-source.json').read_bytes();assert H(s)==R['actual_source_sha256'];amp={r['id']:r['actual_common_amplitude_deg']for r in json.loads(s)}
 rec=json.loads((prior/'leaf-actor-records.json').read_bytes());LP=np.fromfile(prior/'leaf-vertices.f32','<f4').reshape(-1,3);LI=np.fromfile(prior/'leaf-loops.i32','<i4');LS=np.fromfile(prior/'leaf-polygon-start.i32','<i4');LT=np.fromfile(prior/'leaf-polygon-total.i32','<i4');leaf=[];lo=[];hi=[];start=0
 for r in rec:
  i,n=r['first_vertex'],r['vertices'];v=LP[i:i+n].astype('f8');f=tuple(tuple(int(k)-i for k in LI[j:j+m])for j,m in zip(LS[start:start+r['faces']],LT[start:start+r['faces']]));leaf.append((v,f));lo.append(v.min(0));hi.append(v.max(0));start+=r['faces']
 assert len(leaf)==3414;lo=np.asarray(lo);hi=np.asarray(hi);out.mkdir(exist_ok=False);rows=[];held=[];tests=0
 def hit(a,b,own=None):
  n=0;h=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y)
   if own is not None:k=~((owners[Y['face'][v]]==own)&np.isin(X['face'][u],list(range(12))+[36,38,40,42]));u=u[k];v=v[k]
   n+=len(u)
   if len(u):
    z=tri_hits(X['T'][u],Y['T'][v]);
    if np.any(z):h.append([d,int(z.sum())])
  return n,h
 def newpose(r,day):
  f=smooth((day+r['source_day_offset']-78)/36);seat=np.asarray(r['actual_source_root']);assert np.array_equal(V[r['actual_host_vertex']],seat);twig=np.asarray(B[r['actual_host_branchlet']]['actual_vertices'],'f8')[4:].reshape(-1,8,3);C=twig.mean(1);j=r['actual_source_node_row'];rad=float(np.linalg.norm(twig[j]-C[j],axis=1).mean());stalk=.72 if rad<.0004 else .58
  if f<=.002:return None,f
  v=shape(np.asarray(r['vertices'],'f8'),seat,f,stalk)
  if r['id']in amp:
   axis=unit(C[j+1]-C[j-1]);v=seat+(v-seat)@around(axis,math.radians(amp[r['id']]*math.sin(math.pi*f))).T
  return v,f
 for id in (3419,3425):
  ref=D[(id-3414)//2*2+3414];r=D[id];twig=np.asarray(B[r['actual_host_branchlet']]['actual_vertices'],'f8')[4:].reshape(-1,8,3);C=twig.mean(1);j=r['actual_source_node_row'];a=unit(C[j+1]-C[j-1]);rad=unit(twig[j,r['actual_opposed_side']]-C[j]);pitch_axis=unit(np.cross(rad,a));seat=np.asarray(r['actual_source_root']);attempts=[];prepared=[]
  # Same source day and actual neighbor positions as prior V242, computed
  # once then only the held actor's rooted spring path varies naturally.
  for f0 in (.25,.5,.75):
   day=78+36*inv(f0)-ref['source_day_offset'];new={};fractions={}
   for k,q in D.items():
    w,f=newpose(q,day);fractions[k]=f
    if w is not None:new[k]=mesh(w,[tuple(z)for z in q['faces']])
   assert id in new;original=new[id]['vertices'];oldcache={};m=new[id];
   for k in np.flatnonzero(np.all(hi>=m['lo']-.20,axis=1)&np.all(lo<=m['hi']+.20,axis=1)):
    k=int(k);z=rec[k];ff=smooth((day+z['source_day_offset']-78)/36)
    if ff<=.002:continue
    v,F0=leaf[k];root=V[z['actual_host_vertex']];w=shape(v,root,ff);oldcache[k]=(mesh(w,F0),ff)
   prepared.append((f0,day,original,new,oldcache,fractions))
  good=None
  for amp0 in (18.,-18.,36.,-36.,54.,-54.,68.,-68.):
   result=[];failure=[]
   for f0,day,W,new,oldcache,fractions in prepared:
    f=fractions[id];angle=amp0*math.sin(math.pi*f);v=seat+(W-seat)@around(pitch_axis,math.radians(angle)).T;direction=unit(v[:24].reshape(4,6,3)[-1].mean(0)-seat)
    if direction@rad<.20:failure=[f0,'physical_root_outward_posture'];break
    m=mesh(v,[tuple(x)for x in r['faces']]);n,h=hit(m,wood,r['actual_host_branchlet']);tests+=n;bad=[]
    for k,(x,ff)in oldcache.items():
     if np.any(x['hi']<m['lo'])or np.any(m['hi']<x['lo']):continue
     n,z=hit(m,x);tests+=n
     if z:bad.append(['actual_same_date_old_leaf',k,ff,z])
    for k,x in new.items():
     if k==id or np.any(x['hi']<m['lo'])or np.any(m['hi']<x['lo']):continue
     n,z=hit(m,x);tests+=n
     if z:bad.append(['actual_same_date_new_leaf',k,fractions[k],z])
    if h or bad:failure=[f0,h,bad];break
    result.append(dict(id=id,actual_reference_fraction=f0,actual_global_day=day,actual_own_local_open_fraction=f,actual_rooted_pitch_amplitude_deg=amp0,actual_current_pitch_deg=angle,actual_current_world_geometry_sha256=H(v.astype('<f8').tobytes()),actual_current_world_vertices=v.tolist(),actual_same_date_older_source_neighbor_count=len(oldcache)))
   if not failure:good=(amp0,result);break
   attempts.append([amp0,failure])
  if good is None:held.append(dict(id=id,actual_attempts=attempts));continue
  amp0,newrows=good;rows.extend(newrows);print(id,'actual rooted spring pitch pass',amp0,'narrow',tests,flush=True)
 d=raw(rows);(out/'maple-actual-local-same-date-spring-v2421-source.json').write_bytes(d);q0=dict(scope='Actual V239 remaining two fine leaf actors, distinct naturally asymmetric rooted spring pitch at same global date, old/new source neighbor phenology concurrent and unchanged, actual wood/old/new local contacts checked. Full mature endpoint unchanged; prior holds retained. No global/native/art claim.',actual_prior_V236_proof_sha256=H((posture/'maple-actual-unfolding-paired-posture-v236-proof.json').read_bytes()),actual_prior_V239_proof_sha256=H(prev),actual_candidate_residual_actors=2,actual_source_state_count=len(rows),actual_held_states=held,actual_narrow_candidates=tests,actual_source_sha256=H(d),actual_source_bytes=len(d),prior_global_hold_preserved=True);(out/'maple-actual-local-same-date-spring-v2421-proof.json').write_bytes(raw(q0));print(json.dumps(q0,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('prior','stage','snapshot','unfold','posture','samedate','out')];a=p.parse_args();main(a.prior,a.stage,a.snapshot,a.unfold,a.posture,a.samedate,a.out)
