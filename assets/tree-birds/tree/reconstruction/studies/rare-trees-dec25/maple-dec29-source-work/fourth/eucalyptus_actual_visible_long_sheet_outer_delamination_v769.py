"""Actual current V765 front-facing long lamina as literal older paper
substrate; true old dry coating on earlier sheet, with long shared root edge,
irregular broader lifted curled outer tissue. Not pigment/pasted overlay,
preserve all 72 prior physical source sheets and actual host. Same-date only."""
import argparse,collections,hashlib,json,sys,math
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-15)
def sm(t):t=np.clip(t,0,1);return t*t*(3-2*t)
def main(priorfiles,out):
 R=Path('/workspace/shared/rare-trees-dec25/eucalyptus-github-reconstruction-r1');p=R/'audit_v702_current_actual_three_lip_host_adjacent.py';assert H(p.read_bytes())=='41d548b07e5e68b0981b861314fbd9f434f090557fbf407635bba6f8e6fef3d6';s=p.read_text();ns={'__file__':str(p)};exec(compile(s[:s.index('for id in chosen:')],str(p),'exec'),ns)
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits
 B=ns['B'];host=mesh(ns['bole'],[tuple(f)for f in B['faces']]);old={int(i):mesh(v,[tuple(f)for f in F])for i,(_,v,F)in ns['active'].items()};H0=['08a5d1706f76b6216f738875c0bc7201875248d721794bbd9ef92410dfe6339f','020a99fdac15434fbf5b5f0843bf7af51b857ecb34203b60860ae768b21b8989','afff9868afd8bb017c38f98efc5a3fb77b9135d8f49a0f97c8eb73b3154d9ecd','443610c3da1fbeab3bca2fa53d8904ddd5365705486e0acd6655e1f720b16ffb','2dbdc8498109917556051ea9fdfa2a7e77673984df741d935329b8ca6acbac1d','d0270a2ff353851638e06c3dc3224a0d8fcd67388e08e7f646658aa9e21b0e75','58160b5c0f7a7f1367a8c0bc09dfc0ac239aa3de337dedee8c3118e043e07580'];assert len(old)==50
 for p,h in zip(priorfiles,H0):
  b=p.read_bytes();assert H(b)==h
  for r in json.loads(b):old[r['id']]=mesh(np.asarray(r['actual_vertices'],'f8'),[tuple(f)for f in r.get('faces',r.get('actual_faces'))])
 assert len(old)==72;parent=json.loads(priorfiles[-1].read_bytes());out.mkdir(exist_ok=False);records=[];held=[];tests=0
 def hit(a,b,root_shared=False,self_=False):
  n=0;h=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y)
   if self_:k=u<v;u=u[k];v=v[k]
   if self_ or root_shared:k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k]
   n+=len(u)
   if len(u):
    z=tri_hits(X['T'][u],Y['T'][v])
    if np.any(z):h.append([d,int(z.sum())])
  return n,h
 for row in parent:
  id=row['id'];v=np.asarray(row['actual_vertices'],'f8');F0=[tuple(q)for q in row['faces']];h=275;assert len(v)==2*h;outer=v[h:].reshape(25,11,3);N=unit((v[h:]-v[:h]).reshape(25,11,3));top=[tuple(x-h for x in f)for f in F0 if min(f)>=h];assert len(top)==480
  rootmask=np.arange(h)%11==0;edges=collections.defaultdict(list)
  for a,b,c in top:
   for x,y in ((a,b),(b,c),(c,a)):edges[tuple(sorted((x,y)))].append((x,y))
  rim=[x[0]for x in edges.values()if len(x)==1];faces=[tuple(int(k)for k in f[::-1])for f in top]+[tuple(int(k+h)for k in f)for f in top]+[z for a,b in rim for z in ((a,b,b+h),(a,b+h,a+h))]
  assert set(collections.Counter(tuple(sorted((a,b)))for f in faces for a,b in zip(f,f[1:]+f[:1])).values())=={2}
  t=np.linspace(0,1,25);u=np.linspace(0,1,11);axis=unit(np.gradient(outer[:,5],axis=0));tangent=unit(np.gradient(outer,axis=1));anchor=outer[:,0];length=float(np.linalg.norm(np.diff(outer[:,5],axis=0),axis=1).sum());basewidth=float(np.median(np.linalg.norm(np.diff(outer,axis=1),axis=2).sum(1)))
  # Existing layer is a real weathered older source sheet; this second older
  # residual skin separates on its outer physical side asymmetrically. Its
  # root is exact existing tissue, free edge projects across adjacent air.
  for extent,lift in ((.052,.025),(.042,.037),(.031,.049),(.025,.025)):
   gate=.25+.75*np.sin(np.pi*t)**.65;ragged=.70+.14*np.sin(9.1*t+id*.19)+.10*np.sin(27.3*t+id*.07);dis=extent*gate*ragged
   cross=sm((u-.38)/.62);base=outer+N*((.0009*sm(u/.15)+lift*sm(u)*gate[:,None])+0.0006*np.sin(31*t[:,None]+9*u[None,:])*sm(u)[None,:]*gate[:,None])[:,:,None]
   # Free lip extension follows actual tapered local physical tangent, not
   # billboard axis. The outside tissue curls gently out, with ragged width.
   base+=tangent*(dis[:,None]*cross[None,:])[:,:,None]
   base[:,0]=anchor
   normals=np.empty_like(base)
   for j in range(25):
    for k in range(11):
     a=base[min(24,j+1),k]-base[max(0,j-1),k];b=base[j,min(10,k+1)]-base[j,max(0,k-1)];n=unit(np.cross(b,a));normals[j,k]=n if n@N[j,k]>0 else -n
   inside=base.reshape(h,3);outside=(base+normals*.00018).reshape(h,3);W=np.concatenate((inside,outside));assert np.array_equal(W[:h][rootmask],outer.reshape(h,3)[rootmask]);m=mesh(W,faces);n,wh=hit(m,host);tests+=n;n,sh=hit(m,m,self_=True);tests+=n;peers=[]
   for k,x in old.items():
    if np.any(x['hi']<m['lo'])or np.any(m['hi']<x['lo']):continue
    n,z=hit(m,x,root_shared=k==id);tests+=n
    if z:peers.append([k,z])
   width=float(np.median(np.linalg.norm(np.diff(base,axis=1),axis=2).sum(1)));lift0=float(np.max(np.linalg.norm(base-outer,axis=2)));d=dict(actual_substrate_id=id,actual_extent_m=extent,actual_lift_m=lift,actual_width_m=width,actual_original_width_m=basewidth,actual_max_free_lip_m=lift0,host_hits=wh,self_hits=sh,peer_hits=peers);print('actual older overhanging layer',d,flush=True)
   if wh or sh or peers or width<1.15*basewidth:held.append(d);continue
   rec=dict(id=4004000+len(records),actual_old_physical_substrate_id=id,actual_original_substrate_geometry_sha256=H(v.astype('<f8').tobytes()),actual_original_outer_vertex_count=h,actual_root_shared_vertex_indices=np.flatnonzero(rootmask).tolist(),actual_root_exact_count=int(rootmask.sum()),actual_source_layer_age_model='A preceding older dry exfoliation coating, anchored on literal existing paper exterior; age is categorical dead weathered cortex, not a newly calculated living clock.',actual_original_substrate_source_phase_field=row['actual_source_phase_field'],actual_lamina_thickness_m=.00018,actual_axial_source_length_m=length,actual_local_paper_extension_profile_m=dis.tolist(),actual_vertices=W.tolist(),actual_faces=faces,actual_source_sha256=H(W.astype('<f8').tobytes()+raw(faces)),**d)
   records.append(rec);old[rec['id']]=m;break
 b=raw(records);(out/'eucalyptus-actual-visible-long-outer-lamination-v769-source.json').write_bytes(b);q=dict(scope='Actual front old long V765 physical sheets with new older broad dry rind exact attachment, whole current real original source host and all72 preceding distinct papers preserved. Both fan local exact geometry. No actual date sweep/native/art claim.',actual_prior_source_hashes=H0,actual_prior_source_paper_count=72,actual_candidate_substrates=len(parent),actual_admitted_layers=len(records),actual_held_attempts=held,actual_narrow_candidates=tests,actual_source_sha256=H(b),actual_source_bytes=len(b),prior_global_hold_preserved=True);(out/'eucalyptus-actual-visible-long-outer-lamination-v769-proof.json').write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('priorfiles',nargs=7,type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.priorfiles,a.out)
