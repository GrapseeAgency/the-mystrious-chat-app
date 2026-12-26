"""Exact old generator-axis and leaf orientation recipe reconstruction,
actual original supported wood station archives, conservative oriented
juvenile donor boxes. Concrete existing mature shade-frond restoration
via local XYZ geometry factor, no new actors/wood/clock. Previous
orientation-free sphere source held all candidates; this source still
requires strict box separation against actual old local wood segments
and all old lower-site boxes. Actual old current native actor scale/
orientation/donor readback still required, not more assumed evidence.
"""
from pathlib import Path
import ast,hashlib,json,math,random,sys,numpy as np
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def build_recipe(base,slug,Q):
 gen=base/'author_native_tree.py';VFILE=base/'structural-realism/actual-silk-nyctinasty-rigid-blade-source-study/replay_existing_silk_leaf_source_fold_correction_v2.py'
 assert sha(gen)=='7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837'and sha(VFILE)=='5543c98968e22ec81e03fd5c4d8b1c39d88026a0bc9f3acfada62bdc3fb948e6'
 helper={'__name__':'source_old_vector_recipe'};exec(compile(VFILE.read_bytes(),VFILE.name,'exec'),helper);Vec=helper['Vec'];Vec.__getitem__=lambda self,i:float(self.x0[i])
 # Constructor V(old Vector) occurs in exact old author source.
 def V(x):return Vec(x.x0 if isinstance(x,Vec)else x)
 Z=V((0.,0.,1.));O=V((0.,0.,0.));F=ast.parse(gen.read_text()).body
 A=[x for x in F if (isinstance(x,ast.ClassDef)and x.name in ('Axis','G'))or(isinstance(x,ast.FunctionDef)and x.name in ('heading','leaf_shape'))];assert len(A)==4
 j=next(i for i,x in enumerate(F)if isinstance(x,ast.Assign)and any(isinstance(y,ast.Name)and y.id=='axes'for y in x.targets))
 stop=next(i for i,x in enumerate(F)if isinstance(x,ast.FunctionDef)and x.name=='age')
 env=dict(Q=Q,H=Q['habit'],A=slug=='silk',R=random.Random(Q['seed']),random=random,V=V,Z=Z,O=O,W=2*math.pi,sin=math.sin,cos=math.cos,atan2=math.atan2,pi=math.pi,sqrt=math.sqrt,exp=math.exp,Quaternion=helper['Qrot'])
 exec(compile(ast.Module(body=A+F[j:stop],type_ignores=[]),'exact-original-axis-and-leaf-recipe','exec'),env)
 orig=base/('persian-silk-tree'if slug=='silk'else'cerrado-jacaranda-study')/(('persian-silk-tree'if slug=='silk'else'cerrado-jacaranda-study')+'-native-v1.author.json')
 pin='c065ece8dc5215cfae703eca9badd224e887415637f5acd136326ee9ac2a38cd'if slug=='silk'else'91ff4794d69441980a0984891df403bc5738c7ab352b96eb657d7e3a887c284d'
 assert sha(orig)==pin;old=read(orig);axes=env['axes'];W=old['stable_axis_history'];assert len(axes)==len(W)
 for x,y in zip(axes,W):assert x.n==y['id']and (x.par.n if x.par else None)==y['parent']and abs(x.t-y['parent_station'])<1.e-10
 # Actual original juvenile donor source shape. Actual native current
 # donor coordinates still need strict readback before authoring.
 donor=[]
 for j in (0,1):
  g,r=env['leaf_shape'](j,True,0.);p=np.asarray(g.p,dtype='f8');assert r==old['real_leaf_traits'][j]
  if slug=='silk':
   h,r2=env['leaf_shape'](j,True,.82);assert r==r2 and g.f==h.f
   q=np.asarray(h.p,dtype='f8')
  else:q=p.copy()
  sc=np.array([1.10,min(1.10,.27/max(.001,float(p.astype('f4')[:,1].max()))),1.])
  fp=(p.astype('f4')*sc.astype('f4')[None,:]).astype('f4');fq=(q.astype('f4')*sc.astype('f4')[None,:]).astype('f4')
  L=np.minimum(fp.min(0),fq.min(0)).astype('f8')-1.e-6;H=np.maximum(fp.max(0),fq.max(0)).astype('f8')+1.e-6
  root=max(float(np.linalg.norm(fp[:5],axis=1).max()),float(np.linalg.norm(fq[:5],axis=1).max()))+1.e-6
  donor.append(dict(variant=j,lo=L,hi=H,root=root,traits=r,forecasts=[hd(fp),hd(fq)],sc=sc))
 return axes,donor,sha(orig),sha(VFILE)
