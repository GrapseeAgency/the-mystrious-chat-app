"""Fresh biologically plausible mature Albizia axillary shoot+leaf
expansion at genuine existing upper/outer material leaf nodes. Not
invented original actors or historic clocks. Old 2850 leaves and all
actual source wood preserved. Conservative full old leaf bounds plus
strict local new shoot/wood/leaf material contacts."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit,hits
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CK
from compose_dec28_silk_fresh_mature_whole_canopy_common_subset_v4 import wire,scalar
def main(out):
 C=need(D/'dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1/fresh-silk-adult-nonterminal-canopy-recovery.npz','ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d')
 P=need(D/'dec28-silk-fresh-mature-leaf-instancing-partition-v1/fresh-silk-mature-leaf-instancing-partition-source.npz','0cf2581967b60fd42c3dcbe01844de931ae2411f63897e6aed592a231093b83a')
 D0=need(D/'dec28-silk-fresh-mature-bipinnate-leaf-donors-v5/fresh-silk-mature-bipinnate-leaf-donors-receipt.json','aedc3f1b96f3d290b3d577efc7a2ad41c37408ca33d3745a17f73acdbfe86aab')
 Z=np.load(C,allow_pickle=False);P0=np.load(P,allow_pickle=False);J=json.loads(D0.read_bytes());donors={x['variant']:x for x in J['rows']};K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K)
 W=Z['actual_wood_ring_world'][0];o=Z['actual_wood_ring_offsets'];sh=Z['actual_wood_ring_shapes'];loc=Z['source_actor_world_locations'][0];basis=Z['source_actor_world_basis'][0];radii=Z['source_actor_parent_radius_and_petiole_base'][0];ids=Z['source_actor_ids'];axes=Z['source_actor_axis'];stations=Z['source_actor_stations'];variants=Z['source_actor_donor_variants'];assert len(ids)==2850 and np.all(Z['source_actor_gate'][0])
 wood=[W[o[i]:o[i+1]].astype('f8')for i in range(len(sh))];wb=np.asarray([[v.min(0),v.max(0)]for v in wood])
 cache={}
 for k in range(2,7):
  t=f'donor_{k}';cache[k]={name:P0[t+'_'+name]for name in('distal_vertices','distal_triangles','root_vertices','root_triangles','root_adaptive_vertex_indices','root_center_vertex_index')}
 def donor(k,ratio,point,M):
  don=cache[k];v=don['root_vertices'].astype('f8').copy();ix=don['root_adaptive_vertex_indices'];c=v[int(don['root_center_vertex_index'])];v[ix]=c+(v[ix]-c)*ratio
  return v@M.T+point,don['root_triangles'],don['distal_vertices'].astype('f8')@M.T+point,don['distal_triangles']
 # Conservative full physical old leaf enclosure. Exact root patch
 # contained in whole donor root+distal bounds.
 leafbounds=[];corners={}
 for k,don in cache.items():
  v=np.concatenate((don['root_vertices'],don['distal_vertices']));a=v.min(0);b=v.max(0);corners[k]=np.asarray([[x,y,z]for x in(a[0],b[0])for y in(a[1],b[1])for z in(a[2],b[2])])
 for i,k in enumerate(variants):
  q=corners[int(k)]@basis[i].T+loc[i];leafbounds.append([q.min(0),q.max(0)])
 lb=np.asarray(leafbounds)
 def overlaps(box,lo,hi):return np.flatnonzero(np.all((box[:,0]<=hi+K['TOL'])&(box[:,1]>=lo-K['TOL']),axis=1))
 # Highest and most peripheral true leaf nodes, not invented bare
 # points. Actual expected shoot endpoint sparsity ranks candidates.
 eligible=[]
 for i in np.flatnonzero((radii[:,0]>.0016)&(loc[:,2]>4.4)&(np.linalg.norm(loc[:,:2],axis=1)>2.1)&(stations<.86)):
  ax=int(axes[i]);n,m=sh[ax];v=wood[ax].reshape(n,m,3);cent=v.mean(1);u=float(stations[i]);s=u*(n-1);j=min(n-2,int(s));q=s-j;T=unit(cent[j+1]-cent[j]);rad=basis[i,:,1].astype('f8');rad-=T*(rad@T)
  if np.linalg.norm(rad)<1e-8:continue
  radial=unit(rad);up=np.array([0.,0.,1.]);outward=unit(np.r_[loc[i,:2],0.]);direction=unit(.84*T+.36*radial+.45*up+.26*outward)
  if direction@T<.25 or direction@radial<.12 or direction@outward<.20:continue
  target=loc[i]+.28*direction;near=int(sum(np.all((lb[:,0]<=target+.10)&(lb[:,1]>=target-.10),axis=1)));eligible.append((near,int(i),T,radial,direction))
 eligible.sort(key=lambda x:(x[0],-float(np.linalg.norm(loc[x[1],:2])),int(ids[x[1]])))
 selected=[];held=[];arr={};knownaxes=set();selected_tri=[]
 def build_stem(seat,d,L,r,up):
  t=np.linspace(0,1,15);curve=seat[None,:]+L*(t[:,None]*d+.09*t[:,None]**2*up);v=[]
  for j,x in enumerate(t):
   T=unit(d+.18*x*up);u=unit(np.cross(T,[0.,0.,1.])) if abs(T[2])<.96 else unit(np.cross(T,[1.,0.,0.]));b=unit(np.cross(T,u));rad=r*(1-.72*x);angle=np.arange(9)*2*np.pi/9;v.extend((curve[j]+rad*(np.cos(angle)[:,None]*u+np.sin(angle)[:,None]*b)).tolist())
  return np.asarray(v,dtype='f4'),wire(15,9,0),curve
 for _,i,T,rad,d in eligible[:32]:
  ax=int(axes[i]);actor=int(ids[i]);u=float(stations[i]);pet=float(radii[i,1])
  if ax in knownaxes:continue
  n,m=sh[ax];host=wood[ax];ww=host.reshape(n,m,3);cc=ww.mean(1);seg=u*(n-1);j=min(n-2,int(seg));q=seg-j;node=cc[j]*(1-q)+cc[j+1]*q+T*max(.003,2.5*pet)
  hs=[host[wire(n,m,fan)]for fan in(0,1)];E=[hits(t,node,d)for t in hs]
  if not all(len(x)%2 and x[0]>.001 for x in E):held.append([actor,'no true upper axillary material ray']);continue
  R0=min(.0012,.30*min(float(x[0])for x in E));seat=node+d*(min(float(x[0])for x in E)-.48*R0);L=.25+.05*scalar(str(actor)+'fresh mature axillary extension');up=np.array([0.,0.,1.]);v,f,curve=build_stem(seat,d,L,R0,up);tri=v.astype('f8')[f];low=tri.min((0,1));high=tri.max((0,1));bad=False;host_rows=[]
  # Finite intentional new stem seat only; actual parent triangles
  # must contact and no contact > a tiny true basal collar.
  for fan,t0 in enumerate(hs):
   nn,hh=pairs(tri,t0,K);hit_tri=f[hh[:,0]] if len(hh)else np.empty((0,3),dtype='i4');ok=len(hh)>0 and np.max(hit_tri)<18;host_rows.append([fan,nn,len(hh),bool(ok)])
   if not ok:bad=True
  if bad:held.append([actor,'parent finite collar failed',host_rows]);continue
  for a0 in overlaps(wb,low,high):
   if a0==ax:continue
   for fan in(0,1):
    nn,hh=pairs(tri,wood[a0][wire(*sh[a0],fan)],K)
    if len(hh):bad=True;break
   if bad:break
  if bad:held.append([actor,'other actual wood hit']);continue
  # Old leaf material bounding candidates checked against exact
  # complete distal and adaptive root donor triangle crops.
  for a0 in overlaps(lb,low,high):
   k=int(variants[a0]);rv,rf,dv,df=donor(k,radii[a0,2],loc[a0],basis[a0]);tt=np.concatenate((rv[rf],dv[df]));tt=tt[np.all((tt.max(1)>=low)&(tt.min(1)<=high),axis=1)];nn,hh=pairs(tri,tt,K)
   if len(hh):bad=True;break
  if bad:held.append([actor,'old actual compound donor contact']);continue
  # Distinct shoot-only source checkpoint: preserve actual physically
  # qualified new growth, without claiming the held new compound organs.
  # Every accepted new shoot is also checked against all prior selected
  # simultaneously existing new shoots. No source leaf placement.
  conflict=[]
  for old_actor,oldtri in selected_tri:
   nn,hh=pairs(tri,oldtri,K)
   if len(hh):conflict.append([old_actor,nn,len(hh)])
  if conflict:held.append([actor,'actual other new shoot contact',conflict]);continue
  pref=f'actor_{actor:04d}';arr[pref+'_fresh_shoot_vertices']=v;arr[pref+'_fresh_shoot_triangles']=f;arr[pref+'_fresh_shoot_centerline']=curve.astype('f4')
  selected.append(dict(existing_actual_leaf_actor=actor,existing_parent_axis=ax,new_fresh_shoot_length_m=L,actual_new_base_radius_m=R0,actual_finite_parent_contact=host_rows));knownaxes.add(ax);selected_tri.append((actor,tri))
 assert not out.exists();out.mkdir();p=out/'fresh-silk-mature-crown-axillary-shoot-only-cohort.npz';np.savez_compressed(p,**arr);r=out/'fresh-silk-mature-crown-axillary-shoot-only-cohort-receipt.json';r.write_text(json.dumps(dict(scope='Distinct fresh mature axillary shoot-only checkpoint at genuine existing adult material nodes. New leaf organs explicitly held; no historic clock or fake mature leaf density. Actual new shoot finite host material contact, old full leaf donors checked strictly, old original branches and peer new shoots checked. Continuous growth, native and artist held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(C,P,D0,CK)},actual_candidate_count=len(eligible),actual_attempted=len(held)+len(selected),actual_local_fresh_shoot_only_count=len(selected),actual_rows=selected,actual_holds=held,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size),indent=2)+'\n');print(sha(r),len(selected),len(held),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
