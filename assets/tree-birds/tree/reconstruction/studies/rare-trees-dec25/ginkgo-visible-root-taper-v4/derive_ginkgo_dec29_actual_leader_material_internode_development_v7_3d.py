"""Distinct Ginkgo three-dimensional material leader development candidate. True original primary start events provide internode chronology rather than uniformly stretching all future rings. Existing ten nursery organs map to basal material tissue, preserving ID/donor/clocks. Condensed future material occupies no more than actual current apical-internode extent. Every true primary subtree is transported together; actual root support and old all ages remain immutable. No native/strict-contact acceptance."""
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(v,t='<f4'):return hashlib.sha256(np.ascontiguousarray(v,dtype=t).tobytes()).hexdigest()
def need(q,m):
 if not q:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact original source '+p.name);return json.loads(p.read_bytes())
def sm(x):t=np.clip(x,0,1);return t*t*(3-2*t)
def centers(V,ring):
 n=ring.shape[1]//2;good=(ring[:,:n]>=0)&(ring[:,n:]>=0);P=V[np.maximum(ring,0)].astype(float);need(np.all(good.sum(1)>0),'actual opposed surviving material ring points');return (((P[:,:n]+P[:,n:])*.5)*good[...,None]).sum(1)/good.sum(1)[:,None]
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh distinct leader architecture source')
 g=W/'ginkgo-dec28-v3-cache-cold';j=pin(g/'Reconstructed-Cambial-Source-Cache.json','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a')
 tr=pin(D/'Ginkgo-Dec28-Actual-Continuous-Material-Transport-To0460-Source.json','9428d49fdaad4c5bae3c8514c7f299f3ef4bac1ec44ff40d536f93dcff5c459d');reb=pin(D/'Ginkgo-Dec28-Actual-0404-Axis16-Collar-Rebound-Source.json','ed6a8c311b9491f6590fee9c733b4af7c825f98ebc5fde976dde6201b9f0ccc6');adult=pin(D/'Ginkgo-Dec28-Actual-Mature-Source-Transport-Candidate.json','f33a95ffae7eef2144ea67a56b50b0a65f465ef2d1c150bcde017093d7000907')
 whole=pin(D/'Ginkgo-Dec28-Actual-Whole-Mature-Growth-Annual-Point-Source.json','38d87d036bd7e10a52e738de7618f729d644fbeceab4dfb176532424f68cd6ca')
 def read(n,t=None):p=g/n;need(sha(p)==j['members'][n]['sha256'],'actual original source '+n);return np.fromfile(p,t)if t else json.loads(p.read_bytes())
 md=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');offs=read('Face-Offsets.i32le','<i4');flat=read('Face-Indices.i32le','<i4');L,R=read('Original-Organ-Rows.json');axes=md['axes'];n=axes[0]['rings'];ns=axes[0]['sides'];ring=d[:n*ns].reshape(n,ns)
 # Actual exact per-vertex material ownership. Dense source has holes but no duplicate output vertex IDs.
 N=int(d.max()+1);need(np.count_nonzero(d>=0)==N and len(np.unique(d[d>=0]))==N,'actual one owner per surviving material coordinate');owner=np.full(N,-1,np.int32);primary=np.full(N,-1,np.int32);group=np.full(len(axes),-1,np.int32)
 for q in axes:
  i=q['id'];s=md['offset'][i];ids=d[s:s+q['rings']*q['sides']];ids=ids[ids>=0];owner[ids]=i
  if i==0:group[i]=0
  elif q['order']==-1:group[i]=i
  elif q['parent']==0:group[i]=i
  else:group[i]=group[q['parent']]
  primary[ids]=group[i]
  if i and md['collar_offsets'][i]:
   s=md['collar_offsets'][i][0];ids=d[s:s+2*q['sides']];ids=ids[ids>=0];owner[ids]=i;primary[ids]=group[i]
 need(np.all(owner>=0)and np.all(primary>=0),'actual all surviving source points assigned')
 roots=(primary>=1)&(primary<=7);main=owner==0
 # Every actual original shared root/main face identifies protected material rings. No guessed root zone.
 facetid=np.repeat(np.arange(len(offs)-1,dtype=np.int32),np.diff(offs));rootfaces=np.unique(facetid[roots[flat]]);root_host_faces=[int(f)for f in rootfaces if np.any(main[flat[offs[f]:offs[f+1]]])];root_main_ids=set(int(v)for f in root_host_faces for v in flat[offs[f]:offs[f+1]]if main[v]);guard=max(k for k,row in enumerate(ring)if any(int(v)in root_main_ids for v in row))
 # Actual root support is immutable; first primary branch starts after its basal nursery tissue.
 prim=[q for q in axes if q['order']==1 and q['parent']==0];need([q['id']for q in prim]==list(range(8,32)),'actual primary source roster');t=np.asarray([q['t'] for q in prim]);start=np.asarray([q['start']for q in prim]);full=np.asarray([q['full']for q in prim]);birth=np.minimum.accumulate(start[::-1])[::-1];need(np.all(np.diff(t)>0)and np.all(np.diff(birth)>=0),'actual upper node material availability no later than any child source birth')
 first=float(t[0]);guardt=guard/(n-1);need(guardt<first,'actual root support ends before first primary node')
 nursery=[r for r in L if r['branch']==0 and r['spur']==-1];need(len(nursery)==10,'exact old persistent nursery cohort');nursery.sort(key=lambda r:r['age']);old_rest={r['index']:r for r in nursery};used={r['host']for r in L+R if r not in nursery};new_nursery=[]
 # Persistent nursery tissue is the main stem interval below the first actual primary. Preserve source ordering and angular positions; remap only material seat, explicitly distinct from previous clearance. Map relative old nursery node coordinate to available basal material interval (no additional actor).
 # Dynamic sequence alignment of ten original nursery nodes onto actual lower material rings.
 # Minimum total squared material-station displacement, strict ascending node order and same ring-side orientation.
 from functools import lru_cache
 plans=[]
 for r in nursery:
  k,s=map(int,np.argwhere(ring==r['host'])[0]);target=guardt+(first-guardt)*k/(n-1);choices=[i for i in range(guard+1,math.ceil(first*(n-1)))if ring[i,s]>=0 and int(ring[i,s])not in used];plans.append((k,s,target,choices))
 @lru_cache(None)
 def align(i,last):
  if i==len(plans):return (0.,())
  k,s,target,choices=plans[i];best=(float('inf'),())
  for z in choices:
   if z<=last:continue
   cost,rest=align(i+1,z);cost+=(z/(n-1)-target)**2
   if cost<best[0]:best=(cost,(z,)+rest)
  return best
 cost,matched=align(0,guard);need(np.isfinite(cost)and len(matched)==len(nursery),'actual strict source node alignment possible')
 for r,plan,k0 in zip(nursery,plans,matched,strict=True):
  k,s,target,choices=plan;host=int(ring[k0,s]);used.add(host);new_nursery.append({'source_id':r['index'],'source_original_host':r['host'],'source_original_ring':k,'new_material_host':host,'new_material_ring':k0,'actual_source_ring_side_unchanged':s,'actual_original_birth':r['age'],'actual_original_variant':r['variant'],'actual_original_phase':r['phase'],'actual_original_scale':r['scale'],'actual_original_spin_tilt_roll':[r['spin'],r['tilt'],r['roll']],'actual_new_host_physical_requalification_held':True})
 need(all(x['new_material_ring']<y['new_material_ring']for x,y in zip(new_nursery,new_nursery[1:])),'true nursery node sequence must remain monotonic')
 # Exact source stage chain: original early keys, corrected .236-.46 (with .404 specific rebind), current 10 adult keys.
 source={}
 for age in (0.,.038,.083,.130,.180):
  n0=f'Wood-Age-{age:.3f}.f32le'.replace(f'{age:.3f}',f'{age:.3f}'.replace('.','p'));source[age]=(g/n0,j['members'][n0]['sha256'])
 for q in tr['actual_source_rows']:
  age=q['age'];n0=q['actual_candidate_key'];p0=W/('ginkgo-dec28-continuous-young-correction-transport'if age<=.345 else 'ginkgo-dec28-continuous-correction-transport-to0460')/n0;h=q['actual_candidate_key_sha256']
  if age==.404:p0=W/'Ginkgo-Dec28-Actual-0404-Axis16-Collar-Rebound.f32le';h=reb['actual_candidate_key_sha256']
  source[age]=(p0,h)
 for q in adult['actual_older_mother_rows']:
  age=q['age']
  if age<=.46:continue
  p0=W/'ginkgo-dec28-mature-material-candidate'/f'Ginkgo-Dec28-Actual-Adult-Source-Transport-Age-{age:.3f}.f32le'.replace(f'{age:.3f}',f'{age:.3f}'.replace('.','p'))
  source[age]=(p0,q['actual_corrected_candidate_key_sha256'])
 def actual(age):p,h=source[age];need(sha(p)==h,'actual source key '+str(age));return np.fromfile(p,'<f4').reshape(-1,3)
 V1=actual(1.);C1=centers(V1,ring);U=np.arange(n)/(n-1);mheight=float(C1[-1,2]-C1[guard,2]);mbasal=float(np.interp(first,U,C1[:,2])-C1[guard,2]);Va=actual(.083);Ca=centers(Va,ring);seed_height=float(Ca[-1,2]-Ca[guard,2]);seed_tip=float(Ca[-1,2]-Ca[-2,2]);seed_basal=seed_height-seed_tip;need(0<seed_basal<mbasal<mheight,'actual measured seedling tissue and final material interval')
 # Exact chronological station intervals. Intervals whose upper-source onset is tied use preceding distinct actual onset, so never a zero-width clock.
 events=[]
 for k in range(1,len(prim)):
  prev=next((float(birth[h])for h in range(k-1,-1,-1)if birth[h]<birth[k]),float(min(r['age']for r in nursery)))
  events.append({'t0':float(t[k-1]),'t1':float(t[k]),'source_lower_clock':prev,'source_upper_clock':float(birth[k]),'actual_upper_source_axis':prim[k]['id']})
 events.append({'t0':float(t[-1]),'t1':1.,'source_lower_clock':float(birth[-1]),'source_upper_clock':float(full[-1]),'actual_terminal_source_axis':int(prim[-1]['id'])})
 need(all(e['source_upper_clock']>e['source_lower_clock']for e in events),'actual ordered nonzero source clock intervals')
 # Split actual source ring intervals at real source branch station positions; integrate true live extension fraction and preserve source bounds.
 breaks=np.unique(np.r_[U,t]);bp=np.searchsorted(breaks,U);bidx=np.searchsorted(breaks,first);gidx=np.searchsorted(breaks,guardt);need(abs(breaks[gidx]-guardt)<1e-12,'actual root protected knot')
 a.out.mkdir();reports=[];oldtops=[];previous=None;holds=[]
 # Precompute exact source topology affected by main/primary neighborhood. No whole collision claim.
 primmask=np.isin(owner,[q['id']for q in prim]);changed_mask=main|primmask
 faceids=np.unique(facetid[changed_mask[flat]]);quad=[(int(f),flat[offs[f]:offs[f+1]])for f in faceids if offs[f+1]-offs[f] in (3,4)]
 A=np.asarray([x[1][:3]for x in quad],np.int32);F=np.asarray([x[0]for x in quad],np.int32);quad4=[x for x in quad if len(x[1])==4];A2=np.asarray([[x[1][0],x[1][2],x[1][3]]for x in quad4],np.int32);F2=np.asarray([x[0]for x in quad4],np.int32);A=np.concatenate((A,A2));F=np.r_[F,F2]
 for age in sorted(source):
  V=actual(age);C=centers(V,ring);z=C[:,2];need(np.all(np.diff(z)>0),'actual ordered source main material ring centers');old=np.interp(breaks,U,z);oldH=float(z[-1]-z[guard]);apex=float(z[-1]-z[-2]);oldbase=float(old[bidx]-z[guard]);remaining=float(old[-1]-old[bidx]);need(apex>0 and remaining>0 and oldbase>0,'actual material intervals')
  # Basal tissue progresses along the already measured whole-height source curve from actual pre-primary seed .083 to actual mature basal endpoint. Early seed height is preserved into the basal material domain (excluding actual existing tip internode).
  if age<=.083:base=oldH-apex
  else:progress=np.clip((oldH-seed_height)/(mheight-seed_height),0,1);base=seed_basal+(mbasal-seed_basal)*progress
  dz=np.diff(old);newdz=dz.copy();newdz[gidx:bidx]*=base/oldbase
  gate=np.zeros(len(dz));
  for e in events:
   mask=(breaks[:-1]>=e['t0']-1e-12)&(breaks[1:]<=e['t1']+1e-12);f=sm((age-e['source_lower_clock'])/(e['source_upper_clock']-e['source_lower_clock']));gate[mask]=f;newdz[mask]=dz[mask]*(f+(1-f)*apex/remaining)
  gate[:bidx]=1.
  # At actual mature terminal age all clocks are fully developed; keep mature source byte-identical.
  if age==1.:newdz=dz.copy();gate[:]=1.
  zn=np.r_[old[0],old[0]+np.cumsum(newdz)];newz=zn[bp];newC=C.copy();newC[:,2]=newz
  # Apply the same material gate to actual lateral centerline increments, not merely z. Preserve all existing basal material through first primary.
  oldxy=np.column_stack([np.interp(breaks,U,C[:,i])for i in (0,1)]);ratio=np.ones(len(dz));ratio[bidx:]=newdz[bidx:]/dz[bidx:];delta_xy=np.diff(oldxy,axis=0)*ratio[:,None];newxy=np.vstack((oldxy[0],oldxy[0]+np.cumsum(delta_xy,axis=0)));newC[:,:2]=newxy[bp]
  # At any actual emerged primary source node, its supporting material cross section already exists.
  # Extend radius development upward from latest source-born node; condensed future tissue remains in apical bud extent.
  active_nodes=[float(t[k])for k in range(len(prim))if birth[k]<=age]
  active_limit=max([first]+active_nodes);nodegate=np.r_[gate[0],(gate[:-1]+gate[1:])*.5,gate[-1]][bp];nodegate[U<=active_limit+1e-12]=1.;nodegate[:guard+1]=1.
  radial0=np.linalg.norm((V[np.maximum(ring,0)].astype(float)-C[:,None,:])[:,:,:2],axis=2);radii=np.asarray([np.median(radial0[k,ring[k]>=0])for k in range(n)]);need(np.all(radii>0),'actual main ring radii');apical=float(radii[-1]);rs=nodegate+(1-nodegate)*np.minimum(1.,apical/radii);rs[:guard+1]=1.
  # Main source coordinates use material ring ownership, preserve root-support rings exact. Current held root/secondary/branch files untouched.
  Nw=V.astype(float);sc=np.ones((len(V),1));mainids=ring[ring>=0]
  def parent_map(points):
   zz=points[:,2];oc=np.column_stack([np.interp(zz,z,C[:,k])for k in range(3)]);nc=np.column_stack([np.interp(zz,z,newC[:,k])for k in range(3)]);ss=np.interp(zz,z,rs);X=points.copy();X[:,:2]=nc[:,:2]+(points[:,:2]-oc[:,:2])*ss[:,None];X[:,2]=np.interp(zz,z,newz,left=newz[0],right=newz[-1])+np.where(zz<z[0],zz-z[0],np.where(zz>z[-1],zz-z[-1],0));X[zz<=z[guard]]=points[zz<=z[guard]];return X
  # The entire material leader and genuinely dormant primary placeholders use the same continuous point map.
  # This avoids folding a dormant collar at the shared original parent aperture.
  Nw[mainids]=parent_map(V[mainids].astype(float));protected_ids=ring[:guard+1][ring[:guard+1]>=0];Nw[protected_ids]=V[protected_ids]
  collars=[]
  for q in prim:
   i=q['id'];k=md['offset'][i];nr=q['rings'];nsi=q['sides'];pr=d[k:k+nr*nsi].reshape(nr,nsi);s=md['collar_offsets'][i][0];coll=d[s:s+2*nsi].reshape(2,nsi);co0=pr[0][pr[0]>=0];seat=V[co0].astype(float).mean(0);seat_new=parent_map(seat[None,:])[0];delta=seat_new-seat;ids=np.flatnonzero(primary==i);Nw[ids]=parent_map(V[ids].astype(float)) if age<q['start'] else V[ids].astype(float)+delta
   # Preserve exact original child shaft and every descendant/collar relation by whole-subtree rigid translation.
   # Only an actually born primary's own two original bridge rings may deform with the parent aperture.
   # Before the original source birth, dormant source geometry retains shape, while sharing the transported parent seat.
   if age>=q['start']:
    rr0=coll[0][coll[0]>=0];rr1=coll[1][coll[1]>=0];rr2=pr[0][pr[0]>=0];p0=V[rr0].astype(float);p1=V[rr1].astype(float);p2=V[rr2].astype(float)
    a01=float(np.linalg.norm(p1.mean(0)-p0.mean(0)));a12=float(np.linalg.norm(p2.mean(0)-p1.mean(0)));f=a01/max(a01+a12,1e-15)
    Nw[rr0]=parent_map(p0);Nw[rr1]=(1-f)*parent_map(p1)+f*(p1+delta)
    # Actual same-side two-ring cambial bridge: retain each existing ring1 material point's longitudinal coordinate and residual, rotate the residual with its actual new proximal/distal endpoints.
    # No invented collar points or arbitrary blend strength; use the existing original source strip only.
    # Exact prior V4/V5 source comparison: only axes 14 and 21 remove held bridge orientation without adding a new held age.
    for sj in range(nsi) if i in (14,21) else ():
     i0,i1,i2=int(coll[0,sj]),int(coll[1,sj]),int(pr[0,sj])
     if min(i0,i1,i2)<0:continue
     x0,x1,x2=V[[i0,i1,i2]].astype(float);y0,y2=Nw[[i0,i2]];u=x2-x0;v=y2-y0;uu=float(np.dot(u,u));vv=float(np.dot(v,v))
     if min(uu,vv)<1e-16:continue
     alpha=float(np.dot(x1-x0,u)/uu);r0=x1-x0-alpha*u;un=u/math.sqrt(uu);vn=v/math.sqrt(vv);cos0=float(np.clip(np.dot(un,vn),-1,1));cross0=np.cross(un,vn);sn=float(np.linalg.norm(cross0))
     if sn>1e-10:
      w=cross0/sn;r1=cos0*r0+sn*np.cross(w,r0)+(1-cos0)*w*np.dot(w,r0)
     elif cos0>0:r1=r0
     else:continue
     Nw[i1]=y0+alpha*v+r1
   collars.append({'source_axis':i,'source_birth':q['start'],'source_full':q['full'],'source_group_vertices':int(len(ids)),'actual_material_seat_displacement_m':delta.tolist(),'actual_rigid_child_tail_vertex_count':int(len(ids)-sum(np.count_nonzero(rr>=0)for rr in coll))})
  Nw[roots]=V[roots];B=np.asarray(Nw,'<f4')
  if age==1.:B=V.copy()
  need(np.array_equal(B[roots],V[roots]) and np.array_equal(B[ring[:guard+1][ring[:guard+1]>=0]],V[ring[:guard+1][ring[:guard+1]>=0]])and np.isfinite(B).all(),'actual complete root and protected source main vertices exact')
  cn=centers(B,ring);inc=np.diff(cn[:,2]);need(np.all(inc>0),'actual noncollapsed leader axial nodes')
  # Compare actual changed source triangle area/orientation, not artificial proxy. Preserve preexisting degeneracies from dormant source. New exact reversals/collapses remain held.
  def norm(V):
   x=V[A].astype(float);return np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])
  N0=norm(V);N1=norm(B);l0=np.linalg.norm(N0,axis=1);l1=np.linalg.norm(N1,axis=1);oldvalid=l0>1e-11;badcollapse=oldvalid&(l1<=1e-11);badrev=oldvalid&(l1>1e-11)&(np.sum(N0*N1,axis=1)<0)
  if badcollapse.any()or badrev.any():holds.append({'age':age,'actual_new_degenerate_triangles':int(badcollapse.sum()),'actual_reversed_triangles_relative_to_unchanged_source':int(badrev.sum()),'actual_held_face_ids':np.unique(F[badcollapse|badrev]).tolist()})
  if previous is not None:
   priorage,prev=previous;dtop=float(cn[-1,2]-prev[-1,2]);# old raw source may vary between source corrected keys; retain actual monotone proof/holds
   if dtop< -1e-6:holds.append({'age':age,'actual_source_tip_retraction_from_prior_age':priorage,'actual_source_tip_retraction_m':dtop})
  previous=(age,cn)
  out=a.out/f'Ginkgo-Dec28-Actual-Leader-Internode-Development-Age-{age:.3f}.f32le'.replace(f'{age:.3f}',f'{age:.3f}'.replace('.','p'));B.tofile(out);reports.append({'age':age,'actual_old_source_sha256':source[age][1],'actual_candidate_geometry_sha256':sha(out),'actual_candidate_geometry_bytes':out.stat().st_size,'actual_source_old_main_top_m':float(z[-1]),'actual_new_main_top_m':float(cn[-1,2]),'actual_source_old_full_max_z':float(V[:,2].max()),'actual_new_full_max_z':float(B[:,2].max()),'actual_old_original_apical_internode_m':apex,'actual_new_basal_nursery_tissue_extent_m':float(np.interp(first,U,cn[:,2])-cn[guard,2]),'actual_live_material_ring_gate_sha256':dig(nodegate,'<f8'),'actual_future_condensed_upper_extent_m':float(np.sum(newdz[(gate<1e-12)&(breaks[:-1]>=first)])),'actual_future_condensed_upper_3d_arclength_m':float(np.sum(np.sqrt(newdz**2+np.sum(delta_xy**2,axis=1))[(gate<1e-12)&(breaks[:-1]>=first)])),'actual_future_condensed_v6_lateral_uncompressed_3d_arclength_m':float(np.sum(np.sqrt(newdz**2+np.sum(np.diff(oldxy,axis=0)**2,axis=1))[(gate<1e-12)&(breaks[:-1]>=first)])),'actual_min_leader_material_ring_step_m':float(inc.min()),'actual_source_main_and_primary_triangle_count':len(A),'actual_new_degenerate_triangle_count':int(badcollapse.sum()),'actual_relative_reversed_triangle_count':int(badrev.sum()),'actual_source_root_points_unchanged':int(roots.sum()),'actual_new_primary_attachment_displacements':collars,'actual_mature_endpoint_byte_exact':bool(age==1. and np.array_equal(B,V))})
 result={'schema':'anuxeve.ginkgo.dec29.actual_leader_material_internode_development_v7_three_dimensional_source','actual_source_root_support_guard_ring':guard,'actual_root_support_face_ids':root_host_faces,'actual_source_original_nursery_lineage_remap':new_nursery,'actual_primary_source_events':[dict(source_axis=q['id'],material_station=q['t'],source_birth=q['start'],source_full=q['full'],effective_node_availability_clock=float(birth[k]))for k,q in enumerate(prim)],'actual_material_internode_events':events,'actual_measured_seedling_anchor_age':.083,'actual_measured_seedling_basal_anchor_m':seed_basal,'actual_measured_mature_basal_interval_m':mbasal,'actual_source_mother_rows':reports,'actual_held_geometry_orientation_or_chronology':holds,'scope':'Distinct anatomy-driven material leader development; same source axes and branch clocks, root protected exact, whole actual child subtrees translate with actual attachment once born; dormant source placeholders and original leader share the same map, and only existing two primary bridge rings blend, old nursery source ID and clocks unchanged but new basal material host explicitly held for physical requalification. Existing whole lifecycle source remains immutable. No strict local contact, global/continuous contact, native, or artistry acceptance.'}
 (a.out/'manifest.json').open('x').write(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(a.out/'manifest.json'),[(r['age'],round(r['actual_source_old_main_top_m'],3),round(r['actual_new_main_top_m'],3),r['actual_new_degenerate_triangle_count'],r['actual_relative_reversed_triangle_count'])for r in reports],len(holds),flush=True)
if __name__=='__main__':main()
