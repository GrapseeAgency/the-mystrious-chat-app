"""Whole mature provisional Jacaranda source assembly: exact old corrected/owned mature
wood axes as independent canopy scaffold, new physical compound leaf
instances at all original adult material identities, stable seasonal
cohort states. Original young/old histories separate; no mature art or
root/bark/whole distal contact claim."""
import json,sys,hashlib
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit,sample,hits
from derive_dec28_silk_jac_species_seasonal_cohort_events_v1 import phase
def keys(p,i,f):
 d=p[f'axis_{i:04d}_dates'];return sample(d,p[f'axis_{i:04d}_rings'],f)
def wire(N,M,fan):
 F=[]
 for i in range(N-1):
  for j in range(M):k=(j+1)%M;F.append((i*M+j,i*M+k,(i+1)*M+k,(i+1)*M+j))
 F.extend([tuple(range(M-1,-1,-1)),tuple(range((N-1)*M,N*M))]);tri=[]
 for f in F:
  f=f[fan:]+f[:fan];tri.extend((f[0],f[k],f[k+1])for k in range(1,len(f)-1))
 return np.asarray(tri,dtype='i4')
def hits_many(tris,C,R):
 a=tris[:,0];e1=tris[:,1]-a;e2=tris[:,2]-a;p=np.cross(R[:,None,:],e2[None,:,:]);det=np.einsum('ij,kij->ki',e1,p);m=np.abs(det)>1e-15;div=np.where(m,det,1.);t=C[:,None,:]-a[None,:,:];u=np.einsum('kij,kij->ki',t,p)/div;q=np.cross(t,e1[None,:,:]);v=np.einsum('kij,kj->ki',q,R)/div;d=np.einsum('ij,kij->ki',e2,q)/div;ok=m&(u>=-1e-10)&(v>=-1e-10)&(u+v<=1+1e-10)&(d>1e-10)
 rows=[]
 for k in range(len(C)):
  x=np.sort(d[k,ok[k]])
  if len(x):x=x[np.r_[True,np.diff(x)>1e-8]]
  rows.append(x)
 return rows
