"""Fresh provisional Jac f15 source correction, straight/slightly curved
cylindrical hypocotyl and C1 true original stem elbow transition. Exact
previous grounded roots and terminal apex retained. Original material
stations/leaf clocks and local donor geometry unchanged; fresh translation
only re-seats each prior actor on the actual changed host. No historical
native or cotyledon reconstruction claim.
"""
from pathlib import Path
import sys,json
import numpy as np
from compose_dec28_jac_f15_apex_preserved_151_material_split_v1 import D,need,sha,hd,faces,faces2tris,pairs,hits,unit,build,K
from derive_dec28_jac_f15_fresh_grounded_actual_root_axes_v3 import terrain,point_triangle,closest_triangle_pair
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def hermite(p,q,a,b,t,h):
 t=float(t);return (2*t**3-3*t*t+1)*p+(t**3-2*t*t+t)*h*a+(-2*t**3+3*t*t)*q+(t**3-t*t)*h*b
def tangent(p,q,a,b,t,h):
 return ((6*t*t-6*t)*p+(3*t*t-4*t+1)*h*a+(-6*t*t+6*t)*q+(3*t*t-2*t)*h*b)/h
def rotate(x,a,b):
 a=unit(a);b=unit(b);d=float(a@b);cross=np.cross(a,b)
 if np.linalg.norm(cross)<1e-12:assert d>0;return x
 return x+np.cross(cross,x)+np.cross(cross,np.cross(cross,x))/(1+d)
def old_center(C,t):return C[0]+t*(C[1]-C[0])if t<=1 else C[1]+(t-1)*(C[2]-C[1])
def derive_map(v,cut,ground,gt):
 R=v[:33].reshape(3,11,3);C=R.mean(1);d0=C[1]-C[0];d1=C[2]-C[1];end=1+cut;cc=old_center(C,end)
 # Tangent between two measured source centerline directions, equal
 # positional continuity at original center and exact end seams.
 dm=.5*(d0+d1)
 rad=np.linalg.norm(R-C[:,None],axis=2).mean(1)
 h=float(np.linalg.norm(d0));surface=np.asarray([terrain(np.array([C[0,:2]]),ground,t)[0]for t in gt])
 t0=max(0.,float((surface.max()-C[0,2])/d0[2]));transition=2*float(rad[0])/h
 assert 0<t0<.15 and 0<transition<.25
 def fn(p,t):
  old=old_center(C,t)
  if t<=1:
   new=hermite(C[0],C[1],d0,dm,t,1.);tn=tangent(C[0],C[1],d0,dm,t,1.)
  else:
   s=(t-1)/cut;new=hermite(C[1],cc,dm,d1,s,cut);tn=tangent(C[1],cc,dm,d1,s,cut)
  # Source true basal region at/under grade exact: fade centerline change
  # above the actual original grade, not at an arbitrary world-z plane.
  f=smooth((t-t0)/transition);target=old+(new-old)*f
  if t>1:factor=1.
  else:
   ro=(1-t)*rad[0]+t*rad[1];factor=(rad[1]+(ro-rad[1])*(1-f))/ro
  oldt=(1-smooth((t-.7)/.6))*d0+smooth((t-.7)/.6)*d1
  tn=unit((1-f)*oldt+f*tn);delta=p-old
  if abs(t)<1e-13 or abs(t-end)<1e-13:return p.copy(),old
  return target+factor*rotate(delta,oldt,tn),target
 return fn,C,rad,dict(actual_source_base_mean_radius_m=float(rad[0]),actual_source_juvenile_mid_radius_m=float(rad[1]),actual_original_centerline_elbow_angle_deg=float(np.degrees(np.arccos(np.clip(unit(d0)@unit(d1),-1,1)))),actual_true_grade_material_fraction=t0,actual_basal_flare_material_transition=transition,actual_source_basal_segment_length_m=h)
def clip(poly,t,upper,pts,get):
 o=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  x=pts[a][1];y=pts[b][1];ina=x<=t+1e-13 if upper else x>=t-1e-13;inb=y<=t+1e-13 if upper else y>=t-1e-13
  if ina:o.append(a)
  if ina!=inb:
   q=(t-x)/(y-x);o.append(get((1-q)*pts[a][0]+q*pts[b][0],t))
 return [x for j,x in enumerate(o)if j==0 or x!=o[j-1]][:len(o)] if not(o and o[0]==o[-1])else [x for j,x in enumerate(o[:-1])if j==0 or x!=o[j-1]]
