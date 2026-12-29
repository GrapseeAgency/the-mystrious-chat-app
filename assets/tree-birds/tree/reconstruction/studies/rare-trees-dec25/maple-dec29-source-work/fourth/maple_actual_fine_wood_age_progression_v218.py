"""Actual V210 fine axillary wood age progression on exact V2091/V2141
current original host faces. Real bilinear root aperture and changing closed
physical shoot prefixes, source age sampled local contacts; no global/native.
"""
import argparse,collections,hashlib,json,sys,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def sm(x):x=np.clip(x,0,1);return float(x*x*(3-2*x))
def main(src,original,base,corrected,fine,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(src),str(root/'third'),str(root)];from maple_source_live_closed_growth_front_v14 import lookup;from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits
 b=(original/'source-geometry-plan.json').read_bytes();assert H(b)=='0276669d57928cf05ebc0fc6b4f698134f93b3a51d3a5d4ef78de6390a31d48b';D=json.loads(b);L=lookup(D);p=(fine/'maple-actual-fine-axillary-branchlets-v210-proof.json').read_bytes();P=json.loads(p);d=(fine/'maple-actual-fine-axillary-branchlets-v210-source.json').read_bytes();assert H(d)==P['actual_new_source_sha256']and P['actual_admitted_fine_branchlets']==380;rows=json.loads(d)['actual_fine_branchlets'];assert len(rows)==380
 m=(fine/'maple-v210-wood.f64').read_bytes();f=(fine/'maple-v210-wood-faces.json').read_bytes();assert H(m)==P['actual_new_wood_sha256']and H(f)==P['actual_new_faces_sha256'];M=np.frombuffer(m,'<f8').reshape(-1,3);MF=[tuple(k)for k in json.loads(f)]
 def current_shape(r,V,age):
  host=r['host'];station=r['actual_source_node'];side=r['actual_new_axil_side'];ids=[L[host][station,side%8],L[host][station,(side+1)%8],L[host][station+1,(side+1)%8],L[host][station+1,side%8]];oldids=r['actual_shared_parent_original_corner_ids'];old=np.asarray(r['actual_vertices'],'f8');O=V[oldids];C=V[ids];uv=r['actual_source_aperture_uv'];(u0,v0),(u1,v1)=uv
  def xy(u,v):return C[0]*(1-u)*(1-v)+C[1]*u*(1-v)+C[2]*u*v+C[3]*(1-u)*v
  B=np.asarray([xy(u0,v0),xy(u1,v0),xy(u1,v1),xy(u0,v1)])[ [ids.index(x)for x in oldids] ];root=np.asarray([x for i,b in enumerate(B)for x in (b,(b+B[(i+1)%4])*.5)]);rr=old[4:].reshape(-1,8,3);c0=rr[0].mean(0);c=root.mean(0);X=rr[0]-c0;Y=root-c;U,s,T=np.linalg.svd(X.T@Y);R=T.T@U.T
  if np.linalg.det(R)<0:T[-1]*=-1;R=T.T@U.T
  assert np.linalg.det(R)>.999999;scale=np.linalg.norm(Y)/np.linalg.norm(X);err=Y-X@R.T;Z=[root.copy()];oc=rr.mean(1);gain=max(.12,scale*(.45+.55*sm((age-r['actual_birth_age'])/2.)))
  for j,a in enumerate(rr[1:],1):
   z=c+(oc[j]-c0)@R.T+(a-oc[j])@R.T*gain
   if j<=3:z+=err*(1-sm(j/4.))
   Z.append(z)
  Z=np.asarray(Z);u=sm((age-r['actual_birth_age'])/.24)*(len(Z)-1);k=min(len(Z)-1,int(u));frac=u-k;active=Z[:k+1].copy()
  if frac>1e-12 and k<len(Z)-1:active=np.concatenate((active,(Z[k]*(1-frac)+Z[k+1]*frac)[None,:,:]),axis=0)
  if age==27.5:assert np.array_equal(O,old[:4]);active=rr.copy()
  W=np.concatenate((O,active.reshape(-1,3)));nf=[(i,(i+1)%4,4+(2*i+2)%8,4+(2*i+1)%8,4+2*i)for i in range(4)];nf.extend((4+8*j+k,4+8*j+(k+1)%8,4+8*(j+1)+(k+1)%8,4+8*(j+1)+k)for j in range(len(active)-1)for k in range(8));nf.append(tuple(range(4+8*(len(active)-1),4+8*len(active))));return W,nf,len(active)
 def hit(a,b,skip=None,self_=False):
  n=0;h=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y)
   if skip is not None:k=Y['face'][v]!=skip;u=u[k];v=v[k]
   if self_:k=u<v;u=u[k];v=v[k]
   k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k];n+=len(u)
   if len(u):
    z=tri_hits(X['T'][u],Y['T'][v]);
    if np.any(z):h.append([d,int(z.sum())])
  return n,h
 out.mkdir(exist_ok=False);reports=[]
 for age in (2.8,8.,12.,17.,23.,27.5):
  if age==12:
   rr=json.loads((corrected/'maple-actual-early-pair-phototropic-v2141-proof.json').read_bytes());assert rr['actual_candidate_pass'];w=(corrected/'maple-v2141-age12-wood.f64').read_bytes();f=(corrected/'maple-v2141-age12-faces.json').read_bytes();assert H(w)==rr['actual_source_wood_sha256']and H(f)==rr['actual_source_faces_sha256']
  else:
   rr=json.loads((base/f'age-{age}-receipt.json').read_bytes());w=(base/f'age-{age}-wood.f64').read_bytes();f=(base/f'age-{age}-faces.json').read_bytes();assert H(w)==rr['actual_stage_wood_sha256']and H(f)==rr['actual_stage_faces_sha256']
  V=np.frombuffer(w,'<f8').reshape(-1,3);F=[tuple(k)for k in json.loads(f)];by={frozenset(k):i for i,k in enumerate(F)};old=mesh(V,F);active=[];hold=[];used=set();tests=0
  for i in range(0,len(rows),2):
   pair=rows[i:i+2];assert pair[0]['host']==pair[1]['host']and pair[0]['actual_source_node']==pair[1]['actual_source_node'];
   if age<=max(x['actual_birth_age']for x in pair):continue
   result=[];reason=[]
   for r in pair:
    face=by.get(frozenset(r['actual_shared_parent_original_corner_ids']));
    if face is None or face in used:reason=['parent_physical_face_not_current',r['id']];break
    W,nf,nr=current_shape(r,V,age)
    if nr<2:reason=['current_shoot_not_yet_grown',r['id']];break
    if age!=27.5:
     mm=mesh(W,nf);n,h=hit(mm,old,face);tests+=n;n,h2=hit(mm,mm,self_=True);tests+=n
     if h or h2:reason=['old_wood_or_self',r['id'],h,h2];break
     for z in active:
      x=z['mesh'];
      if np.any(x['hi']<mm['lo'])or np.any(mm['hi']<x['lo']):continue
      n,k=hit(mm,x);tests+=n
      if k:reason=['new_current_peer',r['id'],z['id'],k];break
     if reason:break
    else:mm=None
    result.append(dict(id=r['id'],row=r,face=face,vertices=W,faces=nf,mesh=mm,actual_current_ring_count=nr))
   if len(result)==2 and age!=27.5:
    n,h=hit(result[0]['mesh'],result[1]['mesh']);tests+=n
    if h:reason=['opposed_current_peer',h];result=[]
   if reason or len(result)!=2:hold.append(dict(ids=[x['id']for x in pair],reason=reason));continue
   for z in result:active.append(z);used.add(z['face'])
   if tests>15_000_000:raise RuntimeError('V218 actual local source narrow cap held')
  Vs=V.tolist();Fs=[k for i,k in enumerate(F)if i not in used];rpt=[]
  for z in active:
   X=z['vertices'];r=z['row'];ids=r['actual_shared_parent_original_corner_ids']+list(range(len(Vs),len(Vs)+len(X)-4));Vs.extend(X[4:].tolist());Fs.extend(tuple(ids[j]for j in k)for k in z['faces']);rpt.append(dict(id=z['id'],actual_source_birth_age=r['actual_birth_age'],actual_current_ring_count=z['actual_current_ring_count'],actual_geometry_sha256=H(X.astype('<f8').tobytes()),actual_real_current_root_face=ids[:4]))
  vv=np.asarray(Vs,'f8');assert np.array_equal(vv[:len(V)],V);ed=collections.Counter(tuple(sorted((a,b)))for k in Fs for a,b in zip(k,k[1:]+k[:1]));assert set(ed.values())=={2};di=collections.Counter((a,b)for k in Fs for a,b in zip(k,k[1:]+k[:1]));assert all(di[a,b]==di[b,a]for a,b in ed)
  if age==27.5:assert len(active)==380 and not hold and np.array_equal(vv,M)and set(Fs)==set(MF)
  vb=vv.astype('<f8').tobytes();fb=raw(Fs);(out/f'age-{age}-fine-wood.f64').write_bytes(vb);(out/f'age-{age}-fine-wood-faces.json').write_bytes(fb);q=dict(age=age,actual_active_fine_branchlets=len(active),actual_held_groups=hold,actual_source_current_branchlets=rpt,actual_narrow_candidates=tests,actual_closed_oriented=True,actual_original_age_geometry_exact=True,actual_current_vertices=len(vv),actual_current_faces=len(Fs),actual_source_wood_sha256=H(vb),actual_source_faces_sha256=H(fb),actual_mature_V210_geometry_exact=age==27.5);(out/f'age-{age}-receipt.json').write_bytes(raw(q));reports.append(q);print(age,len(active),'held',len(hold),'narrow',tests,flush=True)
 q=dict(scope='Actual V210 real fine opposite twig architecture at six sampled physical source ages, original exact V2091/V2141 current wood and literal parent face preserved; mature original source exact. New local wood-only check; all foliage/wind/global continuous/native/art held.',actual_V210_source_sha256=H(d),actual_source_age_reports=reports,actual_mature_V210_exact=True,prior_global_hold_preserved=True);(out/'maple-actual-fine-wood-age-progression-v218-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_source_age_reports'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('src','original','base','corrected','fine','out')];a=p.parse_args();main(a.src,a.original,a.base,a.corrected,a.fine,a.out)
