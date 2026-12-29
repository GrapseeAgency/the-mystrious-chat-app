"""Distinct natural free-margin torn outer rind at real V761 localized
curvature fold. Original 1001875 actual substrate remains whole; prior V757/
V758/761 thick-shell incomplete candidates remain held. New irregular tear
boundary follows actual folded source region, full local physical checks.
No native/global acceptance."""
import argparse,collections,hashlib,json,sys,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(detail,priorfiles,out):
 R=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');p=R/'audit_v702_current_actual_three_lip_host_adjacent.py';assert H(p.read_bytes())=='41d548b07e5e68b0981b861314fbd9f434f090557fbf407635bba6f8e6fef3d6';s=p.read_text();ns={'__file__':str(p)};exec(compile(s[:s.index('for id in chosen:')],str(p),'exec'),ns)
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits
 host=mesh(ns['bole'],[tuple(f)for f in ns['B']['faces']]);old={int(i):mesh(v,[tuple(f)for f in F])for i,(_,v,F)in ns['active'].items()};hashes=['08a5d1706f76b6216f738875c0bc7201875248d721794bbd9ef92410dfe6339f','020a99fdac15434fbf5b5f0843bf7af51b857ecb34203b60860ae768b21b8989','afff9868afd8bb017c38f98efc5a3fb77b9135d8f49a0f97c8eb73b3154d9ecd','443610c3da1fbeab3bca2fa53d8904ddd5365705486e0acd6655e1f720b16ffb','2dbdc8498109917556051ea9fdfa2a7e77673984df741d935329b8ca6acbac1d'];assert len(old)==50
 for p,h in zip(priorfiles,hashes):
  b=p.read_bytes();assert H(b)==h
  for r in json.loads(b):
   key='actual_faces' if h==hashes[-1]else 'faces';assert key in r;old[r['id']]=mesh(np.asarray(r['actual_vertices'],'f8'),[tuple(f)for f in r[key]])
 assert len(old)==69;d=detail.read_bytes();assert H(d)=='8df027106208dc80d26b353a9fe85554c29896bb8995da980fcbae35b47c01bc';D=json.loads(d);assert D['id']==1001875 and len(D['actual_exact_held_pairs'])==2 and all(len(x['pairs'])==24 for x in D['actual_exact_held_pairs']);V=np.asarray(D['actual_vertices'],'f8');F=np.asarray(D['actual_faces'],'i4');h=len(V)//2;row=np.asarray(D['actual_source_chart_row'],'f8');col=np.asarray(D['actual_source_chart_col'],'f8');assert H(V.astype('<f8').tobytes())==D['actual_candidate_geometry_sha256'];ranges=[]
 for x in D['actual_exact_held_pairs'][0]['pairs']:
  a=np.asarray(x['source_rows']).ravel();b=np.asarray(x['source_cols']).ravel();ranges.append([float(a.min()),float(a.max()),float(b.min()),float(b.max())])
 lo=min(x[0]for x in ranges);hi=max(x[1]for x in ranges);colmin=min(x[2]for x in ranges);assert lo>0 and hi<16 and colmin>0
 # The free margin naturally fractures through the existing sharply folded
 # tissue, leaving a broad attached rind with a localized irregular notch.
 # The actual source substrate is not trimmed, only the new distinct outer
 # flake. No incomplete large-sheet geometry is called complete.
 center=(lo+hi)*.5;radius=(hi-lo)*.5+.8;boundary=6-(6-colmin+1.)*np.exp(-((row-center)/radius)**4);keep=col<=boundary;top=F[np.all(F>=h,axis=1)]-h;top=top[np.all(keep[top],axis=1)];used=np.unique(top);inv=np.full(h,-1,'i4');inv[used]=np.arange(len(used));top=inv[top];N=len(used);W=np.concatenate((V[used],V[h+used]));edge=collections.defaultdict(list)
 for a,b,c in top:
  for x,y in ((a,b),(b,c),(c,a)):edge[tuple(sorted((int(x),int(y))))].append((int(x),int(y)))
 rim=[q[0]for q in edge.values()if len(q)==1];faces=[tuple(int(k)for k in f[::-1])for f in top]+[tuple(int(k+N)for k in f)for f in top]+[z for a,b in rim for z in ((a,b,b+N),(a,b+N,a+N))];E=collections.Counter(tuple(sorted((a,b)))for f in faces for a,b in zip(f,f[1:]+f[:1]));assert set(E.values())=={2}and len(W)-len(E)+len(faces)==2;di=collections.Counter((a,b)for f in faces for a,b in zip(f,f[1:]+f[:1]));assert all(di[a,b]==di[b,a]for a,b in E);m=mesh(W,faces);tests=0
 def hit(a,b,root=False,self_=False):
  n=0;h=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y)
   if self_:k=u<v;u=u[k];v=v[k]
   if self_ or root:k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k]
   n+=len(u)
   if len(u):
    z=tri_hits(X['T'][u],Y['T'][v]);
    if np.any(z):h.append([d,int(z.sum())])
  return n,h
 n,wh=hit(m,host);tests+=n;n,sh=hit(m,m,self_=True);tests+=n;peers=[]
 for k,x in old.items():
  if np.any(x['hi']<m['lo'])or np.any(m['hi']<x['lo']):continue
  n,z=hit(m,x,root=k==1001875);tests+=n
  if z:peers.append([k,z])
 x=np.asarray(ns['active'][1001875][1],'f8');root=np.flatnonzero((col[used]<=1e-12));assert len(root)>0 and np.array_equal(W[:N][root],x[h:][used[root]]);out.mkdir(exist_ok=False);q=dict(scope='Distinct naturally torn free-margin new rind on literal existing full old1001875 physical sheet. Actual localized V761 fold ranges drove tear. Old original geometry and prior69 source papers entirely unchanged. Current local contacts only.',actual_prior_held_contact_detail_sha256=H(d),actual_source_orig_substrate_sha256=H(x.astype('<f8').tobytes()),actual_source_crease_ranges=[lo,hi,colmin],actual_retained_source_outer_vertices=len(used),actual_original_source_outer_vertices=h,actual_true_new_shell_root_shared_count=len(root),actual_physical_host_hits=wh,actual_physical_self_hits=sh,actual_physical_peer_hits=peers,actual_current_source_pass=not(wh or sh or peers),actual_narrow_candidates=tests,prior_global_hold_preserved=True)
 if q['actual_current_source_pass']:
  r=dict(id=4002000,actual_old_physical_substrate_id=1001875,actual_original_substrate_geometry_sha256=q['actual_source_orig_substrate_sha256'],actual_original_outer_vertex_count=h,actual_retained_substrate_outer_indices=used.tolist(),actual_root_shared_vertex_indices=root.tolist(),actual_root_exact_count=len(root),actual_lamina_thickness_m=.00018,actual_outer_normal_offset_m=np.sum((W[:N]-x[h:][used])*(x[h:][used]-x[:h][used])/np.linalg.norm(x[h:][used]-x[:h][used],axis=1,keepdims=True),axis=1).tolist(),actual_vertices=W.tolist(),actual_faces=faces);b=raw([r]);(out/'eucalyptus-actual-torn-outer-rind-v7621-source.json').write_bytes(b);q['actual_source_sha256']=H(b);q['actual_source_bytes']=len(b)
 (out/'eucalyptus-actual-torn-outer-rind-v7621-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('detail',type=Path);p.add_argument('priorfiles',nargs=5,type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.detail,a.priorfiles,a.out)
