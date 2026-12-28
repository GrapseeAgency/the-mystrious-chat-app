"""Distinct physically rooted diagnostic habitat for fresh Jac f15.
Actual original terrain and current curved stem/roots/leaf source retained.
Small irregular closed near-grade mineral/soil aggregates, not decorative
pebble sprites or species-specific measured field plot. Exact real grade
contacts, non-overlap, original leaf/root clearance; no native launch.
"""
from pathlib import Path
import sys,json
import numpy as np
from integrate_dec28_silk_first_pinnate_actual_clock_neighbor_source_v2 import pairs,faces2tris
from derive_dec28_jac_f15_fresh_grounded_actual_root_axes_v3 import terrain,closest_triangle_pair
from derive_dec28_silk_true_belowgrade_root_origin_collar_v1 import K
from measure_dec28_silk_seedling_optic_and_close_camera_v1 import D,need,sha,faces
from derive_dec28_silk_actual_070_cambial_fan_reseat_v1 import hd
def make(rng,xy,rad,ground,gt):
 n=int(rng.integers(7,11));ang=np.arange(n)*2*np.pi/n+rng.uniform(-.15,.15,n);phase=rng.uniform(0,2*np.pi);ang+=phase
 shape=rng.uniform(.73,1.23,n);aspect=rng.uniform(.60,.94);Dxy=np.column_stack((np.cos(ang),np.sin(ang)*aspect))*rad*shape[:,None]
 # Independently irregular small mineral clod facets, buried broad
 # basal ring and lower shoulder, rounded angular upper cap. No lifted
 # ground patch, no imposed circular mineral stone footprint.
 z=terrain(np.array([xy]),ground,gt[0])[0];h=rad*rng.uniform(.24,.61)
 P=[];F=[]
 for j,(rr,zz) in enumerate(((.76,-.48),(.98,-.08),(.72,.53),(.30,.95))):
  xx=xy+Dxy*rr+rng.uniform(-.09,.09,(1,2))*rad
  height=zz*h+rng.uniform(-.09,.09,n)*h
  zs=np.minimum(*[terrain(xx,ground,t)for t in gt])+height
  P.extend(np.column_stack((xx,zs)).tolist())
 for j in range(3):
  for i in range(n):
   k=(i+1)%n;F.extend(((j*n+i,j*n+k,(j+1)*n+k),(j*n+i,(j+1)*n+k,(j+1)*n+i)))
 P.append([xy[0],xy[1],z-h*.55]);F.extend((i,(i-1)%n,4*n)for i in range(n))
 tipxy=xy+rng.uniform(-.16,.16,2)*rad;tipz=float(np.minimum(*[terrain(np.array([tipxy]),ground,t)for t in gt])[0])+h*rng.uniform(.90,1.02)
 P.append([tipxy[0],tipxy[1],tipz]);F.extend((3*n+i,3*n+(i+1)%n,4*n+1)for i in range(n))
 P=np.asarray(P,dtype='f4');F=np.asarray(F,dtype='i4')
 E=np.sort(np.concatenate((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]])),axis=1);_,cnt=np.unique(E,axis=0,return_counts=True);assert np.all(cnt==2)
 return P,F,n,h
