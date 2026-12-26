"""Actual candidate source local native absolute-key materialization and
half-date physical proof. One selected genuine original root axis and one
exact upstream geometry case per bounded pure process. Entire actual new
buried socket/terminal cap terrain footprint; continuously buried real
longitudinal skin edge under BOTH native terrain fans per new segment;
not just vertex seating. Actual old native world wood broadphase/narrow
contact, no native Blender launch. Future actual native pilot required.
"""
from pathlib import Path
import hashlib,json,sys,math,numpy as np
PLAN_SOURCE={'jac':('derive_actual_welded_lateral_root_source_plan_v4.py','27619461511ee53cdf2a17ca670250a5a16f426ab1eab1007abf0da09f49e384'),'silk':('derive_actual_welded_lateral_root_source_plan_v6_silk_transport.py','77f1f1d544798df042fe96de0dcf2e3ea49944fee447eefa4a08fb72fad85f91')}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def project_clearance_segment(soil,u,v,f):
 """The actual old ground is affine on each real source triangle. Clip
 the projected edge to every intersected triangle using exact linear
 barycentric halfspaces; max vertical edge-minus-grade at both interval
 endpoints. This certifies the entire material skin edge, two possible
 real old face triangulations, including across terrain triangle seams.
 """
 w=soil.weights[int(round((f-1)*2))];ans=[]
 for a,b,c,den,z,dz in soil.rows:
  pts=np.stack([u[:2],v[:2]]);q=pts[:,None,:]-a[None];x=(q[:,:,0]*c[:,1]-q[:,:,1]*c[:,0])/den;y=(b[:,0]*q[:,:,1]-b[:,1]*q[:,:,0])/den;A=np.stack([x,y,1.-x-y],axis=-1);h0=A[0];sl=A[1]-h0;eps=1.e-10
  bad=np.any((abs(sl)<1.e-14)&(h0< -eps),axis=1);t=(-eps-h0)/np.where(abs(sl)<1.e-14,1.,sl)
  lo=np.maximum(0.,np.where(sl>1.e-14,t,-np.inf).max(1));hi=np.minimum(1.,np.where(sl< -1.e-14,t,np.inf).min(1));ke=(lo<=hi)&~bad;assert np.any(ke)
  l=lo[ke];h=hi[ke];zz=z[ke]+w*dz[ke];z0=zz[:,0]+x[0,ke]*(zz[:,1]-zz[:,0])+y[0,ke]*(zz[:,2]-zz[:,0]);z1=zz[:,0]+x[1,ke]*(zz[:,1]-zz[:,0])+y[1,ke]*(zz[:,2]-zz[:,0]);d0=u[2]-z0;d1=(v[2]-u[2])-(z1-z0)
  ix=np.argsort(l);cover=0.
  for j in ix:assert l[j]<=cover+2.e-7,(f,l[j],cover);cover=max(cover,float(h[j]))
  assert cover>=1.-2.e-7;ans.append(float(max((d0+l*d1).max(),(d0+h*d1).max())))
 return max(ans)
def full_footprint_floor(soil,points,f):
 # Conservative height floor over ALL real terrain triangles whose XY
 # box touches the face cap or full hidden birth geometry footprint.
 w=soil.weights[int(round((f-1)*2))];l=points[:,:2].min(0);h=points[:,:2].max(0);ans=[]
 for a,b,c,den,z,dz in soil.rows:
  xy=np.stack([a,a+b,a+c],axis=1);keep=np.all((xy.min(1)<=h+1.e-9)&(xy.max(1)>=l-1.e-9),axis=1);assert keep.any();ans.append(float((z[keep]+w*dz[keep]).min()))
 return float(points[:,2].max()-min(ans))
