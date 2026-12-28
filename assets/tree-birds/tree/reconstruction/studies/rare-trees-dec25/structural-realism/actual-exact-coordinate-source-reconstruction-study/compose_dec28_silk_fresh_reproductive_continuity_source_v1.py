"""Fresh mature reproductive continuity: exact existing source head
group identity, visibly remove only fertilized flower after fruit set,
no duplicate retained head stems, single persistent shell grows while
fixed actual stalk stays rooted. Distinct closed/dry/open valve source
geometries; seed release trajectories and full distal clearance held."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from measure_dec28_silk_actual_early_station_support_v1 import D,need,sha,hd
def component_ranges(V,F):
 E=np.concatenate((F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]));graph=coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(len(V),len(V))).tocsr();count,lab=connected_components(graph,directed=False);first=np.full(count,len(V),dtype='i4');np.minimum.at(first,lab,np.arange(len(V),dtype='i4'));return lab,np.argsort(first)
def source_head_groups(W,k):
 tag=f'flower_{k}_anthesis';V=W[tag+'_vertices'];F=W[tag+'_triangles'];lab,ordered=component_ranges(V,F);role=np.full(len(V),-1,dtype='i4');offset=2
 for n in range(20+k):
  rng=np.random.default_rng(20537+k*137+n*811);rng.random();rng.random();rng.random();count=int(rng.integers(25 if n==0 and k%2==0 else 20,33));n0=10+2*count;assert offset+n0<=len(ordered)
  # First component is actual sessile support: retained when the chosen
  # fertile flower becomes pod. All reproductive display geometry after
  # it (calyx/corolla/filaments/anthers/style) assigned actual floret ID.
  role[lab==ordered[offset]]=-2
  for q in ordered[offset+1:offset+n0]:role[lab==q]=n
  offset+=n0
 assert offset==len(ordered);rows=role[F];assert np.all(rows[:,0,None]==rows);return rows[:,0]
def valve(V,N,M,side):
 n=N*M;outer=V[0:n].copy()if side==1 else V[n:2*n].copy();inner=outer.copy();uv=np.linspace(-1,1,M);thickness=.00002+(.00008-.00002)*(1-uv*uv);inner[:,2]-=side*np.tile(thickness,N)
 X=np.concatenate((outer,inner));F=[]
 for i in range(N-1):
  for j in range(M-1):
   a=i*M+j;b=a+1;c=(i+1)*M+j;d=c+1;F.extend(((a,b,d),(a,d,c),(a+n,d+n,b+n),(a+n,c+n,d+n)))
 edge=[*range(M)]+[i*M+M-1 for i in range(1,N)]+[(N-1)*M+j for j in range(M-2,-1,-1)]+[i*M for i in range(N-2,0,-1)]
 for a,b in zip(edge,edge[1:]+edge[:1]):F.extend(((b,a,a+n),(b,a+n,b+n)))
 F=np.asarray(F,dtype='i4');return X,F if side==1 else F[:,::-1]
def main(out):
 B=D/'dec28-silk-fresh-mature-reproductive-canopy-seating-v1';b=need(B/'fresh-silk-mature-reproductive-canopy-source.npz','2e7548542f96af86505965a4c49a8784f4e7e6a6d79f3aaaf6b8050b8fbbefad');br=need(B/'fresh-silk-mature-reproductive-canopy-source-receipt.json','3f30ad487562f6869e58294026f8bafc3f162f93e550c865d38ced4a59c25c0e')
 H=D/'dec28-silk-fresh-mature-reproductive-donors-v2';h=need(H/'fresh-silk-mature-reproductive-donors.npz','6163926b6f61d9a3f27aa5529999ff0f833f60af09cf6ee5d7131e9a8f9aaa52');hr=need(H/'fresh-silk-mature-reproductive-donors-receipt.json','4abc4324d2971da5b17cc02c821e47f3fca9062d68b41e3a973063d57df93ead')
 J=json.loads(br.read_bytes());K=json.loads(hr.read_bytes());assert J['actual_common_reproductive_source_subset_pass']and K['actual_physical_source_pass'];W=np.load(h,allow_pickle=False);Z=np.load(b,allow_pickle=False);arr={};group={}
 for k in range(6):
  role=source_head_groups(W,k);arr[f'flower_{k}_actual_floret_face_role']=role;group[k]=role
 ids=Z['source_qualified_flower_indices'];idx={int(i):k for k,i in enumerate(ids)};state=Z['source_flower_selected_stage'];fs=Z['source_single_fruit_states'];mask=np.full(state.shape,-1,dtype='i1');support=np.zeros(fs.shape[:2],dtype='i1');rows=[]
 for fi,t in enumerate(Z['source_frames']):
  removed=0;heads=0;fruit=0
  for i,r in enumerate(J['actual_fruit_rows']):
   k=idx[r['new_fertile_floret_source_head_index']]
   if fs[fi,i,0]<=0:continue
   fruit+=1
   if state[fi,k]==2:
    n=r['actual_fertile_floret_index'];assert mask[fi,k]<0 or mask[fi,k]==n;mask[fi,k]=n
    v=int(Z['source_flower_variants'][k]);assert np.count_nonzero(group[v]==n)>0;removed+=int(np.count_nonzero(group[v]==n));heads+=1
   elif state[fi,k]==0:support[fi,i]=1
   else:raise AssertionError('fruit not permitted on unopened bud source')
  rows.append(dict(source_frame=float(t),actual_visible_fruit=fruit,actual_visible_fruit_with_actual_senesced_floret_mask=heads,actual_removed_specific_floral_display_faces=removed,actual_retained_head_support_instances=int(support[fi].sum()),actual_duplicate_head_support_instances=0))
 arr.update(source_flower_fertile_display_mask=mask,source_visible_independent_retained_head_support=support)
 # Actual pod shell coordinates, exact fixed stalk preserved. Mature body
 # starts at ovary length3.5..4mm and grows on the same shell, not old
 # two full pod objects fading or a whole-object scale shrinking stalk.
 podrows=[]
 for k,row in enumerate(x for x in K['pod_rows']if x.get('actual_green_dry_same_shell')):
  tag=f'pod_{k}_single_closed';V=W[tag+'_vertices'];F=W[tag+'_triangles'];L=row['actual_length_m'];width=row['actual_width_m'];N,M=25,15;n=2*N*M;assert len(V)>n
  for name,q,dry in(('new_fertilized_ovary',0.,0.),('green_elongating',.4,0.),('green_full',1.,0.),('dry_persistent',1.,1.)):
   U=V.astype('f8').copy();fy=(.0038/L)+(1-.0038/L)*q;fx=(.0018/width)+(1-.0018/width)*q;fz=.30+.70*q
   U[:n,0]*=fx;U[:n,1]*=fy;U[:n,2]*=fz*(1-.10*dry);U=U.astype('f4');assert np.array_equal(U[n:],V[n:]);assert np.all(np.linalg.norm(np.cross(U[F[:,1]]-U[F[:,0]],U[F[:,2]]-U[F[:,0]]),axis=1)>1e-14)
   arr[f'pod_{k}_{name}_vertices']=U;podrows.append(dict(donor=k,stage=name,actual_exact_stalk_vertices=len(V)-n,actual_actual_body_length_m=float(U[:n,1].max()),actual_actual_body_width_m=float(np.ptp(U[:n,0])),actual_single_shell_vertex_sha256=hd(U)))
  # Separate actual two thin physical valves derived from dry same shell.
  # Opening gestures rotate around longitudinal material axis and split
  # both margins above retained base; no duplicated green/dry fruit.
  dry=arr[f'pod_{k}_dry_persistent_vertices'];states=[]
  for stage,opening in enumerate((0.,.40,.78)):
   vals=[]
   for side in(1,-1):
    U,F0=valve(dry,N,M,side);u=np.clip(U[:,1]/L,0,1);a=side*np.radians(26)*opening*np.sin(np.pi*u);c=np.cos(a);s=np.sin(a);x=U[:,0].copy();z=U[:,2].copy();U[:,0]=x*c+z*s;U[:,2]=-x*s+z*c+side*opening*.0035*np.sin(np.pi*u)
    U=U.astype('f4');E=np.sort(np.concatenate((F0[:,[0,1]],F0[:,[1,2]],F0[:,[2,0]])),axis=1);_,cnt=np.unique(E,axis=0,return_counts=True);assert np.all(cnt==2);assert np.array_equal(U[np.abs(U[:,1])<1e-9],valve(dry,N,M,side)[0].astype('f4')[np.abs(U[:,1])<1e-9]);assert np.all(np.linalg.norm(np.cross(U[F0[:,1]]-U[F0[:,0]],U[F0[:,2]]-U[F0[:,0]]),axis=1)>1e-14)
    name=f'pod_{k}_valve_{stage}_{side:+d}';arr[name+'_vertices']=U;arr[name+'_triangles']=F0;vals.append(U)
   # Both physical margins on each row should peel apart progressively;
   # true full cross-valve/self/contact tests and seed release remain held.
   mid=N//2;outer_upper=vals[0][mid*M:(mid+1)*M];outer_lower=vals[1][mid*M:(mid+1)*M];gap=np.linalg.norm(outer_upper[[0,-1]]-outer_lower[[0,-1]],axis=1)
   states.append(dict(actual_selected_opening_strength_not_clock=opening,actual_midpod_two_suture_gaps_m=gap.tolist(),actual_basal_valve_points_unchanged=True))
  podrows.append(dict(donor=k,stage='two_valve_opening_selected_source',actual_source_valve_states=states,actual_seed_trajectory_and_full_valve_contact_held=True))
 assert not out.exists();out.mkdir();a=out/'fresh-silk-reproductive-continuity-source.npz';np.savez_compressed(a,**arr);r=out/'fresh-silk-reproductive-continuity-source-receipt.json';r.write_text(json.dumps(dict(scope='Fresh adult whole source reproductive continuity correction. Actual selected fertile floret display removed once its fruit develops (same head remaining visible), retained exact head support only when flower not visible; no duplicate head/pod. Fixed real pod stalk and actual early ovary growth into mature same closed shell, dry material shape, two selected thin valve opening shapes. Full cross-valve contacts/seed ejection physics, continuous bloom opening, native/optics remain held.',source_hashes={str(p.relative_to(D)):sha(p)for p in(b,br,h,hr)},actual_source_visibility_and_single_shell_pass=True,actual_source_frame_rows=rows,actual_pod_source_rows=podrows,actual_archive_sha256=sha(a),actual_archive_bytes=a.stat().st_size,actual_array_hashes={k:hd(v)for k,v in arr.items()}),indent=2)+'\n');print(sha(r),sha(a),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
