#!/usr/bin/env python3
"""Full original mature leaf ground-source recheck using conservative actual
old/new adult root wind envelope vs entire actual physically laid donor.
Retain previous land exactly if strict direct root-vs-donor clearance passes.
No fake burial or inflated leaf size; no Blender run."""
import sys,json,math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;B=P.parent;J=B/'paired-native-r10C-first-year-true-donor-root-clear-source-study';sys.path.insert(0,str(J))
from actual_first_cycle_native_clock_donor_direct_root_clear import *
from actual_petiole_lifetime_frame_source import R3
from actual_r6_mature_litter_donor_floor_census import oldground
P=Path(__file__).resolve().parent;PR=B/'paired-native-r10C-mature-real-leaf-contact-rebind-source-study'

def run(k):
 assert np.__version__=='2.2.4'
 if k=='ginkgo':from root_crest_true_exposed_taper_v2 import reshape
 else:from root_crest_true_exposed_taper import reshape
 _,_,meta,dense,off,flat,roles,hosts,spec=read_inputs(B,k);from botanical_geometry import lamina
 keys,raw=actual(k,[19]);adult=keys[19];nv=len(adult)-96;roots,rids,trunk,_=source_arrays(meta,dense,off,flat);params,O0,F0,M0,aff,v=layout(roots,adult[:nv],off,flat,roles);tri,_=local_face_triangles(v,O0,F0,np.r_[rids,np.arange(nv,v,dtype=np.int32)],trunk[:10][trunk[:10]>=0]);certfile=C/(f'{k}-Actual-R8L-True-Exposed-Crest-Taper-v2-All39-Source-Gate.json'if k=='ginkgo'else f'{k}-Actual-R8L-True-Exposed-Crest-Taper-All39-Source-Gate.json');cert=json.loads(certfile.read_bytes());assert not cert['failures'];future,_=reshape(adult,roots,params,1.);assert digest(future)==cert['actual_all39_source_keys'][-1]['actual_new_candidate_source_key_or_midpoint_sha256']and np.array_equal(adult[hosts],future[hosts])
 u=soil_grid();grid=grade(u[None,:],u[:,None]);L=floor_lipschitz(u,grid);bound=[]
 for x in (adult,future):
  p=x[tri].astype(float);top=p[:,:,2].max(1);wind=1.09*.28*np.clip(np.maximum(top,0.)/spec['height'],0.,1.)**1.72;lo=p[:,:,:2].min(1)-wind[:,None]-.002;hi=p[:,:,:2].max(1)+wind[:,None]+.002;lower=cell_bound(u,grid,lo,hi,'min');keep=top>lower-.0003;bound.append((lo[keep],hi[keep],top[keep]))
 rmin=np.min(np.stack([q[0].min(0)for q in bound]),axis=0)-.003;rmax=np.max(np.stack([q[1].max(0)for q in bound]),axis=0)+.003
 previous=PR/f'{k}-Actual-Current-R9B-And-Proved-R10C-Mature-Ground-Physical-Rebind.json';pd=json.loads(previous.read_bytes());assert pd['actual_proved_R10C_root_cap_source_full39_sha256']==sha(certfile);cache=B/R3[k]['cache']/'Original-Organ-Rows.json';allrows=[q for q in json.loads(cache.read_bytes())[0]if q['spur']!=-1];assert sha(cache)==pd['actual_original_row_cache_sha256'];proof=[];count=0
 donorfile=B/'paired-native-r10C-first-cycle-actual-clock-source-study'/f'{k}-Actual-R9B-Native-First-Cycle-Donor-Geometry-Source.json';donor=json.loads(donorfile.read_bytes());assert donor['actual_native_master_sha256']==pd['actual_current_R9B_native_master_sha256']
 for i,prior_entry in enumerate(pd['actual_exact_original_actor_fields']):
  oldfile=F/f'{k}-Actual-R6-Mature-Ground-Contact-Actor{i}-Readable-Field.json';old=json.loads(oldfile.read_bytes());df=PR/prior_entry['file'];assert sha(df)==prior_entry['sha256'];delta=json.loads(df.read_bytes());assert sha(oldfile)==delta['actual_original_R6_readable_physical_contact_field_sha256'];rows=[q for q in allrows if q['variant']==i];sid=np.asarray([q['index']for q in rows],np.int32);host=np.asarray([q['host']for q in rows],np.int32);birth=np.asarray([q['age']for q in rows],np.float32).astype(float);sz=np.asarray([q['scale']for q in rows],np.float32);phase=np.asarray([q['phase']for q in rows],np.float32).astype(float);orig=oldground(rows,adult);assert digest(sid)==old['original_stable_id_order_sha256']and digest(orig)==old['original_exact_adult_ground_field_sha256'];land=orig.copy();land[:,2]=np.asarray(old['ground_height_m_original_row_order'],np.float32);by={int(v):j for j,v in enumerate(sid)}
  for a,x,y in old['actual_wood_deflected_nearby_landing_xy_m']:land[by[a],:2]=(x,y)
  assert digest(land)==delta['actual_prior_physically_landed_mature_field_sha256']
  for r in delta['actual_readable_source_exact_old_new_landing_deltas']:
   j=by[r['original_stable_id']];assert np.array_equal(land[j],np.asarray(r['old_exact_physical_seat_m'],np.float32));land[j]=np.asarray(r['new_exact_physical_seat_m'],np.float32)
  assert digest(land)==delta['actual_new_both_current_and_proposed_roots_clear_mature_field_sha256'];new=land.copy();enable=(sm(birth,birth+.071,1.)*sm(.055,.175,adult[host,2].astype(float))).astype(np.float32);scale=(sz*enable).astype(np.float32);active=np.flatnonzero(scale>.018);assert digest(enable)==delta['actual_original_unchanged_mature_release_enable_sha256'];V,F0,_=lamina(k,i);V=np.asarray(V,np.float32);assert digest(V)==donor['actual_exact_original_native_donor_variants'][f'OBTrue {k} leaf {i} | lamina and veins']['actual_native_position_sha256'];D=donor_diameter(V,F0);changed=[];near_count=0;min_root_clear=1e9;min_floor_gap=1.
  for batch in range(0,len(active),128):
   ix=active[batch:batch+128];ph=phase[ix];rotations=rot(np.column_stack((.14*np.sin(ph),.12*np.sin(ph*13.),ph*math.tau)));ve=np.einsum('nij,kj->nki',rotations,V.astype(float))*scale[ix,None,None];xy=ve[:,:,:2]+land[ix,None,:2].astype(float);lo=xy.min(1)-.00025;hi=xy.max(1)+.00025;near=np.flatnonzero(np.all((lo<=rmax)&(hi>=rmin),axis=1))
   def contacts(j,seatxy,existingZ=None):
    c=np.asarray(seatxy,np.float32).astype(float);C0=ve[j,:,:2]+c;l=C0.min(0)-.00025;h=C0.max(0)+.00025;tt=[]
    if not (np.any(h<rmin)or np.any(l>rmax)):
     for r0,r1,r2 in bound:
      ok=np.all((l<=r1)&(h>=r0),axis=1)
      if np.any(ok):tt.append(float(np.max(r2[ok])))
    top=max(tt,default=-1.);_,f=soil_floor_bounds(C0[:,0],C0[:,1]);height=float(np.float32(np.max(f-ve[j,:,2])+L*D*float(scale[ix[j]])+.00035))if existingZ is None else float(existingZ);gap=float(np.min(ve[j,:,2]+height-f));bottom=float(ve[j,:,2].min()+height);return bottom>=top+.00010 and gap>=L*D*float(scale[ix[j]])+.00034,c,height,top,bottom,gap
   for j in near:
    near_count+=1;si=int(ix[j]);q=land[si,:2].astype(float);ok,c,z,top,bottom,gap=contacts(j,q,float(land[si,2]))
    if not ok:
     # First try exact same XY with corrected true floor. Then only nearby
     # physical drift if root intersects the actual lowest whole donor.
     ok,c,z,top,bottom,gap=contacts(j,q)
     travel=q-adult[host[si],:2].astype(float);travel/=max(1e-12,float(np.linalg.norm(travel)));normal=q-(rmin+rmax)*.5;normal/=max(1e-12,float(np.linalg.norm(normal)));normal=normal if np.linalg.norm(normal)>.5 else travel;ds=[]
     for a in (0.,.55,-.55,1.05,-1.05,1.55,-1.55,math.pi):
      cs,sn=math.cos(a),math.sin(a);ds.append(np.asarray([cs*normal[0]-sn*normal[1],sn*normal[0]+cs*normal[1]]))
     if not ok:
      for step in (.025,.05,.075,.10,.125,.15,.20,.25):
       ok,c,z,top,bottom,gap=contacts(j,q+step*travel)
       if ok:break
     if not ok:
      for step in (.06,.09,.13,.19,.25,.33,.42,.53,.66,.82):
       for dr in ds:
        ok,c,z,top,bottom,gap=contacts(j,q+step*dr)
        if ok:break
       if ok:break
     if not ok:
      lv=ve[j,:,:2].min(0);hv=ve[j,:,:2].max(0);dirs=[np.asarray([rmin[0]-(q[0]+hv[0])-.012,0.]),np.asarray([rmax[0]-(q[0]+lv[0])+.012,0.]),np.asarray([0.,rmin[1]-(q[1]+hv[1])-.012]),np.asarray([0.,rmax[1]-(q[1]+lv[1])+.012])];ok,c,z,top,bottom,gap=contacts(j,q+min(dirs,key=lambda d:np.linalg.norm(d)))
     shift=float(np.linalg.norm(c-q));assert ok and shift<1.25,('actual strict donor-root local clearance',int(sid[si]),shift);new[si]=[c[0],c[1],z];assert not np.array_equal(new[si],land[si]);changed.append({'original_stable_id':int(sid[si]),'prior_exact_ground_m':land[si].astype(float).tolist(),'new_exact_F32_ground_m':new[si].astype(float).tolist(),'actual_nearby_local_deflection_m':shift,'actual_whole_donor_bottom_m':bottom,'actual_current_future_root_swept_top_m':top,'actual_strict_clearance_m':bottom-top,'actual_exact_donor_floor_gap_m':gap})
    assert ok and bottom-top>=.0001;min_root_clear=min(min_root_clear,bottom-top)
   real=ve+new[ix,None,:].astype(float);_,terrain=soil_floor_bounds(real[:,:,0],real[:,:,1]);gap=np.min(real[:,:,2]-terrain,axis=1);required=L*D*scale[ix].astype(float)+.00034
   # Prior physically committed original seats are retained only while the
   # exact stock native F32 scale and original true soil triangle bound pass.
   assert np.all(gap>=required),(k,i,int(np.sum(gap<required)),float(np.min(gap-required)));min_floor_gap=min(min_floor_gap,float(gap.min()))
  assert len(changed)==int(np.count_nonzero(np.any(new!=land,axis=1)));count+=len(active)
  f=P/f'{k}-Actual-R10C-Mature-Actor{i}-Direct-Donor-Root-Contact-Delta.json';d={'schema':'anuxeve.rare-tree.mature-direct-whole-donor-root-clear-extra-ground-delta.v2','species':k,'variant':i,'actual_prior_original_ground_delta_source_sha256':sha(df),'actual_prior_exact_F32_ground_field_sha256':digest(land),'actual_new_F32_ground_field_sha256':digest(new),'actual_same_original_native_stable_id_order_sha256':digest(sid),'actual_same_original_native_enable_sha256':digest(enable),'actual_same_original_native_F32_frozen_scale_sha256':digest(scale),'actual_same_mature_released_rows':len(active),'actual_root_near_live_donor_rows_screened':near_count,'actual_true_donor_min_conservative_root_clearance_m':min_root_clear,'actual_whole_native_donor_min_soil_gap_m':min_floor_gap,'actual_strict_additional_only_changed_rows':len(changed),'actual_ground_delta_rows':changed};f.open('x').write(json.dumps(d,sort_keys=True,indent=2)+'\n');proof.append({'file':f.name,'bytes':f.stat().st_size,'sha256':sha(f),'actual_native_released_rows':len(active),'actual_new_strict_affected_rows':len(changed),'actual_min_conservative_root_clearance_m':min_root_clear});print(k,i,len(active),len(changed),min_root_clear,sha(f),flush=True)
 assert count==pd['actual_total_mature_same_original_release_rows'];d={'schema':'anuxeve.rare-tree.actual-current-R9B-proved-R10C-whole-mature-original-donor-direct-root-clear-v2.v1','species':k,'actual_original_R9B_current_source_sha256':pd['actual_current_R9B_native_master_sha256'],'actual_original_R9B_current_stock_sha256':pd['actual_current_R9B_native_stock_sha256'],'actual_R10C_proved_root_source_sha256':sha(certfile),'actual_original_R10C_prior_ground_delta_source_sha256':sha(previous),'actual_original_native_donor_source_sha256':sha(donorfile),'actual_native_current_stock_numpy':np.__version__,'actual_same_original_native_mature_stable_release_rows':count,'actual_strict_further_ground_delta_rows':sum(x['actual_new_strict_affected_rows']for x in proof),'actual_each_native_actor_delta':proof,'scope':'Every original physical mature leaf row keeps exact R10C previous F32 seat when actual old/new adult root face full wind AABB and entire real donor lowest point are separated by explicit 0.1mm margin, full true soil donor triangle bound independently passed. Correct only measured remaining nearby seats. No new native run or in-flight collision/optical claim.'};q=P/f'{k}-Actual-R10C-Mature-Direct-Donor-Root-Clear-Source.json';q.open('x').write(json.dumps(d,sort_keys=True,indent=2)+'\n');print(k,sha(q),count,d['actual_strict_further_ground_delta_rows'],flush=True)
if __name__=='__main__':run(sys.argv[1])
