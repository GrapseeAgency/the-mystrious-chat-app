"""Actual original source Albizia f553 flowering cohort. Full physical donor
anthesis geometry (individual free stamens) on exact actual seasonal wood/
leaf scaffold, adaptive measured proximal peduncle ring only. All original
flower IDs/timing preserved. Exact full old foliage and raw other wood,
conservative entire other flower/fruit scope. No visual/native claim."""
from pathlib import Path
import json,sys
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
from compose_dec29_jac_fresh_lower_mature_crown_opposite_compounds_v2 import fastpairs,CK
def main(out):
 C=need(D/'dec29-silk-fresh-adult-nonterminal-canopy-recovery-v1/fresh-silk-adult-nonterminal-canopy-recovery.npz','ad700a65fc7444913b0e5d035188068df70ca4a44bd9be68d4bbc6639e122e7d');P=need(D/'dec28-silk-fresh-mature-leaf-instancing-partition-v1/fresh-silk-mature-leaf-instancing-partition-source.npz','0cf2581967b60fd42c3dcbe01844de931ae2411f63897e6aed592a231093b83a');A=need(D/'dec28-silk-fresh-mature-reproductive-canopy-seating-v1/fresh-silk-mature-reproductive-canopy-source.npz','2e7548542f96af86505965a4c49a8784f4e7e6a6d79f3aaaf6b8050b8fbbefad');AR=need(A.parent/'fresh-silk-mature-reproductive-canopy-source-receipt.json','3f30ad487562f6869e58294026f8bafc3f162f93e550c865d38ced4a59c25c0e');B=need(D/'dec28-silk-fresh-mature-reproductive-donors-v2/fresh-silk-mature-reproductive-donors.npz','6163926b6f61d9a3f27aa5529999ff0f833f60af09cf6ee5d7131e9a8f9aaa52');BR=need(B.parent/'fresh-silk-mature-reproductive-donors-receipt.json','4abc4324d2971da5b17cc02c821e47f3fca9062d68b41e3a973063d57df93ead')
 Z=np.load(C);Q=np.load(P);X=np.load(A);O=np.load(B);J=json.loads(AR.read_bytes());K={};exec(compile(CK.read_bytes(),CK.name,'exec'),K);tol=K['TOL'];f=1;assert Z['source_frames'][f]==X['source_frames'][f]==553 and np.all(X['source_flower_selected_stage'][f]==2);W=Z['actual_wood_ring_world'][f];off=Z['actual_wood_ring_offsets'];S=Z['actual_wood_ring_shapes'];wood=[W[off[i]:off[i+1]].astype('f8')for i in range(len(S))];wb=np.array([[v.min(0),v.max(0)]for v in wood]);loc=Z['source_actor_world_locations'][f];basis=Z['source_actor_world_basis'][f];radii=Z['source_actor_parent_radius_and_petiole_base'][f];variants=Z['source_actor_donor_variants'];ids=Z['source_actor_ids'];cache={};corn={}
 def corners(v):
  a=v.min(0);b=v.max(0);return np.array([[x,y,z]for x in(a[0],b[0])for y in(a[1],b[1])for z in(a[2],b[2])])
 for k in range(2,7):
  t=f'donor_{k}';d={n:Q[t+'_'+n]for n in('root_vertices','root_triangles','root_adaptive_vertex_indices','root_center_vertex_index','distal_vertices','distal_triangles')};cache[k]=d;corn[k]=corners(np.concatenate((d['root_vertices'],d['distal_vertices'])))
 active=np.flatnonzero(Z['source_actor_gate'][f]);lb=np.asarray([[q.min(0),q.max(0)]for i in active for q in[corn[int(variants[i])]@basis[i].T+loc[i]]])
 def oldleaf(i):
  d=cache[int(variants[i])];v=d['root_vertices'].astype('f8').copy();ix=d['root_adaptive_vertex_indices'];c=v[int(d['root_center_vertex_index'])];v[ix]=c+(v[ix]-c)*radii[i,2];return np.concatenate(((v@basis[i].T+loc[i])[d['root_triangles']],(d['distal_vertices'].astype('f8')@basis[i].T+loc[i])[d['distal_triangles']]))
 fl=X['source_flower_location'][f];fb=X['source_flower_basis'][f];fv=X['source_flower_variants'];fa=X['source_flower_axis'];fid=X['source_qualified_flower_indices'];rad=X['source_true_flower_parent_radius_and_peduncle_base'][f];fcache={};fco={}
 for k in range(6):
  tag=f'flower_{k}_anthesis';d={n:O[tag+'_'+n]for n in('vertices','triangles','material_indices')};fcache[k]=d;fco[k]=corners(d['vertices'])
 boxes=np.asarray([[q.min(0),q.max(0)]for i,k in enumerate(fv)for q in[fco[int(k)]@fb[i].T+fl[i]]]);mp={int(x):i for i,x in enumerate(fid)};fruit=[]
 for i,row in enumerate(J['actual_fruit_rows']):
  if not X['source_single_fruit_states'][f,i,0]:continue
  tag=f"pod_{row['actual_persistent_single_shell_donor']}_single_closed";q=corners(O[tag+'_vertices']);pose=X['source_single_fruit_world_pose'][f,i];q=q@pose[3:].reshape(3,3).T+pose[:3];fruit.append([q.min(0),q.max(0)])
  h=mp[int(row['new_fertile_floret_source_head_index'])];q=corners(X['source_persistent_fruit_support_local'][i])@fb[h].T+fl[h];fruit.append([q.min(0),q.max(0)])
 fruit=np.asarray(fruit);assert len(fruit)>0
 def overlaps(box,lo,hi):return np.flatnonzero(np.all((box[:,0]<=hi+tol)&(box[:,1]>=lo-tol),axis=1))
 eligible=[]
 for i,(lo,hi)in enumerate(boxes):
  peer=[int(x)for x in overlaps(boxes,lo,hi)if x!=i];fruitnear=overlaps(fruit,lo,hi)
  if len(peer)>2 or len(fruitnear):continue
  leaves=overlaps(lb,lo,hi);other=[int(x)for x in overlaps(wb,lo,hi)if x!=fa[i]];eligible.append((len(peer),len(leaves)+len(other),-float(np.linalg.norm(fl[i,:2])),i))
 eligible.sort();prior=D/'dec29-silk-actual-f553-flowering-cohort-v3';pr=need(prior/'silk-actual-f553-flowering-cohort-receipt.json','541f3a0832d0d822ef8595eb50ffe456fc97009991d62d40fac6a13ee2b4a83d');pa=need(prior/'silk-actual-f553-flowering-cohort.npz','3dc3dc66e86f96104365d4ca9ef8681b2e36c0c3dc3966b3fa4ad45a3bc57fbb');P0=np.load(pa);Pj=json.loads(pr.read_bytes());assert Pj['actual_complete_qualified_flower_cohort_count']==85
 rows=[];held=list(Pj['actual_holds']);arr={};prior_rows={r['actual_original_flower_source_index']:r for r in Pj['actual_rows']};oldholds={int(r[0])for r in held};assert not set(prior_rows)&oldholds
 def compact(i,ratio,nominal,V,F,material,row):
  actor=int(fid[i]);pref=f'flower_{actor:04d}';arr[pref+'_location']=fl[i];arr[pref+'_basis']=fb[i];arr[pref+'_root_ratio']=np.asarray(ratio,dtype='f8');row=dict(row);row.update(actual_compact_donor_variant=int(fv[i]),actual_compact_source_location=fl[i].tolist(),actual_compact_source_basis=fb[i].tolist(),actual_source_nominal_root_radius_m=nominal,actual_compact_world_geometry_sha256=hd(V),actual_exact_donor_faces_sha256=hd(F),actual_exact_donor_material_indices_sha256=hd(material));rows.append(row)
 
 prospective=[q for q in eligible if q[0]>0][:48];attempts=0
 for _,_,_,i in [q for q in eligible if q[0]==0]+prospective:
  k=int(fv[i]);actor=int(fid[i]);ax=int(fa[i]);d=fcache[k];v=d['vertices'].astype('f8').copy();nominal=float(np.linalg.norm(v[:6,:2],axis=1).max());measured=float(rad[i,1]);ratio=min(measured,nominal)/nominal;assert 0<ratio<=1 and nominal>0;v[:6,:2]*=ratio;V=(v@fb[i].T+fl[i]).astype('f4');F=d['triangles'];tri=V.astype('f8')[F];lo=tri.min((0,1));hi=tri.max((0,1));hostrows=[];bad=False
  if actor in prior_rows:
   pref=f'flower_{actor:04d}';assert np.array_equal(fl[i],P0[pref+'_location'])and np.array_equal(fb[i],P0[pref+'_basis'])and float(P0[pref+'_root_ratio'])==ratio and hd(V)==prior_rows[actor]['actual_compact_world_geometry_sha256'] and hd(F)==prior_rows[actor]['actual_exact_donor_faces_sha256'] and hd(d['material_indices'])==prior_rows[actor]['actual_exact_donor_material_indices_sha256'];compact(i,ratio,nominal,V,F,d['material_indices'],prior_rows[actor]);continue
  if actor in oldholds:continue
  for fan in(0,1):
   T=wood[ax][wire(*S[ax],fan)];n,h=fastpairs(tri,T,K);contact=F[h[:,0]]if len(h)else np.empty((0,3),'i4');ok=bool(len(h)>0 and np.all(np.isin(contact,np.r_[np.arange(12),24])));hostrows.append([fan,n,len(h),ok])
   if not ok:bad=True
  if bad:held.append([actor,'actual finite proximal peduncle support',hostrows]);continue
  actualother=[]
  for a0 in overlaps(wb,lo,hi):
   if a0==ax:continue
   for fan in(0,1):
    n,h=fastpairs(tri,wood[a0][wire(*S[a0],fan)],K);actualother.append([int(a0),fan,n,len(h)])
    if len(h):bad=True;break
   if bad:break
  if bad:held.append([actor,'other actual wood',actualother]);continue
  leafrows=[]
  for n0 in overlaps(lb,lo,hi):
   i0=int(active[n0]);T=oldleaf(i0);n,h=fastpairs(tri,T,K);leafrows.append([int(ids[i0]),n,len(h)])
   if len(h):bad=True;break
  if bad:held.append([actor,'old full compound leaf',leafrows]);continue
  peerrows=[];assert not len(overlaps(fruit,lo,hi));peer_ids=[int(x)for x in overlaps(boxes,lo,hi)if x!=i];assert len(peer_ids)<=2
  for j in peer_ids:
   dk=fcache[int(fv[j])];vv=dk['vertices'].astype('f8').copy();nomj=float(np.linalg.norm(vv[:6,:2],axis=1).max());vv[:6,:2]*=min(float(rad[j,1]),nomj)/nomj;P1=(vv@fb[j].T+fl[j]).astype('f4').astype('f8')[dk['triangles']];n,h=fastpairs(tri,P1,K);peerrows.append([int(fid[j]),n,len(h)]);bad=bad or bool(len(h))
   if bad:break
  if bad:held.append([actor,'actual original overlapping flowering head',peerrows]);continue
  row=dict(actual_original_flower_source_index=actor,actual_source_axis=ax,actual_source_station=float(X['source_flower_station'][i]),actual_donor_variant=k,actual_peduncle_root_scale=ratio,actual_source_nominal_root_radius_m=nominal,actual_seated_root_radius_m=measured,actual_original_source_events=X['source_flower_events'][i].tolist(),actual_host_both_fans=hostrows,actual_other_wood_rows=actualother,actual_old_complete_leaf_rows=leafrows,actual_no_possible_visible_fruit_bounds=True,actual_all_possible_original_flower_pair_rows=peerrows,actual_original_distal_source_unchanged=True);compact(i,ratio,nominal,V,F,d['material_indices'],row)
  if len(rows)%24==0:print('qualified complete original flowering sites',len(rows),'held',len(held),flush=True)
 assert not out.exists();out.mkdir();rec=out/'silk-actual-f553-flowering-cohort-receipt.json';result=dict(scope='Actual original mature Albizia f553 1183 flowering source candidates; full real anthesis geometry with adaptive measured proximal ring only. Distal donor, historical actor IDs, source material stations/events unchanged. Exact both source fan finite proximal contact only, other raw wood/full old adult foliage strict contacts and exact narrow checks for up to two overlapping original flowering heads, conservative visible fruit/retained head bounds. New additional prospective foliage and continuous/native/art not covered.',source_hashes={str(x.relative_to(R)):sha(x)for x in(C,P,A,AR,B,BR,CK,pr,pa)},actual_total_original_f553_visible_flower_count=len(fid),actual_total_original_f553_leaf_count=len(active),actual_broad_fruit_excluded_up_to_two_peer_candidate_count=len(eligible),actual_complete_qualified_flower_cohort_count=len(rows),actual_source_pass=bool(rows),actual_prior_85_source_replayed_exact_without_retesting=True,actual_new_bounded_peer_candidate_count=len(prospective),actual_compact_instance_reconstructive_recipe="Exact actual donor variant, location, basis and measured root ring ratio; original donor vertices branch root first6 xy multiplied only, world = (v @ basis.T + location).astype(float32), expected exact world and face/material hashes per row. No replicated expanded mesh required.",actual_rows=rows,actual_holds=held)
 if rows:
  p=out/'silk-actual-f553-flowering-cohort.npz';np.savez_compressed(p,**arr);result.update(actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()})
 rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),len(rows),len(eligible),len(held),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
