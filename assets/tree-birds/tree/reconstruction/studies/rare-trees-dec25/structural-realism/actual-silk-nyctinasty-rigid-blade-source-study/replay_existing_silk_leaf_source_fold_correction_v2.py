"""Pure one-variant forecast from pinned original exact generator and
existing actual native donor shape-key hashes/root source. Geometry
candidate true-pulvinule arc interpolation; original calendar retained,
no fabricated daily clock. Both fans existing local source changed
triangle contact regression and leaf metric checks. Hold implicated
blade groups rather than introduce new old-source contact. Actual old
donor native coordinate gate and independent native visual proof pending.
"""
from pathlib import Path
import ast,hashlib,json,math,random,sys,collections,numpy as np
SHA_GEN='7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
class Vec:
 def __init__(self,x):self.x0=np.asarray(x,dtype='f8')
 def __iter__(self):return iter(self.x0)
 @property
 def x(self):return float(self.x0[0])
 @property
 def y(self):return float(self.x0[1])
 @property
 def z(self):return float(self.x0[2])
 @property
 def length(self):return float(np.linalg.norm(self.x0))
 def normalized(self):return Vec(self.x0/self.length)
 def cross(self,v):return Vec(np.cross(self.x0,v.x0))
 def __add__(self,v):return Vec(self.x0+v.x0)
 def __sub__(self,v):return Vec(self.x0-v.x0)
 def __mul__(self,v):return Vec(self.x0*v)
 def __rmul__(self,v):return self*v
class Qrot:
 def __init__(self,a,x):self.a=a.normalized().x0;self.t=x
 def __matmul__(self,b):
  a=self.a;t=self.t;x=b.x0;return Vec(np.cos(t)*x+np.sin(t)*np.cross(a,x)+(1.-np.cos(t))*np.dot(a,x)*a)
def source(base,variant):
 old=base/'structural-realism/actual-mature-organ-wood-seat-study';a=base/'author_native_tree.py';ss=base/'persian-silk-tree/specimen.json';src=base/'persian-silk-tree/v3-1-fruit-binding-source/author_living_crown_v3_1.py'
 assert sha(a)==SHA_GEN and sha(ss)=='33ab9d24ab8fcbfc092c5dd90f73427e82f6cca03d02cd85b7dd24c75d473b67' and sha(src)=='6f0d0302f57f6b675b2390539594602a06234c1c8ab4dc1799d83aae2e8b034d'
 forecast=old/'actual-leaf-pinna-source-recipe-seat-forecast-v2-attempt1/silk-source-recipe-seat-forecast.json';audit=old/'actual-mature-terminal-donor-support-attempt1/silk-actual-mature-terminal-donor-support.json';act=old/'actual-native-leaf-pinna-selective-seat-v3-attempt2/silk-actual-leaf-pinna-seat-candidate.json'
 assert sha(forecast)=='de1684148db92ccb26b8ac7b7767765764a996f3bf69963860e8ed42c974e51f' and sha(audit)=='4a8ec2ae027e58acad26c3f85a34dd024f7e57ddb077d7d35ba78745a1bcbf60'
 name='Native twice-divided compound leaf • %02d'%variant;f=next(x for x in read(forecast)['source_recipe_pinna_rows']if x['donor']==name);u=read(audit);r=u['actual_native_rooted_leaf_flower_donor_rows'][name];p=read(act);w=next(x for x in p['actual_source_donor_root_seat_rows']if x['donor']==name)
 assert p['source_master_sha256']==u['source_master_sha256'] and w['actual_original_position_float32_sha256']==r['actual_mesh_vertex_sha256'] and len(w['actual_existing_native_shape_key_target_payloads'])==2
 Q=read(ss);H=Q['habit'];defs=[x for x in ast.parse(a.read_text()).body if (isinstance(x,ast.FunctionDef)and x.name=='leaf_shape')or(isinstance(x,ast.ClassDef)and x.name=='G')]
 assert len(defs)==2
 env=dict(Q=Q,H=H,A=True,random=random,sin=math.sin,cos=math.cos,pi=math.pi,sqrt=math.sqrt,W=2*math.pi,V=Vec,Z=Vec((0.,0.,1.)),Quaternion=Qrot)
 exec(compile(ast.Module(body=defs,type_ignores=[]),'exact_original_recipe_source_no_native_launch','exec'),env)
 g,traits=env['leaf_shape'](variant,False,0.);h,tr2=env['leaf_shape'](variant,False,.82);assert traits==tr2 and g.f==h.f and g.m==h.m
 b=np.asarray(g.p,dtype='f8');q=np.asarray(h.p,dtype='f8')
 scale=np.array([1.23,min(1.16,.50/max(.001,float(b[:,1].max()))),1.]);b*=scale;q*=scale
 assert abs(scale[1]-f['source_native_y_scale_recovered_from_actual_root_ring'])<5.e-7 and len(b)==w['actual_native_vertex_count'] and len(g.f)==w['actual_native_face_count'] and len(b)==f['source_recipe_predicted_native_vertex_count']
 err=float(np.linalg.norm(b[:5]-np.asarray(r['actual_root_ring_xyz_m']),axis=1).max());assert err<5.e-9
 P,N=traits['pinna_pairs'],traits['leaflet_pairs_per_pinna'];assert P==f['source_original_pinna_pairs']and N==f['source_original_leaflet_pairs_per_pinna']
 assert len(w['actual_existing_native_shape_key_target_payloads'])==2
 return b,q,g.f,scale,P,N,r,w,err,dict(source_original_generator_sha256=sha(a),source_species_recipe_sha256=sha(ss),source_prior_broadened_actual_native_author_sha256=sha(src),source_actual_native_root_census_sha256=sha(audit),source_actual_previous_donor_key_position_audit_sha256=sha(act),source_actual_previous_recipe_calibration_sha256=sha(forecast),source_master_sha256=u['source_master_sha256'],source_author_sha256=u['source_author_sha256'])