def main(out):
 p=need(D/'dec28-jac-f15-curved-cylindrical-hypocotyl-source-v3/fresh-jac-f15-curved-cylindrical-hypocotyl-source.npz','24752e599b9559228ef17a5fafa29cde90e23ae523bd5896a0c9f5c051c17709')
 r=need(p.parent/'fresh-jac-f15-curved-cylindrical-hypocotyl-source-receipt.json','2060be803e28f7538885c8d1b57079ffc778ce888966af435d9ba43ae361e073')
 j=need(D/'dec28-jac-f15-four-juvenile-fresh-rooted-source-v2/fresh-jac-four-juvenile-rooted-f15-source-receipt.json','1128245ca83e8b026d61c65195291aad0ff7f41c41f35cf1db13d65fe1b3249e')
 A=json.loads(r.read_bytes());J=json.loads(j.read_bytes());assert A['actual_source_all_pass'];Z=dict(np.load(p,allow_pickle=False));ground=Z['ground_basis'].astype('f8')+J['actual_source_ground_pressure']*(Z['ground_pressure'].astype('f8')-Z['ground_basis'].astype('f8'));gt=[faces2tris(faces(Z['ground_corners'],Z['ground_offsets']),k)for k in(0,1)]
 # Exact AABB cull of unchanged terrain faces disjoint from the entire
 # admitted patch plus maximum 3.5mm source footprint. This does not
 # change terrain vertices, fan ray hits, or collision tolerance.
 gtfull=gt;patchlo=np.array([-.07,-.08]);patchhi=np.array([.082,.092]);gt=[]
 for T in gtfull:
  a=ground[T]
  keep=np.all(a[:,:,:2].max(1)>=patchlo,axis=1)&np.all(a[:,:,:2].min(1)<=patchhi,axis=1)
  gt.append(T[keep]);assert keep.any()
 host=Z['apex_corrected_compact_host_world'].astype('f8');HT=Z['apex_corrected_compact_host_triangles'];root=Z['six_active_roots_world'];Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q)
 shapes=[host[HT]]
 for rt in root:
  shapes.append(rt.astype('f8')[Q['indices'](3,11,0)])
  shapes.append(rt.astype('f8')[Q['indices'](3,11,1)])
 for k in range(4):shapes.append(Z[f'leaf_{k}_world'].astype('f8')[Z[f'leaf_{k}_triangles']])
 bounds=[(x.min((0,1)),x.max((0,1)))for x in shapes]
 rng=np.random.default_rng(184107);rows=[];coords=[];tris=[];mats=[];offsets=[0];oldbounds=[]
 # Source actual camera close frame covers ~0.12m; keep a 14cm×16cm
 # continuous near-stem patch, seeded mineral clods correlated locally
 # in 17 irregular clusters with broad bare gaps. Foreground not green
 # graphic cards and no tall invented stones.
 clusters=rng.uniform([-.064,-.074],[.076,.086],(17,2))
 def exists_contact(A,B):
  n,h=pairs(A,B,Q);return n,len(h)
 for tries in range(1000):
  if len(rows)>=180:break
  if rng.random()<.66:xy=clusters[int(rng.integers(len(clusters)))]+rng.normal(0,.008,2)
  else:xy=rng.uniform([-.064,-.074],[.076,.086])
  if np.any(xy<[-.064,-.074])or np.any(xy>[.076,.086]):continue
  rad=float(np.clip(np.exp(rng.normal(np.log(.00072),.55)),.00032,.0027))
  # Protect true root collar physically by original actual base radius.
  if np.linalg.norm(xy-host[:11,:2].mean(0))<float(A['actual_hypocotyl_geometry']['actual_source_base_mean_radius_m'])+rad*1.6:continue
  P,T,N,h=make(rng,xy,rad,ground,gt);assert np.all(P[:,:2]>=patchlo)and np.all(P[:,:2]<=patchhi);tt=P.astype('f8')[T];lo=P.min(0);hi=P.max(0)
  # Closed physical solid; no overlapping accumulated clods or
  # original source geometry other than intentional actual soil anchor.
  if any(np.all(lo<=b)and np.all(hi>=a)for a,b in oldbounds):continue
  good=True;nall=0
  for B,(a,b) in zip(shapes,bounds):
   if np.all(lo<=b)and np.all(hi>=a):
    n,h0=exists_contact(tt,B);nall+=n
    if h0:good=False;break
  if not good:continue
  # Two true terrain triangulations. Exactly finite intersection at
  # embedded basal and partially buried shoulder; no floating stones.
  contacts=[];terrain_good=True
  for fan,tt0 in enumerate(gt):
   n,hit=pairs(tt,ground[tt0],Q)
   if not len(hit):terrain_good=False;break
   field=terrain(P[:,:2],ground,tt0)-P[:,2]
   if not np.all(field[:N]>0)or not np.any(field[-N-2:]<0):terrain_good=False;break
   near=[]
   for a,b in hit:
    c=Q['contact_points'](tt[a],ground[tt0][b])
    if not len(c):
     c=closest_triangle_pair(tt[a],ground[tt0][b]);d=float(np.linalg.norm(c[0]-c[1]));near.append(d)
     if d>Q['TOL']:terrain_good=False;break
   contacts.append(dict(fan=fan,actual_pairs=len(hit),actual_min_buried_base_m=float(field[:N].min()),actual_max_visible_relief_m=float(-field.min()),actual_max_near_distance_m=max(near,default=0.)))
  if not terrain_good:continue
  # Independent closed nonadjacent self contacts for each irregular clod.
  n,hp=pairs(tt,tt,Q);aa,bb=hp[:,0],hp[:,1];keep=(aa<bb)&~np.any(T[aa,:,None]==T[bb,None,:],axis=(1,2))
  if keep.any():continue
  tris.extend((T+offsets[-1]).tolist());coords.extend(P.tolist());offsets.append(len(coords));oldbounds.append((lo,hi))
  # Tiny hue/material variation around original earth colors, not a
  # painted rock palette; deterministic texture value for native shader.
  value=float(rng.uniform(.83,1.12));mats.extend([value]*len(P))
  rows.append(dict(actual_center_xy_m=xy.tolist(),actual_radius_source_m=rad,actual_visible_profile_height_m=h,actual_vertex_count=len(P),actual_triangle_count=len(T),actual_original_organ_narrow_pairs=nall,actual_source_self_strict_new_pairs=0,actual_true_ground_contact=contacts,actual_point_color_weight=value))
 assert len(rows)>=120
 A0=np.asarray(coords,dtype='f4');B0=np.asarray(tris,dtype='i4');M=np.asarray(mats,dtype='f4');off=np.asarray(offsets,dtype='i4')
 assert not out.exists();out.mkdir();ar=out/'fresh-jac-f15-grounded-soil-aggregates-source.npz';np.savez_compressed(ar,soil_aggregate_source_world=A0,soil_aggregate_triangles=B0,soil_aggregate_source_color_weights=M,soil_aggregate_vertex_offsets=off)
 rec=out/'fresh-jac-f15-grounded-soil-aggregates-source-receipt.json';rec.write_text(json.dumps(dict(scope='New diagnostic heterogeneous rooted near-grade mineral/soil aggregates only. Existing actual terrain and original fresh tree/organ source not altered; no measured Cerrado plot or final habitat/native/optics claim. General mineral particle size context USDA NRCS SSIR45: sand .05–2mm; clods are larger irregular soil aggregates, not classified individual sand grains. Some rare clusters reach2.7mm radius. All contact and topology actual.',source_hashes={str(x.relative_to(D)):sha(x)for x in(p,r,j)},actual_original_ground_fan_triangle_counts=[len(x)for x in gtfull],actual_exact_local_ground_fan_triangle_counts=[len(x)for x in gt],actual_source_aggregate_count=len(rows),actual_source_total_vertices=len(A0),actual_source_total_triangles=len(B0),actual_source_no_overlap_AABB=True,actual_source_all_tree_root_organ_no_new_contacts=True,actual_source_all_terrain_contacts_qualified=True,actual_source_array_sha256=sha(ar),actual_source_array_bytes=ar.stat().st_size,actual_source_array_hashes={k:hd(v)for k,v in dict(soil_aggregate_source_world=A0,soil_aggregate_triangles=B0,soil_aggregate_source_color_weights=M,soil_aggregate_vertex_offsets=off).items()},rows=rows),indent=2)+'\n');print(sha(rec),len(rows),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