def scalar(s):return int.from_bytes(hashlib.sha256(s.encode()).digest()[:8],'big')/2**64
def main(out):
 a=need(R/'cerrado-jacaranda-study/v2-publish-source/cerrado-jacaranda-native-v2-dry-living-crown.author.json','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3');p=need(D/'dec28-system-corrected-ring-source-jac-v1/corrected-coordinate-reconstruction-candidate.npz','1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849');o=need(D/'dec28-system-owner-curve-source-jac-v1/owner-curve-archive-reconstruction-candidate.npz','92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b')
 E=need(D/'dec28-silk-jac-species-seasonal-cohort-events-v1/jac-event-plan.npz','d461909b4e62bf5f4071b6f3207a494dfa25461cf0c890cfb7568de84ce12a93');ER=need(E.parent/'actual-seasonal-cohort-event-plan-receipt.json','657cd461e0e2312ef1eaec062ac237dabea03d51d61746d9794a5aa2d6e82130')
 H=need(D/'dec28-jac-fresh-mature-sessile-winged-bipinnate-donors-v3/fresh-jac-mature-sessile-winged-bipinnate-donors-receipt.json','d443456f38c0792c74f41356269099886cc46857b19f6408fea1adc71c3343d8')
 A=json.loads(a.read_bytes());J=json.loads(H.read_bytes());assert J['actual_source_pass'];X=dict(np.load(p,allow_pickle=False));O=dict(np.load(o,allow_pickle=False));C=np.load(E,allow_pickle=False);ids=C['source_actor_index'];events=C['source_station_event_frames'];assert len(ids)==6077 and len(A['stable_axis_history'])==802 and len(A['leaf_anchor_witnesses'])==6128
 # Read each axis once; preserve exact source coordinate/owner rings
 # in the new source scaffold, no ad-hoc regenerated historical geometry.
 wood=[];shape=[];off=[0];forig=[];o0=[];axes={x['id']:x for x in A['stable_axis_history']};frames=np.asarray([451.]);frames=frames.astype('f4');nfr=len(frames)
 for i in range(802):
  d=X[f'axis_{i:04d}_dates'];q=X[f'axis_{i:04d}_rings'];N,M=q.shape[1:3];shape.append([N,M]);vv=[]
  for f in frames:
   W=sample(d,q,float(f))
   if i>=7:
    od=O[f'axis_{i:04d}_dates'];sc=float(sample(od,O[f'axis_{i:04d}_uniform_scale'],float(f)));loc=sample(od,O[f'axis_{i:04d}_location'],float(f));assert sc>0;W=sc*W+loc
   vv.append(W.astype('f4'))
  W=np.asarray(vv,dtype='f4');wood.append(W);off.append(off[-1]+N*M);forig.append(wire(N,M,0));o0.append(wire(N,M,1))
 allwood=np.concatenate([w.reshape(nfr,-1,3)for w in wood],axis=1)
 # Same exact source material identity across each snapshot; no random
 # re-selection of leaves on each season. Mature donor type assigned by
 # stable actor identity; new selection is not historic old variant.
 leaf=A['leaf_anchor_witnesses'];byaxis={}
 for k,i in enumerate(ids):byaxis.setdefault(leaf[int(i)]['axis'],[]).append(k)
 order={};pairs0={}
 for i,ks in byaxis.items():
  groups={}
  for k in ks:groups.setdefault(float(leaf[int(ids[k])]['station']),[]).append(k)
  for rank,(u,site)in enumerate(sorted(groups.items())):
   assert len(site)<=2
   for side,k in enumerate(sorted(site,key=lambda k:int(ids[k]))):order[k]=(rank,side);pairs0[k]=len(site)
 donors={x['variant']:x for x in J['rows']};variant=np.asarray([2+int(scalar(leaf[int(i)]['name']+'|adult donor')*5)for i in ids],dtype='i1');length=np.asarray([donors[int(i)]['actual_old_source_traits']['rachis_length_m']for i in variant],dtype='f4')
 locations=np.zeros((nfr,len(ids),3),dtype='f4');bases=np.zeros((nfr,len(ids),3,3),dtype='f4');radii=np.zeros((nfr,len(ids),3),dtype='f4');qualified=np.zeros((nfr,len(ids)),dtype=bool);gen=np.zeros((nfr,len(ids)),dtype='i1');gate=np.zeros((nfr,len(ids)),dtype='i1');openfrac=np.zeros((nfr,len(ids)),dtype='f4');held=[];report=[]
 # The exact same ray tolerances and parity test, vectorized by source
 # actual parent axis, no source geometry or parity simplification.
 for fi,frame in enumerate(frames):
  for ax,group in byaxis.items():
   W=wood[ax][fi].astype('f8');N,M=W.shape[:2];centers=W.mean(1);T0=W.reshape(-1,3)[forig[ax]];T1=W.reshape(-1,3)[o0[ax]]
   records=[]
   for k in group:
    i=ids[k];row=leaf[int(i)];u=float(row['station'])
    if row['first']>451:continue
    x=u*(N-1);j=min(N-2,int(x));t=x-j;delta=centers[j+1]-centers[j]
    if np.linalg.norm(delta)<1e-8:held.append([float(frame),int(i),ax,u,'collapsed actual material segment']);continue
    c=centers[j]*(1-t)+centers[j+1]*t;axis=unit(delta);ref=(W[j,0]-centers[j])*(1-t)+(W[j+1,0]-centers[j+1])*t;ref=ref-axis*(axis@ref)
    if np.linalg.norm(ref)<1e-9:held.append([float(frame),int(i),ax,u,'degenerate actual material radial']);continue
    ref=unit(ref);side=unit(np.cross(axis,ref));rank,side0=order[k];theta=2*np.pi*scalar(str(ax)+'|stable adult first opposite')+rank*np.pi*.5+side0*np.pi+(scalar(str(ax)+'|'+str(u)+'|site-specific pair orientation')-.5)*.12
    radial=unit(ref*np.cos(theta)+side*np.sin(theta));terminal=min(float(np.mean(np.linalg.norm(W[j+1]-centers[j+1],axis=1)))*1.6,float(np.linalg.norm(delta))*.25)
    records.append((k,int(i),u,c,axis,radial,terminal))
   if not records:continue
   C0=np.array([r[3]for r in records]);D0=np.array([r[5]for r in records]);E0=hits_many(T0,C0,D0);E1=hits_many(T1,C0,D0);B0=hits_many(T0,C0,-D0);B1=hits_many(T1,C0,-D0);valid=[];seats=[];petioles=[];exits=[]
   for z,(k,i,u,c,tangent,radial,terminal)in enumerate(records):
    e0,e1,b0,b1=E0[z],E1[z],B0[z],B1[z]
    if (not all(len(w)%2 for w in(e0,e1,b0,b1))or min(e0[0],e1[0])<.00035)and u>=.98:
     c=c-tangent*terminal;e0=hits(T0,c,radial);e1=hits(T1,c,radial);b0=hits(T0,c,-radial);b1=hits(T1,c,-radial)
    if not all(len(w)%2 for w in(e0,e1,b0,b1))or min(e0[0],e1[0])<.00035:held.append([float(frame),i,ax,u,'ray parity or nominal pre-affine parent radius below .35mm']);continue
    exit=min(float(e0[0]),float(e1[0]));pet0=float(donors[int(variant[k])]['actual_base_petiolar_radius_m']);pet=min(pet0,.32*exit);seat=c+radial*(exit-.65*pet);valid.append((k,i,u,c,tangent,radial,pet0));seats.append(seat);petioles.append(pet);exits.append(exit)
   if not valid:continue
   C1=np.asarray(seats);D1=np.array([r[5]for r in valid]);S1=C1+D1*(2*np.asarray(petioles))[:,None]
   ok0=hits_many(T0,C1,D1);ok1=hits_many(T1,C1,D1);out0=hits_many(T0,S1,D1);out1=hits_many(T1,S1,D1)
   for z,(k,i,u,c,tangent,radial,pet0)in enumerate(valid):
    if not(len(ok0[z])%2 and len(ok1[z])%2 and len(out0[z])%2==0 and len(out1[z])%2==0):held.append([float(frame),i,ax,u,'finite source petiole probe']);continue
    rise=np.array([0.,0.,1.]);Y=unit(radial+(.10+.18*scalar(leaf[i]['name']+'|tip raise'))*rise);xx=np.cross(Y,rise)
    if np.linalg.norm(xx)<1e-6:xx=np.cross(Y,tangent)
    xx=unit(xx);zz=unit(np.cross(xx,Y));locations[fi,k]=seats[z];bases[fi,k]=np.column_stack((xx,Y,zz));pet=petioles[z];radii[fi,k]=[exits[z],pet,pet/pet0];qualified[fi,k]=True;gn,at,op=phase(events[k],float(frame));gen[fi,k]=gn;gate[fi,k]=at;openfrac[fi,k]=op
 # Preserve all old actors and same qualified fresh subset at every date.
 common=qualified.all(0);idx=np.flatnonzero(common);fallback=[int(i) for i in ids if leaf[int(i)]['first']>451];rejected=[int(i) for i in ids[~common] if int(i) not in fallback]
 assert len(idx)+len(fallback)+len(rejected)==len(ids)and len(idx)>3500 and np.all(qualified[:,idx])
 season=np.asarray([451.,493.,601.,738.,798.,840.],dtype='f4');GG=np.zeros((len(season),len(idx)),dtype='i1');GN=np.zeros_like(GG);OP=np.zeros_like(GG,dtype='f4')
 for fi,frame in enumerate(season):
  for j,i in enumerate(idx):
   gn,at,op=phase(events[i],float(frame));GG[fi,j]=at;GN[fi,j]=gn;OP[fi,j]=op
 report=[]
 for fi,frame in enumerate(season):
  gg=GG[fi];gn=GN[fi];rr=radii[0,idx]
  report.append(dict(source_frame=float(frame),actual_common_physical_actor_count=len(idx),actual_attached_count=int(gg.sum()),actual_original_attached=int(np.sum((gg>0)&(gn==0))),actual_replacement_attached=int(np.sum((gg>0)&(gn>0))),actual_min_true_material_radius_m=float(rr[:,0].min()),actual_min_adaptive_petiole_radius_m=float(rr[:,1].min()),actual_total_attached_leaflet_count=sum(donors[int(variant[k])]['actual_fresh_donor_leaflet_count']for k in idx[gg>0])))
 result=dict(scope='Fresh provisional Jacaranda cuspidifolia mature whole canopy coherent COMMON numerically supported adult source subset at six selected artist dry/rain phases on one fixed mature windless source f451 scaffold (historical wind arrays preserved separately); original whole young affine height field is missing, all coordinates here explicitly PRE-AFFINE old numeric source, not historical world/physical scale or definitive species identification. Exact 802 old corrected/owned wood scaffold, fresh true donor geometry, stable source actor identities and new gen gates. 159 old fallback source actors held, any tiny/inconsistent true ancestor socket held across ALL dates (not seasonal wink). Historical younger and original all actors preserved separately; mature bark/root, branch collars, full distal leaf contact, continuous seasonal release/optical remain unqualified. This is not a complete original actor set.',source_hashes={str(p.relative_to(R)):sha(p)for p in(a,p,o,E,ER,H)},actual_qualified_common_source_subset_pass=True,actual_whole_original_actor_set_held=True,actual_exact_old_wood_axis_count=802,actual_provisional_taxon=True,actual_original_whole_young_affine_missing_sha256='6aba40d0dd13e80b022234079f15525b11789d963681f6daecaac4c4301e7ef5',actual_original_numeric_pre_affine_only=True,actual_original_leaf_actor_count=6128,actual_original_admitted_adult_leaf_actor_count=len(ids),actual_preserved_juvenile_count=6128-len(ids),actual_fallback_actors_held=fallback,actual_physical_bad_socket_actors_held=rejected,actual_detailed_physical_holds=held,actual_common_actor_ids=ids[idx].tolist(),actual_source_wood_array_sha256=hd(allwood),actual_common_exact_opposite_site_count=int(sum(v==2 for v in __import__('collections').Counter((leaf[int(ids[k])]['axis'],leaf[int(ids[k])]['station'])for k in idx).values())),actual_wood_vertex_offsets=off,actual_wood_ring_shapes=shape,actual_static_scaffold_source_frame=451,actual_source_frames=season.tolist(),actual_seasonal_source_same_static_material_seats=True,actual_source_rows=report)
 assert not out.exists();out.mkdir();ar=out/'fresh-jac-mature-static-canopy-seasonal-source.npz'
 Z=dict(source_frames=season,static_scaffold_source_frame=np.asarray(451.,dtype='f4'),actual_wood_ring_world=allwood[0],actual_wood_ring_offsets=np.asarray(off,dtype='i4'),actual_wood_ring_shapes=np.asarray(shape,dtype='i4'),all_original_adult_actor_ids=ids,all_original_actor_events=events,source_actor_ids=ids[idx],source_actor_axis=np.asarray([leaf[int(i)]['axis']for i in ids[idx]],dtype='i4'),source_actor_stations=np.asarray([leaf[int(i)]['station']for i in ids[idx]],dtype='f8'),source_actor_events=events[idx],source_actor_donor_variants=variant[idx],source_actor_donor_lengths=length[idx],source_actor_world_locations=locations[0,idx],source_actor_world_basis=bases[0,idx],source_actor_parent_radius_and_petiole_base=radii[0,idx],source_actor_generation=GN,source_actor_gate=GG,source_actor_open_fraction=OP)
 np.savez_compressed(ar,**Z);result.update(actual_archive_sha256=sha(ar),actual_archive_bytes=ar.stat().st_size,actual_array_hashes={k:hd(v)for k,v in Z.items()})
 rr=out/'fresh-jac-mature-static-canopy-seasonal-source-receipt.json';rr.write_text(json.dumps(result,indent=2)+'\n');print(sha(rr),len(idx),len(fallback),len(rejected),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