def old_rot(axes,seed,ordinal,w,F):
 x=axes[w['axis']];r=random.Random(seed*23+ordinal*197);phi=r.uniform(-.75,.75)
 # Exact actual original source j ordinal from material site on each
 # original young nontrunk axis, original generator tuple ordering.
 j=(.29,.46,.64,.82,.97).index(w['station'])
 ori=x.a+phi+(math.pi*.85 if j%2 else math.pi*.12)+r.uniform(-.28,.27)
 unit=r.uniform(.74,1.19);kind=r.randrange(2)
 tip=.11+.21*math.sin(phi)+.072*np.sin(.162*F+phi);roll=.23*math.sin(phi*2.7)+.072*np.sin(.138*F+x.ph+ordinal*.071);yaw=ori+.033*np.sin(.127*F+ordinal*.181)
 return kind,np.column_stack([tip,roll,yaw]).astype('f4')
def matrix(e):
 x,y,z=e.T;cx,sx=np.cos(x),np.sin(x);cy,sy=np.cos(y),np.sin(y);cz,sz=np.cos(z),np.sin(z)
 # Blender default XYZ Euler basis (Rz @ Ry @ Rx)
 return np.stack([cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx,sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx,-sy,cy*sx,cy*cx],axis=1).reshape(-1,3,3)
def box(r,scale):
 s=scale*r['os'][:,None];lo=r['D']['lo'];hi=r['D']['hi'];rot=r['rot'];c=r['center']+np.einsum('hij,hj->hi',rot,s*(lo+hi)*.5);e=s*(hi-lo)*.5
 return c,rot,e
def boxes_overlap(a,b,margin=.002):
 A,ar,ae=a;B,br,be=b;delta=B-A
 sep=np.zeros(len(A),dtype=bool)
 axes=[ar[:,:,i]for i in range(3)]+[br[:,:,i]for i in range(3)]+[np.cross(ar[:,:,i],br[:,:,j])for i in range(3)for j in range(3)]
 for w in axes:
  norm=np.linalg.norm(w,axis=1);q=np.abs(np.einsum('hi,hij->hj',w,ar));p=np.abs(np.einsum('hi,hij->hj',w,br));l=np.abs(np.sum(w*delta,axis=1))
  sep|=(norm>1.e-10)&(l>np.sum(q*ae,axis=1)+np.sum(p*be,axis=1)+margin*norm)
 return ~sep
def box_tube_overlap(b,c,r,exclude=(),margin=.003):
 """Conservative capsule/OBB separation. Old stem segment radial
 envelope enclosed in a slab-inflated OBB. If no intersection even
 with that wider box, no possible leaf envelope/old stem overlap.
 """
 C,R,E=b;a=np.einsum('hsi,hij->hsj',c[:,:-1]-C[:,None,:],R);z=np.einsum('hsi,hij->hsj',c[:,1:]-C[:,None,:],R);v=z-a
 e=E[:,None,:]+np.maximum(r[:,:-1],r[:,1:])[:,:,None]+margin;zero=np.abs(v)<1.e-12
 x=(-e-a)/np.where(zero,1.,v);y=(e-a)/np.where(zero,1.,v);ll=np.where(zero,-np.inf,np.minimum(x,y));hh=np.where(zero,np.inf,np.maximum(x,y));ok=~np.any(zero&(np.abs(a)>e),axis=2)
 hit=ok&(np.maximum(0.,ll.max(2))<=np.minimum(1.,hh.min(2)))
 for j in exclude:
  if 0<=j<hit.shape[1]:hit[:,j]=False
 return hit.any(1)