def face_triangles(f,G,n,fan):
 group=np.empty(n,dtype='i4')
 for k,(a,c,*_)in enumerate(G):group[a:a+c]=k
 T=[];gg=[]
 for w in f:
  assert len(set(group[list(w)]))==1;vv=w if not fan else w[1:]+w[:1]
  T.extend((vv[0],vv[i],vv[i+1])for i in range(1,len(vv)-1));gg.extend([int(group[w[0]])]*(len(vv)-2))
 return np.asarray(T,dtype='i4'),np.asarray(gg,dtype='i4'),group
def candidate_group_pairs(oldposes,newposes,G):
 # All sampled old and full-candidate geometries; any per-group disable
 # selects one of the two, hence those same swept bounds cover every
 # subsequent selective candidate at every tested phase exactly.
 lo=np.minimum(oldposes.min(0),newposes.min(0));hi=np.maximum(oldposes.max(0),newposes.max(0));L=[];H=[]
 for a,n,*_ in G:L.append(lo[a:a+n].min(0));H.append(hi[a:a+n].max(0))
 L=np.asarray(L);H=np.asarray(H);ii=[];jj=[];changed=np.array([k[2]=='blade'for k in G])
 for i in range(len(G)):
  j=np.flatnonzero((np.arange(len(G))>i)&(changed[i]|changed)&np.all((L[i]<=H+2.e-7)&(L<=H[i]+2.e-7),axis=1))
  ii.extend([i]*len(j));jj.extend(j.tolist())
 return list(zip(ii,jj))
def tri_pairs(T,G,pairs):
 groups=[np.flatnonzero(G==i)for i in range(int(max(G))+1)]
 u=[];v=[]
 for i,j in pairs:
  a,b=groups[i],groups[j];u.append(np.repeat(a,len(b)));v.append(np.tile(b,len(a)))
 return np.concatenate(u),np.concatenate(v)
