"""Fresh later juvenile compound source on actual original old actor
material nodes, not historical missing action/donor recovery. True fresh
Silk alternate and provisional Jac opposite phyllotaxy; new proposed
Jac mates explicit separate identities only on originally unpaired nodes.
Actual corrected/owned numeric host stage seats both source fans. New
stable full-size retention/abscission phase, never shrunk existing leaf."""
import json,sys,hashlib,collections
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit,sample
from compose_dec28_jac_fresh_mature_static_canopy_seasonal_v3 import wire,hits_many
from compose_dec29_silk_jac_whole_adult_transition_material_seats_v1 import PINS,frame
JUV={'silk':('dec29-silk-fresh-later-juvenile-bipinnate-donors-v1/fresh-silk-later-juvenile-bipinnate-leaf-donors-receipt.json','cf034d7fa81c21baca0928b383bff7b0137f42ee4a29f489c056ca8c1665d919'),'jac':('dec29-jac-fresh-later-juvenile-sessile-winged-bipinnate-donors-v1/fresh-jac-later-juvenile-sessile-winged-bipinnate-donors-receipt.json','106c3b891b4775a7052dc4e1dfcb47392792ad35134639f66079a194fb972c60')}
def scalar(s):return int.from_bytes(hashlib.sha256(s.encode()).digest()[:8],'big')/2**64
def main(s,out):
 pin=PINS[s];a=need(R/pin[0],pin[1]);p=need(R/pin[2],pin[3]);o=need(D/pin[4],pin[5]);m=need(D/pin[6],pin[7]);dp=need(D/JUV[s][0],JUV[s][1]);A=json.loads(a.read_bytes());J=json.loads(dp.read_bytes());assert J['actual_source_pass'];donors={r['variant']:r for r in J['rows']};X=dict(np.load(p,allow_pickle=False));O=dict(np.load(o,allow_pickle=False));M=np.load(m,allow_pickle=False);leaf=A['leaf_anchor_witnesses'];axes=A['stable_axis_history'];oldids=sorted(set(range(len(leaf)))-set(M['all_original_adult_actor_ids']));assert len(oldids)==51;groups={}
 for i in oldids:groups.setdefault((leaf[i]['axis'],leaf[i]['station']),[]).append(i)
 records=[];ranks={}
 for (ax,u),ids in sorted(groups.items()):
  rank=ranks.get(ax,0);ranks[ax]=rank+1;assert len(ids)<=2
  for side,id in enumerate(ids):records.append((id,id,ax,float(u),rank,side,int(leaf[id]['first']),False))
  if s=='jac'and len(ids)==1:
   # Prospective missing opposite mate, not an old actor or old action.
   id=ids[0];records.append((10000+id,id,ax,float(u),rank,1,int(leaf[id]['first']),True))
 N=len(records);assert N==(51 if s=='silk'else 98);dates=np.asarray([90.,132.,175.,198.,245.,290.,338.,362.,380.]);nd=len(dates);nax=len(axes);shape=[];offsets=[0];wood=[]
 for i in range(nax):
  r=X[f'axis_{i:04d}_rings'];d=X[f'axis_{i:04d}_dates'];shape.append(r.shape[1:3]);offsets.append(offsets[-1]+int(np.prod(r.shape[1:3])));vv=[]
  for f in dates:
   v=sample(d,r,f)
   if i>=7:
    ds=O[f'axis_{i:04d}_dates'];v=v*float(sample(ds,O[f'axis_{i:04d}_uniform_scale'],f))+sample(ds,O[f'axis_{i:04d}_location'],f)
   vv.append(v.astype('f4'))
  wood.append(np.asarray(vv))
 W=np.concatenate([w.reshape(nd,-1,3)for w in wood],axis=1);P=np.zeros((nd,N,3),'f4');B=np.zeros((nd,N,3,3),'f4');Q=np.zeros((nd,N,3),'f4');SIZ=np.zeros((nd,N),'f4');gate=np.zeros((nd,N),bool);var=np.asarray([int(scalar(f'{s}|fresh later juvenile donor|{x[1]}')>.5)for x in records],dtype='i1');lens=np.asarray([donors[int(k)].get('actual_prior_species_variant_traits',donors[int(k)].get('actual_old_source_traits'))['rachis_length_m']for k in var]);fixed=np.zeros(N);drops=[];holds=[];rows=[]
 for i,(id,old,ax,u,rank,side,first,new)in enumerate(records):
  h=scalar(f'{s}|actual juvenile material node|{ax}|{u:.12g}|late retire');drop=261+74*h if ax==0 else (405. if h<.11 else 285+122*h);drops.append(drop)
 for k,f in enumerate(dates):
  for i,(id,old,ax,u,rank,side,first,new)in enumerate(records):
   if f<max(first,axes[ax]['born']) or f>=drops[i]:continue
   if fixed[i]==0:
    # At first active late-juvenile witness age, fixed physiological
    # leaf target size constrained by actual source height, not inflated
    # later automatically as trunk grows.
    top=wood[0][k,:, :,2].max();base=wood[0][k,0,:,2].mean();height=float(top-base);fixed[i]=np.clip(.24*height/lens[i],.12,1.)
   w=wood[ax][k].astype('f8');n,ns=w.shape[:2]
   try:c,F,j=frame(w,u);assert np.isfinite(c).all()and np.isfinite(F).all()
   except (AssertionError,ValueError):holds.append([float(f),id,'collapsed actual material section']);continue
   theta=2*np.pi*scalar(f'{s}|later juvenile original axis|{ax}')+rank*(np.radians(141.5322423235814)if s=='silk'else np.pi*.5)+(np.pi*side if s=='jac'else 0.);rad=unit(F[:,0]*np.cos(theta)+F[:,1]*np.sin(theta));T=F[:,2];mesh=w.reshape(-1,3);ht=[mesh[wire(n,ns,fan)]for fan in(0,1)];E=[hits_many(v,c[None,:],rad[None,:])[0]for v in ht]+[hits_many(v,c[None,:],-rad[None,:])[0]for v in ht]
   if not all(len(x)%2 for x in E)or min(E[0][0],E[1][0])<.00035:holds.append([float(f),id,'actual juvenile material host ray or radius']);continue
   R0=min(float(E[0][0]),float(E[1][0]));q=float(np.clip((f-first)/31.,.02,1));q=q*q*(3-2*q);scale=float(fixed[i])*q;nom=float(donors[int(var[i])]['actual_base_petiolar_radius_m']);pet=min(nom*scale,.32*R0);seat=c+rad*(R0-.65*pet)
   if not all(len(hits_many(v,seat[None,:],rad[None,:])[0])%2 and not len(hits_many(v,(seat+rad*2*pet)[None,:],rad[None,:])[0])%2 for v in ht):holds.append([float(f),id,'actual finite juvenile material root probe']);continue
   rise=np.array([0.,0.,1.]);Y=unit(rad+(.14+.18*scalar(f'{s}|young leaf upper tilt|{old}'))*rise);x=np.cross(Y,rise)
   if np.linalg.norm(x)<1e-6:x=np.cross(Y,T)
   x=unit(x);z=unit(np.cross(x,Y));P[k,i]=seat;B[k,i]=np.column_stack((x,Y,z));Q[k,i]=[R0,pet,pet/(nom*scale)];SIZ[k,i]=scale;gate[k,i]=True
  newmask=np.asarray([r[-1]for r in records]);rows.append(dict(actual_source_age_frame=float(f),actual_source_old_actor_seats=int(sum(gate[k]&~newmask)),actual_prospective_opposite_mate_seats=int(sum(gate[k]&newmask)),actual_total_finite_material_seats=int(sum(gate[k])),actual_source_height_raw_numeric_m=float(wood[0][k,:,:,2].max()-wood[0][k,0,:,2].mean())))
 arr=dict(source_age_frames=dates,actual_new_source_actor_ids=np.asarray([r[0]for r in records],'i4'),actual_original_source_actor_ids=np.asarray([r[1]for r in records],'i4'),actual_source_axis=np.asarray([r[2]for r in records],'i4'),actual_source_station=np.asarray([r[3]for r in records],'f8'),actual_source_actor_first_original=np.asarray([r[6]for r in records],'i4'),actual_prospective_new_opposite_mate=np.asarray([r[-1]for r in records],bool),actual_source_actor_donor_variants=var,actual_new_source_retire_prospective=np.asarray(drops,'f4'),actual_source_target_size_factor=fixed.astype('f4'),actual_source_visible_gate=gate,actual_new_world_locations=P,actual_new_world_basis=B,actual_new_material_radius_and_petiole=Q,actual_new_source_opening_scale=SIZ,actual_old_corrected_numeric_wood_ring_world=W,actual_old_wood_ring_offsets=np.asarray(offsets,'i4'),actual_old_wood_ring_shapes=np.asarray(shape,'i4'));assert not out.exists();out.mkdir();f=out/f'{s}-fresh-later-juvenile-crown-material-seats.npz';np.savez_compressed(f,**arr);r=out/f'{s}-fresh-later-juvenile-crown-material-seats-receipt.json';r.write_text(json.dumps(dict(scope='Distinct V2 receipt source path variable shadow corrected; V1 partial archive preserved. Fresh species-specific later juvenile compound leaves at original 51 old actor material sites, actual old first historical identifiers retained but no original lost action/mesh recovery. Fresh true alternate Silk and prospective true opposite Jac mates at actual existing material nodes independent new IDs. Exact older raw corrected/owned source numeric pre-affine scaffold (not historic full world), two-fan actual local finite support, fixed developmental target size and stable proposed retirement without shrinking mature leaf. Earlier fresh seed/cotyledon stages separate; full distal/peer, continuous abscission/artist/native held.',source_hashes={str(x.relative_to(R)):sha(x)for x in(a,p,o,m,dp)},actual_old_actor_identity_count=51,actual_new_prospective_opposite_mate_count=N-51,actual_original_missing_archive_recovery_claim=False,actual_rows=rows,actual_material_holds=holds,actual_archive_sha256=sha(f),actual_archive_bytes=f.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(s,sha(r),sha(f),rows,flush=True)
if __name__=='__main__':main(sys.argv[1],Path(sys.argv[2]))
