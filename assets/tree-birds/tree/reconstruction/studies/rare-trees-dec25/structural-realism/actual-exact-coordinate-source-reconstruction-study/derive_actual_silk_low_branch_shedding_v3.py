"""Actual low juvenile Silk branches 451/453 and their original secondary
wood/20 leaf actors. Biological self-pruning candidate after original
nursery foliage naturally declined; exact actual parent integrated V5 skin
fracture ray at every sector, old distal tube retained, scar barycentrically
bound to actual parent source skin. Cut twig physical rigid fall and actual
mature terrain settling source first; native/full contact not yet passed."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from derive_actual_silk_integrated_root_crown_all_age_v5 import soil
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def smooth(x):x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def segment_hit(p,q,v,T):
 a=v[T[:,0]];u=v[T[:,1]]-a;w=v[T[:,2]]-a;d=q-p;h=np.cross(np.broadcast_to(d,u.shape),w);det=np.einsum('ij,ij->i',u,h);ok=np.abs(det)>1e-14;a,u,w,h,det,ids=a[ok],u[ok],w[ok],h[ok],det[ok],np.flatnonzero(ok);s=p-a;b=np.einsum('ij,ij->i',s,h)/det;k=np.cross(s,u);c=k@d/det;t=np.einsum('ij,ij->i',w,k)/det
 mask=(b>=-1e-9)&(c>=-1e-9)&(b+c<=1+1e-9)&(t>=-1e-9)&(t<=1+1e-9)
 if not np.any(mask):return []
 out=[]
 for j in np.flatnonzero(mask):out.append((float(t[j]),int(ids[j]),[float(1-b[j]-c[j]),float(b[j]),float(c[j])]))
 return sorted(out)
def main(base,out):
 assert not out.exists();out.mkdir()
 vpath=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(vpath)=='9fe76871b10e261839c0bcd5a2178e01e88bed0674906506da89b7d8be37179a'
 z=np.load(vpath);dates=z['dates'];V=z['vertices'];F=[z['faces_flat'][z['face_offsets'][j]:z['face_offsets'][j+1]].tolist()for j in range(len(z['face_offsets'])-1)];Ti=triangulate(F,0);Tj=triangulate(F,1)
 E=orig.binding(base,'silk');owner=orig.owner_path(base,'silk');assert sha(owner)==orig.OWNER_PINS['silk']['owner_archive_sha'];G=soil()
 S=json.loads((D/'actual-rebuilt-supported-emergence-silk-v1/actual-distinct-supported-emergence-author-receipt.json').read_bytes());P=D/'actual-silk-existing-leaf-actions-pure-v1/actual-silk-existing-leaf-source-actions-receipt.json';L=json.loads(P.read_bytes());assert sha(P)=='e7076f892dc1f5b7d2f026b74c26b275f16805b9c2fb91fa72fde8713ab2250c';lrows={r['actor']:r for r in L['rows']};lp=P.parent/'actual-silk-existing-leaf-source-actions.npz';assert sha(lp)=='3d5a3acbdce202c3489815cf68d9749c4031c05af6b92bbec432daec19924fa1'
 ep=D/'actual-silk-native-organ-donor-numeric-pure-v3/actual-silk-organ-donor-source-numeric-receipt.json';ez=ep.parent/'actual-silk-organ-donor-source-numeric.npz'
 assert sha(ep)=='055261f74962297983f1f8e93fd70f3ffffe64b8e1ee21707e913b20e50c6f23'and sha(ez)=='21d71f6d4172076d386f26510491e493aa5fa8b3f5a1b07d82e043be7a35387d'
 dims={}
 with np.load(ez,allow_pickle=False)as donor:
  for r0 in json.loads(ep.read_bytes())['rows']:
   if not r0['donor'].startswith('Native twice-divided'):continue
   vv=donor[r0['archive_tag']+'_positions'];assert hd(vv)==r0['actual_original_position_sha256'];dims[r0['donor']]=np.ptp(vv.astype('f8'),axis=0)
 arrays={};rows=[]
 with np.load(E['arr'],allow_pickle=False)as q,np.load(owner,allow_pickle=False)as o,np.load(lp,allow_pickle=False)as oldleaf:
  for k,(i,j,release)in enumerate(((451,452,498.),(453,454,522.))):
   assert release in dates;v=V[np.flatnonzero(dates==release)[0]].astype('f8');ground,w=G(release);assert float(w).hex()=={498.:'0x1.fffffffffffffp-1',522.:'0x1.0000000000000p+0'}[release]
   def axis(a):
    tag=f'axis_{a:04d}';d=q[tag+'_dates'];x=E['combined'].get(a,q[tag+'_rings']);z=E['sample'](d,x,release).astype('f8');dd=o[tag+'_dates'];g=o[tag+'_uniform_scale'];l=o[tag+'_location'];return z*float(np.interp(release,dd,g))+np.array([np.interp(release,dd,l[:,h])for h in range(3)])
   a=axis(i);b=axis(j);c=a.mean(1);# first exact parent surface exit along each source branch side ray
   cross=[];cut=[];tri=[];bar=[];ds=[]
   for n in range(11):
    hits=[]
    for s in range(12):
     for t,x,y in segment_hit(a[s,n],a[s+1,n],v,Ti):hits.append((s,t,x,y))
    assert hits;h=sorted(hits)[0];s,t,x,y=h;pt=(1-t)*a[s,n]+t*a[s+1,n]
    # Both native face fans independently hit same local actual parent
    # branch emergence interval; source fan0 used for barycentric patch.
    alt=[]
    for ss in range(12):
     alt.extend((ss,tt,xx,yy)for tt,xx,yy in segment_hit(a[ss,n],a[ss+1,n],v,Tj))
    assert alt;aa=sorted(alt)[0];assert abs(aa[0]+aa[1]-s-t)<.12
    cross.append(s+t);cut.append(pt);tri.append(Ti[x].tolist());bar.append(y);ds.append(float(np.linalg.norm(pt-(np.asarray(y)@v[Ti[x]]))))
   cut=np.asarray(cut);after=int(np.ceil(max(cross)));assert 0<after<12 and max(ds)<1e-8
   # Closed detached branch primary cut cross-section + exact old distal
   # source rings; original secondary source tube stays as a body.
   primary=np.concatenate([cut[None],a[after:]],axis=0)
   pv=primary.reshape(-1,3);sv=b.reshape(-1,3);whole=np.concatenate([pv,sv],axis=0);center=whole.mean(0);local=whole-center
   outward=cut.mean(0)[:2];outward/=np.linalg.norm(outward);unit=np.array([outward[0],outward[1],0.]);direction=c[-1]-cut.mean(0);direction/=np.linalg.norm(direction)
   Rf,_=Rotation.align_vectors(unit[None],direction[None]);slerp=Slerp([0.,1.],Rotation.concatenate([Rotation.identity(),Rf]))
   xyend=center[:2]+outward*(.24+.10*k);lf=Rf.apply(local);zland=float(np.max(ground(lf[:,:2]+xyend)-lf[:,2])+.0002)
   duration=18+2*k;landing=release+duration;frames=np.arange(release,landing+.01,.5);u=(frames-release)/duration
   loc=[];rot=[];clear=[]
   for t in u:
    s=float(smooth(t));xy=center[:2]+outward*(.24+.10*k)*(.75*t+.25*s);R=slerp([s])[0];v0=R.apply(local);zz=center[2]+(zland-center[2])*(t**1.25);gh=ground(v0[:,:2]+xy);zz=max(zz,float(np.max(gh-v0[:,2])+.0002));loc.append([*xy,zz]);rot.append(R.as_quat());clear.append(float(np.min(v0[:,2]+zz-gh)))
   loc=np.asarray(loc,dtype='f4');rot=np.asarray(rot,dtype='f4');assert np.max(np.abs(loc[0].astype('f8')-center))<2e-7 and min(clear)>=.00019999
   leafrows=[]
   for r in S['organ_rows']:
    if r['axis']not in (i,j):continue
    assert r['kind']=='leaf';l0=lrows[r['actor']];fields=l0['actual_native_curves'];oldsc=[oldleaf[fields['scale:'+str(t)]['array']]for t in range(3)]
    # Original juvenile decline maintained through f425; only already
    # reduced vestigial tissue then completed before physical branch shed.
    dt=np.unique(np.r_[oldsc[0][:,0],np.arange(425,452,2),451.]).astype('f4')
    vals=[];late=[];ratios=[]
    for t,sc in enumerate(oldsc):
     assert hd(sc)==fields['scale:'+str(t)]['sha256'];v0=np.interp(dt,sc[:,0],sc[:,1]);v1=v0*(1.-smooth((dt-425.)/26.));rel=float(np.max(v0[dt>=425])/np.max(v0));assert rel<.1025 and np.all(v1[dt>=451]==0.);ratios.append(rel);late.append(v0[dt>=425])
     vals.append(np.column_stack((dt,v1)).astype('f4').tolist())
    ok0=f'axis_{r["axis"]:04d}';od=o[ok0+'_dates'];og=o[ok0+'_uniform_scale'];size=np.asarray(late).T*dims[l0['source_donor']][None]*np.interp(dt[dt>=425],od,og)[:,None];physical=float(size.max());assert physical<.026
    leafrows.append(dict(actor=r['actor'],axis=r['axis'],actual_source_original_local_action_fingerprint=r['preserved_local_action_fingerprint'],actual_new_senescent_scale_xyz_curves=vals,actual_new_retired_day=451,actual_old_all_component_late_to_peak_relative=[float(x)for x in ratios],actual_old_max_late_physical_world_dimension_m=physical))
   assert len(leafrows)==10
   tag=f'branch_{k:02d}';arrays[tag+'_primary_cut_world_vertices']=primary.astype('f4');arrays[tag+'_secondary_world_vertices']=b.astype('f4');arrays[tag+'_center']=center.astype('f4');arrays[tag+'_dates']=frames.astype('f4');arrays[tag+'_location']=loc;arrays[tag+'_quaternion_xyzw']=rot
   rows.append(dict(axis=i,secondary_axis=j,actual_source_detach_frame=release,actual_source_ground_landing_frame=landing,actual_original_lower_branch_dead_leaf_count=len(leafrows),actual_cut_surface_intersection_station_range=[float(min(cross)),float(max(cross))],actual_cut_surface_fan0_barycentric_triangles=tri,actual_cut_surface_barycentric_weights=bar,actual_cut_source_surface_roundoff_m=max(ds),actual_retained_old_original_primary_distal_ring_start=after,actual_cut_branch_new_primary_vertices=len(pv),actual_secondary_original_vertices=len(sv),actual_ground_min_clearance_m=min(clear),leaf_actor_source_rows=leafrows))
 p=out/'actual-silk-low-branch-shedding-source-v3.npz';np.savez_compressed(p,**arrays);j=out/'actual-silk-low-branch-shedding-source-receipt-v3.json';j.write_text(json.dumps(dict(scope='Source candidate real low juvenile Silk branches age-dependent whole twig self-pruning. Actual exact original twig shafts cut at true new integrated trunk surface, scar barycentric material station, pre-existing early nursery foliage preserved until after original decline. Actual ground source sample clearance; full trunk/other wood/falling and native/optic held.',actual_source_integrated_root_crown_v5_numeric_sha256=sha(vpath),actual_source_original_leaf_actions_sha256=sha(P),actual_new_branches=2,actual_new_retired_original_nursery_leaf_actors=20,actual_candidate_numeric_sha256=sha(p),actual_candidate_numeric_bytes=p.stat().st_size,actual_full_contact_and_native_held=True,rows=rows),indent=2)+'\n');print(sha(j))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
