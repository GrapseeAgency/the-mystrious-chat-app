"""Provisional Jac distinct genuine new opposite compound pairs on qualified
lower mature axillary shoot axes. Real complete winged/sessile donor shapes
at two opening sizes, fixed material station, exact prior mature donors and
All original exact tolerance preserved with conservative spatial BV pairs, one bounded existing shoot candidate per receipt. all genuine woody axes plus V4 connected root/collar. No invented old IDs."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit,hits
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CK
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire

def fastpairs(A,B,K):
 tol=K['TOL'];n=0;found=[]
 if not len(A) or not len(B):return 0,np.empty((0,2),'i4')
 alo=A.min(1);ahi=A.max(1);blo=B.min(1);bhi=B.max(1);a=np.flatnonzero(np.all((alo<=bhi.max(0)+tol)&(ahi>=blo.min(0)-tol),axis=1));b=np.flatnonzero(np.all((blo<=ahi.max(0)+tol)&(bhi>=alo.min(0)-tol),axis=1))
 if not len(a) or not len(b):return 0,np.empty((0,2),'i4')
 def leaves(ids,lo,hi):
  if len(ids)<=64:return [ids]
  c=(lo[ids]+hi[ids])*.5;ax=int(np.ptp(c,axis=0).argmax());q=ids[np.argsort(c[:,ax],kind='stable')];mid=len(q)//2;return leaves(q[:mid],lo,hi)+leaves(q[mid:],lo,hi)
 aa=leaves(a,alo,ahi);bb=leaves(b,blo,bhi);bl=np.array([blo[z].min(0)for z in bb]);bh=np.array([bhi[z].max(0)for z in bb]);
 for ia in aa:
  near=np.flatnonzero(np.all((bl<=ahi[ia].max(0)+tol)&(bh>=alo[ia].min(0)-tol),axis=1))
  for j in near:
   ib=bb[j];u,v=np.nonzero(np.all((alo[ia,None]<=bhi[ib][None]+tol)&(ahi[ia,None]>=blo[ib][None]-tol),axis=2));u=ia[u];v=ib[v];n+=len(u)
   if len(u):hit=K['sat'](A[u],B[v]);found.extend(zip(u[hit],v[hit]))
 return n,np.asarray(found,dtype='i4').reshape(-1,2)

def main(out,selected_actor):
 H=D/'dec29-jac-fresh-mature-lower-middle-crown-axillary-shoot-only-cohort-v1';h=need(H/'fresh-jac-mature-lower-middle-crown-axillary-shoot-only-cohort.npz','0c0ed031e482eda3fb3a239317e6e488a55df5657d25ec2af17f49e064122f25');hr=need(H/'fresh-jac-mature-lower-middle-crown-axillary-shoot-only-cohort-receipt.json','0c6f60da76bc4de9f172c4dbff1f52296084239018fcc6d53ef8512caf5df13f')
 C=need(D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c');P=need(D/'dec28-jac-fresh-mature-leaf-instancing-partition-v1/fresh-jac-mature-leaf-instancing-partition.npz','a874f34cd3042a554a32a8ab43e2ff41285936fc6a774284be62001717cead92');B=need(D/'dec29-jac-moving-ray-root-four-qualified-collars-v1/jac-moving-ray-root-four-qualified-collars.npz','f1df90752c4971c4eb636d39dd53c3f814d14dfb16c24a38cf60a83b32ecbc55');Y=need(D/'dec29-jac-fresh-later-juvenile-sessile-winged-bipinnate-donors-v1/fresh-jac-later-juvenile-sessile-winged-bipinnate-donors.npz','503b74783bdac7af7b217f570e33f7e3f5b05a9892f624b2bef0db30d6a13e26');YR=need(Y.parent/'fresh-jac-later-juvenile-sessile-winged-bipinnate-donors-receipt.json','106c3b891b4775a7052dc4e1dfcb47392792ad35134639f66079a194fb972c60');
 Z=np.load(C);P0=np.load(P);X=np.load(h);J=json.loads(hr.read_bytes());O=np.load(Y);K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K);tol=K['TOL'];W=Z['actual_wood_ring_world'];o=Z['actual_wood_ring_offsets'];sh=Z['actual_wood_ring_shapes'];loc=Z['source_actor_world_locations'];basis=Z['source_actor_world_basis'];radii=Z['source_actor_parent_radius_and_petiole_base'];variants=Z['source_actor_donor_variants'];ids=Z['source_actor_ids'];wood=[W[o[i]:o[i+1]].astype('f8')for i in range(len(sh))];wb=np.array([[v.min(0),v.max(0)]for v in wood]);V4=np.load(B);corrected=V4['vertices'].astype('f8')[V4['triangles']];cache={};corners={};
 for k in range(2,7):
  t=f'donor_{k}';don={n:P0[t+'_'+n]for n in('distal_vertices','distal_triangles','root_vertices','root_triangles','root_adaptive_vertex_indices','root_center_vertex_index')};cache[k]=don;v=np.concatenate((don['root_vertices'],don['distal_vertices']));a=v.min(0);b=v.max(0);corners[k]=np.array([[x,y,z]for x in(a[0],b[0])for y in(a[1],b[1])for z in(a[2],b[2])]);
 lb=np.array([[q.min(0),q.max(0)]for i,k in enumerate(variants)for q in[corners[int(k)]@basis[i].T+loc[i]]]);
 def overlaps(box,lo,hi):return np.flatnonzero(np.all((box[:,0]<=hi+tol)&(box[:,1]>=lo-tol),axis=1))
 def olddonor(i):
  d=cache[int(variants[i])];v=d['root_vertices'].astype('f8').copy();ix=d['root_adaptive_vertex_indices'];c=v[int(d['root_center_vertex_index'])];v[ix]=c+(v[ix]-c)*float(radii[i,2]);return np.concatenate(((v@basis[i].T+loc[i])[d['root_triangles']],(d['distal_vertices'].astype('f8')@basis[i].T+loc[i])[d['distal_triangles']]))
 shoots={r['existing_actual_leaf_actor']:(X[f"actor_{r['existing_actual_leaf_actor']:04d}_fresh_shoot_vertices"].astype('f8'),X[f"actor_{r['existing_actual_leaf_actor']:04d}_fresh_shoot_triangles"],X[f"actor_{r['existing_actual_leaf_actor']:04d}_fresh_shoot_centerline"].astype('f8'))for r in J['actual_rows']};assert len(shoots)==7;D0={}
 for k in(0,1):
  t=f'donor_{k}';v=O[t+'_vertices'].astype('f8');F=O[t+'_triangles'];g=O[t+'_group_ranges'];cen=int(g[0,1])-2;mask=np.all(np.isin(F,np.r_[np.arange(16),cen]),axis=1);assert int(mask.sum())==24;D0[k]=(v,F,cen,mask)
 jt=json.loads(YR.read_bytes());nom={r['variant']:r['actual_base_petiolar_radius_m']for r in jt['rows']};accepted=[];held=[];archive={};previous={.55:[],.85:[]};up=np.array([0.,0.,1.]);
 for actor,(v,f,cl) in shoots.items():
  if actor!=selected_actor:continue
  node_u=.72;xx=node_u*14;j=int(xx);t=xx-j;node=cl[j]*(1-t)+cl[j+1]*t;T=unit(cl[j+1]-cl[j]);outer=unit(np.r_[node[:2],0.]);ref=unit(outer-T*(outer@T));side=unit(np.cross(T,ref));host=[v[wire(15,9,k)]for k in(0,1)];errors=[];complete=False
  for theta in (0.,45.,90.,135.):
   rad0=unit(np.cos(np.radians(theta))*ref+np.sin(np.radians(theta))*side);radials=(rad0,-rad0);poses={};rows=[];bad=False
   for sz in(.55,.85):
    cur=[]
    for k,rad in enumerate(radials):
     E=[hits(q,node,rad)for q in host]+[hits(q,node,-rad)for q in host];
     if not all(len(e)%2 and e[0]>.00025 for e in E):errors.append([theta,sz,k,'material ray']);bad=True;break
     R0=min(float(E[0][0]),float(E[1][0]));pet=min(nom[k]*sz,.32*R0);p=node+rad*(R0-.65*pet);Q=unit(rad+.20*up);A=np.cross(Q,up);A=unit(A if np.linalg.norm(A)>1e-6 else np.cross(Q,T));M=np.column_stack((A,Q,unit(np.cross(A,Q))));m,F,cen,rootmask=D0[k];m=m.copy();m[:8]=m[cen]+(m[:8]-m[cen])*pet/(nom[k]*sz);m=(m*sz@M.T+p).astype('f4');tri=m.astype('f8')[F];lo=tri.min((0,1));hi=tri.max((0,1));tests=[]
     for fan,ht in enumerate(host):
      nn,hh=fastpairs(tri,ht,K);ok=len(hh)>0 and np.all(rootmask[hh[:,0]]);tests.append([fan,nn,len(hh),bool(ok)]);
      if not ok:errors.append([theta,sz,k,'finite true shoot petiole',fan,len(hh)]);bad=True;break
     if bad:break
     for ax in overlaps(wb,lo,hi):
      for fan in(0,1):
       nn,hh=fastpairs(tri,wood[ax][wire(*sh[ax],fan)],K)
       if len(hh):errors.append([theta,sz,k,'actual old wood',int(ax),fan]);bad=True;break
      if bad:break
     if bad:break
     nn,hh=fastpairs(tri,corrected,K)
     if len(hh):errors.append([theta,sz,k,'actual connected V4 wood']);bad=True;break
     for a,(vv,ff,_) in shoots.items():
      if a!=actor:
       nn,hh=fastpairs(tri,vv[ff],K)
       if len(hh):errors.append([theta,sz,k,'actual other new shoot',a]);bad=True;break
     if bad:break
     for i in overlaps(lb,lo,hi):
      tt=olddonor(i);tt=tt[np.all((tt.max(1)>=lo-tol)&(tt.min(1)<=hi+tol),axis=1)];nn,hh=fastpairs(tri,tt,K)
      if len(hh):errors.append([theta,sz,k,'actual old full compound donor',int(ids[i])]);bad=True;break
     if bad:break
     for other in previous[sz]+[x[1]for x in cur]:
      nn,hh=fastpairs(tri,other,K)
      if len(hh):errors.append([theta,sz,k,'actual peer new compound']);bad=True;break
     if bad:break
     cur.append((m,tri));rows.append(dict(physical_opening_shape_not_old_clock=sz,opposite_side=k,finite_actual_host_rows=tests,actual_root_radius_m=pet,actual_world_bounds_m=[lo.tolist(),hi.tolist()]))
    if bad:break
    assert len(cur)==2;poses[sz]=cur
   if bad:continue
   for sz,cur in poses.items():
    for k,(m,tri) in enumerate(cur):archive[f'new_at_{actor}_side_{k}_shape_{int(sz*100)}']=m;previous[sz].append(tri)
   accepted.append(dict(new_proposed_opposite_pair_at_existing_leaf_shoot=actor,actual_fixed_node_station=node_u,actual_common_azimuth_deg=theta,actual_four_source_rows=rows));complete=True;break
  if not complete:held.append([actor,errors])
  print('candidate',actor,complete,flush=True)
 for k,(_,F,_,_) in D0.items():archive[f'donor_{k}_triangles']=F
 assert not out.exists();out.mkdir();a=out/'fresh-jac-lower-mature-crown-opposite-compounds.npz';np.savez_compressed(a,**archive);r=out/'fresh-jac-lower-mature-crown-opposite-compounds-receipt.json';r.write_text(json.dumps(dict(scope='Entire actual proposed opposite compound pair source at fixed existing new shoot material station, two opening morphology size samples not historical clock, both faces physical host contact, mature old source donor and old wood, new peer shoot and compound contact checked. No fake existing actor, historical source recovery, or full mature optic/lifecycle acceptance.',source_hashes={str(v.relative_to(R)):sha(v)for v in(h,hr,C,P,B,Y,YR,CK)},actual_complete_new_opposite_pair_count=len(accepted),actual_total_qualified_shoot_count=len(shoots),actual_selected_shoot=selected_actor,actual_rows=accepted,actual_holds=held,actual_archive_sha256=sha(a)),indent=2)+'\n');print(sha(r),sha(a),len(accepted),len(held),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]),int(sys.argv[2]))