def subdivide_and_fair(v,F,fan,cut,priorR,aspect,fn):
 n,t,new,pr=build(v,F,fan,cut,priorR,aspect);lo=pr['actual_source_old_lower_triangles_retained'];split=pr['actual_source_clipped_triangles'];end=1+cut
 assert lo==22 and split==33;modified=t[:lo+split];retained=t[lo+split:];params={x:0. for x in range(11)};params.update({x:1. for x in range(11,22)})
 seam=np.unique(modified[modified>=len(v)]);assert len(seam)==22;params.update({int(x):end for x in seam})
 # Preserve all original old rows in provenance. Material-coordinate
 # partitions add shared edge intersections; original basal/terminal
 # seams remain byte-identical and surrounding old faces stay exact.
 pts=[(a.copy(),params.get(i,None))for i,a in enumerate(n)];index={tuple(np.round(pts[i][0],13))+(round(pts[i][1],13),):i for i in params}
 def get(p,x):
  key=tuple(np.round(p,13))+(round(x,13),)
  if key not in index:index[key]=len(pts);pts.append((p.copy(),float(x)))
  return index[key]
 cuts=sorted(set(np.linspace(0,1,25)[1:-1].tolist()+[1.]+np.linspace(1,end,21)[1:-1].tolist()))
 facesnew=[]
 for tri in modified:
  rem=[int(x)for x in tri]
  for c in cuts:
   if len(rem)<3:break
   low=clip(rem,c,True,pts,get);rem=clip(rem,c,False,pts,get)
   if len(set(low))>=3:
    facesnew.extend((low[0],low[j],low[j+1])for j in range(1,len(low)-1)if len({low[0],low[j],low[j+1]})==3)
  if len(set(rem))>=3:facesnew.extend((rem[0],rem[j],rem[j+1])for j in range(1,len(rem)-1)if len({rem[0],rem[j],rem[j+1]})==3)
 X=np.asarray([x[0]if x[1]is None else fn(x[0],x[1])[0]for x in pts],dtype='f4');T=np.concatenate((np.asarray(facesnew,dtype='i4'),retained));assert np.array_equal(X[seam],n[seam].astype('f4')) and np.array_equal(X[:11],n[:11].astype('f4')) and np.array_equal(X[retained],n[retained].astype('f4'))
 used=np.unique(T);mp=np.full(len(X),-1,dtype='i4');mp[used]=np.arange(len(used),dtype='i4');X=X[used];T=mp[T];N=len(facesnew)
 e=np.sort(np.concatenate((T[:,[0,1]],T[:,[1,2]],T[:,[2,0]])),axis=1);_,cnt=np.unique(e,axis=0,return_counts=True);assert np.all(cnt==2),np.unique(cnt,return_counts=True)
 return X,T,N,pr,n,t