def contact(poses,olds,active,tf,pairsets,SAT):
 bad=set();newCount=0;oldCount=0;allchecks=0;records=[]
 for it,(po,va) in enumerate(zip(olds,poses)):
  x=np.where(active[:,None],va,po)
  for (T,gg,vg),(i,j) in zip(tf,pairsets):
   n=x[T];o=po[T];L=n.min(1);H=n.max(1)
   early=(np.any(active[T[i]],axis=1)|np.any(active[T[j]],axis=1))&np.all((L[i]<=H[j]+2.e-7)&(L[j]<=H[i]+2.e-7),axis=1)
   k=np.flatnonzero(early);a=i[k];b=j[k];allchecks+=len(k)
   if not len(k):continue
   hit=SAT(n[a],n[b]);a=a[hit];b=b[hit]
   if not len(a):continue
   oh=SAT(o[a],o[b]);oldCount+=int(oh.sum());a=a[~oh];b=b[~oh];newCount+=len(a)
   if len(a):
    here={(int(gg[u]),int(gg[v]))for u,v in zip(a,b)};bad.update(z for x in here for z in x if np.any(active[vg==z]))
    records.append([it,sorted(here),int(len(a))])
 return bad,newCount,oldCount,allchecks,records
def main(base,folder,variant):
 k=folder/'actual_source_nyctinasty_rotational_correction_kernel_v2.py';K={};exec(compile(k.read_bytes(),k.name,'exec'),K)
 ct=base/'structural-realism/native-upper-cambium-source-study/native_changed_triangle_collision_kernel.py';assert sha(ct)=='17b95395a1586686540a28f63b55c351223caee70cf9e685e61095cfe864d2b8';S={};exec(compile(ct.read_bytes(),ct.name,'exec'),S)
 b,q,f,scale,P,N,r,w,er,src=source(base,variant);G,C,rows,endpoint=K['field'](b,q,P,N,scale);n=len(b);cut=np.array(sorted(set(np.linspace(0.,1.,17).tolist()+[.82])))
 olds=np.array([b*(1.-t)+q*t for t in cut]);new=np.array([K['value'](b,q,C,t)for t in cut]);assert np.array_equal(olds[0],new[0]) and np.array_equal(olds[-1],new[-1])
 tf=[face_triangles(f,G,n,fan)for fan in (0,1)];grp=tf[0][2];assert np.array_equal(grp,tf[1][2])
 gp=candidate_group_pairs(olds,new,G);ps=[tri_pairs(x[0],x[1],gp)for x in tf];active=np.array([G[k][2]=='blade'for k in grp]);rounds=[];newrows=[]
 # Every actual sampled new contact is held, never accepted. Existing
 # old contact is explicitly retained. Keep full blade-pair corrections
 # together so paired movement remains anatomically coherent.
 for it in range(8):
  bad,nc,oc,tests,detail=contact(new,olds,active,tf,ps,S['sat']);rounds.append(dict(round=it,new_source_pairs=nc,old_source_pairs=oc,actual_source_candidate_aabb_narrow_phase_tests=tests,actual_changed_group_ids_to_hold=sorted(bad),source_new_contact_rows=detail))
  if nc==0:break
  hold=set(bad)
  for g0 in list(hold):
   if G[g0][2]=='blade':
    pair=g0+1 if G[g0][4]<0 else g0-1
    # Group index pair may be either side orientation of an existing
    # j pair; adjacency is verified from the exact source group record.
    if not(0<=pair<len(G)and G[pair][2]=='blade'and G[pair][3]==G[g0][3] and G[pair][5]==G[g0][5]):pair=g0-1 if pair==g0+1 else g0+1
    assert 0<=pair<len(G)and G[pair][2]=='blade'and G[pair][3]==G[g0][3]and G[pair][5]==G[g0][5]and G[pair][4]==-G[g0][4]
    hold.add(pair)
  active&=~np.isin(grp,list(hold))
 assert rounds[-1]['new_source_pairs']==0
 kept=[x for x in rows if active[x['start']+1]];assert len(kept)>0
 for x in rows:assert bool(active[x['start']+1])==bool(active[x['start']+2])
 aa=np.array([x['start'] for x in kept],dtype='i4');bladeidx=aa[:,None]+np.arange(7)[None,:];orig=b[bladeidx]/scale[None,None,:]
 baseedge=np.linalg.norm(orig[:,:,None,:]-orig[:,None,:,:],axis=-1);mask=baseedge>1.e-6
 oldWorst=0.;newWorst=0.;oldArea=1.;newArea=1.;mm=0.
 T=np.array([[j,(j+1)%6,6]for j in range(6)]);oo=orig[:,T];ar0=np.linalg.norm(np.cross(oo[:,:,1]-oo[:,:,0],oo[:,:,2]-oo[:,:,0]),axis=-1)
 for t,oldx,newx in zip(cut,olds,new):
  for z,name in [(oldx,'old'),(newx,'new')]:
   p=z[bladeidx]/scale[None,None,:];e=np.linalg.norm(p[:,:,None,:]-p[:,None,:,:],axis=-1)
   w0=float(np.max(abs(e[mask]/baseedge[mask]-1.)));u=p[:,T];a1=np.linalg.norm(np.cross(u[:,:,1]-u[:,:,0],u[:,:,2]-u[:,:,0]),axis=-1);a0=float(np.min(a1/ar0))
   if name=='old':oldWorst=max(oldWorst,w0);oldArea=min(oldArea,a0)
   else:newWorst=max(newWorst,w0);newArea=min(newArea,a0)
  mm=max(mm,float(np.max(np.linalg.norm((newx-oldx)[active],axis=1))))
 assert newWorst<oldWorst*.07 and newArea>oldArea and oldWorst>.045
 retained=sorted(x['group']for x in kept);cm=np.asarray(C*active[None,:,None],dtype='f4')
 return dict(scope='Existing exact pinned source generator replay with independently prior actual adult donor/root/shape-key fingerprints and calibrated actual root ring. New shared corrective relative shape slots repair interpolation chord contraction at the same original native fold value. Actual old donor position bytes and actual native fold action readback remain required. Sampled both source triangle fans only; no continuous contact, native render, young donor or new daily-clock claim.',species_slug='silk',variant=variant,exact_readable_input_dependencies=src,actual_donor_name=w['donor'],actual_original_native_base_position_sha256=w['actual_original_position_float32_sha256'],actual_original_native_shape_keys=w['actual_existing_native_shape_key_target_payloads'],actual_root_ring_source_recipe_replay_residual_m=er,actual_source_recipe_old_endpoint_rotation_fit_residual_m=endpoint,source_candidate_basis_recipe_sha256=hd(b.astype('f4')),source_candidate_full_fold_recipe_sha256=hd(q.astype('f4')),actual_native_original_shape_key_endpoint_hashes_not_replaced=True,actual_source_rachis_and_pinna_tube_coordinates_unedited=True,source_P=P,source_N=N,source_native_broadening_scale=scale.tolist(),source_existing_total_blade_count=len(rows),source_candidate_selected_blade_count=len(kept),source_candidate_held_blade_count=len(rows)-len(kept),source_candidate_active_group_ids=retained,source_candidate_driver_weight_simple_expressions=[K['driver_expression'](k)for k in range(1,K['NSTEP'])],source_candidate_correction_field_forecast_hashes=[hd(cm[k])for k in range(1,K['NSTEP'])],source_candidate_existing_leaf_anchors_exact=True,source_sample_values=cut.tolist(),source_conservative_swept_group_pair_count=len(gp),source_old_new_contact_selective_rounds=rounds,source_final_sampled_new_local_triangle_contacts=0,source_old_contact_not_claimed_corrected=True,source_old_new_max_relative_exact_unscaled_recipe_blade_edge_length_error=[oldWorst,newWorst],source_old_new_min_relative_exact_unscaled_recipe_blade_area_ratio=[oldArea,newArea],source_maximum_selected_candidate_local_native_metric_geometry_correction_m=mm,source_no_native_decode_or_launch=True)
if __name__=='__main__':
 assert len(sys.argv)==4 and 2<=int(sys.argv[3])<=6
 print(json.dumps(main(Path(sys.argv[1]),Path(sys.argv[2]),int(sys.argv[3])),ensure_ascii=False,separators=(',',':')))
