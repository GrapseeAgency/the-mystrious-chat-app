"""Future Blender stock READ-ONLY capture. One exact species per separately
root-approved bounded lane. Check every true old retained lower leaf curve,
geometry donor, local material station and old wood/owner key bytes against
the actual oriented source forecast. All eleven unresolved broadphase old
trunk leaves must be zero-sized and/or hidden for every affected source
sample. No author/save/render. Any mismatch holds the entire source plan;
never silently rewrite forecast or weaken physical gates.
"""
from pathlib import Path
import hashlib,json,sys,numpy as np
import bpy
PIN={
'jac':('417f611ba617720c71a8ad58566eae0d0ea5f44953e236e06a81c79dd83e59ec','91627ef7f7f13aeec4018f29343985f8622ae2660a6ddf929a50e70b922c74ef','8e491e177d62f392faaef523ee917276953c29739f170737d910d101db0d18fc','1e7e8e4ddd3062a7d451666eb21a68de6df217c9bc1b225835a78ee4bb0a8c60'),
'silk':('65b368251dd1440c4a5a3ade687d1fd1319a77f056280a183d51d157f8e80283','1121919b7920437e2924dff8074991590e98407860cfe16065bb37e4d8e6baf7','476e581c1e6a32573a1f0568854c01e572ae17b19a84e8f9b2a4e6e53f9ded5d','a799dfe6d175b167106d7f2945f525d5205bf1c91abd9cf2b84cb6d47d5766d4')}
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def hs(a):return hashlib.sha256(json.dumps(a,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,d):
 assert p.parent.is_dir()and not p.exists()and not p.is_symlink()
 with p.open('x',encoding='utf-8')as f:json.dump(d,f,ensure_ascii=False,separators=(',',':'))
def cols(c,k,w,d='f4'):
 a=np.empty(len(c)*w,dtype=d);c.foreach_get(k,a);return a.reshape(-1,w)
def old_action(o,exclude=()):
 a=o.animation_data;assert a and a.action and not a.drivers and not a.nla_tracks
 s=[]
 for f in a.action.fcurves:
  if f.data_path in exclude:continue
  k=f.keyframe_points;assert not f.mute and f.is_valid and f.driver is None and not f.modifiers
  s.append((f.data_path,f.array_index,hd(cols(k,'co',2)),hd(cols(k,'handle_left',2)),hd(cols(k,'handle_right',2)),[(z.interpolation,z.handle_left_type,z.handle_right_type,z.easing,z.amplitude,z.back,z.period)for z in k],f.extrapolation))
 return hs([a.action.name,sorted(s)])
def ch(o,path,j,H,default=None,linear=True):
 a=o.animation_data.action;f=a.fcurves.find(path,index=j)
 if f is None:
  assert default is not None,(o.name,path,j);return np.full(len(H),default,dtype='f8')
 assert not f.mute and f.is_valid and f.driver is None and not f.modifiers and f.extrapolation=='CONSTANT',(o.name,path,j)
 k=f.keyframe_points;assert all(z.interpolation==('LINEAR'if linear else 'CONSTANT')for z in k),(o.name,path,j)
 raw=cols(k,'co',2);assert len(raw)>=1 and np.all(np.diff(raw[:,0])>0.)
 v=np.asarray([f.evaluate(float(x))for x in H],dtype='f8');assert np.isfinite(v).all()
 return v
def xyz(o,path,H,default=None):return np.column_stack([ch(o,path,j,H,None if default is None else default[j])for j in range(3)])
def hide(o,H):
 x=ch(o,'hide_render',0,H,linear=False);y=ch(o,'hide_viewport',0,H,linear=False);assert np.array_equal(x,y)and np.all(np.isin(x,[0.,1.])),o.name
 return x>.5
def ident(o,parent):
 assert o.type=='MESH' and o.parent==parent and (parent is None or o.parent_type=='OBJECT')and not o.constraints and not o.modifiers
 assert o.rotation_mode=='XYZ' and tuple(o.delta_location)==(0.,0.,0.)and tuple(o.delta_scale)==(1.,1.,1.)and tuple(o.delta_rotation_euler)==(0.,0.,0.)and tuple(o.delta_rotation_quaternion)==(1.,0.,0.,0.)
 assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4'))
def convex_fold_bounds(fc):
 # Original Silk key action uses actual automatic Bezier controls, not an
 # invented LINEAR approximation. The key values and both inner segment
 # Bezier handles must remain in [0,1] and time-ordered, guaranteeing the
 # old donor stays inside its actual expanded/fold endpoint convex hull.
 assert fc and not fc.mute and fc.is_valid and not fc.modifiers and fc.extrapolation=='CONSTANT'
 k=fc.keyframe_points;xy=cols(k,'co',2).astype('f8');lh=cols(k,'handle_left',2).astype('f8');rh=cols(k,'handle_right',2).astype('f8');assert np.all(np.diff(xy[:,0])>0.)and np.all((xy[:,1]>=0.)&(xy[:,1]<=1.))
 for j in range(len(k)-1):
  assert k[j].interpolation in ('LINEAR','CONSTANT','BEZIER')
  if k[j].interpolation=='BEZIER':
   assert 0.<=rh[j,1]<=1. and 0.<=lh[j+1,1]<=1. and xy[j,0]<=rh[j,0]<=lh[j+1,0]<=xy[j+1,0],(fc.data_path,j,'fold convex control bound')
 return True
def donor(m):
 b=cols(m.vertices,'co',3);q=m.shape_keys;shapes=[b];sig=[];fold=None
 if q:
  assert q.use_relative and len(q.key_blocks)==2 and q.reference_key==q.key_blocks[0]
  z,t=q.key_blocks;assert t.relative_key==z and np.array_equal(cols(z.data,'co',3),b);shapes.append(cols(t.data,'co',3));assert t.slider_min>=0. and t.slider_max<=1.
  sig=[(k.name,hd(cols(k.data,'co',3)))for k in q.key_blocks];f=q.animation_data.action.fcurves;assert len(f)==1 and f[0].data_path.endswith('.value')
  h=np.arange(1.,840.01,.5);assert convex_fold_bounds(f[0]);fold=np.asarray([f[0].evaluate(float(x))for x in h],dtype='f8');assert np.min(fold)>=0. and np.max(fold)<=1.
  fold=dict(action_sha256=old_action(q),key_data_name=q.name,source_curve_local_factor_range=[float(fold.min()),float(fold.max())],source_curve_all_half_date_values_sha256=hd(fold.astype('f4')))
 p=np.concatenate(shapes);root=max(float(np.linalg.norm(a[:5].astype('f8'),axis=1).max())for a in shapes)
 topo=hs([hd(cols(m.edges,'vertices',2,'i4')),hd(cols(m.loops,'vertex_index',1,'i4')),hd(cols(m.polygons,'loop_start',1,'i4')),hd(cols(m.polygons,'loop_total',1,'i4')),hd(cols(m.polygons,'material_index',1,'i4')),hd(cols(m.polygons,'use_smooth',1,'?')),[a.name for a in m.materials]])
 root_centers=[np.mean(a[:5].astype('f8'),axis=0).tolist()for a in shapes]
 assert max(np.linalg.norm(c)for c in root_centers)<=1.e-7
 return dict(mesh=m.name,position_sha256=hd(b),shape_keys=sig,fold=fold,topology_sha256=topo,counts=[len(m.vertices),len(m.edges),len(m.loops),len(m.polygons)],bounds=[p.min(0).tolist(),p.max(0).tolist()],root_radius_m=root,root_centers_xyz_m=root_centers)
def old_wood(o,d,v):
 k=o.data.shape_keys;assert k and not k.use_relative and len(k.key_blocks)==len(d)==len(v)
 for j,b in enumerate(k.key_blocks):
  assert np.array_equal(cols(b.data,'co',3),v[j].reshape(-1,3))and b.interpolation=='KEY_LINEAR',(o.name,j)
 f=k.animation_data.action.fcurves.find('eval_time');keys=cols(f.keyframe_points,'co',2);assert all(z.interpolation=='LINEAR'for z in f.keyframe_points)
 assert np.array_equal(keys[:,0],d.astype('f4'))and np.max(abs(keys[:,1]-[x.frame for x in k.key_blocks]))<=1.e-4,o.name
 return old_action(k)
def safe_bound(a,b,message):
 z=float(np.max(np.abs(np.asarray(a,dtype='f8')-np.asarray(b,dtype='f8'))));assert z<=2.e-6,(message,z);return z

def bind(base,sp,stock):
 folder=base/'structural-realism/actual-living-lower-scaffold-shade-foliage-source-study';root=folder.parent
 src=folder/'retained_lower_actual_site_shade_foliage_source_v1.py';assert sha(src)=='31d34af7b55661e00a31af29432cb727fb7101902cab0c9a754e138f14b8d7da'
 K={'__name__':'source_lower_forecast'};exec(compile(src.read_bytes(),src.name,'exec'),K);p=K['PIN'][sp]
 plan=folder/'actual-source-lower-scaffold-shade-foliage-oriented-v2-attempt1'/(sp+'.json');exp=folder/'actual-lower-foliage-stock-forecast-inputs-attempt1'/(sp+'.json');allwood=folder/'actual-whole-native-wood-lower-shade-clearance-v2-attempt1'/(sp+'.json')
 assert tuple(sha(q)for q in (plan,exp,allwood,stock))==PIN[sp]
 native=Path(bpy.data.filepath);a=base/p['source_author'];r=root/p['ring'];t=root/p['transform'];assert tuple(sha(q)for q in (native,a,r,t))==(p['M'],p['A'],p['R'],p['T'])
 A=read(a);E=read(exp);P=read(plan);W=read(allwood);assert W['source_all_actual_wood_candidate_clearance_except_original_intended_host']and not W['source_wood_possible_touch_rows']
 assert (bpy.context.scene.frame_start,bpy.context.scene.frame_end,bpy.context.scene.render.fps)==(1,840,24)and not bpy.data.libraries
 return folder,K,p,native,a,r,t,A,E,P,W

def main(base,sp,stock,out):
 folder,K,p,native,a,r,t,A,E,P,W=bind(base,sp,stock)
 H=np.arange(408.,840.01,.5);D=np.asarray(E['source_original_physical_key_dates']);F={x['actual_existing_original_leaf_actor']:x for x in P['source_candidate_selected_actor_rows']};allactive=np.zeros(len(H),dtype=bool);active={};G=np.load(r);T=np.load(t)
 for n,z in F.items():
  f=np.asarray(z['source_candidate_native_local_modifier_factor_xyz_keys'],dtype='f4');assert hd(f)==z['source_candidate_native_modifier_factor_keys_sha256'] and f[0,0]==1. and f[-1,0]==840. and np.all(f[:,1:]>=1.)
  q=np.column_stack([np.interp(H,f[:,0],f[:,j])for j in (1,2,3)]);active[n]=np.any(q>1.+1.e-6,axis=1);allactive|=active[n]
 h=H[allactive];assert len(h)>20
 rows={};donors={};owners={};Wrows=A['stable_axis_history'];oset={0}|{x['actual_existing_owner_axis']for x in E['source_all_actual_existing_lower_leaf_forecast_rows']};assert len(oset)==11
 for i in sorted(oset):
  o=bpy.data.objects[Wrows[i]['native_object']];ident(o,None);q='axis_%04d_'%i;d=G[q+'dates'];v=G[q+'rings'];ss=old_wood(o,d,v)
  g=xyz(o,'scale',h,(1.,1.,1.));l=xyz(o,'location',h,(0.,0.,0.));rr=xyz(o,'rotation_euler',h,(0.,0.,0.));assert np.max(np.abs(rr))<=1.e-10 and np.all(g[:,0]==g[:,1])and np.all(g[:,0]==g[:,2])
  e0=np.ones(len(h));e1=np.zeros((len(h),3))
  if i:e0=np.interp(h,T[q+'dates'],T[q+'uniform_scale']);e1=K['interp_multi'](T[q+'dates'],T[q+'location'],h)
  md=max(safe_bound(g[:,0],e0,(o.name,'owner scale')),safe_bound(l,e1,(o.name,'owner location')))
  owners[i]=dict(name=o.name,source_shape_action_sha256=ss,source_object_action_sha256=old_action(o),source_max_actual_archive_owner_curve_discrepancy=md,source_all_half_date_hidden_count=int(hide(o,h).sum()),local_rings=K['interp_multi'](d,v,h),scale=g[:,0],loc=l)
 for x in E['source_all_actual_existing_lower_leaf_forecast_rows']:
  n=x['actual_existing_leaf_actor'];i=x['actual_existing_owner_axis'];o=bpy.data.objects[n];ow=bpy.data.objects[owners[i]['name']];ident(o,ow);assert o.data.name==x['source_expected_original_juvenile_donor_name']
  d=donors.get(o.data.name)
  if d is None:
   d=donor(o.data);j=int(o.data.name.rsplit(' ',1)[1]);ex=E['source_juvenile_donor_recipe_bounds'][j];assert np.all(np.asarray(d['bounds'][0])>=ex['lo'])and np.all(np.asarray(d['bounds'][1])<=ex['hi'])and d['root_radius_m']<=ex['root_radius_bound_m'],(o.data.name,d['bounds'],ex);donors[o.data.name]=d
  q=xyz(o,'scale',h);rot=xyz(o,'rotation_euler',h);loc=xyz(o,'location',h);vis=~hide(o,h);assert np.min(q)>=0.
  e=K['interp_multi'](D,np.asarray(x['source_original_structural_old_scale_key_xyz_forecast']),h);er=K['interp_multi'](D,np.asarray(x['source_original_mature_rotation_key_xyz_forecast']),h)
  ds=safe_bound(q,e,(n,'actual scale forecast'));dr=safe_bound(rot,er,(n,'actual rotation forecast'))
  cc=owners[i]['local_rings'].mean(2);u=x['actual_existing_source_material_station']*(cc.shape[1]-1);j=min(cc.shape[1]-2,int(u));s=cc[:,j]*(1.-(u-j))+cc[:,j+1]*(u-j);dl=safe_bound(loc,s,(n,'actual original node seat'))
  if n in F:
   aa=active[n][allactive];assert np.all(vis[aa])and np.all(q[aa]>0.) and not np.any(hide(ow,h[aa])),(n,'candidate effect on hidden old source')
  rows[n]=dict(actual_original_actor_action_sha256=old_action(o),actual_original_owner=i,actual_original_mesh=o.data.name,actual_original_source_half_date_scale_values_sha256=hd(q.astype('f4')),actual_original_source_half_date_rotation_values_sha256=hd(rot.astype('f4')),actual_original_source_half_date_local_seat_values_sha256=hd(loc.astype('f4')),actual_source_half_date_hidden_count=int((~vis).sum()),actual_forecast_scale_max_error=ds,actual_forecast_rotation_max_error_rad=dr,actual_node_seat_max_error_m=dl)
 assert len(rows)==40 and len(donors)==2
 dead=[]
 for x in W['source_other_old_organ_actual_native_readback_candidate_rows']:
  n=x['actual_existing_other_organ'];assert x['actual_existing_owner_axis']==0 and x['organ_type']=='leaf';o=bpy.data.objects[n];ident(o,bpy.data.objects[owners[0]['name']]);q=xyz(o,'scale',h);hidden=hide(o,h);assert np.all(hidden|np.all(q==0.,axis=1)),(n,'unresolved actual source first trunk leaf not absent');dead.append(dict(actor=n,actual_source_all_changed_dates_hidden_or_exact_zero=True,actual_source_nonzero_visible_dates=0,actual_max_source_scale_xyz=float(q.max()),actual_source_hidden_dates=int(hidden.sum()),actual_original_actor_action_sha256=old_action(o)))
 assert len(dead)==11 and len({x['actor']for x in dead})==11
 # Independently enforce conservative source maximum organ bounds for each
 # other original organ, not just the eleven non-disjoint old stations.
 # Prior exact author's supported owner/shape/source stock phases bind all
 # old source organs. Here check same actual actor identities, donor
 # union shape radius and existing continuous FCurve component maximum.
 env=W['source_old_local_maximum_organ_geometry_radius_recipe_bound_m'];allold=[];rad={};num={}
 for cl,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
  for row in A[key]:
   o=bpy.data.objects[row['name']];i=row['axis'];assert o.parent==bpy.data.objects[Wrows[i]['native_object']]and not o.modifiers and not o.constraints
   n=o.data.name
   if n not in rad:
    q0=o.data.shape_keys;points=[cols(o.data.vertices,'co',3)]
    if q0:
     assert q0.use_relative and len(q0.key_blocks)==2 and q0.key_blocks[1].relative_key==q0.key_blocks[0]
     b,t0=q0.key_blocks;assert np.array_equal(cols(b.data,'co',3),points[0]);points.append(cols(t0.data,'co',3));g=q0.animation_data.action.fcurves;assert len(g)==1 and convex_fold_bounds(g[0])
    rad[n]=max(float(np.linalg.norm(v.astype('f8'),axis=1).max())for v in points)
   g=o.animation_data.action.fcurves;peak=[]
   for j in range(3):
    c=g.find('scale',index=j);assert c and not c.modifiers and all(z.interpolation=='LINEAR'for z in c.keyframe_points)
    xy=cols(c.keyframe_points,'co',2);assert np.min(xy[:,1])>=0.;peak.append(float(xy[:,1].max()))
   bound=max(peak)*rad[n];assert bound<=env[cl],(o.name,n,bound,env[cl]);allold.append((o.name,i,n,peak,rad[n]));num[cl]=num.get(cl,0)+1
 assert len(allold)==sum(len(A[x])for x in ('leaf_anchor_witnesses','flower_anchor_witnesses','fruit_anchor_witnesses'))
 for x in owners.values():
  for z in ('local_rings','scale','loc'):del x[z]
 assert tuple(sha(q)for q in (native,a,r,t,stock))==(p['M'],p['A'],p['R'],p['T'],PIN[sp][3])
 write(out,dict(scope='Actual exact stock lower retained original curve/seat/donor/owner input verification against source forecast on every affected half date; actual zero/hidden eleven former trunk leaf actors; all existing old donor local radius times max scale source bound. Source broadphase, not final image or complete continuous physical collision proof. No author, save or render.',species_slug=sp,source_master_sha256=p['M'],source_author_sha256=p['A'],exact_stock_parent_receipt_sha256=PIN[sp][3],exact_source_candidate_sha256=PIN[sp][0],exact_source_forecast_sha256=PIN[sp][1],exact_actual_source_all_wood_clearance_sha256=PIN[sp][2],exact_stock_preflight_source_sha256=sha(Path(__file__)),actual_old_selected_and_neighbor_curve_inputs_valid=True,actual_old_full_donor_envelope_bounds_valid=True,actual_source_affected_half_dates=h.tolist(),actual_source_40_existing_lower_leaf_rows=rows,actual_source_2_old_juvenile_donors=donors,actual_source_11_original_live_owner_rows=owners,actual_source_11_resolved_absent_original_trunk_leaves=dead,actual_source_all_old_organ_max_scale_donor_envelope_rows_sha256=hs(allold),actual_source_all_old_organ_max_scale_donor_envelope_counts=num,actual_native_no_save_no_render=True))
if __name__=='__main__':
 v=sys.argv[sys.argv.index('--')+1:];assert len(v)==4 and v[1]in PIN;main(Path(v[0]),v[1],Path(v[2]),Path(v[3]))