def main(out):
 p=need(D/'dec28-jac-f15-four-juvenile-fresh-rooted-source-v2/fresh-jac-four-juvenile-rooted-f15-source.npz','f17be1ac18a3af19eb3b663999b3897597ec5738955c068522e739e8797c5d23')
 j=need(D/'dec28-jac-f15-four-juvenile-apex-source-v1/fresh-jac-f15-four-juvenile-apex-source-receipt.json','cba3b28d0177be0a2ef864e0ed4050ee8809ecb3160f1b0cb915afc32adff13b')
 r=need(p.parent/'fresh-jac-four-juvenile-rooted-f15-source-receipt.json','1128245ca83e8b026d61c65195291aad0ff7f41c41f35cf1db13d65fe1b3249e')
 prior=need(D/'dec28-jac-f15-curved-cylindrical-hypocotyl-source-v2/fresh-jac-f15-curved-cylindrical-hypocotyl-source-receipt.json','431868525656d0e6a2c1b7b8bda45ef0a1a69b6149d77c05b9921788d03e3795');assert not json.loads(prior.read_bytes())['actual_source_all_pass'];J=json.loads(j.read_bytes());R=json.loads(r.read_bytes());assert J['actual_new_apex_source_pass']and R['actual_all_four_joint_source_pass'];Z=dict(np.load(p,allow_pickle=False));v=Z['root_host_world'].astype('f8');F=faces(Z['root_host_faces_flat'],Z['root_host_face_offsets']);cut=J['actual_derived_cut_material_fraction'];g=R['actual_source_ground_pressure'];ground=Z['ground_basis'].astype('f8')+g*(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'));gt=[faces2tris(faces(Z['ground_corners'],Z['ground_offsets']),k)for k in(0,1)]
 fn,C,rad,meta=derive_map(v,cut,ground,gt)
 Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);host=[];rows=[];held=[]
 for fan,old in enumerate(J['actual_fan_rows']):
  X,T,N,pr,oldv,oldt=subdivide_and_fair(v,F,fan,cut,old['actual_historical_bud_radius_bound_m'],J['actual_prior_jac_bud_physical_axis_aspect'],fn)
  used=np.unique(oldt);mp=np.full(len(oldv),-1,dtype='i4');mp[used]=np.arange(len(used),dtype='i4');assert hd(oldv.astype('f4'))==old['actual_float32_candidate_geometry_sha256']and hd(oldv.astype('f4')[used])==old['actual_compacted_vertex_sha256']and hd(mp[oldt])==old['actual_compacted_triangle_sha256']
  # Changed physical source host against all actual host triangles. Adjacent
  # topological edges exempted only by exact shared vertex IDs.
  tri=X.astype('f8')[T];n,h=pairs(tri[:N],tri,Q);ii=h[:,0];jj=h[:,1];ok=(ii!=jj)&~np.any(T[ii,:,None]==T[jj,None,:],axis=(1,2));hh=np.unique(np.sort(np.column_stack((ii[ok],jj[ok])),axis=1),axis=0)
  if len(hh):held.append([fan,'new host self'])
  # Only changed stem surface touches terrain in genuine basal crossing;
  # retain actual root/terrain intersections at the old unmodified lower
  # zone; distinguish any newly raised root/soil contact above old grade.
  rootT=Q['indices'](3,11,fan);rr=[]
  for a,rt in enumerate(Z['six_active_roots_world'],1):
   rt=rt.astype('f8')[rootT];n2,k=pairs(tri[:N],rt,Q);witness=[];minburial=1.;maxold=0.;maxnear=0.
   for ai,bi in k:
    pts=Q['contact_points'](tri[ai],rt[bi]);sat_only=not len(pts)
    if sat_only:
     pts=closest_triangle_pair(tri[ai],rt[bi]);dist=float(np.linalg.norm(pts[0]-pts[1]));maxnear=max(maxnear,dist)
     if dist>Q['TOL']:held.append([fan,a,'SAT-only root distance',dist])
    hh0=np.minimum(*[terrain(pts[:,:2],ground,t)for t in gt]);burial=float(np.min(hh0-pts[:,2]));minburial=min(minburial,burial)
    # Actual root/host crossing must sit on the exact old, undeformed
    # basal source material patch, never a new root contact or upper leaf.
    oldbasal=oldv[oldt[:22]];oldgap=max(min(float(np.linalg.norm(p-point_triangle(p,t)))for t in oldbasal)for p in pts)
    maxold=max(oldgap,maxold)
    if burial<=0 or oldgap>Q['TOL']:held.append([fan,a,'actual root witness abovegrade or not old basal surface',burial,oldgap])
    witness.append(dict(new_tri=int(ai),root_tri=int(bi),SAT_only=sat_only,actual_min_ground_burial_m=burial,actual_old_basal_surface_max_gap_m=oldgap))
   rr.append(dict(axis=a,narrow_pairs=n2,actual_contact_pairs=len(k),actual_min_true_contact_burial_m=minburial,actual_max_old_basal_material_gap_m=maxold,actual_max_SAT_only_nearest_distance_m=maxnear,witnesses=witness))
  host.append((X,T,N,oldv,oldt));rows.append(dict(fan=fan,actual_changed_host_narrow_pairs=n,actual_changed_host_nonadjacent_self_pairs=len(hh),actual_root_checks=rr,actual_vertices=len(X),actual_triangles=len(T),actual_compact_host_sha256=hd(X),actual_compact_triangles_sha256=hd(T),actual_self_witnesses=hh[:8].tolist()))
 proofs=[x for x in R['actual_source_checks']if 'actual_original_source_actor'in x];assert len(proofs)==4
 worlds=[];shifts=[];actors=[]
 for i,proof in enumerate(proofs):
  P=Z[f'leaf_{i}_world'].astype('f8');T=Z[f'leaf_{i}_triangles'];u=proof['actual_original_source_actor']['station']*12;oldc=C[int(u)]*(1-u%1)+C[int(u)+1]*(u%1);newc=fn(oldc,u)[1];axis=unit(C[int(u)+1]-C[int(u)]);dr=unit(P[19]-P[18])
  if i==1:dr=unit(dr-axis*(dr@axis))
  oldr=hits(host[0][3][host[0][4]],oldc,dr);newr=hits(host[0][0].astype('f8')[host[0][1]],newc,dr)
  assert len(oldr)%2 and len(newr)%2 and len(oldr)==len(newr)
  delta=newc-oldc+dr*(newr[0]-oldr[0]);V=(P+delta).astype('f4');worlds.append(V);shifts.append(delta);actors.append((V,T));leafrow=dict(actor=i,actual_original_material_station=u/12,actual_old_exit_m=oldr.tolist(),actual_new_exit_m=newr.tolist(),actual_source_translation_xyz_m=delta.tolist(),actual_original_local_leaf_geometry_sha256=hd(Z[f'leaf_{i}_local']),actual_candidate_world_sha256=hd(V),fan_checks=[])
  for fan,(X,T0,N,_,_)in enumerate(host):
   n,h=pairs(V.astype('f8')[T],X.astype('f8')[T0],Q);ok=h[:,0]<36;bad=h[~ok];leafrow['fan_checks'].append(dict(fan=fan,actual_narrow_pairs=n,actual_finite_petiole_contacts=int(ok.sum()),actual_distal_contacts=len(bad)))
   if not ok.any()or len(bad):held.append([fan,i,'leaf seat'])
  for fan,gg in enumerate(gt):
   ng,hg=pairs(V.astype('f8')[T],ground[gg],Q)
   if len(hg):held.append([fan,i,'leaf ground',len(hg)])
  for fan in(0,1):
   rt=Q['indices'](3,11,fan)
   for k,rr in enumerate(Z['six_active_roots_world'],1):
    ng,hg=pairs(V.astype('f8')[T],rr.astype('f8')[rt],Q)
    if len(hg):held.append([fan,i,k,'leaf root',len(hg)])
  for k,(V0,T0) in enumerate(actors[:-1]):
   n,h=pairs(V.astype('f8')[T],V0.astype('f8')[T0],Q)
   if len(h):held.append([i,k,'leaf neighbor',len(h)])
  rows[0].setdefault('actual_source_leaf_reseat',[]).append(leafrow)
 result=dict(scope='Fresh f15 actual source stem curvature with real cylindrical taper and source material-station preserving translation re-seat. Source old root/tip and all four local donor shapes preserved. Figure4G of exact provisional species supports nearly straight cylindrical hypocotyl and actual early compound leaves. No invented old cotyledon or old native, no full lifecycle.',actual_source_hashes={str(x.relative_to(D)):sha(x)for x in(p,j,r,prior)},actual_hypocotyl_geometry=meta,actual_source_all_pass=not held,actual_held=held,actual_source_checks=rows)
 assert not out.exists();out.mkdir()
 if not held:
  X,T,*_=host[0];Z.update(apex_corrected_compact_host_world=X,apex_corrected_compact_host_triangles=T)
  for i,W in enumerate(worlds):
   Z[f'leaf_{i}_world']=W;delta=shifts[i].copy();delta[2]/=R['actual_source_f15_growth'];Z[f'leaf_{i}_fresh_carrier_location_xyz']=(Z[f'leaf_{i}_fresh_carrier_location_xyz'].astype('f8')+delta).astype('f4')
  arc=out/'fresh-jac-f15-curved-cylindrical-hypocotyl-source.npz';np.savez_compressed(arc,**Z);result.update(actual_source_archive_sha256=sha(arc),actual_source_archive_bytes=arc.stat().st_size,actual_source_array_members={k:dict(shape=list(w.shape),sha256=hd(w))for k,w in Z.items()})
 rec=out/'fresh-jac-f15-curved-cylindrical-hypocotyl-source-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),held,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
