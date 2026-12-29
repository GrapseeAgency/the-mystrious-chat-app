"""Actual two held Silk f380 developing actors only. True small pulvinar
posture and finite physical material seat correction on actual original
host, source clock/size/donor/ID immutable. Every affected full donor
wood both existing fans and all actual 73 simultaneous peers checked.
No prior hold hidden or other actor moved; continuous timing held."""
import json,sys,collections
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CK
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
from verify_dec29_silk_jac_actual_developing_crown_full_host_peer_v1 import PINS

def rot(axis,deg):
 a=np.radians(deg);c=np.cos(a);s=np.sin(a);R=np.eye(3);i,j=(axis+1)%3,(axis+2)%3;R[i,i]=R[j,j]=c;R[i,j]=-s;R[j,i]=s;return R

def main(out):
 pin=PINS['silk'];hist=need(R/pin[0],pin[1]);don=need(D/pin[2],pin[3]);part=need(D/pin[4],pin[5]);stage=need(D/'dec29-silk-whole-adult-transition-material-seats-v1/silk-whole-adult-transition-material-seats.npz',pin[6]);growth=need(D/'dec29-silk-persistent-adult-crown-growth-shape-v2/silk-persistent-adult-crown-growth-shape.npz',pin[7]);br=need(D/'dec29-silk-actual-developing-crown-stage-broad-f380-v1/silk-actual-developing-crown-stage-broad-receipt.json','07694b3bb6fc53e233c43c80aa1ed9e3ead2c2c00315a25c5a9ba5301acfada1');hc=need(D/'dec29-silk-actual-developing-crown-full-host-f380-v4/silk-actual-developing-crown-full-host-receipt.json','c89019d3746c9efd8467b99b397859f0a0cbc1e707109fc27348be4f25e6474e');pc=need(D/'dec29-silk-actual-developing-crown-full-peer-f380-v3/silk-actual-developing-crown-full-peer-receipt.json','b57f8455fea488cc5c5acb2fed381145e10b8015e1e94469469918057677fb92');assert json.loads(pc.read_bytes())['actual_peer_scope_pass'];old=json.loads(hist.read_bytes());X=np.load(don);P=np.load(part);A=np.load(stage);Z=np.load(growth);K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K);tol=K['TOL'];k=int(np.flatnonzero(Z['source_frames']==380)[0]);I=np.flatnonzero(Z['actual_local_finite_adaptive_root_source'][k]);actual=Z['actual_source_actor_ids'];axis=A['source_actor_axis'];var=A['source_actor_donor_variants'];station=A['source_actor_station'];W=A['actual_wood_ring_world'][k];O=A['actual_wood_ring_offsets'];S=A['actual_wood_ring_shapes'];active=[i for i,x in enumerate(old['stable_axis_history'])if x['born']<=380];wood={i:W[O[i]:O[i+1]].astype('f8')for i in active};bounds={x['actual_source_index']:np.asarray(x['actual_world_bounds'])for x in json.loads(br.read_bytes())['actual_rows']};hashes={x['actual_source_index']:x['actual_world_vertex_sha256']for x in json.loads(br.read_bytes())['actual_rows']};wb={i:(q.min(0),q.max(0))for i,q in wood.items()};cache={};step=.022
 for j in range(2,7):
  t=f'donor_{j}';v=X[t+'_vertices'].astype('f8');F=X[t+'_triangles'];g=X[t+'_group_ranges'];r=P[t+'_root_vertices'];d,ix=cKDTree(v).query(r);assert np.all(d==0);adapt=ix[P[t+'_root_adaptive_vertex_indices']];cen=ix[int(P[t+'_root_center_vertex_index'])];mask=np.all(np.isin(F,ix),axis=1);cache[j]=(v,F,g,adapt,cen,mask)
 def geom(i,basis=None,loc=None):
  v,F,g,adapt,cen,rootmask=cache[int(var[i])];v=v.copy();v[adapt]=v[cen]+(v[adapt]-v[cen])*float(Z['actual_adaptive_root_factor'][k,i]);v*=Z['actual_shared_donor_positive_affine_xyz'][k,i];v=v@(Z['actual_world_basis'][k,i]if basis is None else basis).astype('f8').T+(Z['actual_world_locations'][k,i]if loc is None else loc);return v,F,g,rootmask
 def overlap(a,b,c,d):return np.all((a<=d+tol)&(b>=c-tol))
 def geometry_fields(v,F,g):
  tri=v[F];return tri,tri.min(1),tri.max(1),np.minimum.reduceat(v,g[:,0],axis=0),np.maximum.reduceat(v,g[:,0],axis=0)
 wt={(i,fan):wood[i][wire(*S[i],fan)]for i in active for fan in(0,1)}
 def hostcheck(i,v,F,g,rootmask):
  lo=v.min(0);hi=v.max(0);T,tlo,thi,glo,ghi=geometry_fields(v,F,g);counts=[]
  for fan in (0,1):
   root=0;total=0
   for ax,(a,b)in wb.items():
    if not overlap(lo,hi,a,b):continue
    G=wt[ax,fan];gl=G.min(1);gh=G.max(1);gj=np.flatnonzero(np.all((gl<=hi+tol)&(gh>=lo-tol),axis=1));
    if not len(gj):continue
    gi,jj=np.nonzero(np.all((glo[:,None]<=gh[None,gj]+tol)&(ghi[:,None]>=gl[None,gj]-tol),axis=2));jj=gj[jj];ii=[];ww=[]
    for gr in np.unique(gi):
     sub=jj[gi==gr];c,d=g[gr,2:4];u,w=np.nonzero(np.all((tlo[c:d,None]<=gh[None,sub]+tol)&(thi[c:d,None]>=gl[None,sub]-tol),axis=2));
     if len(u):ii.append(u+c);ww.append(sub[w]);total+=len(u)
    if not ii:continue
    u=np.concatenate(ii);w=np.concatenate(ww);hit=np.flatnonzero(K['sat'](T[u],G[w]));
    if not len(hit):continue
    if ax==int(axis[i]):
     root+=int(np.count_nonzero(rootmask[u[hit]]));bad=hit[~rootmask[u[hit]]]
     if len(bad):return False,dict(fan=fan,axis=ax,own_nonseat_face=int(u[bad[0]]),actual_other_face=int(w[bad[0]]),narrow=total)
    else:return False,dict(fan=fan,axis=ax,external_face=int(u[hit[0]]),actual_other_face=int(w[hit[0]]),narrow=total)
   if root==0:return False,dict(fan=fan,missing_actual_finite_root_contact=True,narrow=total)
   counts.append(dict(fan=fan,actual_finite_root_contacts=root,actual_narrow=total))
  return True,counts
 def grid(glo,ghi):
  grid0=collections.defaultdict(list)
  for i,(lo,hi)in enumerate(zip(glo,ghi)):
   a=np.floor((lo-tol)/step).astype(int);b=np.floor((hi+tol)/step).astype(int)
   for x in range(a[0],b[0]+1):
    for y in range(a[1],b[1]+1):
     for z in range(a[2],b[2]+1):grid0[x,y,z].append(i)
  return grid0
 selected={}
 def peercheck(i,v,F,g):
  lo=v.min(0);hi=v.max(0);A,al,ah,aglo,aghi=geometry_fields(v,F,g);ag=grid(aglo,aghi);counts=[]
  for j in I:
   j=int(j)
   if j==i:continue
   b=bounds[j]
   if not overlap(lo,hi,b[0],b[1]):continue
   if j in selected:v2,F2,g2,rootmask=selected[j]
   else:v2,F2,g2,rootmask=geom(j);assert hd(v2.astype('f4'))==hashes[j]
   B,bl,bh,bglo,bghi=geometry_fields(v2,F2,g2);bg=grid(bglo,bghi);cand=set()
   for key in ag.keys()&bg.keys():cand.update((a,b)for a in ag[key]for b in bg[key]);
   total=0
   for a,b in sorted(cand):
    if not overlap(aglo[a],aghi[a],bglo[b],bghi[b]):continue
    c,d=g[a,2:4];e,h=g2[b,2:4];u,w=np.nonzero(np.all((al[c:d,None]<=bh[None,e:h]+tol)&(ah[c:d,None]>=bl[None,e:h]-tol),axis=2));u+=c;w+=e;total+=len(u);hit=np.flatnonzero(K['sat'](A[u],B[w]))if len(u)else []
    if len(hit):return False,dict(actual_peer_actor=int(actual[j]),actual_face=int(u[hit[0]]),actual_peer_face=int(w[hit[0]]),actual_narrow=total)
   counts.append([int(actual[j]),total])
  return True,counts
 rows=[];holds=[];arr={}
 for aid in(2108,2508):
  i=int(np.flatnonzero(actual==aid)[0]);assert i in I;orig,F,g,rootmask=geom(i);assert hd(orig.astype('f4'))==hashes[i];base=Z['actual_world_basis'][k,i].astype('f8');seat=Z['actual_world_locations'][k,i].astype('f8');ww=wood[int(axis[i])].reshape(*S[int(axis[i])],3);c=ww.mean(1);j=min(len(c)-2,int(station[i]*(len(c)-1)));t=station[i]*(len(c)-1)-j;mid=c[j]*(1-t)+c[j+1]*t;T=unit(c[j+1]-c[j]);rad=seat-mid;rad=unit(rad-T*(rad@T));pet=float(Z['actual_radius_and_adaptive_root'][k,i,1]);choices=[(0,0,d)for d in(.10,.20,.30,.40,.50)]if aid==2108 else [(ax,deg,0.)for deg in(7.5,-7.5,15.,-15.,22.5,-22.5)for ax in(0,2,1)];reject=[];accepted=False
  for ax,deg,d in choices:
   b=base@rot(ax,deg);p=seat+rad*d*pet;v,F,g,mask=geom(i,b,p);ok,h=hostcheck(i,v,F,g,mask)
   if not ok:reject.append([ax,deg,d,'actual old wood',h]);continue
   ok,q=peercheck(i,v,F,g)
   if not ok:reject.append([ax,deg,d,'actual peer',q]);continue
   selected[i]=(v,F,g,mask);bounds[i]=np.asarray([v.min(0),v.max(0)]);arr[f'actor_{aid}_new_basis']=b.astype('f4');arr[f'actor_{aid}_new_seat']=p.astype('f4');rows.append(dict(original_source_actor=aid,actual_old_host=int(axis[i]),actual_local_hinge_axis=ax,actual_hinge_degrees=deg,actual_physical_outward_root_shift_m=d*pet,actual_same_source_donor_variant=int(var[i]),actual_unchanged_development_fraction=float(Z['actual_fresh_development_fraction'][k,i]),actual_new_world_vertex_sha256=hd(v.astype('f4')),actual_all_host_fan_rows=h,actual_all_peer_broad_rows=q,actual_prior_rejected_candidates=reject));accepted=True;print('physical pass',aid,ax,deg,d,flush=True);break
  if not accepted:holds.append([aid,reject]);print('physical held',aid,len(reject),flush=True)
 assert not out.exists();out.mkdir();a=out/'silk-f380-two-developing-actor-physical-seat-correction.npz';np.savez_compressed(a,**arr);r=out/'silk-f380-two-developing-actor-physical-seat-correction-receipt.json';r.write_text(json.dumps(dict(scope='Actual two prior held f380 Silk developing adult actors only; small physical hinge and/or actual finite root seat adjustment, entire actual original morphology/size and clock/ID unchanged. Every new candidate checked all actual born old wood both source fans and all simultaneous selected73 complete donor peers. Previous 71 source actors unchanged; continuous pose/other earlier juvenile/full lifecycle and visual held.',source_hashes={str(v.relative_to(R)):sha(v)for v in(hist,don,part,stage,growth,br,hc,pc,CK)},actual_qualified_actor_count=len(rows),actual_source_rows=rows,actual_holds=holds,actual_archive_sha256=sha(a),actual_archive_bytes=a.stat().st_size),indent=2)+'\n');print(sha(r),sha(a),len(rows),len(holds),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
