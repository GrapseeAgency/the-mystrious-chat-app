"""Read-only exact Persian V4.2 tissue/cohort and dry scaffold census.
Uses the previously saved exact pure SDNA helper and independently verified
absolute wood ring archive. No Blender run, scene save or visual claim."""
from pathlib import Path
import hashlib,json,sys,math,collections
import numpy as np
root=Path(sys.argv[1]);slug='persian-silk-tree';sys.argv=[sys.argv[0],str(root),slug]
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
source=root/'structural-realism/persian-jacaranda-intrinsic-bark-study/actual-native-bark-and-leaf-source-census.py'
assert digest(source)=='e1722a8ff660c49a6d3bbe2a576b2041c932231dbf1e95e32a8cef16afb1c436'
s=source.read_text()
assert s.count('mt={};counts=')==1 and s.count('# Actual parent-aware native local-scale census')==1 and s.count('parent={}')==1
exec(compile(s.split('mt={};counts=')[0],source.name,'exec'))
exec(compile(s.split('# Actual parent-aware native local-scale census')[1].split('parent={}')[0].split('\n',1)[1],source.name,'exec'))
assert len(objs)==5203 and len(W)==576
def hh(a):return hashlib.sha256(a).hexdigest()
def arr(b,dt):
 return np.frombuffer(raw,dtype=dt,count=b['length']//np.dtype(dt).itemsize,offset=b['off'])
def layer(m,dom,name,typ,dt,extent):
 off=ME['fields'][dom]['offset'];n=intfield(m,CD,'totlayer',off);q=by[val(m,CD,'*layers',shift=off)]
 found=[]
 for j in range(n):
  k=j*CL['sdna_size']
  if txt(q,CL,'name[68]',k)==name:
   assert intfield(q,CL,'type',k)==typ
   found.append(arr(by[val(q,CL,'*data',shift=k)],dt))
 assert len(found)==1 and found[0].size==extent
 return found[0]
def mesh_info(m):
 n,e,f,l=(intfield(m,ME,k)for k in ('totvert','totedge','totpoly','totloop'))
 v=layer(m,'vdata','position',48,'<f4',3*n).reshape(-1,3)
 edges=layer(m,'edata','.edge_verts',46,'<i4',2*e).reshape(-1,2)
 mat=layer(m,'pdata','material_index',11,'<i4',f)
 loops=layer(m,'ldata','.corner_vert',11,'<i4',l)
 po=arr(by[val(m,ME,'*poly_offset_indices')],'<i4')
 assert po.size==f+1 and po[0]==0 and po[-1]==l and np.all(np.diff(po)>=3)
 assert np.min(loops)>=0 and np.max(loops)<n and np.min(mat)>=0 and np.max(mat)<=4
 assert val(m,ME,'*key')==0 and np.isfinite(v).all()
 return v,edges,mat,loops,po
def check_tube(v,edges,mat,loops,po,start,fs,rings,sides,segments):
 n=rings*sides;nf=(rings-1)*sides+2
 assert start+n<=len(v) and fs+nf<=len(mat)
 expected=[]
 for i in range(rings-1):
  for j in range(sides):
   k=(j+1)%sides
   expected.append((start+i*sides+j,start+i*sides+k,start+(i+1)*sides+k,start+(i+1)*sides+j))
 expected.append(tuple(start+k for k in reversed(range(sides))))
 expected.append(tuple(start+(rings-1)*sides+k for k in range(sides)))
 actual=[tuple(loops[po[q]:po[q+1]])for q in range(fs,fs+nf)]
 # Blender preserves face order; cyclic rotations of loops would need a new audit.
 assert actual==expected,(start,fs,actual[0],expected[0])
 assert mat[fs:fs+nf].tolist()==[k for k in segments for _ in range(sides)]+[segments[0],segments[-1]]
 coords=v[start:start+n].reshape(rings,sides,3)
 ctr=coords.astype('f8').mean(axis=1);rad=np.linalg.norm(coords-ctr[:,None,:],axis=-1).mean(axis=1)
 assert np.min(rad)>0 and np.all(np.linalg.norm(np.diff(ctr,axis=0),axis=1)>0)
 return start+n,fs+nf,ctr,rad
def stats(x):
 a=np.asarray(x,dtype='f8')
 return [float(q)for q in np.quantile(a,[0,.05,.5,.95,1])]
def donor(m,k):
 v,e,mat,loops,po=mesh_info(m);i=j=0
 i,j,ctr,rad=check_tube(v,e,mat,loops,po,i,j,3,6,[4,4])
 assert np.linalg.norm(ctr[0])<1.e-9
 root=ctr[-1];florets=[];allfil=[];allrad=[];alltip=[];bounds=[v.min(0).tolist(),v.max(0).tolist()]
 for fl in range(13+k%3):
  i,j,spc,spr=check_tube(v,e,mat,loops,po,i,j,4,7,[4]*3)
  i,j,cal,cra=check_tube(v,e,mat,loops,po,i,j,3,6,[4,4])
  assert np.linalg.norm(spc[0]-root)<2.e-8 and np.linalg.norm(spc[-1]-cal[0])<2.e-8
  N=17+(fl+k)%9;parts=[]
  for z in range(N):
   start=i
   i,j,c,r=check_tube(v,e,mat,loops,po,i,j,5,4,[0,0,1,2 if (fl+z)%8 else 3])
   lengths=np.linalg.norm(np.diff(c,axis=0),axis=1)
   allfil.append(float(lengths.sum()));allrad.extend(r);alltip.append(float(np.linalg.norm(c[-1]-c[0])))
   # Actual filament first ring is embedded in the existing calyx; keep it fixed.
   # Closest point on the last calyx segment, physical native radius retained.
   a,b=cal[1],cal[2];d=b-a;t=float(np.clip((c[0]-a)@d/(d@d),0,1))
   seat=float(np.linalg.norm(c[0]-(a+t*d)));assert seat<.003
   parts.append(dict(vertex_start=start,first_ring_center_m=c[0].tolist(),tip_center_m=c[-1].tolist(),first_ring_calyx_axis_distance_m=seat))
  florets.append(dict(index=fl,native_filament_count=N,actual_calyx_centers=cal.tolist(),native_filament_start_vertices=[x['vertex_start']for x in parts],maximum_filament_base_calyx_axis_distance_m=max(x['first_ring_calyx_axis_distance_m']for x in parts)))
 assert i==len(v) and j==len(mat)
 # Tube vertex blocks are disjoint. Native original surface is not a fused blossom.
 # Actual loop topology already verifies every face; no cross-tube edges permitted.
 membership=np.empty(len(v),dtype='i4');pos=18;seq=0;membership[:18]=seq
 for fl in range(13+k%3):
  for size in [28,18]+[20]*(17+(fl+k)%9):
   seq+=1;membership[pos:pos+size]=seq;pos+=size
 assert pos==len(v) and np.all(membership[e[:,0]]==membership[e[:,1]])
 return dict(variant=k,native_mesh_name=txt(m,ID,'name[66]')[2:],native_vertices=len(v),native_edges=len(e),native_faces=len(mat),native_corner_vertices=len(loops),native_position_sha256=hh(v.tobytes()),native_edge_vertices_sha256=hh(e.tobytes()),native_face_material_sha256=hh(mat.tobytes()),native_corner_vertices_sha256=hh(loops.tobytes()),native_face_offsets_sha256=hh(po.tobytes()),native_mesh_has_no_shape_keys=True,native_head_peduncle_root_m=ctr[0].tolist(),native_head_bounds_local_m=bounds,actual_florets=len(florets),actual_filament_tubes=len(allfil),actual_filament_centerline_length_m_quantiles_0_5_50_95_100=stats(allfil),actual_filament_radius_m_quantiles_0_5_50_95_100=stats(allrad),actual_filament_extension_m_quantiles_0_5_50_95_100=stats(alltip),actual_floret_rows=florets)
parent={}
for i,w in enumerate(W):
 c=action_curves(objs[w['native_object']]);a=cv(c['scale',0])if ('scale',0)in c else np.ones(len(F))
 if ('scale',0)in c:assert all(np.array_equal(a,cv(c['scale',j]))for j in(1,2))
 parent[i]=(a,vis(c))
bloom=author['flower_anchor_witnesses'];leaves=author['leaf_anchor_witnesses'];fruit=author['fruit_anchor_witnesses']
assert (len(bloom),len(leaves),len(fruit))==(1290,3081,236)
donors={};C=collections.Counter();cohort=[];scale_data={};anisotropy=[]
agg=np.zeros((840,3));count=np.zeros((840,3),dtype='i4')
def effective(w,kind):
 o=objs[w['name']];m=by[val(o,OB,'*data')];n=txt(m,ID,'name[66]')[2:]
 assert val(o,OB,'*parent')==objs[W[w['axis']]['native_object']]['addr']
 c=action_curves(o);g,v=parent[w['axis']]
 xyz=np.column_stack([cv(c['scale',j])for j in range(3)])
 uniform=xyz.max(axis=1);assert np.min(xyz)>=0
 if kind==0:anisotropy.append(float(np.max((uniform-xyz.min(axis=1))*g)))
 a=np.where(vis(c)&v,uniform*g,0);assert np.min(a)>=0 and np.isfinite(a).all()
 agg[:,kind]+=a;count[:,kind]+=a>.06
 return o,m,n,a
for w in bloom:
 o,m,n,a=effective(w,0)
 assert n.startswith('Actual flowering anatomy variant ')
 k=int(n.rsplit(' ',1)[1]);assert 0<=k<6
 if k not in donors:donors[k]=donor(m,k)
 assert val(m,ME,'*key')==0
 C[k]+=1;assert not val(o,OB,'modifiers')
 first=a[469:612];second=a[786:840];p1=float(first.max());p2=float(second.max())
 assert p1>.5
 def dates(a,start,peak):
  inds=np.where(a>=.15*peak)[0];assert len(inds)>0
  ix=int(np.argmax(a))
  def cross(q):return int(np.where(a[:ix+1]>=q*peak)[0][0]+start)
  return [cross(.15),cross(.35),cross(.65),cross(.90),ix+start,int(inds[-1]+start)]
 f1=dates(first,470,p1);f2=dates(second,787,p2)if p2>.25 else None
 cohort.append(dict(name=w['name'],axis=w['axis'],station=w['station'],variant=k,first_peak_scale=p1,first_growth_15_35_65_90_peak_last=f1,return_peak_scale=p2,return_growth_15_35_65_90_peak_last=f2))
 scale_data[w['name']]=a
assert sorted(donors)==list(range(6))
for w in leaves:effective(w,1)
for w in fruit:effective(w,2)
# Pick real front-biased head candidates only from actual adult archive positions.
p=root/'structural-realism/persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz'
P='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a';assert digest(p)==P
def sample(d,v,f):
 j=int(np.searchsorted(d,f,side='right'))
 if j==0:return v[0].astype('f8')
 if j==len(d):return v[-1].astype('f8')
 u=(f-d[j-1])/(d[j]-d[j-1])
 return v[j-1].astype('f8')*(1-u)+v[j].astype('f8')*u
def seat(c,t):
 u=t*(len(c)-1);j=min(len(c)-2,int(u));return c[j]*(1-u+j)+c[j+1]*(u-j)
frames=(510,534,690,726,738,750,774,822)
depth={};children=collections.Counter(x['parent']for x in W if x['parent'] is not None);wood={};ends={}
with np.load(p,allow_pickle=False)as z:
 for i,w in enumerate(W):
  depth[i]=0 if i==0 else depth[w['parent']]+1
  d=z[f'axis_{i:04d}_dates'];r=z[f'axis_{i:04d}_rings']
  assert min(d)<=510 and max(d)==840
  a0=sample(d,r,534);c=a0.mean(axis=1)
  ar=np.sqrt(np.mean(np.sum((a0-c[:,None,:])**2,axis=2),axis=1))
  cd=np.stack([sample(d,r,f).mean(axis=1)for f in frames])
  wood[i]=dict(id=i,depth=depth[i],parent=w['parent'],root='root toe'in w['native_object'],terminal=not children[i],radius_base_m=float(ar[0]),radius_tip_m=float(ar[-1]),centerline_length_m=float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum()),max_dry_tip_displacement_m=float(np.max(np.linalg.norm(cd[3:7,-1]-cd[4,-1],axis=-1))),tip_relative_dry_excursion_m=float(np.max(np.linalg.norm((cd[3:7,-1]-cd[3:7,0])-(cd[4,-1]-cd[4,0]),axis=-1))))
  ends[i]=c
