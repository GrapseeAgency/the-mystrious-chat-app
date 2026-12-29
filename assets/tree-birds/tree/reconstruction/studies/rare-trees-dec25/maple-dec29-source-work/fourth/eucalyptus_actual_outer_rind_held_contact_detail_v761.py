"""Actual V757 held largest old physical paper1001875. Curvature-adherent
outer rind: actual local radius/normal differential limits lift where folded,
keeps exact long root edge and previous 69 paper bodies. No source predicate
relaxation, native or artist claim."""
import argparse,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-15)
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def main(priorfiles,accepted,out):
 R=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');p=R/'audit_v702_current_actual_three_lip_host_adjacent.py';assert H(p.read_bytes())=='41d548b07e5e68b0981b861314fbd9f434f090557fbf407635bba6f8e6fef3d6';s=p.read_text();ns={'__file__':str(p)};exec(compile(s[:s.index('for id in chosen:')],str(p),'exec'),ns)
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits
 B=ns['B'];host=mesh(ns['bole'],[tuple(f)for f in B['faces']]);old={int(i):mesh(v,[tuple(f)for f in F])for i,(_,v,F)in ns['active'].items()};H0=['08a5d1706f76b6216f738875c0bc7201875248d721794bbd9ef92410dfe6339f','020a99fdac15434fbf5b5f0843bf7af51b857ecb34203b60860ae768b21b8989','afff9868afd8bb017c38f98efc5a3fb77b9135d8f49a0f97c8eb73b3154d9ecd','443610c3da1fbeab3bca2fa53d8904ddd5365705486e0acd6655e1f720b16ffb'];assert len(old)==50
 for p,h in zip(priorfiles,H0):
  b=p.read_bytes();assert H(b)==h
  for r in json.loads(b):old[r['id']]=mesh(np.asarray(r['actual_vertices'],'f8'),[tuple(f)for f in r['faces']])
 assert len(old)==67;ab=accepted.read_bytes();assert H(ab)=='2dbdc8498109917556051ea9fdfa2a7e77673984df741d935329b8ca6acbac1d';aa=json.loads(ab);assert len(aa)==2
 for r in aa:old[r['id']]=mesh(np.asarray(r['actual_vertices'],'f8'),[tuple(f)for f in r['actual_faces']])
 assert len(old)==69;out.mkdir(exist_ok=False);records=[];held=[];tests=0
 def hit(a,b,root_shared=False,self_=False):
  n=0;h=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y)
   if self_:k=u<v;u=u[k];v=v[k]
   if self_ or root_shared:
    k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k]
   n+=len(u)
   if len(u):
    z=tri_hits(X['T'][u],Y['T'][v]);
    if np.any(z):h.append([d,int(z.sum()),[[int(X['face'][i]),int(Y['face'][j])]for i,j in zip(u[z],v[z])]])
  return n,h
 for id in (1001875,):
  _,v,F0=ns['active'][id];v=np.asarray(v,'f8');F=np.asarray(ns['triang'](F0),'i4');h=len(v)//2;ref=ns['refs'][id];I=np.asarray(ref['actual_original_source_indices'],'i4')[:h];wt=np.asarray(ref['actual_convex_source_weights'],'f8')[:h];assert I.max()<119;row=np.einsum('ij,ij->i',I//7,wt);col=np.einsum('ij,ij->i',I%7,wt);N=unit(v[h:]-v[:h]);outer=v[h:];top=F[np.all(F>=h,axis=1)]-h;assert len(top)>0 and len(np.unique(top))==h;edge=collections.defaultdict(list)
  for a,b,c in top:
   for x,y in ((a,b),(b,c),(c,a)):edge[tuple(sorted((int(x),int(y))))].append((int(x),int(y)))
  rim=[x[0]for x in edge.values()if len(x)==1];# old exterior source side orientation remains literal
  normal=np.cross(outer[top[:,1]]-outer[top[:,0]],outer[top[:,2]]-outer[top[:,0]]);assert np.min(np.einsum('ij,ij->i',normal,N[top].sum(1)))>0
  # Distinct real physical outer layers rooted along existing attached side;
  # source strip has an original free side determined by prior source parity.
  free_right=id%2==1;u=col/6 if free_right else 1-col/6;rootmask=u<=1e-12;gate=.35+.65*np.sin(np.pi*np.clip(row/16,0,1))**.7;desired=.010*sm(u)*gate;cap=np.full(h,.010);adj=[set()for _ in range(h)]
  for a,b in edge:
   adj[a].add(b);adj[b].add(a);length=float(np.linalg.norm(outer[a]-outer[b]));angle=float(np.arccos(np.clip(N[a]@N[b],-1,1)));radius=length/max(2*math.sin(angle*.5),1e-10);bound=max(0.,.23*radius-.00018);cap[a]=min(cap[a],bound);cap[b]=min(cap[b],bound)
  # True thin dry cortex conforms at sharp local folds; wide flatter zones
  # can detach farther. Conservative neighbour envelope prevents offset ridges.
  for _ in range(3):cap=np.asarray([min(cap[i],min((cap[j]+.20*np.linalg.norm(outer[i]-outer[j])for j in adj[i]),default=cap[i]))for i in range(h)])
  offset=np.minimum(desired,cap);inner=outer+N*offset[:,None];inner[rootmask]=outer[rootmask];outernew=inner+N*.00018;W=np.concatenate((inner,outernew));assert np.array_equal(W[:h][rootmask],outer[rootmask]);faces=[tuple(int(k)for k in f[::-1])for f in top]+[tuple(int(k+h)for k in f)for f in top]+[z for a,b in rim for z in ((a,b,b+h),(a,b+h,a+h))]
  E=collections.Counter(tuple(sorted((a,b)))for f in faces for a,b in zip(f,f[1:]+f[:1]));assert set(E.values())=={2}and len(W)-len(E)+len(faces)==2;di=collections.Counter((a,b)for f in faces for a,b in zip(f,f[1:]+f[:1]));assert all(di[a,b]==di[b,a]for a,b in E);m=mesh(W,faces);n,wh=hit(m,host);tests+=n;n,sh=hit(m,m,self_=True);tests+=n;peers=[]
  for k,x in old.items():
   if np.any(x['hi']<m['lo'])or np.any(m['hi']<x['lo']):continue
   n,z=hit(m,x,root_shared=k==id);tests+=n
   if z:peers.append([k,z])
  if wh or sh or peers:
   # Detailed actual held geometry pair diagnosis only, no qualified body.
   details=[{'fan':z[0],'pairs':[{'faces':[a,b],'source_rows':[row[np.asarray(faces[a])%h].tolist(),row[np.asarray(faces[b])%h].tolist()],'source_cols':[col[np.asarray(faces[a])%h].tolist(),col[np.asarray(faces[b])%h].tolist()]}for a,b in z[2]]}for z in sh];(out/'eucalyptus-v761-held-curvature-contact-detail.json').write_bytes(raw(dict(id=id,actual_candidate_geometry_sha256=H(W.astype('<f8').tobytes()),actual_exact_held_pairs=details,actual_vertices=W.tolist(),actual_faces=faces,actual_source_chart_row=row.tolist(),actual_source_chart_col=col.tolist())));held.append(dict(old_sheet=id,actual_host_hits=wh,actual_self_hits=sh,actual_peer_hits=peers));continue
  row=dict(id=4001000+len(records),actual_old_physical_substrate_id=id,actual_original_substrate_geometry_sha256=H(v.astype('<f8').tobytes()),actual_original_outer_vertex_count=h,actual_root_shared_vertex_indices=np.flatnonzero(rootmask).tolist(),actual_root_exact_count=int(rootmask.sum()),actual_original_source_chart_row=row.tolist(),actual_original_source_chart_col=col.tolist(),actual_outer_normal_offset_m=offset.tolist(),actual_lamina_thickness_m=.00018,actual_max_physical_free_lip_m=float(offset.max()),actual_vertices=W.tolist(),actual_faces=faces,actual_source_sha256=H(W.astype('<f8').tobytes()+raw(faces)));records.append(row);old[row['id']]=m
 b=raw(records);(out/'eucalyptus-actual-layered-outer-rind-v761-source.json').write_bytes(b);q=dict(scope='Actual old refined physical paper outer tissue, distinct thin attached exterior lamina with exact original long root side, current same-date original tissue plus actual source host/self/peer clear; no actual weather trajectory/native/artist claim.',actual_prior_source_paper_count=69,actual_prior_V757_source_sha256=H(ab),actual_local_curvature_adherent_offset=True,actual_candidate_substrates=1,actual_admitted_layers=len(records),actual_held_layers=held,actual_narrow_candidates=tests,actual_source_sha256=H(b),actual_source_bytes=len(b),prior_global_hold_preserved=True);(out/'eucalyptus-actual-layered-outer-rind-v761-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('priorfiles',nargs=4,type=Path);p.add_argument('accepted',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.priorfiles,a.accepted,a.out)
