"""Actual V2091 held age12 opposite branchlet group1110/1111. Direct
readback of existing exact current age12 wood; unchanged living aperture and
mature endpoints. Distinct local developmental steering around actual host
axis; model, not field measurement or continuous lifecycle claim.
"""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
def sm(x):x=np.clip(x,0,1);return float(x*x*(3-2*x))
def main(original,stage1,stage2,old,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(Path(__file__).resolve().parent),str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query,around;from spruce_actual_linked_needle_surface_r577 import tri_hits
 from maple_actual_layered_wood_growth_v2091 import ring_faces
 p=(old/'age-12.0-receipt.json').read_bytes();q=json.loads(p);assert q['actual_held_new_branch_groups']==[{'reason':['current_old_wood',1110,[[0,11],[1,11]]],'source_group':[1110,1111]}];w=(old/'age-12.0-wood.f64').read_bytes();f=(old/'age-12.0-faces.json').read_bytes();assert H(w)==q['actual_stage_wood_sha256']and H(f)==q['actual_stage_faces_sha256'];V=np.frombuffer(w,'<f8').reshape(-1,3);F=[tuple(k)for k in json.loads(f)];face={frozenset(z):i for i,z in enumerate(F)};wood=mesh(V,F)
 d=(stage2/'maple-actual-polar-collared-opposed-branchlets-v2032-source.json').read_bytes();assert H(d)=='704be0187e72b70765a6ddec4aab7007fb744519d9e0fdfb7e5d5afe2150b9d9';R=[r for r in json.loads(d)['actual_branchlets']if r['id']in(1110,1111)];assert len(R)==2;oldF=[tuple(z)for z in json.loads((stage1/'maple-v203-wood-faces.json').read_bytes())];D=json.loads((original/'source-geometry-plan.json').read_bytes());A=D['axis_records'];tests=0
 def exact_pose(r):
  B=V[r['actual_shared_boundary_vertex_ids']];O=np.asarray(r['actual_rod_vertices'],'f8').reshape(-1,8,3);C0=O[0].mean(0);C=B.mean(0);X=O[0]-C0;Y=B-C;U,s,T=np.linalg.svd(X.T@Y);R=T.T@U.T
  if np.linalg.det(R)<0:T[-1]*=-1;R=T.T@U.T
  assert np.linalg.det(R)>.999999;err=B-(C+X@R.T);scale=np.linalg.norm(Y)/np.linalg.norm(X);gain=max(.10,scale*(.35+.65*sm((12-r['actual_birth_age'])/3)));oc=O.mean(1);Z=[B.copy()]
  for j,k in enumerate(O[1:],1):
   a=C+(oc[j]-C0)@R.T+(k-oc[j])@R.T*gain
   if j<=3:a+=err*(1-sm(j/4))
   Z.append(a)
  Z=np.asarray(Z);t=sm((12-r['actual_birth_age'])/.48);u=t*(len(Z)-1);k=min(len(Z)-1,int(u));d=u-k;P=Z[:k+1].copy()
  if d>1e-12 and k<len(Z)-1:P=np.concatenate((P,(Z[k]*(1-d)+Z[k+1]*d)[None,:,:]),axis=0)
  cells=[face[frozenset(oldF[j])]for j in r['actual_parent_cells_removed']];return P,cells
 def hit(a,b,skip=(),self_=False):
  n=0;h=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y)
   if skip:k=~np.isin(Y['face'][v],skip);u=u[k];v=v[k]
   if self_:k=u<v;u=u[k];v=v[k]
   k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k];n+=len(u)
   if len(u):
    z=tri_hits(X['T'][u],Y['T'][v]);
    if np.any(z):h.append([d,int(z.sum())])
  return n,h
 base=[exact_pose(r)for r in R];assert all(len(x)>2 for x,c in base);h0=A[R[0]['host']];rings=h0['mesh_rings'];root_axis=unit(V[rings[-1]].mean(0)-V[rings[-2]].mean(0));attempts=[];winner=None
 for angle in (0.,12.,-12.,24.,-24.,36.,-36.,48.,-48.):
  pair=[];fail=[]
  for r,(P,cells)in zip(R,base):
   C=P[0].mean(0);W=P.copy()
   for j in range(1,len(P)):
    a=math.radians(angle*sm(j/3.));W[j]=C+(P[j]-C)@around(root_axis,a).T
   W[0]=P[0];assert np.array_equal(W[0],V[r['actual_shared_boundary_vertex_ids']]);m=mesh(W.reshape(-1,3),ring_faces(len(W)));n,h=hit(m,wood,cells);tests+=n;n,h2=hit(m,m,self_=True);tests+=n
   if h or h2:fail=[r['id'],h,h2];break
   pair.append((r,W,cells,m))
  if len(pair)==2:
   n,z=hit(pair[0][3],pair[1][3]);tests+=n
   if not z:winner=(angle,pair);break
   fail=['opposed',z]
  attempts.append([angle,fail])
 out.mkdir(exist_ok=False);q0=dict(scope='Actual V2091 age12 held opposite group current wood plus exact living socket. Local smoothly ramped common angular developmental steering; earlier held result retained. Same mature V2032 source unchanged. No future continuous/native/artist acceptance.',actual_prior_age12_receipt_sha256=H(p),actual_prior_held_group=[1110,1111],actual_attempts=attempts,actual_narrow_candidates=tests,actual_candidate_pass=winner is not None,prior_global_hold_preserved=True)
 if winner:
  angle,pair=winner;vertices=V.tolist();removed={j for _,_,cs,_ in pair for j in cs};faces=[f for j,f in enumerate(F)if j not in removed];rows=[]
  for r,W,c,m in pair:
   w=W.reshape(-1,3);ids=r['actual_shared_boundary_vertex_ids']+list(range(len(vertices),len(vertices)+len(w)-8));vertices.extend(w[8:].tolist());faces.extend(tuple(ids[j]for j in f)for f in ring_faces(len(W)));rows.append(dict(id=r['id'],actual_vertices=w.tolist(),actual_faces=ring_faces(len(W)),actual_removed_face_ids=c,actual_global_ids=ids))
  E=collections.Counter(tuple(sorted((a,b)))for f in faces for a,b in zip(f,f[1:]+f[:1]));assert set(E.values())=={2};ed=collections.Counter((a,b)for f in faces for a,b in zip(f,f[1:]+f[:1]));assert all(ed[a,b]==ed[b,a]for a,b in E);vb=np.asarray(vertices,'<f8').tobytes();fb=raw(faces);rb=raw(rows);assert vb[:len(V)*24]==V.astype('<f8').tobytes();(out/'maple-v2141-age12-wood.f64').write_bytes(vb);(out/'maple-v2141-age12-faces.json').write_bytes(fb);(out/'maple-v2141-age12-pair-source.json').write_bytes(rb);q0.update(actual_common_developmental_steering_deg=angle,actual_original_current_vertices_exact=True,actual_full_closed_oriented=True,actual_source_pair_sha256=H(rb),actual_source_wood_sha256=H(vb),actual_source_faces_sha256=H(fb))
 (out/'maple-actual-early-pair-phototropic-v2141-proof.json').write_bytes(raw(q0));print(json.dumps(q0,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('original','stage1','stage2','old','out')];a=p.parse_args();main(a.original,a.stage1,a.stage2,a.old,a.out)
