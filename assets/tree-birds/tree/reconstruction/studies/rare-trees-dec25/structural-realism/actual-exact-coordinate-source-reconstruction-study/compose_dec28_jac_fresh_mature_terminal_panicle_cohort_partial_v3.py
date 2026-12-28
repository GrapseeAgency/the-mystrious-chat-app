"""One true new terminal panicle per qualified source flowering shoot,
not 2644 multi-flower panicles. All old actor anchors remain distinct in
historical custody. Source static pre-affine f451 adult stage only."""
import json,sys,math
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit,hits
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire,scalar
def main(out):
 A=need(R/'cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3')
 B=D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3';b=need(B/'fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c');br=need(B/'fresh-jac-mature-static-canopy-seasonal-source-receipt.json','1700de9cb638cacff6055ad0ef5f744f0387be3869bbb63046ffcc2df927cd6d')
 H=D/'dec28-jac-fresh-mature-reproductive-donors-v1';h=need(H/'fresh-jac-mature-reproductive-donors.npz','beb11b21952c64b5e161b7943131f1a72c28454eb67cbc29350cf208e09aac8c');hr=need(H/'fresh-jac-mature-reproductive-donors-receipt.json','cfb96cab4c0a9d261abe1333d1b60fd565e78955e2909f843666db3d03f638ad')
 J=json.loads(A.read_bytes());K=json.loads(hr.read_bytes());Z=np.load(b,allow_pickle=False);W=np.load(h,allow_pickle=False);F=J['flower_anchor_witnesses'];wood=Z['actual_wood_ring_world'];off=Z['actual_wood_ring_offsets'];sh=Z['actual_wood_ring_shapes'];assert len(F)==2644
 by={};fruit={}
 for k,row in enumerate(F):by.setdefault(row['axis'],[]).append(k)
 for k,row in enumerate(J['fruit_anchor_witnesses']):fruit.setdefault((row['axis'],row['station']),{})[bool(row['dry'])]=(k,row)
 assert len(by)==706 and len(fruit)==160
 def material(ax,u,radial_hint=None):
  N,M=sh[ax];V=wood[off[ax]:off[ax+1]].astype('f8').reshape(N,M,3);C=V.mean(1);s=u*(N-1);j=min(N-2,int(s));t=s-j;v=C[j+1]-C[j]
  if np.linalg.norm(v)<1e-8:return
  tangent=unit(v);c=C[j]*(1-t)+C[j+1]*t;ref=(V[j,0]-C[j])*(1-t)+(V[j+1,0]-C[j+1])*t
  radial=np.array([0.,0.,1.]) if radial_hint is None else radial_hint;radial=radial-tangent*(radial@tangent)
  if np.linalg.norm(radial)<.10:radial=ref-tangent*(ref@tangent)
  if np.linalg.norm(radial)<1e-9:return
  radial=unit(radial);T=[V.reshape(-1,3)[wire(N,M,fan)] for fan in (0,1)]
  def measure(c):return [hits(q,c,radial) for q in T]+[hits(q,c,-radial) for q in T]
  E=measure(c)
  if (not all(len(e)%2 for e in E) or min(e[0]for e in E[:2])<.00025)and u>=.98:
   c-=tangent*min(float(np.mean(np.linalg.norm(V[-1]-C[-1],axis=1)))*1.6,float(np.linalg.norm(v))*.25);E=measure(c)
  if not all(len(e)%2 for e in E)or min(e[0]for e in E[:2])<.00025:return
  r=min(e[0]for e in E[:2]);p=min(.0019,.32*r);loc=c+radial*(r-.65*p)
  if not all(len(hits(q,loc,radial))%2 and len(hits(q,loc+2*p*radial,radial))%2==0 for q in T):return
  d=unit(.75*radial+.66*tangent+.12*np.array([0.,0.,1.]));x=unit(np.cross([0.,1.,0.],d)) if abs(d[1])<.9 else unit(np.cross([1.,0.,0.],d));y=unit(np.cross(d,x));return loc,np.column_stack((x,y,d)),[r,p]
 records=[];holds=[];qualified={}
 for ax,ks in sorted(by.items()):
  k=max(ks,key=lambda k:F[k]['station']);u=float(F[k]['station'])
  if u<.90:holds.append([ax,ks,'no actual distal terminal representative']);continue
  seat=material(ax,u)
  if seat is None:holds.append([ax,ks,'actual two-fan distal stem support failed']);continue
  loc,M,r=seat;var=int(scalar(F[k]['name']+'|whole terminal panicle')*6);qualified[ax]=len(records);lag=(scalar(F[k]['name']+'|dry flowering clock')-.5)*14
  records.append(dict(axis=ax,old_individual_anchor_ids=ks,distal_actual_old_anchor=k,station=u,location=loc.tolist(),basis=M.tolist(),actual_parent_radius_and_adaptive_base=r,donor_variant=var,artist_event_frames=[461+lag,493+lag,523+lag,558+lag,772+lag,798+lag,820+lag,850+lag]))
 assert len(records)==276 and len(holds)==430
 # Original whole-crown coverage gate (>400 terminals) remains FAILED.
 # This distinct partial SOURCE-only diagnostic preserves measured subset
 # and explicit holds rather than treating altered threshold as a pass.
 # Preserve old fruit pair identities. Fresh previous cohort has exact
 # original separate twig material socket. New generation uses genuine
 # selected fertile pedicel in the actual new panicle donor.
 old=[];new=[];fruitheld=[];lens={r['actual_exact_old_source_length_m']:i for i,r in enumerate(K['pod_rows'])}
 for (ax,u),v in sorted(fruit.items()):
  assert set(v)=={False,True};k0,row=v[False];k1,_=v[True]
  prior=material(ax,float(u),np.array([0.,0.,-1.]));pidx=qualified.get(ax)
  if prior is None or pidx is None:fruitheld.append([k0,k1,ax,u,'prior actual socket or same axis terminal panicle unqualified']);continue
  rec=records[pidx]
  if abs(rec['station']-u)>.25:fruitheld.append([k0,k1,ax,u,'actual same-axis material distance beyond .25']);continue
  L,M,r=prior;variant=rec['donor_variant'];ovary=W[f'panicle_{variant}_anthesis_ovary_points'];floret=int(scalar(row['name']+str(u)+'|actual fertile ovary')*len(ovary));p=np.asarray(rec['location'])+np.asarray(rec['basis'])@ovary[floret];dist=float(np.linalg.norm(p-L));length=row['length_m']
  # Simple conservative spatial separation of old dry/new max capsule
  # envelopes; retain previous dry year only on separate viable socket.
  if dist<2*length+.010:fruitheld.append([k0,k1,ax,u,'previous/new actual anchor envelope too close',dist]);continue
  old.append(dict(old_green_actor=k0,old_dry_actor=k1,axis=ax,station=u,location=L.tolist(),basis=M.tolist(),radius=r,single_capsule_donor=lens[length],actual_old_new_anchor_distance_m=dist))
  new.append(dict(source_old_pair=[k0,k1],panicle_record=pidx,actual_fertile_floret_index=floret,actual_ovary_world=p.tolist(),actual_ovary_local=ovary[floret].tolist(),single_capsule_donor=lens[length],new_artist_event_frames=[530,575,690,790,840,930],scope='new crop from first dry cycle; mature release after following annual cycle, not same-year fall'))
 # Selected phases retain old dry until distinct new crop matures in the
 # following cycle. These are artist gates, never empirical month map.
 frames=np.asarray([451,493,601,738,798,840],dtype='f4');stage=[]
 for rec in records:
  E=rec['artist_event_frames'];g=[]
  for t in frames:
   s=0
   for ev0,ev1,ev2,ev3 in (E[:4],E[4:]):
    if ev0<=t<ev1:s=1
    elif ev1<=t<ev2:s=2
    elif ev2<=t<ev3:s=3
   g.append(s)
  stage.append(g)
 P=np.asarray(stage,dtype='i1').T
 O=np.asarray([[int(t<812) for _ in old]for t in frames],dtype='i1');N=np.asarray([[float(np.clip((t-530)/260,0,1)) for _ in new]for t in frames],dtype='f4')
 report=[dict(source_frame=float(t),actual_panicle_bud=int(sum(P[i]==1)),actual_panicle_anthesis=int(sum(P[i]==2)),actual_panicle_flower_senescence=int(sum(P[i]==3)),actual_old_previous_dry=int(sum(O[i])),actual_new_crop_growing=int(sum(N[i]>0)))for i,t in enumerate(frames)]
 assert not out.exists();out.mkdir();p=out/'fresh-jac-mature-terminal-panicle-cohort-source.npz';G=dict(source_frames=frames,panicle_axis=np.asarray([r['axis']for r in records],dtype='i4'),panicle_location=np.asarray([r['location']for r in records],dtype='f4'),panicle_basis=np.asarray([r['basis']for r in records],dtype='f4'),panicle_radius=np.asarray([r['actual_parent_radius_and_adaptive_base']for r in records],dtype='f4'),panicle_donor=np.asarray([r['donor_variant']for r in records],dtype='i1'),panicle_stage=P,old_previous_capsule_gate=O,new_crop_growth=N,old_previous_capsule_base=np.asarray([r['location']for r in old],dtype='f4'),new_fertile_ovary_base=np.asarray([r['actual_ovary_world']for r in new],dtype='f4'));np.savez_compressed(p,**G);r=out/'fresh-jac-mature-terminal-panicle-cohort-source-receipt.json';r.write_text(json.dumps(dict(scope='HELD original whole coverage. Partial subset diagnostic: provisional species fresh actual mature static PRE-AFFINE terminal material support and one terminal panicle per qualified original shoot, NOT multiplication of 2644 old individual anchor actors; original all actors preserved separately. Previous dry capsules and actual new fertile ovary anchors in distinct spatially separated cohorts. Exact donor adaptive peduncle basal mesh, persistent floret support after senescence, physical dry valve/seed release, full crown collision, wind, native and historical young affine remain held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(A,b,br,h,hr)},actual_source_pass=False,actual_physical_subset_only=True,actual_original_whole_coverage_failed=True,actual_original_individual_actor_count=len(F),actual_original_flowering_shoot_count=len(by),actual_qualified_terminal_promotion_count=len(records),actual_terminal_holds=holds,actual_terminal_records=records,actual_original_green_dry_pairs=len(fruit),actual_distinct_previous_and_new_crop_pairs=len(old),actual_old_previous_crop=old,actual_new_fertile_crop=new,actual_fruit_holds=fruitheld,actual_selected_frame_rows=report,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in G.items()}),indent=2)+'\n');print(sha(r),len(records),len(old),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
