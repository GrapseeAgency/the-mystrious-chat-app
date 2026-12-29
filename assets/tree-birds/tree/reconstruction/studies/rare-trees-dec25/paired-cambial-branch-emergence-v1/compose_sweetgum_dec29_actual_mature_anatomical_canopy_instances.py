"""Actual mature Sweetgum source anatomy and native-ready instancing table:
exact original adult 48,985 actors + recorded 50 direct material sites.
Four original refined nonconvex palmate donors and original annual source
identity/clock preserved; no new density or complete physical contact claim.
"""
import argparse,json,hashlib,sys,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;S=D.parent/'american-sweetgum-v4-cambial-crown';sys.path.insert(0,str(S))
from botanical_presets import SPEC
from screen_sweetgum_dec28_actual_established_crown_leaf_wood_clearance import euler
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'actual exact source '+p.name);return json.loads(p.read_bytes())
def dig(x,t='<f4'):return hashlib.sha256(np.ascontiguousarray(x,dtype=t).tobytes()).hexdigest()
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh mature canopy instance table')
 cache=W/'sweetgum-dec28-cold-source/geometry';j=pin(cache/'Reconstructed-Cambial-Source-Cache.json','6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb');c=SPEC['sweetgum']
 transport=pin(D/'Sweetgum-Dec28-Actual-Mature-Source-Transport-Candidate.json','b3a89ff3dfb5cd7bbc3f0efcd5f18b253f9b66c9621a94bd875bf21550bcd88c')
 canopy=pin(D/'Sweetgum-Dec28-Actual-Mature-Canopy-Source.json','d72fa9f4fea7a8e47a127ff5d731119afea9bc5bd09ea8766c20ac26c65e8437') # full digest pinned below
 annual=pin(D/'Sweetgum-Dec28-Actual-Mature-Canopy-Season-Binding-Source.json','c9ed1fda16aace70015aecfa6fdf23f6a81df85c5d96132d6cb547b45c613b1c')
 dm=pin(D/'Sweetgum-Dec28-Actual-Original-Donor-Nonconvex-Blade-And-Veins-v3-Manifest.json','ec43099490c3860fb5d824414643d621626311dde797dee96232783fb3d1b9a9')
 need(not transport['actual_growth_structure_holds'],'actual established mature source geometry')
 for n in ('botanical_geometry.py','botanical_presets.py'):need(sha(S/n)==j['original_stock_source_sha256'][n],'original mature species clock/donor')
 key=W/'sweetgum-dec28-mature-material-candidate/Sweetgum-Dec28-Actual-Adult-Source-Transport-Age-1p000.f32le';need(sha(key)==transport['actual_older_mother_rows'][-1]['actual_corrected_candidate_key_sha256']==annual['actual_mature_corrected_geometry_sha256'],'actual mature geometry, canopy and annual key match')
 V=np.fromfile(key,'<f4').reshape(-1,3)
 def read(n,t=None):q=cache/n;need(sha(q)==j['members'][n]['sha256'],'exact source member');return np.fromfile(q,t)if t else json.loads(q.read_bytes())
 L,R=read('Original-Organ-Rows.json');m=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');ax=m['axes']
 ids=np.asarray([r['index']for r in L],np.int32);host=np.asarray([r['host']for r in L],np.int32);br=np.asarray([r['branch']for r in L],np.int32);birth=np.asarray([r['age']for r in L]);phase=np.asarray([r['phase']for r in L]);sc=np.asarray([r['scale']for r in L]);var=np.asarray([r['variant']for r in L],np.int32);spur=np.asarray([r['spur']for r in L],np.int32);dur=np.where(np.isin(br,list(range(8,15))),.059*.58/5*2.5,.071)
 weight=sc*smooth((1.-birth)/dur)*smooth((V[host,2].astype(float)-.055)/.120)*smooth((.5-c['flush']-phase*c['flush_spread'])/.068);weight=np.where(spur==-1,0.,weight);ok=weight>.018;old=canopy['actual_mature_source_stage_roster'][-1]
 need(int(ok.sum())==48985 and dig(ids[ok],'<i4')==old['actual_original_source_active_id_sha256'] and dig(weight[ok],'<f8')==old['actual_original_source_material_host_age_weight_sha256'] and dig(V[host[ok]],'<f4')==old['actual_original_source_host_position_sha256'],'actual original adult exact visible roster, weight and seat')
 rows=[r for r,k in zip(L,ok)if k];mats=np.asarray([euler(r['tilt'],r['roll'],r['spin'])for r in rows]);weights=weight[ok].tolist()
 donor={}
 for x in dm['actual_all8_original_source_donors']:
  if x['nursery']:continue
  rr=pin(W/'sweetgum-dec28-original-nonconvex-blade-conforming-vein-donors-v3'/x['actual_output_file'],x['actual_output_sha256']);donor[x['source_variant']]=rr
 for q in canopy['actual_new_and_preserved_direct_source_actor_rows']:
  r=q['actual_source_actor'];z=q['actual_adult_source_states'][-1];need(z['actual_visible'],'actual mature direct source is visible')
  M=np.asarray(q['actual_source_rest_matrix']);dv=np.asarray(donor[r['variant']]['vertices']);ww=z['actual_source_weight'];P=np.asarray(dv*ww@M.T+V[r['host']],'<f4');need(dig(P)==z['actual_source_world_sha256'] and dig(dv,'<f8')==q['actual_actual_donor_sha256'],'actual every 50 direct mature world and donor exact')
  rows.append(r);mats=np.concatenate((mats,M[None,:,:]));weights.append(ww)
 need(len(rows)==49035 and len({x['index']for x in rows})==len(rows),'actual full mature source roster')
 ids=np.asarray([r['index']for r in rows],'<i4');host=np.asarray([r['host']for r in rows],'<i4');br=np.asarray([r['branch']for r in rows],'<i4');var=np.asarray([r['variant']for r in rows],'<i4');birth=np.asarray([r['age']for r in rows]);phase=np.asarray([r['phase']for r in rows]);weights=np.asarray(weights);seats=V[host];need(np.max(np.abs(np.linalg.det(mats)-1))<1e-9,'actual proper source leaf rest transforms')
 # Resolve all current material seats against actual original owned rings.
 # Radial outwardness is a measurement, not physical collision qualification.
 radial=np.zeros_like(seats,dtype=float);mapped=np.zeros(len(rows),bool);order=np.asarray([ax[i]['order']for i in br],'<i4')
 for i in np.unique(br):
  q=ax[i];start=m['offset'][i];ring=d[start:start+q['rings']*q['sides']].reshape(q['rings'],q['sides']);valid=ring>=0;P=V[np.maximum(ring,0)].astype(float);C=np.sum(P*valid[:,:,None],axis=1)/np.maximum(valid.sum(1),1)[:,None];mp={int(h):k for k,rr in enumerate(ring)for h in rr if h>=0};which=np.flatnonzero(br==i)
  for k in which:
   if int(host[k])not in mp:continue
   v=seats[k]-C[mp[int(host[k])]];n=np.linalg.norm(v)
   if n>1e-8:radial[k]=v/n;mapped[k]=True
 dot=np.sum(radial*mats[:,:,1],axis=1)
 # Instancing uses one exact donor per variant; exact complete world extent
 # of each body computed in small batches, not substituted flags or proxies.
 B=np.zeros((len(rows),2,3),'<f4');anatomy=[]
 for kind,D0 in donor.items():
  vv=np.asarray(D0['vertices'],float);ff=D0['faces'];rm=np.asarray(D0['roles']);bi=np.unique([i for x,r in zip(ff,rm)if r==0 for i in x]);pi=np.unique([i for x,r in zip(ff,rm)if r==1 for i in x]);vein=np.count_nonzero(rm==2);P=vv[bi];pet=vv[pi];blade_len=float(np.ptp(P[:,1]));blade_w=float(np.ptp(P[:,0]));pet_len=float(np.ptp(pet[:,1]));isx=np.flatnonzero(var==kind)
  for k in range(0,len(isx),48):
   ii=isx[k:k+48];Q=np.einsum('vj,bij->bvi',vv,mats[ii],optimize=True)*weights[ii,None,None]+seats[ii,None,:];Q=np.asarray(Q,'<f4');B[ii,0]=Q.min(1);B[ii,1]=Q.max(1)
  # Published adult blade size range is a biological comparison, not a hard
  # rule on young or low-size actors, and no model source is altered.
  size=weights[isx];qualified=(blade_len*size>=.07)&(blade_len*size<=.19)&(blade_w*size>=.044)&(blade_w*size<=.16)
  anatomy.append({'source_variant':kind,'actual_original_refined_vertices':len(vv),'actual_original_refined_faces':len(ff),'actual_refined_vein_faces':int(vein),'actual_mature_direct_actor_count':len(isx),'actual_unscaled_blade_length_width_m':[blade_len,blade_w],'actual_unscaled_petiole_axial_extent_m':pet_len,'actual_source_blade_size_within_flora_typical_count':int(qualified.sum()),'actual_source_blade_outside_typical_range_not_deleted_count':int((~qualified).sum()),'actual_world_size_weight_quantile':np.quantile(size,[0,.05,.5,.95,1.]).tolist()})
 need(np.isfinite(B).all(),'actual all source world bounds finite')
 a.out.mkdir();members={}
 for name,arr,dtype in [('SourceActorId.i32le',ids,'<i4'),('SourceHostId.i32le',host,'<i4'),('BranchId.i32le',br,'<i4'),('DonorVariant.i32le',var,'<i4'),('SourceBirth.f64le',birth,'<f8'),('SourceAnnualPhase.f64le',phase,'<f8'),('SourceMatureSummerWeight.f64le',weights,'<f8'),('RestMatrix.f64le',mats,'<f8'),('HostPosition.f32le',seats,'<f4'),('WorldBounds.f32le',B,'<f4'),('SourceHostRadialDot.f32le',dot,'<f4'),('SourceHostRadialMapped.u8',mapped,'u1')]:
  p=a.out/name;np.ascontiguousarray(arr,dtype=dtype).tofile(p);members[name]={'sha256':sha(p),'bytes':p.stat().st_size}
 q={'schema':'anuxeve.sweetgum.dec29.actual_mature_anatomical_canopy_instances','actual_source_geometry_sha256':sha(key),'actual_previous_canopy_source_sha256':sha(D/'Sweetgum-Dec28-Actual-Mature-Canopy-Source.json'),'actual_previous_annual_source_sha256':sha(D/'Sweetgum-Dec28-Actual-Mature-Canopy-Season-Binding-Source.json'),'actual_source_total_visible_actor_count':len(rows),'actual_source_original_actor_count':48985,'actual_existing_direct_actor_count':50,'actual_source_full_canopy_world_bounds_m':[B[:,0].min(0).tolist(),B[:,1].max(0).tolist()],'actual_source_mapped_material_ring_count':int(mapped.sum()),'actual_source_mapped_outward_petiole_count':int(np.count_nonzero(mapped&(dot>0))),'actual_source_mapped_inward_or_tangent_petiole_count':int(np.count_nonzero(mapped&(dot<=0))),'actual_original_source_unmapped_material_slot_count':int((~mapped).sum()),'actual_source_anatomical_donor_rows':anatomy,'actual_source_flora_reference':'https://www.efloras.org/florataxon.aspx?flora_id=1&taxon_id=220007687','actual_source_branch_order_counts':{str(i):int(np.count_nonzero(order==i))for i in np.unique(order)},'members':members,'scope':'Exact current real mature original source visible identities and entire refined actual nonconvex blade/petiole/vein donor transform/bounds instance table, original source clocks and direct50 exact world replay. Radial seat direction and size are diagnostic measurements, no changed actor, no whole host/peer/flight/contact or native optical qualification.'}
 (a.out/'manifest.json').open('x').write(json.dumps(q,indent=2,sort_keys=True)+'\n');print(sha(a.out/'manifest.json'),len(rows),int(mapped.sum()),int(np.count_nonzero(mapped&(dot>0))),flush=True)
if __name__=='__main__':main()