def exact_other_world_axes(base,sp,rk,D,H,lo,hi):
 root=base/'structural-realism';tp=root/('jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz'if sp=='jac'else'persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz');hh='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b'if sp=='jac'else'8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486';assert sha(tp)==hh;T=np.load(tp);G=np.load(rk);n=802 if sp=='jac' else 576;hit=[]
 def sub(d):return slice(max(0,np.searchsorted(d,H[0],side='right')-1),min(len(d),np.searchsorted(d,H[-1],side='left')+1))
 for i in range(7,n):
  q='axis_%04d_'%i;d=G[q+'dates'];v=G[q+'rings'];u=T[q+'dates'];g=T[q+'uniform_scale'];l=T[q+'location'];p=v[sub(d)];s=g[sub(u)];l0=l[sub(u)];assert np.min(s)>=0.;x=p.min((0,1,2));y=p.max((0,1,2));a=np.stack([x*s.min(),x*s.max(),y*s.min(),y*s.max()]);mn=a.min(0)+l0.min(0);mx=a.max(0)+l0.max(0)
  if np.all((mn<=hi+2.e-7)&(mx>=lo-2.e-7)):hit.append((i,d,v,u,g,l))
 return n,hh,hit

def restrict_actual_soil_triangle_rectangle(soil,lo,hi):
 # Any triangle that can intersect any actual candidate point, full
 # cap rectangle or full physical skin edge must have its exact XY AABB
 # intersect the enclosing actual native-key vertex rectangle. Remove
 # only globally impossible triangles; preserve their original order.
 rows=[]
 for a,b,c,den,z,dz in soil.rows:
  xy=np.stack([a,a+b,a+c],axis=1);ke=np.all((xy.min(1)<=hi+1.e-8)&(xy.max(1)>=lo-1.e-8),axis=1);assert np.any(ke)
  rows.append(tuple(q[ke]for q in (a,b,c,den,z,dz)))
 soil.rows=rows

