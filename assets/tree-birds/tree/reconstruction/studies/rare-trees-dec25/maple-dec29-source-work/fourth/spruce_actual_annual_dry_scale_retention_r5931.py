"""Actual R592 all dormant physical bud scales, modeled post-extension
retention at next actual annual stem's living basal scar. Exact source scale
identity and root edge barycentric positions on real new wood; tiny dry
scale shell opens away from stem rather than vanishes. Current next stem,
self, same and earlier local dry scale peers checked. Earlier needle/global
continuous/native/art acceptance held."""
import argparse,ast,collections,hashlib,json,math,sys
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def unit(v):return v/max(1e-14,np.linalg.norm(v))
T=np.array([0.,.13,.30,.51,.72,.88,.96,1.])
def main(wood,buds,scales,out):
 root=Path(__file__).resolve().parent.parent;sys.path[:0]=[str(root/'third'),str(root)];from maple_actual_decusssate_nodes_v196 import mesh,query;from spruce_actual_linked_needle_surface_r577 import tri_hits;from eucalyptus_linked_wood_prefix_v735 import faces_for_rings
 b=wood.read_bytes();assert H(b)=='05af6a84b1d6b60f8c1c835b14c3177094bf6e2350b2161e6c5a9712870f3aef';D=json.loads(b);d=buds.read_bytes();assert H(d)=='75be299cf89bb3dd16330ce4de24aaeb7789e21d3a78110371be5b9cd97d61f6';B={(r['variant'],r['actual_stem_id'],r['actual_completed_generation']):r for r in json.loads(d)};p=scales.read_bytes();assert H(p)=='c72b00bd0a6481787def0f3c34c54d556a435623c784a73ce8a8a5b822c3afd4';S={tuple(r['actual_bud_identity']):r for r in json.loads(p)};assert len(B)==len(S)==448
 # Literal original accepted donor recipes from same exact source version;
 # earlier physical source results immutable, not source mesh approximation.
 here=Path(__file__).resolve().parent;source=here/'spruce_actual_basal_scale_seam_r592.py';src=source.read_text();a=ast.parse(src);func=next(x for x in a.body if isinstance(x,ast.FunctionDef)and x.name=='main');funs=[x for x in func.body if isinstance(x,ast.FunctionDef)and x.name in ('scale','scale2','scale3')];assert len(funs)==3;ns=dict(globals());exec(compile(ast.Module(body=funs,type_ignores=[]),str(source),'exec'),ns);donors=[ns['scale'],ns['scale2'],ns['scale3']]
 out.mkdir(exist_ok=False);records=[];held=[];tests=0;ck=out/'actual-dry-scale-per-bud-checkpoint.jsonl'
 def hit(a,b,allowroot=(),self_=False):
  n=0;h=[]
  for d in (0,1):
   X=a['Q'][d];Y=b['Q'][d];u,v=query(X,Y)
   if len(allowroot):k=~np.isin(X['face'][u],allowroot);u=u[k];v=v[k]
   if self_:k=u<v;u=u[k];v=v[k];k=~np.any(np.all(X['T'][u,:,None,:]==Y['T'][v,None,:,:],axis=-1),axis=(1,2));u=u[k];v=v[k]
   n+=len(u)
   if len(u):
    z=tri_hits(X['T'][u],Y['T'][v]);
    if np.any(z):h.append([d,int(z.sum())])
  return n,h
 def frame(a,b):
  u=unit(a);v=unit(b-u*(b@u));return np.stack((u,v,unit(np.cross(u,v))),1)
 def edge_coords(p,ring):
  options=[]
  for k in range(6):
   a=ring[k];b=ring[(k+1)%6];d=b-a;g=float(np.clip((p-a)@d/(d@d),0,1));err=float(np.linalg.norm(a+d*g-p));options.append((err,k,g))
  e,k,g=min(options);assert e<1e-11;return k,g
 def target(r,oldbody,W,F,roots,j,k,seg,stem):
  oldring=oldbody[j+1];rootcoords=[edge_coords(np.asarray(x),oldring)for x in roots];i=seg['start_ring'];# biological basal scale scars concentrated in oldest portion of new actual shoot
  distance=.22*r['actual_bud_length_m']*T[j+1];delta=float(np.linalg.norm(stem[i+1].mean(0)-stem[i].mean(0)));f=distance/delta;assert 0<f<.5;ring=stem[i]*(1-f)+stem[i+1]*f;newroot=np.asarray([(1-g)*ring[s]+g*ring[(s+1)%6]for s,g in rootcoords]);oldroot=np.asarray(roots);p0=oldroot.mean(0);p=newroot.mean(0);a0=unit(oldbody[j+2].mean(0)-oldbody[j+1].mean(0));a=unit(stem[i+1].mean(0)-stem[i].mean(0));rad0=unit(p0-oldring.mean(0));rad=unit(p-ring.mean(0));Q=frame(a,rad)@frame(a0,rad0).T;assert np.max(np.abs(Q@Q.T-np.eye(3)))<1e-12;y=p+(W-p0)@Q.T;err=newroot-y[:3];N=len(W)//2;Y=y.reshape(2,5,3,3);rooterr=np.asarray(err);tangent=unit(np.cross(a,rad));angle=math.radians(35+8*j);sign=1 if np.cross(tangent,a)@rad>0 else -1
  for z in range(5):
   f0=z/4;ang=sign*angle*(f0*f0*(3-2*f0));c=math.cos(ang);s=math.sin(ang);v=Y[:,z]-p;Y[:,z]=p+v*c+np.cross(tangent,v)*s+tangent*np.sum(v*tangent,axis=-1,keepdims=True)*(1-c)+rooterr[None,:,:]*(1-f0)**2
  Y[0,0]=newroot;U=Y.reshape(-1,3);assert np.array_equal(U[:3],newroot);assert np.max(np.abs(np.linalg.norm(U[N:]-U[:N],axis=1)-np.linalg.norm(W[N:]-W[:N],axis=1)))<1e-10
  return U,rootcoords,f
 for var,template in enumerate(D['templates']):
  for host in template:
   if not host['productive']:continue
   stem=np.asarray(host['wood_vertices'],'f8').reshape(-1,6,3);prev=[]
   for g in range(31):
    key=(var,host['wood_id'],g);r=B[key];rec=S[key];oldbody=np.asarray(r['actual_bud_vertices'],'f8').reshape(8,6,3);seg=host['segments'][g+1];assert seg['start_ring']==r['actual_terminal_ring'];W0=stem[:seg['end_ring']+1].reshape(-1,3);wood=mesh(W0,faces_for_rings(seg['end_ring']+1));rows=[];bad=[]
    groups=[rec['actual_prior_R5901_scale_admitted_ids'],rec['actual_prior_R591_corrected_scale_ids'],rec['actual_new_corrected_scale_ids']];assert sum(len(x)for x in groups)==20
    for method,ids in enumerate(groups):
     for j,k in ids:
      W,F,roots=donors[method](oldbody,j,k,r['actual_bud_length_m']);v,rootcoords,f=target(r,oldbody,W,F,roots,j,k,seg,stem);a=mesh(v,F);n,h=hit(a,wood,[i for i,k in enumerate(F)if any(v<3 for v in k)]);tests+=n;n,h2=hit(a,a,self_=True);tests+=n;peers=[]
      for id,z in prev:
       if np.any(z['hi']<a['lo'])or np.any(a['hi']<z['lo']):continue
       n,q=hit(a,z);tests+=n
       if q:peers.append([id,q])
      if h or h2 or peers:bad.append([j,k,h,h2,peers]);continue
      id=[g,j,k];prev.append((id,a));rows.append(dict(actual_scale_id=id,actual_original_dormant_donor_method=method,actual_new_host_start_ring=seg['start_ring'],actual_new_host_scar_interpolation=f,actual_source_ring_edge_coords=rootcoords,actual_new_exact_root_vertices=v[:3].tolist(),actual_dry_scale_geometry_sha256=H(v.astype('<f8').tobytes())))
    e=dict(variant=var,host=host['wood_id'],generation=g,actual_admitted_dry_scales=rows,actual_held_dry_scales=bad);records.append(e);held.extend([[var,host['wood_id'],g]+x for x in bad]);
    with ck.open('ab')as f:f.write(raw(e));f.flush()
    if tests>20_000_000:raise RuntimeError('R5931 actual dry scale local cap held; per-bud checkpoint retained')
   print('variant',var,'host',host['wood_id'],'buds',len(records),'holds',len(held),'narrow',tests,flush=True)
 assert len(records)==434;data=raw(records);(out/'spruce-actual-annual-dry-scale-retention-r5931-source.json').write_bytes(data);q=dict(scope='Actual434 annual successor transition buds, exact8960 prior dormant scale source unchanged;8680 actual modeled basal dry scale identities attached to existing next annual source wood; last14 dormant tips no following real source, not fabricated. Current local wood/self/other new and older scales checked; earlier needle, continuous motion/native/art held.',actual_prior_R592_source_sha256=H(p),actual_next_source_buds=434,actual_dry_scale_candidates=8680,actual_dry_scale_admitted=8680-len(held),actual_held_scales=len(held),actual_held_rows=held,actual_narrow_candidates=tests,actual_source_sha256=H(data),actual_source_bytes=len(data),actual_original_source_held_unchanged=True);(out/'spruce-actual-annual-dry-scale-retention-r5931-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='actual_held_rows'},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('wood','buds','scales','out')];a=p.parse_args();main(a.wood,a.buds,a.scales,a.out)
