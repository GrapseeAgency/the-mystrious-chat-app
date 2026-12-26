"""Original living lower pioneer branch sites: concrete source correction
for permanent mature foliage miniaturization. No new objects, no changed
wood/owner/source actions. Replays pinned original source leaf recipe /
subsequent native structural-organ scale source only where later mature
source is known preserved. Actual old native leaf actor curve/donor
readback and native scene proof still required. Real source woody
station and existing owner archive used for conservative local support,
trunk and nearby other pioneer stem/leaf envelope checks.
"""
from pathlib import Path
import hashlib,json,math,random,sys,numpy as np
PIN={
'jac':dict(first=583,seed=184107,source_author='cerrado-jacaranda-study/v33-opaque-continued-bed-rna-v2-author-attempt2/cerrado-jacaranda-native-v33-opaque-continued-bed-study.author.json',A='132d021ae664bb39743e3af04f2f40513d792909c2b1ffc23df7a330a9f857cf',M='8a8dc71a0e8999d63f51508cf417ec36f250c323698573eb4fc7f27aac34751f',spec='cerrado-jacaranda-study/specimen.json',SPEC='03dfda00ed5fc1269b7255455e7bd1b78a3453370a2580f85f0e4a139c2620b3',ring='persian-jacaranda-reviewed-v4-v3/jacaranda-v3-offline-precompute-attempt1/corrected-native-ring-arrays.npz',R='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849',transform='jacaranda-v31-supported-emergence/jacaranda-v31-offline-emergence-attempt1/jacaranda-v31-actual-emergence-transform-curves.npz',T='92b3945a8f82474f5187d6588b6fa3a02508ec5be76fea6227a98fa5aace019b'),
'silk':dict(first=451,seed=20537,source_author='persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.author.json',A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',spec='persian-silk-tree/specimen.json',SPEC='33ab9d24ab8fcbfc092c5dd90f73427e82f6cca03d02cd85b7dd24c75d473b67',ring='persian-jacaranda-reviewed-v4-v3/persian-v4-offline-precompute-attempt1/corrected-native-ring-arrays.npz',R='2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a',transform='persian-v41-supported-emergence/persian-v41-offline-emergence-attempt1/persian-v41-actual-emergence-transform-curves.npz',T='8cfdbb5879cce2fa9d2d55a3e165937af240affd9842c1b57f25b83494267486')}
GEN='7fa6aea85a77d03c1e3a31a2ee1fb62489fa7381c3a58ddd4e65281a4c747837'
KPIN='3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def stable(x):return int.from_bytes(hashlib.sha256(x.encode()).digest()[:8],'big')/(2**64-1)
def r0(x,a,b):
 t=min(1.,max(0.,(x-a)/(b-a)));return t*t*(3.-2.*t)
def w0(x,a,b,c,d):return r0(x,a,b)*(1-r0(x,c,d))
def sm(t):t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
def ramp(t,a,b):return sm((t-a)/(b-a))
def source_leaf_size(slug,seed,ordinal,first,F,K):
 # Exact original sparse_light_leaf random draw order for these existing
 # juvenile nontrunk actors; the original uniformly tiny mature relief
 # and structural organ source are deliberately retained in old recipe.
 r=random.Random(seed*23+ordinal*197);r.uniform(-.75,.75);r.uniform(-.28,.27);unit=r.uniform(.74,1.19);variant=r.randrange(2)
 S=[]
 for f in F:
  f=int(f);vis=.005+.995*r0(f,first-2,first+31)
  if f>=452:
   if slug=='silk':vis*=1-.999*w0(f,637.+r.random()*12,673.+r.random()*14,752.,791.+r.random()*14)
   else:
    vis*=(.11+.89*r0(f,550.+r.random()*9,600.+r.random()*11))*(1-.997*w0(f,723.+r.random()*15,764.+r.random()*9,813.,839.))
    if f<550:vis*=.14+.86*(r.random()<.14)
  vis*=1.-.89*r0(f,285,407)
  S.append(unit*vis)
 old=np.repeat(np.array(S,dtype='f4')[:,None],3,axis=1).astype('f8')
 # Earlier V2/V3.1 young correction only touched axis0. Original prior
 # nontrunk leaf had no hide channel, so the structural author uses
 # visible=True (pinned source). Later V42/V31 mature endpoint unchanged.
 structural=K['organ_scales']('leaf',slug=='silk',F,old,np.ones(len(F),dtype=bool),first,ordinal).astype('f4')
 return variant,old.astype('f4'),structural
def interp_multi(d,v,t):
 x=np.asarray(d,dtype='f8');v=np.asarray(v,dtype='f8');j=np.clip(np.searchsorted(x,t,side='right')-1,0,len(x)-2);z=np.clip((t-x[j])/(x[j+1]-x[j]),0.,1.)
 return v[j]*(1-z.reshape((-1,)+(1,)*(v.ndim-1)))+v[j+1]*z.reshape((-1,)+(1,)*(v.ndim-1))
def world_wood(G,T,axis,H):
 p='axis_%04d_'%axis;d=G[p+'dates'];r=interp_multi(d,G[p+'rings'],H)
 if p+'uniform_scale'in T:
  t=T[p+'dates'];sc=np.interp(H,t,T[p+'uniform_scale']);loc=interp_multi(t,T[p+'location'],H)
 else:
  assert axis==0;sc=np.ones(len(H));loc=np.zeros((len(H),3))
 world=r*sc[:,None,None,None]+loc[:,None,None,:];cen=world.mean(2);rr=np.linalg.norm(world-cen[:,:,None,:],axis=-1)
 return cen,rr.max(2),rr.min(2),sc
def station(c,r,s,t):
 u=t*(c.shape[1]-1);i=min(c.shape[1]-2,int(u));v=u-i
 return c[:,i]*(1-v)+c[:,i+1]*v,np.minimum(r[:,i],r[:,i+1])*np.cos(np.pi/s)
def wood_surface_lower_bound(x,c,r):
 # Entire old tube polygon is within the maximum radial envelope of
 # each centerline segment; this is a conservative source distance
 # lower bound to the actual old wood, not a native triangle test.
 a=c[:,:-1];b=c[:,1:];u=b-a;v=x[:,None,:]-a;den=np.sum(u*u,axis=-1);t=np.clip(np.sum(v*u,axis=-1)/np.maximum(den,1.e-18),0.,1.)
 z=a+u*t[:,:,None];return (np.linalg.norm(z-x[:,None,:],axis=-1)-np.maximum(r[:,:-1],r[:,1:])).min(1)
def source_recipe_envelope(L):
 # Conservative source geometric donor upper bound from exact original
 # compound recipe: central L, pinna up to .42L, leaflet up to .18L,
 # minor true stalk/curve and later juvenile donor max 1.10 X/Y broaden.
 return 1.10*(1.75*L+.045),1.10*(L*.006)
def main(base,slug):
 p=PIN[slug];root=base/'structural-realism';a=base/p['source_author'];spec=base/p['spec'];gen=base/'author_native_tree.py';k=root/'persian-jacaranda-reviewed-v4-v3/living_structural_axes.py';arc=root/p['ring'];tx=root/p['transform']
 assert tuple(sha(z)for z in (a,spec,gen,k,arc,tx))==(p['A'],p['SPEC'],GEN,KPIN,p['R'],p['T'])
 text=gen.read_text();assert '1.-.89*ramp(f,285,407)'in text and '1-.999*ramp(f,261,335)if a is tr' in text and 'variant=r.randrange(2)if juvenile' in text
 Q=read(spec);A=read(a);assert Q['seed']==p['seed'];F=np.asarray(A['physical_pose_frames'],dtype='i4');assert len(F)==55
 assert A['sha256']==p['M'];W=A['stable_axis_history'];rows=A['leaf_anchor_witnesses'];first=p['first'];pioneer=list(range(first,first+10))
 g=np.load(arc);tr=np.load(tx);K={};exec(compile(k.read_bytes(),k.name,'exec'),K)
 H=np.arange(408.,840.01,.5);wood={i:world_wood(g,tr,i,H)for i in [0]+pioneer}
 # actual old original actor metadata: only original V1 leaf names on
 # existing old pioneer axes. No substitute actor and no new foliage.
 old=[]
 for i,w in enumerate(rows):
  if w['axis']not in pioneer:continue
  assert w['name'].startswith('Leaf ')and int(w['name'].split()[1])==i and w['station']in (.29,.46,.64,.82,.97)
  var,sv,st=source_leaf_size(slug,p['seed'],i,w['first'],F,K)
  # For Jac current V33 dry-window edits are intentionally never touched
  # by new boost; stock exact old leaf curves outside those windows
  # must later match these actual source-recipe mature values.
  cur=interp_multi(F,st,H);cen,rb,rm,os=wood[w['axis']];center,rs=station(cen,rm,11 if w['axis']%2==first%2 else 7,w['station'])
  L=float(A['real_leaf_traits'][var]['rachis_length_m']);env,rootrad=source_recipe_envelope(L);orig_rad=env*np.max(cur,axis=1)*os
  old.append(dict(ordinal=i,w=w,var=var,sv=sv,st=st,L=L,env=env,rootrad=rootrad,cur=cur,center=center,rs=rs,os=os,orig_rad=orig_rad))
 assert len(old)==40
 # The existing lower scaffold really stays thick and living; source
 # old branch leaf sites on the trunk itself were intentionally shed and
 # are not touched. Choose only real distal pioneer site exposure.
 proposed=[];held=[]
 for r in old:
  w=r['w'];i=r['ordinal'];axis=w['axis'];name=w['name'];t=w['station']
  if t<.64:held.append(dict(actor=name,reason='proximal lower shade site held original'));continue
  oldsize=r['st'];yy=r['cur'][:,1]
  early=np.flatnonzero(F<=245);assert len(early)>0
  jj=int(early[np.argmax(oldsize[early,1])]);earlypeak=oldsize[jj].astype('f8')
  mature=(H>=558)&(H<=670)if slug=='jac'else(H>=486)&(H<=626)
  peak=np.max(r['cur'][mature],axis=0);assert np.max(peak)>0 and np.all(peak>0)
  q0=stable('source actual living shade '+name)
  # Model choice: fewer viable shaded sites and genuinely smaller
  # mature shade fronds than old expanded youthful donor pose. Maintain
  # existing natural original early donor shape proportions instead of
  # stretching old permanently narrow tiny mature blade card.
  fraction=(.38+.09*q0)if slug=='jac'else(.40+.11*q0)
  if t==.97:fraction+=.055
  target=earlypeak*fraction;boost=np.maximum(1.,np.minimum(18.,target/peak))
  start=(556.+12.*q0)if slug=='jac'else(418.+13.*q0);full=(608.+15.*q0)if slug=='jac'else(474.+13.*q0)
  fade0=(670.+12.*q0)if slug=='jac'else(627.+15.*q0);fade1=702. if slug=='jac'else(660.+8.*q0)
  ret0=(814.+5.*q0)if slug=='jac'else(771.+8.*q0);ret1=840. if slug=='jac'else(815.+7.*q0)
  # Use existing source true mature scale envelope. Small-size/dormant
  # source gate unchanged: no leaf fabricated when old actor zero.
  oldnorm=yy/max(1.e-12,float(peak[1]));grow=sm((oldnorm-.22)/.73)
  time0=ramp(H,start,full)*(1-ramp(H,fade0,fade1));time1=ramp(H,ret0,ret1);time=np.maximum(time0,time1)
  fac=1.+(boost-1.)[None,:]*(grow*time)[:,None]
  # Native candidate uses sparse actual source-time modifier keys
  # (linear interpolation), not a dense simulation or old action rewrite.
  knots=np.unique(np.r_[1.,408.,np.arange(408.,841.,3.),F.astype('f8'),840.,np.floor(start),np.ceil(start),np.floor(full),np.ceil(full),np.floor(fade0),np.ceil(fade0),np.floor(fade1),np.ceil(fade1),np.floor(ret0),np.ceil(ret0),np.floor(ret1),np.ceil(ret1),[451.,510.,702.,774.]])
  kv=np.column_stack([np.interp(knots,H,fac[:,j],left=1.,right=float(fac[-1,j]))for j in range(3)]).astype('f4')
  ff=np.column_stack([np.interp(H,knots,kv[:,j])for j in range(3)])
  changed=np.any(ff>1.+1.e-6,axis=1)
  # Jac prior actual V33 altered only two dry windows, which are wholly
  # excluded from this new modifier. Original earlier stage/dormant
  # true actor gate always remains untouched.
  if slug=='jac':assert not np.any(changed&(((H>=451)&(H<=510))|((H>=702)&(H<=774))))
  else:assert not np.any(changed&(H==738.))
  if not np.any(changed):held.append(dict(actor=name,reason='no real mature source size increase'));continue
  nsize=r['cur']*ff;new_rad=r['env']*np.max(nsize,axis=1)*r['os'];node_rad=r['rootrad']*np.max(nsize,axis=1)*r['os']
  own=axis
  clear=np.min(np.stack([wood_surface_lower_bound(r['center'],c,wr)for i,(c,wr,wm,os)in wood.items()if i!=own]),axis=0)-new_rad
  if np.any(clear[changed]<.006):held.append(dict(actor=name,reason='conservative new whole-frond sphere near other preserved local wood/trunk',min_source_geometry_clearance_m=float(clear[changed].min())));continue
  rr=node_rad/np.maximum(r['rs'],1.e-12)
  if np.max(rr[changed])>.40:held.append(dict(actor=name,reason='actual source host ring conservative root-radius limit',max_candidate_root_to_wood_radius_ratio=float(np.max(rr[changed]))));continue
  proposed.append(dict(r=r,shade=fraction,kv=kv,knots=knots,changed=changed,fac=ff,newsize=nsize,newrad=new_rad,old_peak=peak,earlypeak=earlypeak,clear=clear,rr=rr,boost=boost))
 # Conservative whole local leaf sphere mutual clearance selection:
 # all 40 old full source leaf sites considered, no changing old wood.
 # Existing old original overlaps not declared repaired; reject any
 # candidate whose enlarged envelope could overlap another old or new
 # local frond on an active old same source date.
 accepted=[];chosen={}
 for b in sorted(proposed,key=lambda z:(-z['r']['w']['station'],-float(np.max(z['newrad'])),z['r']['ordinal'])):
  r=b['r'];other_bad=[];badgap=[]
  for q0 in old:
   if q0['ordinal']==r['ordinal']:continue
   other=chosen.get(q0['ordinal']);op=q0['orig_rad'] if other is None else other['newrad']
   gap=np.linalg.norm(r['center']-q0['center'],axis=1)-b['newrad']-op
   active=b['changed']&(op>1.e-5)
   if np.any(gap[active]<.004):other_bad.append(q0['w']['name']);badgap.append(float(gap[active].min()))
  if other_bad:
   held.append(dict(actor=r['w']['name'],reason='conservative neighboring existing or candidate lower leaf envelope',held_neighbor_actor_names=other_bad,minimum_conservative_source_gap_m=min(badgap)));continue
  chosen[r['ordinal']]=b;accepted.append(b)
 out=[]
 for b in accepted:
  r=b['r'];w=r['w'];ch=b['changed'];nr=b['newrad'];cl=b['clear'];rr=b['rr'];s0=r['cur'];s1=b['newsize']
  assert np.all(nr[ch]>=r['orig_rad'][ch])and np.all(b['fac']>=1.-1.e-7)and np.all(np.isfinite(b['fac']))
  out.append(dict(ordinal=r['ordinal'],actual_existing_leaf=w['name'],actual_owner_axis=w['axis'],actual_material_station=w['station'],actual_original_first_leaf_source_date=w['first'],source_expected_juvenile_donor_variant=r['var'],source_actual_juvenile_recipe_rachis_length_m=r['L'],source_conservative_juvenile_donor_local_extent_m=r['env'],source_conservative_juvenile_root_radius_m=r['rootrad'],source_original_v1_actor_scale_key_recipe_sha256=hd(r['sv']),source_structural_v3_v4_predicted_old_leaf_scale_keys_sha256=hd(r['st']),source_predicted_old_source_frames=F.tolist(),source_predicted_old_structural_scale_xyz=r['st'].tolist(),source_expected_mature_green_old_peak_scale_xyz=b['old_peak'].tolist(),source_expected_early_expanded_old_scale_xyz=b['earlypeak'].tolist(),source_selected_adult_shade_fraction_of_old_early_size=b['shade'],source_native_candidate_local_geometry_modifier_xyz_multiplier_keys=np.column_stack([b['knots'],b['kv']]).tolist(),source_exact_new_modifier_keys_float32_sha256=hd(np.column_stack([b['knots'],b['kv']]).astype('f4')),source_candidate_actual_half_date_count=int(ch.sum()),source_predicted_old_candidate_max_effective_leaf_scale_xyz=[s0[ch].max(0).tolist(),s1[ch].max(0).tolist()],source_candidate_minimum_other_actual_pioneer_wood_or_trunk_conservative_clearance_m=float(cl[ch].min()),source_candidate_max_own_node_root_radius_to_native_conservative_host_radius=float(rr[ch].max()),source_candidate_max_relative_single_half_date_leaf_multiplier_delta=float(np.max(np.abs(np.diff(b['fac'],axis=0)))),actual_existing_original_native_leaf_actor_donor_owner_and_growth_clock_kept=True))
 assert len(out)>0
 return dict(scope='Concrete additive retained lower scaffold shade foliage source. Actual older native source branch/owner ring archive and existing leaf site identities. Old actual native per-leaf scale keys still required to match pinned original generator plus later structural scale-source recipe outside existing changed Jac dry windows. Selected new modifier locally enlarges only viable old distal foliage, restores previously permanently miniaturized original nontrunk leaf; true old dry windows/earlier juvenile/trunk/crown actor states untouched. Conservative source donor-envelope bounds and actual archived wood stations/near local pioneer stem contacts; not full world collision, native or visual acceptance.',species_slug=slug,source_current_native_master_sha256=p['M'],source_current_native_author_sha256=p['A'],exact_original_seed_source_author_sha256=GEN,exact_old_structural_leaf_scale_source_sha256=KPIN,exact_actual_existing_original_wood_ring_archive_sha256=p['R'],exact_actual_old_supported_owner_transform_archive_sha256=p['T'],actual_original_lower_pioneer_axes=10,actual_original_lower_pioneer_leaf_sites=len(old),actual_source_selected_new_shade_sites=len(out),actual_source_held_sites=len(old)-len(out),actual_old_native_leaf_action_readback_gate_pending=True,actual_unchanged_stock_original_trunk_and_crown_actor_states=True,actual_source_no_native_decode_or_launch=True,source_candidate_selected_existing_leaf_rows=out,source_held_original_existing_leaf_rows=held)
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in PIN
 print(json.dumps(main(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
