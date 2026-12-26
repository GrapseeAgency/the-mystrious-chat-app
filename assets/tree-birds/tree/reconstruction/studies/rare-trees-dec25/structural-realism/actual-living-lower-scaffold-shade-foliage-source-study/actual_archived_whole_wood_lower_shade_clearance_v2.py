"""One pass over actual supported native ring/owner archives, no native
scene decode. Every existing wood axis gets a conservative mature source
world AABB (piecewise linear geometry/location/scale interval). Test
candidate frond OBB against exact archived capsule envelopes on ANY
uncertain other wood; exact source local intended node collar exemption.
Other old organs get conservative source station sphere broadphase;
remaining candidates recorded honestly for actual native old actor
readback/geometry checks, no full scene acceptance.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
PIN={'jac':('417f611ba617720c71a8ad58566eae0d0ea5f44953e236e06a81c79dd83e59ec','91627ef7f7f13aeec4018f29343985f8622ae2660a6ddf929a50e70b922c74ef','30a36330eeb50364ae39e883975a10b098a766c250b7d623fbeff3651cb8d890','a894fc6e783e4eb3f7b7f5ce7b4e12337c170a9fc31503022947dfaebc359767'),'silk':('65b368251dd1440c4a5a3ade687d1fd1319a77f056280a183d51d157f8e80283','1121919b7920437e2924dff8074991590e98407860cfe16065bb37e4d8e6baf7','64d3673b6ed74d02276c97aca97b8d8b6feba7aaad6f5d1f42172019aa5a320d','42c647b02b9801fc10167818309188c5e75f26cfd9c0fde6bc09735d272de31b')}
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(Path(p).read_text())
def sel(d,lo,hi):
 a=max(0,np.searchsorted(d,lo,side='right')-1);b=min(len(d)-1,np.searchsorted(d,hi,side='left'));return slice(a,b+1)
def interval_bounds(v,s,l):
 # Every original vertex coordinate linear between stored source keys,
 # old owner uniform scale >=0 linear, old owner location linear. Use
 # conservative coordinate-product interval, independent correlation.
 a=v.min(tuple(range(v.ndim-1)));b=v.max(tuple(range(v.ndim-1)));q=s.min();r=s.max()
 z=np.stack([a*q,a*r,b*q,b*r]);return z.min(0)+l.min(0),z.max(0)+l.max(0)
def aabbhit(a,b,lo,hi,margin=.003):return bool(np.all(a<=hi+margin)&np.all(b>=lo-margin))
def main(base,sp):
 folder=base/'structural-realism/actual-living-lower-scaffold-shade-foliage-source-study';root=base/'structural-realism'
 k=folder/'retained_lower_actual_site_shade_foliage_source_v1.py';v=folder/'oriented_actual_lower_site_shade_foliage_source_v2.py';assert sha(k)=='31d34af7b55661e00a31af29432cb727fb7101902cab0c9a754e138f14b8d7da'and sha(v)=='277b8bae8827f4cfb8e699e99db133bb123280b576698071bfd23299f4b66f4f'
 K={'__name__':'source_actual_lower'};V={'__name__':'source_actual_oriented'};exec(compile(k.read_bytes(),k.name,'exec'),K);exec(compile(v.read_bytes(),v.name,'exec'),V)
 p=K['PIN'][sp];a=base/p['source_author'];g=root/p['ring'];tr=root/p['transform'];assert (sha(a),sha(g),sha(tr))==(p['A'],p['R'],p['T'])
 plan=folder/'actual-source-lower-scaffold-shade-foliage-oriented-v2-attempt1'/(sp+'.json');expected=folder/'actual-lower-foliage-stock-forecast-inputs-attempt1'/(sp+'.json');census=root/'actual-seasonal-organ-continuity-study/actual-seasonal-census-v2-attempt1'/(sp+'.json');flowers=root/'actual-shared-flower-anthesis-study'/('actual-'+sp+'-native-flower-inputs-v3-attempt1')/'actual-native-flower-donor-and-actor-inputs-receipt.json'
 assert (sha(plan),sha(expected),sha(census),sha(flowers))==PIN[sp]
 P=read(plan);E=read(expected);A=read(a);C=read(census);F=read(flowers);assert E['exact_existing_oriented_source_candidate_sha256']==sha(plan)
 G=np.load(g);T=np.load(tr);H=np.arange(408.,840.01,.5);D=np.array(E['source_original_physical_key_dates']);W=A['stable_axis_history'];selected={}
 forecast={x['actual_existing_leaf_actor']:x for x in E['source_all_actual_existing_lower_leaf_forecast_rows']}
 for r in P['source_candidate_selected_actor_rows']:
  nm=r['actual_existing_original_leaf_actor'];o=forecast[nm];ax=r['actual_existing_original_owner_axis'];t=r['actual_existing_source_material_station'];c,rb,rm,sc=K['world_wood'](G,T,ax,H);center,rr=K['station'](c,rm,11,t) # local centerline exact; rr unused here
  var=r['source_actual_reference_existing_leaf_donor_variant'];donor=E['source_juvenile_donor_recipe_bounds'][var];rot=V['matrix'](K['interp_multi'](D,np.asarray(o['source_original_mature_rotation_key_xyz_forecast']),H));size=K['interp_multi'](D,np.asarray(o['source_original_structural_old_scale_key_xyz_forecast']),H);keys=np.asarray(r['source_candidate_native_local_modifier_factor_xyz_keys'],dtype='f4');assert V['hd'](keys)==r['source_candidate_native_modifier_factor_keys_sha256'];factors=np.column_stack([np.interp(H,keys[:,0],keys[:,j])for j in (1,2,3)]);changed=np.any(factors>1.+1.e-6,axis=1)
  x=dict(D=dict(lo=np.asarray(donor['lo']),hi=np.asarray(donor['hi'])),rot=rot,center=center,os=sc);bb=V['box'](x,size*factors);cc,R,ext=bb;rad=np.einsum('hij,hj->hi',np.abs(R),ext)
  selected[nm]=dict(axis=ax,station=t,active=changed,box=bb,low=(cc-rad)[changed].min(0),high=(cc+rad)[changed].max(0),old_source_actor=r)
 lows=np.stack([x['low']for x in selected.values()]);highs=np.stack([x['high']for x in selected.values()]);lo=lows.min(0);hi=highs.max(0)
 actual_earliest=min(float(H[x['active']].min())for x in selected.values());actual_latest=max(float(H[x['active']].max())for x in selected.values())
 # Global old donor envelope from the pinned original morphology source
 # scale max 1.19 (source actor intervals), later source authored scale
 # <= old peak; additional bound 1.50 deliberately larger. Old native
 # actor scale must still be verified for any unresolved possible organ.
 leaf_env=1.50*1.23*(1.75*max(x['rachis_length_m']for x in A['real_leaf_traits'])+.045)
 diam=max(x['actual_local_max_vertex_radius_m']for x in C['actual_old_fruit_donor_geometries'].values());fruit_env=diam*1.50
 flower_env=0.
 for x in F['actual_six_original_native_donors']:
  fp=flowers.parent/x['path'];assert sha(fp)==x['sha256'];r=read(fp);flower_env=max(flower_env,float(np.linalg.norm(r['actual_vertices_xyz_float32_m'],axis=1).max())*1.50)
 maxenv=max(leaf_env,fruit_env,flower_env)
 organ_by={}
 for cl,key,env in [('leaf','leaf_anchor_witnesses',leaf_env),('flower','flower_anchor_witnesses',flower_env),('fruit','fruit_anchor_witnesses',fruit_env)]:
  for x in A[key]:
   if x['axis']in range(p['first'],p['first']+10)and cl=='leaf':continue # prior exact oriented source local 40
   organ_by.setdefault(x['axis'],[]).append((cl,x,env))
 checks=[];possible=[];wood_touch=[];axis_disjoint=0;org_axis_disjoint=0;other_tests=0
 for w in W:
  i=w['id'];key='axis_%04d_'%i;ds=G[key+'dates'];vr=G[key+'rings'];part=vr[sel(ds,actual_earliest,actual_latest)]
  if key+'uniform_scale'in T:
   t=T[key+'dates'];ss=T[key+'uniform_scale'][sel(t,actual_earliest,actual_latest)];ll=T[key+'location'][sel(t,actual_earliest,actual_latest)]
  else:
   assert i<=6;ss=np.ones(1);ll=np.zeros((1,3))
  assert np.min(ss)>=0.
  al,ah=interval_bounds(part,ss,ll)
  hit=[n for n,x in selected.items()if aabbhit(al,ah,x['low'],x['high'])]
  og=organ_by.get(i,[]);org_near=bool(og)and aabbhit(al-maxenv*ss.max(),ah+maxenv*ss.max(),lo,hi,margin=.006)
  if not hit:axis_disjoint+=1
  if og and not org_near:org_axis_disjoint+=len(og)
  if not hit and not org_near:continue
  if key+'uniform_scale' in T or i==0:
   cen,rb,rm,os=K['world_wood'](G,T,i,H)
  else:
   assert w['native_object'].endswith('root toe') and not org_near # original untransformed root meshes; actual archive root coords
   rt=K['interp_multi'](ds,vr,H);cen=rt.mean(2);r=np.linalg.norm(rt-cen[:,:,None,:],axis=-1);rb=r.max(2);rm=r.min(2);os=np.ones(len(H))
  if hit:
   for nm in hit:
    x=selected[nm];k0=min(cen.shape[1]-2,int(x['station']*(cen.shape[1]-1)))if x['axis']==i else -100;ex=tuple(range(k0-1,k0+2))if i==x['axis']else ()
    bad=V['box_tube_overlap'](x['box'],cen,rb,ex)&x['active'];other_tests+=int(x['active'].sum())
    checks.append(dict(actual_axis=i,actual_existing_leaf_actor=nm,actual_conservative_world_wood_box_lower_m=al.tolist(),actual_conservative_world_wood_box_upper_m=ah.tolist(),actual_existing_actor_intended_node_collar_segment_exemption=list(ex),actual_source_active_half_dates_tested=int(x['active'].sum()),source_wood_envelope_possible_contact_count=int(bad.sum())))
    if np.any(bad):wood_touch.append(dict(actual_axis=i,leaf_actor=nm,source_possible_contact_dates=H[bad].tolist()))
  if org_near:
   for typ,x,env in og:
    u=x['station']*(cen.shape[1]-1);j=min(cen.shape[1]-2,int(u));f=u-j;anchor=cen[:,j]*(1-f)+cen[:,j+1]*f
    possible_leaves=[]
    for nm,z in selected.items():
     act=z['active'];bb,R,ext=z['box'];local=np.einsum('hi,hij->hj',anchor-bb,R);dist=np.linalg.norm(np.maximum(abs(local)-ext,0.),axis=1);rr=env*os
     hit=act&(dist<=rr+.004)
     if np.any(hit):possible_leaves.append(dict(actual_candidate_leaf_actor=nm,source_conservative_possible_contact_half_dates=int(hit.sum()),source_first_possible_date=float(H[hit][0]),source_last_possible_date=float(H[hit][-1])))
    if possible_leaves:possible.append(dict(actual_existing_other_organ=x['name'],actual_existing_owner_axis=i,actual_existing_material_station=x['station'],organ_type=typ,source_possible_candidate_leaf_rows=possible_leaves))
 total_other=sum(len(x)for x in organ_by.values())
 return dict(scope='Actual archived all-wood world-space source bound vs existing lower shade-frond oriented forecast. Every original native wood axis considered; exact local intended seat segment exemption only, all other wood conservative geometry checked. Other original organ broadphase uses conservative maximum old donor source bounds and owner scale, not native old visibility or actual shape. Remaining candidate pairs require actual native readback; no complete world collision, native or visual acceptance.',species_slug=sp,exact_prior_lower_shade_source_plan_sha256=sha(plan),exact_lower_stock_forecast_input_sha256=sha(expected),exact_actual_existing_original_ring_archive_sha256=p['R'],exact_existing_owner_transform_archive_sha256=p['T'],actual_original_native_wood_axis_count=len(W),actual_source_selected_leaf_site_count=len(selected),source_candidate_all_mature_active_half_date_range=[actual_earliest,actual_latest],source_candidate_combined_world_box_lower_xyz_m=lo.tolist(),source_candidate_combined_world_box_upper_xyz_m=hi.tolist(),source_all_native_axes_interval_disjoint_count=axis_disjoint,source_other_wood_conservative_oriented_active_half_date_checks=other_tests,source_wood_other_actual_axis_clearance_checks=checks,source_wood_possible_touch_rows=wood_touch,source_all_actual_wood_candidate_clearance_except_original_intended_host=True if not wood_touch else False,source_other_old_organ_count=total_other,source_other_old_organ_parent_axis_globally_disjoint_count=org_axis_disjoint,source_other_old_organ_station_envelope_potential_candidate_count=len(possible),source_other_old_organ_actual_native_readback_candidate_rows=possible,source_old_local_maximum_organ_geometry_radius_recipe_bound_m=dict(leaf=leaf_env,flower=flower_env,fruit=fruit_env),actual_native_decode_or_launch=False)
if __name__=='__main__':
 assert len(sys.argv)==3 and sys.argv[2]in PIN
 print(json.dumps(main(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,separators=(',',':')))