def main(base,sp,plan,pin,axis,case,start,end):
 folder=base/'structural-realism/actual-welded-lateral-root-emergence-source-study';p=folder/PLAN_SOURCE[sp][0];assert sha(p)==PLAN_SOURCE[sp][1] and sha(plan)==pin
 J={'__name__':'root_lateral_source_plan'};exec(compile(p.read_bytes(),p.name,'exec'),J);_,G,rk,K,SAT,soil,D,old,crest,C=J['bind'](base,sp)
 P=read(plan);assert P['species_slug']==sp and P['source_exact_native_master_sha256']==G['source_current_native_master_sha256']
 row=next(v for v in P['actual_source_focal_candidates']if v['actual_original_root_owner']==axis);face=row['actual_original_socket_face_index'];args=row['source_geometry_parameters'];switch=row['actual_fully_buried_new_topology_switch_source_frame'];assert case in ('original','separate_crest_and_cap_source') and switch<=start<=end<=840
 data=old if case=='original'else crest;V=J['make_native_keys'](data,D,axis,face,row['actual_buried_birth_source_frame'],row['actual_source_mature_branch_growth_frame'],args,K);assert hd(V)==row['source_old_and_crest_candidate_native_absolute_key_payload_sha256'][case];assert np.array_equal(V[:,:K['OLD']],data[axis].reshape(len(D),K['OLD'],3))
 F,keep,new,sock=K['topology'](face);allids=np.r_[np.array(sock),np.arange(K['OLD'],V.shape[1])];vv=V[D>=switch][:,allids,:2];restrict_actual_soil_triangle_rectangle(soil,vv.min((0,1)),vv.max((0,1)));birth=J['interp'](D,V,[switch])[0];birth_depth=full_footprint_floor(soil,birth[allids],switch);assert birth_depth<=-.0003,(axis,case,'entire hidden birth footprint',birth_depth)
 H=np.arange(float(start),float(end)+.001,.5);assert len(H)>=2;V0=J['interp'](D,V,H);old0=J['interp'](D,data[axis],H).reshape(len(H),K['OLD'],3);assert np.array_equal(V0[:,:K['OLD']],old0)
 lo=V0[:,allids].min((0,1));hi=V0[:,allids].max((0,1));n,transform_hash,near=exact_other_world_axes(base,sp,rk,D,H,lo,hi);others={i:J['interp'](D,a,H).reshape(len(H),K['OLD'],3)for i,a in data.items()if i!=axis};extra={}
 for i,d,v,u,s,l in near:
  shape=J['interp'](d,v,H);scale=np.interp(H,u,s);loc=J['interp'](u,l,H);nr,ns=shape.shape[1:3];extra[i]=(shape*scale[:,None,None,None]+loc[:,None,None,:],nr,ns)
 original_near_pair=J['near_pair']
 def exact_same_near_pair(a,b,S,ia=None,ib=None):
  e=S['TOL'];l=a.min((0,1));h=a.max((0,1));l2=b.min((0,1));h2=b.max((0,1));
  if not (np.all(l<=h2+e)and np.all(l2<=h+e)):return 0,0
  return original_near_pair(a,b,S,ia,ib)
 J['near_pair']=exact_same_near_pair
 top=[(K['tri'](new,k),K['tri'](keep,k),K['tri'](K['oldfaces'](),k))for k in (0,1)];nums=0;area=1.e9;exposed=0;first=None;cm=-1.e9;tip=-1.e9;nohover=-1.e9;minroot=1.e9;contact=[];fail=[]
 for j,(f,full)in enumerate(zip(H,V0)):
  P0=full[K['OLD']:].reshape(len(K['ARC']),K['SIDES'],3);a,b=soil.at(P0.reshape(-1,3),f);a=a.reshape(P0.shape[:2]);b=b.reshape(P0.shape[:2]);dlo=P0[:,:,2]-b;dhi=P0[:,:,2]-a;upper=float(dlo.max());cm=max(cm,upper);e=int(np.sum(dlo.max(1)>.001));exposed+=int(e>0)
  if e and first is None:first=float(f)
  # Whole terminal cap remains deeply underground (not point-only).
  tail=full_footprint_floor(soil,P0[-1],f);tip=max(tip,tail)
  if tail>-.004:fail.append(dict(source_frame=float(f),gate='whole_distal_cap_not_buried',value=tail));break
  edgevals=[]
  for z0 in range(len(P0)-1):
   score=np.maximum(dhi[z0],dhi[z0+1]);q=None
   for k in np.argsort(score):
    if score[k]>2.e-7:break
    err=project_clearance_segment(soil,P0[z0,k],P0[z0+1,k],f)
    if err<=2.e-7:q=(int(k),err);break
   if q is None:fail.append(dict(source_frame=float(f),gate='no_entire_continuous_buried_material_skin_edge',actual_new_root_ring_segment=z0,local_endpoint_soil_clearance_best=float(score.min())));break
   edgevals.append(q[1]);minroot=min(minroot,float(score.min()))
  if fail:break
  nohover=max(nohover,max(edgevals))
  for fan,(tn,tk,rold)in enumerate(top):
   vv=full[tn];bb=full[tk];m=np.linalg.norm(np.cross(vv[:,1]-vv[:,0],vv[:,2]-vv[:,0]),axis=1);area=min(area,float(m.min()));assert m.min()>1.e-16,(f,'degenerate new face')
   for tag,b,ia,ib in [('retained original own wood',bb,tn,tk),('new root itself',vv,tn,tn)]:
    x,y=J['near_pair'](vv,b,SAT,ia,ib);nums+=y
    if x:fail.append(dict(source_frame=float(f),gate='new_root_triangle_contact',other=tag,fan=fan,contact_count=x));break
   if fail:break
   for i,v in others.items():
    oldv=v[j];q=oldv[rold];x,y=J['near_pair'](vv,q,SAT);nums+=y
    if x:fail.append(dict(source_frame=float(f),gate='new_root_triangle_contact_with_existing_root_or_trunk',actual_old_axis=i,fan=fan,contact_count=x));break
   if fail:break
   for i,(v,nr,ns)in extra.items():
    ids=SAT['indices'](nr,ns,fan);q=v[j].reshape(-1,3)[ids];x,y=J['near_pair'](vv,q,SAT);nums+=y
    if x:fail.append(dict(source_frame=float(f),gate='contact_with_existing_nonroot_axis',actual_old_axis=i,fan=fan,contact_count=x));break
   if fail:break
  if fail:break
  contact.append((float(f),e,max(edgevals),tail))
 payload=dict(scope='Exact source current original or separate actual crest+cap root base; old parent vertices preserved, new real shared-boundary source geometry appends without new old wood IDs. Physical half-date actual source whole buried cap/birth footprint and continuously buried skin edge proof across original terrain triangles, actual old wood shell contacts tested both real fans. Not native or optical acceptance. All new geometry source key coordinates only if full scope passes.',species_slug=sp,exact_source_candidate_plan_sha256=pin,exact_source_original_ring_archive_sha256=sha(rk),source_current_native_master_sha256=G['source_current_native_master_sha256'],source_current_native_author_sha256=G['source_current_native_author_sha256'],exact_source_ground_payload_sha256=P['exact_ground_payload_sha256'],exact_source_owner_transform_archive_sha256=transform_hash,source_root_upstream_geometry_case=case,actual_existing_root_owner_axis=axis,actual_original_removed_single_root_quad_face_index=face,actual_original_shared_boundary_vertex_ids=list(sock),actual_total_original_root_native_vertices=K['OLD'],actual_added_local_vertices=V.shape[1]-K['OLD'],actual_replacement_closed_genus_zero_face_list=[list(x)for x in F],actual_original_root_vertex_payloads_all_source_keys_exact=True,exact_candidate_full_native_absolute_key_vertex_payload_sha256=hd(V),actual_native_source_absolute_key_dates=D.tolist(),actual_separately_new_fully_welded_root_geometry_source_key_rows_sha256=hd(V[:,K['OLD']:]),actual_birth_topology_switch_source_frame=switch,actual_entire_birth_socket_and_new_geometry_maximum_grade_clearance_bound_m=birth_depth,actual_source_half_date_range=[float(H[0]),float(H[-1])],actual_source_half_dates_requested=len(H),actual_source_half_dates_passed=len(contact),actual_all_wood_source_axis_count=n,actual_all_nonroot_source_axis_interval_bound_possible_axes=[x[0]for x in near],actual_source_changed_triangle_narrow_tests=nums,actual_source_min_new_triangle_double_area_m2=area,actual_source_worst_entire_buried_longitudinal_edge_grade_clearance_m=nohover,actual_source_worst_full_terminal_cap_grade_clearance_bound_m=tip,actual_source_max_confirmed_root_crest_above_native_grade_m=cm,actual_source_first_confirmed_new_root_exposure_half_date=first,actual_source_exposed_half_dates=exposed,actual_source_failures=fail,actual_source_all_requested_half_dates_pass=not fail and len(contact)==len(H),actual_source_other_organs_contact_unverified=True,actual_source_separate_new_lateral_vs_other_new_laterals_unverified=True,actual_no_native_launch_or_save=True)
 if payload['actual_source_all_requested_half_dates_pass']and start==switch and end==840:
  payload['actual_complete_existing_root_single_lateral_half_date_proof']=True;payload['actual_new_only_local_native_source_absolute_key_xyz_m']=V[:,K['OLD']:].tolist()
 else:payload['actual_complete_existing_root_single_lateral_half_date_proof']=False
 print(json.dumps(payload,ensure_ascii=False,separators=(',',':')))
 if fail:raise SystemExit(3)
if __name__=='__main__':
 assert len(sys.argv)==9;main(Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]),sys.argv[4],int(sys.argv[5]),sys.argv[6],int(sys.argv[7]),int(sys.argv[8]))