def main(base,slug):
 folder=base/'structural-realism/actual-living-lower-scaffold-shade-foliage-source-study';src=folder/'retained_lower_actual_site_shade_foliage_source_v1.py';assert sha(src)=='31d34af7b55661e00a31af29432cb727fb7101902cab0c9a754e138f14b8d7da'
 K0={'__name__':'source_lower_leaf'};exec(compile(src.read_bytes(),src.name,'exec'),K0);p=K0['PIN'][slug];root=base/'structural-realism';au=base/p['source_author'];spec=base/p['spec'];g=root/p['ring'];tx=root/p['transform'];kk=root/'persian-jacaranda-reviewed-v4-v3/living_structural_axes.py'
 assert tuple(sha(x)for x in (au,spec,g,tx,kk))==(p['A'],p['SPEC'],p['R'],p['T'],K0['KPIN'])
 A=read(au);Q=read(spec);F=np.asarray(A['physical_pose_frames'],dtype='i4');G=np.load(g);T=np.load(tx);K={};exec(compile(kk.read_bytes(),kk.name,'exec'),K);axes,donor,original_author_sha,vecsha=build_recipe(base,slug,Q)
 H=np.arange(408.,840.01,.5);ids=list(range(p['first'],p['first']+10));wood={i:K0['world_wood'](G,T,i,H)for i in [0]+ids};old=[]
 for i,w in enumerate(A['leaf_anchor_witnesses']):
  if w['axis']not in ids:continue
  assert i==int(w['name'].split()[1])
  var,sv,ss=K0['source_leaf_size'](slug,p['seed'],i,w['first'],F,K);j,rot=old_rot(axes,p['seed'],i,w,F);assert j==var
  cur=K0['interp_multi'](F,ss,H);e=K0['interp_multi'](F,rot,H)
  c,rb,rm,os=wood[w['axis']];center,rs=K0['station'](c,rm,11 if w['axis']%2==p['first']%2 else 7,w['station'])
  D=donor[var];assert D['traits']==A['real_leaf_traits'][var]
  r=dict(i=i,w=w,cur=cur,orig=ss,orig_v1=sv,rotation=rot,rot=matrix(e),center=center,rs=rs,os=os,var=var,D=D)
  r['oldbox']=box(r,cur);old.append(r)
 assert len(old)==40
 candidates=[];holds=[]
 for r in old:
  w=r['w'];i=r['i'];name=w['name'];s=w['station'];ax=w['axis']
  if s<.64:holds.append(dict(actor=name,reason='original proximal lower site retained'));continue
  F0=r['orig'];early=np.flatnonzero(F<=245);earlypeak=F0[early[np.argmax(F0[early,1])]].astype('f8')
  mat=(H>=558)&(H<=670)if slug=='jac'else(H>=486)&(H<=626);peak=np.max(r['cur'][mat],axis=0);assert np.all(peak>0.)
  u=K0['stable']('source actual living shade '+name);fraction=(.38+.09*u)if slug=='jac'else(.40+.11*u)
  if s==.97:fraction+=.055
  start=556.+12.*u if slug=='jac'else 418.+13.*u;full=608.+15.*u if slug=='jac'else 474.+13.*u
  fade0=670.+12.*u if slug=='jac'else 627.+15.*u;fade1=702. if slug=='jac'else 660.+8.*u
  ret0=814.+5.*u if slug=='jac'else 771.+8.*u;ret1=840. if slug=='jac'else 815.+7.*u
  mature_norm=r['cur'][:,1]/peak[1];grow=K0['sm']((mature_norm-.22)/.73);time=np.maximum(K0['ramp'](H,start,full)*(1-K0['ramp'](H,fade0,fade1)),K0['ramp'](H,ret0,ret1))
  knots=np.unique(np.r_[1.,408.,np.arange(408.,841.,3.),F.astype('f8'),840.,np.floor(start),np.ceil(start),np.floor(full),np.ceil(full),np.floor(fade0),np.ceil(fade0),np.floor(fade1),np.ceil(fade1),np.floor(ret0),np.ceil(ret0),np.floor(ret1),np.ceil(ret1),[451.,510.,702.,774.]])
  tries=[];reasons=[]
  for amp in (1.,.80,.65):
   des=earlypeak*fraction*amp;boost=np.maximum(1.,np.minimum(18.,des/peak));fac=1.+(boost-1.)[None,:]*(grow*time)[:,None]
   kv=np.column_stack([np.interp(knots,H,fac[:,j],left=1.,right=float(fac[-1,j]))for j in range(3)]).astype('f4');ff=np.column_stack([np.interp(H,knots,kv[:,j])for j in range(3)]);ch=np.any(ff>1.+1.e-6,axis=1)
   if slug=='jac':assert not np.any(ch&(((H>=451)&(H<=510))|((H>=702)&(H<=774))))
   else:assert not np.any(ch&(H==738.))
   if not np.any(ch):continue
   ns=r['cur']*ff;bb=box(r,ns);rr=r['D']['root']*np.max(ns,axis=1)*r['os']/np.maximum(r['rs'],1.e-12)
   if np.max(rr[ch])>.40:reasons.append([amp,'root envelope too wide',float(np.max(rr[ch]))]);continue
   hit=[]
   for j,(cen,rb,rm,os) in wood.items():
    q=min(cen.shape[1]-2,int(s*(cen.shape[1]-1)))if j==ax else -100
    # Only intentional wood-seat segment and immediately enclosing
    # node collar (neighboring one segment each side) exempt; old stem
    # beyond that region still tested with candidate oriented box.
    ex=tuple(range(q-1,q+2))if j==ax else ()
    if np.any(box_tube_overlap(bb,cen,rb,ex)[ch]):hit.append(j)
   if hit:reasons.append([amp,'actual archived other or beyond-seat tube segment conservative oriented box contact',hit]);continue
   tries.append(dict(amp=amp,kv=kv,knots=knots,ff=ff,ch=ch,ns=ns,box=bb,rr=rr,early=earlypeak,peak=peak,frac=fraction*amp))
  if tries:candidates.append(dict(r=r,tries=tries))
  else:holds.append(dict(actor=name,reason='all whole-frond oriented wood/root candidates held',source_held_attempts=reasons))
 accepted=[];chosen={}
 # Stronger real exposed distal node weighting, prior old actor names
 # deterministic. No candidate accepted if its full oriented box risks
 # touching any other old or already accepted actual source local box.
 for r in sorted(candidates,key=lambda z:(-z['r']['w']['station'],-float(np.max(z['tries'][0]['ns'])),z['r']['i'])):
  x=r['r'];reason=[]
  for b in r['tries']:
   seen=[]
   for o in old:
    if o['i']==x['i']:continue
    prior=chosen.get(o['i']);ob=o['oldbox']if prior is None else prior['box'];other_size=o['cur']if prior is None else prior['ns']
    live=b['ch']&(np.max(other_size,axis=1)>1.e-5)
    if np.any(boxes_overlap(b['box'],ob)[live]):seen.append(o['w']['name'])
   if not seen:
    chosen[x['i']]=b;accepted.append((x,b));break
   reason.append([b['amp'],seen])
  else:holds.append(dict(actor=x['w']['name'],reason='all candidate orientations held local existing frond-envelope conflict',source_held_attempts=reason))
 out=[]
 for r,b in accepted:
  x=r['w'];row=dict(actual_existing_original_leaf_actor=x['name'],actual_existing_original_owner_axis=x['axis'],actual_existing_source_material_station=x['station'],actual_existing_original_first_leaf_source_date=x['first'],source_actual_reference_existing_leaf_donor_variant=r['var'],source_actual_original_recipe_donor_xyz_bounds_m=[r['D']['lo'].tolist(),r['D']['hi'].tolist()],source_actual_original_recipe_donor_root_envelope_m=r['D']['root'],source_actual_original_recipe_donor_basis_and_fold_prediction_sha256=r['D']['forecasts'],source_original_recipe_native_old_scale_xyz_keys=r['orig'].tolist(),source_original_recipe_native_old_rotation_xyz_keys=r['rotation'].tolist(),source_original_recipe_native_key_dates=F.tolist(),source_original_recipe_old_scale_prediction_sha256=hd(r['orig']),source_original_recipe_old_rotation_prediction_sha256=hd(r['rotation']),source_candidate_native_local_modifier_factor_xyz_keys=np.column_stack([b['knots'],b['kv']]).astype('f4').tolist(),source_candidate_native_modifier_factor_keys_sha256=hd(np.column_stack([b['knots'],b['kv']]).astype('f4')),source_candidate_adult_shade_peak_fraction_of_existing_early_expanded_size=b['frac'],source_candidate_original_new_peak_effective_scale_xyz=[r['cur'][b['ch']].max(0).tolist(),b['ns'][b['ch']].max(0).tolist()],source_candidate_actual_old_native_actor_half_dates_active=int(b['ch'].sum()),source_candidate_max_actual_conservative_root_to_owner_radial_geometry_ratio=float(np.max(b['rr'][b['ch']])),source_candidate_all_neighbor_oriented_source_leaf_and_other_wood_box_tests_pass=True)
  out.append(row)
 # Final mutually independent global selected-source box proof: every
 # accepted growing site versus every final predicted old/new local leaf
 # for the full source changed mature date set.
 final_count=0
 for x,b in accepted:
  for o in old:
   if o['i']==x['i']:continue
   prior=chosen.get(o['i']);ob=o['oldbox']if prior is None else prior['box'];other_size=o['cur']if prior is None else prior['ns'];active=b['ch']&(np.max(other_size,axis=1)>1.e-5);assert not np.any(boxes_overlap(b['box'],ob)[active]);final_count+=int(active.sum())
 return dict(scope='Concrete lower living juvenile scaffold existing retained shade foliage; original deterministic axis and leaf orientation recipe and exact actual archived wood/owner geometry. Select only actual old distal leaf actor IDs. Candidate old native late leaf scale/orientation and actual donor coordinate envelope still need actual stock readback, source predicted rather than extracted; no whole surrounding scene collisions/native/optical claim. Existing trunk/wood/crown/earlier age/old dry windows and native source action unchanged.',species_slug=slug,source_current_native_master_sha256=p['M'],source_current_native_author_sha256=p['A'],exact_original_native_v1_author_receipt_sha256=original_author_sha,exact_original_source_axis_generator_sha256=K0['GEN'],exact_original_source_rotation_recipe_vector_helper_sha256=vecsha,exact_source_actual_old_structural_leaf_scale_kernel_sha256=K0['KPIN'],exact_actual_existing_original_wood_ring_archive_sha256=p['R'],exact_actual_existing_supported_owner_transform_archive_sha256=p['T'],actual_original_wood_graph_original_names_parent_station_matching_count=len(axes),actual_existing_lower_original_leaf_actor_count=len(old),actual_source_original_forty_existing_actor_forecast_inputs=[dict(actor=x['w']['name'],axis=x['w']['axis'],station=x['w']['station'],variant=x['var'],old_scale_prediction_sha256=hd(x['orig']),old_rotation_prediction_sha256=hd(x['rotation']))for x in old],actual_candidate_selected_existing_shade_leaf_sites=len(out),actual_source_final_existing_other_leaf_actor_half_date_oriented_box_checks=final_count,actual_source_held_existing_sites=len(old)-len(out),source_candidate_selected_actor_rows=out,source_held_existing_actor_rows=holds,actual_stock_native_old_curve_and_donor_readback_required=True,actual_native_no_decode_or_launch=True)
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in ('jac','silk')
 print(json.dumps(main(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