term=[q for q in wood.values()if q['terminal']and not q['root']]
outer=[q for q in term if q['depth']>=3]
assert outer
# Frontal ranking is a source-only candidate and not a verified camera or occlusion pass.
cand=[]
for row in cohort:
 c=seat(ends[row['axis']],float(row['station']))
 if 480<=row['first_growth_15_35_65_90_peak_last'][0]<=525 and c[1]<-.5 and c[2]>3.5 and row['return_peak_scale']>.5:
  cand.append({**row,'actual_mature_534_owner_station_m':c.tolist()})
cand=sorted(cand,key=lambda x:x['actual_mature_534_owner_station_m'][1])
assert len(cand)>6
summary=dict(scope='Read-only actual native SDNA flower donor topology and exact all native owner-aware scale/gate curves; dry wood from identical stock-audited mature ring arrays, no visual/pollination/physics/authored shape claim.',source_master_sha256=M,source_author_sha256=A,sdna_prelude_sha256=digest(source),corrected_wood_archive_sha256=P,flowers=len(bloom),leaves=len(leaves),fruit=len(fruit),native_donor_counts=dict(C),all_bloom_actor_meshes_have_no_shape_keys=True,actual_bloom_world_scale_component_range_quantiles=stats(anisotropy),actual_donors=[donors[k]for k in sorted(donors)],first_absolute_peak_scale_quantiles=stats([x['first_peak_scale']for x in cohort]),first_threshold_date_quantiles={str(i):stats([x['first_growth_15_35_65_90_peak_last'][i]for x in cohort])for i in range(6)},return_peak_scale_quantiles=stats([x['return_peak_scale']for x in cohort]),actual_normalized_15_to_90_growth_duration_frame_quantiles=stats([x['first_growth_15_35_65_90_peak_last'][3]-x['first_growth_15_35_65_90_peak_last'][0]for x in cohort]),native_organ_counts_effective_local_scale_gt_point06_not_render_area=[[f,count[f-1].tolist(),agg[f-1].tolist()]for f in [470,486,498,510,522,534,546,558,570,582,594,612,666,702,726,738,750,774,786,798,810,822,834,840]],native_dry_wood_scope='Actual mature relative endpoint displacement is only stored source movement, not aerodynamic inference.',native_axis_count=len(wood),native_terminal_nonroot_axes=len(term),native_outer_terminal_axes=len(outer),native_terminal_outer_radius_tip_m_quantiles=stats([x['radius_tip_m']for x in outer]),native_terminal_outer_radius_ratio_quantiles=stats([x['radius_tip_m']/x['radius_base_m']for x in outer]),native_terminal_outer_centerline_length_m_quantiles=stats([x['centerline_length_m']for x in outer]),native_terminal_outer_dry_relative_tip_excursion_m_quantiles=stats([x['tip_relative_dry_excursion_m']for x in outer]),native_terminal_outer_largest_tip_radii=sorted(outer,key=lambda x:x['radius_tip_m'],reverse=True)[:8],potential_front_flower_macro_sources=cand[:14],candidate_scope='Actual owner station at f534 and native FCurve cohort; no camera ray, collision, flower visibility or visual acceptance. Candidate head opening source should hold original first stamen rings and exact mature topology, not scale full donor up or invent buds.')
print(json.dumps(summary,ensure_ascii=False,separators=(',',':')))
