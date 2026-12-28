"""Actual fresh terminal reproductive wood-to-panicle seamless single
closed structural component at qualified dry-grown shoots. Preserve
other floral donor components and actual stem centers. Source diagnostic."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire
from compose_dec28_silk_fresh_epigeal_to_alternate_juvenile_stages_v2 import pairs,K as CONTACT_KERNEL
def main(out):
 T=D/'dec28-jac-fresh-dry-reproductive-terminal-growth-v1';t=need(T/'fresh-jac-dry-reproductive-terminal-growth.npz','9c4e6c621a3f0fa0b5abea5f0964addd73cf61a4c50f818e88bffcd3a9f6d6af');tr=need(T/'fresh-jac-dry-reproductive-terminal-growth-receipt.json','ab54a0ca2bf7fab0a8489402563429dbf4bc5ee3e0c0f181d78c6fd4182c811d')
 H=D/'dec28-jac-fresh-mature-reproductive-donors-v1';h=need(H/'fresh-jac-mature-reproductive-donors.npz','beb11b21952c64b5e161b7943131f1a72c28454eb67cbc29350cf208e09aac8c');hr=need(H/'fresh-jac-mature-reproductive-donors-receipt.json','cfb96cab4c0a9d261abe1333d1b60fd565e78955e2909f843666db3d03f638ad')
 C=D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3';c=need(C/'fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c')
 E=D/'dec28-jac-fresh-actual-terminal-extension-seats-v1/fresh-jac-actual-terminal-extension-seats-receipt.json';e=need(E,'92fff587c08e55b052187449c6a67c881984b2b384e8497c71615f421f958bae')
 L=need(D/'dec28-jac-fresh-mature-sessile-winged-bipinnate-donors-v3/fresh-jac-mature-sessile-winged-bipinnate-donors.npz','cb5ddb030302984ad5bae06034839703f42d4ab8ecb433dd040e694cdd969cbc')
 A=json.loads(tr.read_bytes());Q=json.loads(e.read_bytes());ex={r['axis']:r for r in Q['actual_new_support_rows']};assert A['actual_selected_dry_axis_count']==10
 G=np.load(t,allow_pickle=False);W=np.load(h,allow_pickle=False);Z=np.load(c,allow_pickle=False);LV=np.load(L,allow_pickle=False);old=Z['actual_wood_ring_world'];off=Z['actual_wood_ring_offsets'];sh=Z['actual_wood_ring_shapes'];K={};exec(compile(CONTACT_KERNEL.read_bytes(),CONTACT_KERNEL.name,'exec'),K)
 wd={i:old[off[i]:off[i+1]].astype('f8') for i in range(len(sh))}
 for r in A['actual_rows']:ax=r['axis'];wd[ax]=G[f'axis_{ax:04d}_new_rings'].astype('f8').reshape(-1,3)
 boxes=np.asarray([[v.min(0),v.max(0)]for v in wd.values()]);actors=Z['source_actor_ids'];gate=Z['source_actor_gate'][1];leafs=[];leafdonors={k:LV[f"donor_{k}_vertices"]for k in range(2,7)}
 for i in np.flatnonzero(gate>0):
  k=int(Z['source_actor_donor_variants'][i]);tag=f'donor_{k}';V=leafdonors[k];M=Z['source_actor_world_basis'][i];loc=Z['source_actor_world_locations'][i];V=V@M.T+loc;leafs.append((i,V.min(0),V.max(0)))
 leaf_bounds=np.asarray([[lo,hi]for _,lo,hi in leafs]);answer=[];hold=[];archive={};selected=[]
 def edgeproof(F):
  E=np.concatenate((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]));S=np.sort(E,axis=1);U,ii,nn=np.unique(S,axis=0,return_inverse=True,return_counts=True);balance=np.bincount(ii,weights=np.where(E[:,0]<E[:,1],1,-1));return bool(np.all(nn==2)),bool(np.all(balance==0))
 for r in A['actual_rows']:
  ax=r['axis'];n,m=sh[ax];assert m==7;host=wd[ax];H0=host.reshape(n,m,3);hc=H0.mean(1);tangent=unit(hc[-1]-hc[-2]);u=H0[-1,0]-hc[-1];u=unit(u-tangent*(u@tangent));v=unit(np.cross(tangent,u));T0=np.column_stack((u,v,tangent));k=ex[ax]['fresh_donor_variant'];tags=[];OK=True
  for stage in('bud','anthesis'):
   tag=f'panicle_{k}_{stage}';don=W[tag+'_vertices'].astype('f8');df=W[tag+'_triangles'].copy();dm=W[tag+'_material_indices'];assert np.array_equal(W[tag+'_group_faces'][0],[0,56])
   # Exact old donor tube helper had BOTH cap windings reversed:
   # audited 14 directed boundary mismatches, undirected closure
   # intact. Correct only original distal primary cap winding here;
   # proximal cap is internal/removed anyway. No vertex changes.
   assert edgeproof(df[:56])==(True,False);df[42:56]=df[42:56,::-1];assert edgeproof(df[:56])==(True,True)
   c0=don[28];axis=unit(don[29]-c0);x=unit(don[0]-c0);y=unit(np.cross(axis,x));B=np.column_stack((x,y,axis));M0=T0@B.T;assert np.max(abs(M0.T@M0-np.eye(3)))<1e-7 and np.linalg.det(M0)>.99999
   # Exact final grown parent cap, exactly aligned donor ring and real
   # living 1.9mm-long connecting segment. Remove ONLY two enclosed
   # old caps, not any original exterior wood/donor tissue.
   d=(don-c0)@M0.T+hc[-1]+tangent*.0019
   if ((np.cross(H0[-1,0]-hc[-1],H0[-1,1]-hc[-1])@tangent)*(np.cross(d[0]-d[:7].mean(0),d[1]-d[:7].mean(0))@tangent))<=0:hold.append([ax,stage,'opposite exact ring winding']);OK=False;break
   V=np.concatenate((host,d));N=len(host);BR=[]
   for j in range(m):
    q=(j+1)%m;a0=N-m+j;b0=N-m+q;c0=N+j;d0=N+q;BR.extend(((a0,b0,d0),(a0,d0,c0)))
   BR=np.asarray(BR,dtype='i4');F0=wire(n,m,0);origcap=F0[-(m-2):];assert np.all(origcap>=N-m)
   dbase=np.arange(42,49);assert np.all(df[dbase,-1]==28);keep=np.ones(len(df),dtype=bool);keep[dbase]=False;F=np.concatenate((F0[:-(m-2)],BR,df[keep]+N));mat=np.concatenate((np.full(len(F0)-(m-2),9,dtype='i4'),np.full(len(BR),0,dtype='i4'),dm[keep]));P=V[F];areas=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)*.5
   structure=F[:len(F0)-(m-2)+len(BR)+49];closed,orient=edgeproof(structure);allclosed,_=edgeproof(F)
   if not closed or not orient or not allclosed or areas.min()<=1e-14:hold.append([ax,stage,'joined structural topology/orientation or area',closed,orient,allclosed,float(areas.min())]);OK=False;break
   # Actual new donor and seam vs own external stem triangles, both
   # original host side triangulations. Shared seam edges exempt only.
   checks=[];bad=0;Pdon=np.concatenate((V[BR],d[df]));lo=Pdon.min((0,1));hi=Pdon.max((0,1));near=np.flatnonzero(np.all((boxes[:,0]<=hi+1e-8)&(boxes[:,1]>=lo-1e-8),axis=1));near=near[near!=ax]
   for fan in (0,1):
    f0=wire(n,m,fan);f0=f0[:-(m-2)];Own=host[f0];nn,hit=pairs(V[BR],Own,K);self0=0
    for i,j in hit:
     if not np.intersect1d(BR[i],f0[j]).size:self0+=1
    # exclude old donor basal cap from all actual external checks.
    nn1,hit1=pairs(d[df[keep]],Own,K);self0+=len(hit1);other=0;nn+=nn1
    for j in near:
     tt=wd[int(j)][wire(*sh[int(j)],fan)];nn2,h0=pairs(Pdon,tt,K);nn+=nn2;other+=len(h0)
    checks.append([fan,nn,self0,other]);bad+=self0+other
   if bad:hold.append([ax,stage,'strict panicle/seam-to-wood contact',checks]);OK=False;break
   # Conservative dry foliage bounds: if any actual attached donor AABB
   # intersects this panicle, retain held (no hidden inter-leaf collision).
   leafhit=np.flatnonzero(np.all((leaf_bounds[:,0]<=hi)&(leaf_bounds[:,1]>=lo),axis=1))
   if len(leafhit):hold.append([ax,stage,'actual dry opposite compound-leaf bounding envelope intersects', [int(actors[leafs[i][0]])for i in leafhit]]);OK=False;break
   tags.append(dict(stage=stage,actual_combined_vertices=V.astype('f4'),actual_combined_triangles=F,actual_material_indices=mat,actual_source_donor_pose=M0,actual_donor_translation=(hc[-1]+tangent*.0019-don[28]@M0.T),actual_checks=checks,actual_min_triangle_area_m2=float(areas.min()),actual_flower_bounds=[lo.tolist(),hi.tolist()]))
  if not OK:continue
  # All ten are geographically distinct, still test direct bounding
  # overlap of selected simultaneous panicle pairs to avoid duplicate site.
  if any(np.all(np.asarray(tags[1]['actual_flower_bounds'][0])<=np.asarray(b['actual_flower_bounds'][1]))and np.all(np.asarray(b['actual_flower_bounds'][0])<=np.asarray(tags[1]['actual_flower_bounds'][1]))for _,b in selected):hold.append([ax,'simultaneous adult panicle conservative bounds']);continue
  selected.append((ax,tags[1]));stage_rows=[]
  for z in tags:
   stage=z['stage'];prefix=f'axis_{ax:04d}_{stage}';archive[prefix+'_vertices']=z.pop('actual_combined_vertices');archive[prefix+'_triangles']=z.pop('actual_combined_triangles');archive[prefix+'_material_indices']=z.pop('actual_material_indices');z['actual_source_donor_pose']=z['actual_source_donor_pose'].tolist();z['actual_donor_translation']=z['actual_donor_translation'].tolist();stage_rows.append(z)
  answer.append(dict(axis=ax,variant=k,actual_old_exterior_source_wood_unchanged_from_qualified_growth=True,actual_internal_caps_only_removed=[int(m)-2,7],actual_original_primary_tip_cap_face_winding_corrected=7,actual_bridge_faces=2*int(m),actual_stages=stage_rows))
 assert len(answer)+len(hold)==len(A['actual_rows'])
 assert not out.exists();out.mkdir();p=out/'fresh-jac-dry-terminal-panicle-join.npz';np.savez_compressed(p,**archive);r=out/'fresh-jac-dry-terminal-panicle-join-receipt.json';r.write_text(json.dumps(dict(scope='Actual qualified fresh grown dry terminal shoot and original fresh species donor connected as one oriented closed structural tissue shell by exact real 7-to-7 ring extension. Old parent/donor exterior vertex geometry unchanged, only internal caps removed and exact original erroneous distal primary cap winding corrected. Source selected bud/anthesis discrete geometry, actual wood strict both fans and conservative known dry foliage bounds. Panicle internal flower contacts, continuous bud expansion, later wet seat readaptations, full coverage, old pre-affine, native/art held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(t,tr,h,hr,c,e,L,CONTACT_KERNEL)},actual_source_subset_pass=bool(answer),actual_original_whole_coverage_hold_preserved=True,actual_new_dry_growth_candidates=len(A['actual_rows']),actual_qualified_structural_join_count=len(answer),actual_rows=answer,actual_holds=hold,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in archive.items()}),indent=2)+'\n');print(sha(r),len(answer),len(hold),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
