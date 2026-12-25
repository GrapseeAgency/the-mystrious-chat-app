"""Independent stock native V3.2 actual local readback, one bounded phase.
Phase leaf-wood proves inherited 31,427 keys and all 6,128 native leaf input
curves/owner bindings/immutable donors exactly. Phase crop independently
proves actual 160 first/current crop pairs, 2,644 flower native sources,
original late seats and real hidden zero state. No rendering or saving."""
from pathlib import Path
import bpy,hashlib,json,sys
import numpy as np
from mathutils import Vector,Matrix
M='f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d'
A='5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b'
I='3eb5a98f4387407bf01d5874b012cd6a92d11e8a8b997f39e8fe2ad2228b1658'
OLD='1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb'
OLDA='f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e'
OLDI='3881a3e0282bfc99b2eb2abfabc853c3d64e3e01091851c735f5959c64f2aafb'
stock=dict(keys='558b30fe96707106ce4e7ed448a3c42edd592dfbe5973a4ca0ff2bebdf0cef04',young='9356ff6c2fc4864a70c858db860ede7e6172399b42662119bc62cdc12ff75932',emergence='a9cfa7f7f712b44c8127719d2ee353b9a4eeb562556b42db7081d03335990bde',season='6c55cf7603c9bc79021be485f017a2647e2eff02a0e5e0e212233e35d4d1926d')
WIT='3a28609bf75d76db4e612e9d659b2786311834cc45dcb1d2288f3b84bf368d0e'
KEYS='1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849'
FORE='f9b73e3c1ec4d48ad12d08fa598b48419ccaea02c6f5a6fd8017cf095a21584d'
def sha(p):
 p=Path(p);assert p.is_file()and not p.is_symlink(),p.name
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
def j(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def read(p):return json.loads(Path(p).read_text())
def cols(c,p,w,t='f4'):
 a=np.empty(len(c)*w,dtype=t);c.foreach_get(p,a);return a.reshape(-1,w)
def co(f):return cols(f.keyframe_points,'co',2)
def channels(o):
 a=o.animation_data;assert a and a.action and not a.drivers
 out={}
 for f in a.action.fcurves:
  assert not f.mute and not f.modifiers
  xy=co(f);ipo=np.fromiter(({'CONSTANT':0,'LINEAR':1,'BEZIER':2}[k.interpolation]for k in f.keyframe_points),dtype='u1',count=len(f.keyframe_points))
  assert np.isfinite(xy).all() and np.all(np.diff(xy[:,0])>0)
  out[f.data_path,f.array_index]=(xy,ipo)
 return out
def csig(r):return [[p,i,h(xy.tobytes()),h(ipo.tobytes())]for (p,i),(xy,ipo)in sorted(r.items())]
def rec(o,r):return [o.name,o.data.name,o.parent.name if o.parent else None,csig(r)]
def digest_rows(d):return h(b'\n'.join(j(v)for _,v in sorted(d.items()))+b'\n')
def geom(m):
 assert not m.shape_keys
 v=cols(m.vertices,'co',3);e=cols(m.edges,'vertices',2,'i4');mat=cols(m.polygons,'material_index',1,'i4');l=cols(m.loops,'vertex_index',1,'i4')
 start=cols(m.polygons,'loop_start',1,'i4').reshape(-1);n=cols(m.polygons,'loop_total',1,'i4').reshape(-1)
 po=np.r_[start,np.array([len(l)],dtype='i4')].astype('i4');assert np.array_equal(np.diff(po),n)
 return [m.name,len(v),len(e),len(mat),len(l),[x.name for x in m.materials],[h(a.tobytes())for a in(v,e,mat,l,po)]]
dates=np.arange(1,841,dtype='f8')
def cv(c):
 xy,ipo=c
 if np.all(ipo==0):return xy[np.clip(np.searchsorted(xy[:,0],dates,side='right')-1,0,len(xy)-1),1]
 assert np.all(ipo==1);return np.interp(dates,xy[:,0],xy[:,1])
def gate(c):
 a=cv(c['hide_render',0])<.5;assert np.array_equal(a,cv(c['hide_viewport',0])<.5);return a
def owner(o):
 cur=channels(o);sc=cv(cur['scale',0])if ('scale',0)in cur else np.ones(840)
 if ('scale',0)in cur:assert all(np.array_equal(sc,cv(cur['scale',k]))for k in (1,2))
 return sc,gate(cur)
def mass(cur,ow):
 sc,vis=ow;size=np.max(np.column_stack([cv(cur['scale',i])for i in range(3)]),axis=1)
 return np.where(gate(cur)&vis,size*sc,0.)
def first(a,threshold=0.):
 idx=np.flatnonzero(a>threshold);return int(idx[0]+1)if len(idx)else None
def cam_sha(S):
 rows=[]
 for o in sorted((x for x in S.objects if x.type=='CAMERA'),key=lambda x:x.name):
  vals=[]
  for d in (o,o.data):
   ac=d.animation_data.action if d.animation_data else None
   if ac:
    for f in sorted(ac.fcurves,key=lambda f:(f.data_path,f.array_index)):
     vals.append((f.data_path,f.array_index,co(f).tobytes().hex(),tuple(k.interpolation for k in f.keyframe_points)))
  rows.append((o.name,o.data.name,tuple(vals)))
 return h(json.dumps(rows,ensure_ascii=False).encode())
args=sys.argv[sys.argv.index('--')+1:];assert len(args)==5
phase,out_arg,w_arg,key_arg,forecast_arg=args;assert phase in ('leaf-wood','crop')
out=Path(out_arg);wit=Path(w_arg);oldkeys=Path(key_arg);forecast=Path(forecast_arg)
P=Path(bpy.data.filepath);AP=P.with_suffix('.author.json');IP=P.parent/'neutral-factory-ui-identity-proof.json'
assert sha(P)==M and sha(AP)==A and sha(IP)==I and sha(wit)==WIT and sha(oldkeys)==KEYS and sha(forecast)==FORE
assert not out.exists()and not out.is_symlink()and out.parent.is_dir()
au=read(AP);pv=read(wit);fcst=read(forecast);ident=read(IP)
assert au['sha256']==M and au['nbytes']==P.stat().st_size and au['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional'in au['status']
assert ident['clean_master_sha256']==M and ident['author_receipt_sha256']==A and ident['actual_private_browser_path_count']==0
assert pv['exact_new_master_sha256']==M and pv['exact_new_author_sha256']==A and pv['actual_exact_all_original_leaf_actions_and_owner_bindings']
assert fcst['actual_native_v31_sha256']==OLD and fcst['actual_native_author_sha256']==OLDA and fcst['actual_leaf_actor_count']==6128
prior=P.parent.parent/'v31-supported-emergence-clean-native-source'
for p,d in stock.items():
 f=prior/('independent-stock-v31-'+p+'-attempt1')/('native-v31-'+p+'-reopen.json')
 assert sha(f)==d;x=read(f)
 assert x['phase']==p and x['native_master_sha256']==OLD and x['native_author_sha256']==OLDA and x['neutral_identity_sha256']==OLDI
 assert x['native_wood_axes']==802 and x['actual_native_organ_parents']==9092
support=au['supported_juvenile_emergence_revision'];crop=au['first_displayed_reproductive_crop_revision']
assert support['all_existing_native_absolute_wood_key_payloads_byte_identical_count']==31427 and support['actual_organ_native_parent_bindings']==9092
assert crop['exact_supported_predecessor_master_sha256']==OLD and crop['exact_supported_predecessor_author_sha256']==OLDA and crop['exact_supported_predecessor_neutral_proof_sha256']==OLDI
assert crop['actual_native_capsule_pairs']==160 and crop['original_prior_unshown_dry_crop_actors_zeroed']==118
D=bpy.data;S=bpy.context.scene;entry=S.frame_current;assert not D.libraries and len(S.objects)==9914
assert (S.frame_start,S.frame_end,S.render.fps)==(1,840,24)and S.camera.name==au['full_profile_camera']
camera=cam_sha(S);assert camera==support['original_camera_native_action_sha256']
W=au['stable_axis_history'];nodes={w['id']:D.objects[w['native_object']]for w in W};assert len(nodes)==802
r=dict(scope='Independent exact Blender stock reopen of actual provisional Jacaranda V3.2 current first crop. No source save/render; not biological pollination or visual proof.',phase=phase,native_master_sha256=M,native_author_sha256=A,neutral_identity_sha256=I,exact_prior_v31_stock_receipts=stock,exact_pure_v31_v32_semantic_comparison_sha256=WIT,exact_prior_parent_aware_leaf_forecast_sha256=FORE,native_stock=bpy.app.version_string,actual_native_scene_objects=len(S.objects),actual_camera_native_action_sha256=camera)
def organ(w):
 o=D.objects[w['name']];assert o.type=='MESH'and o.parent==nodes[w['axis']] and o.parent_type=='OBJECT'
 assert np.array_equal(np.asarray(o.matrix_parent_inverse,dtype='f4'),np.eye(4,dtype='f4')) and not o.modifiers and not o.constraints
 return o
if phase=='leaf-wood':
 wood={};leaf={};donors={};hashkeys=hashlib.sha256();key_count=0
 for i,w in enumerate(W):
  o=nodes[i];assert o.parent is None and o.type=='MESH'and not o.modifiers and not o.constraints
  wood[o.name]=rec(o,channels(o))
  K=o.data.shape_keys;assert K and not K.use_relative
  for k in K.key_blocks:
   v=cols(k.data,'co',3);hashkeys.update(j([i,k.name,len(v),h(v.tobytes())]));key_count+=1
 assert key_count==31427 and hashkeys.hexdigest()==pv['actual_exact_wood_key_name_and_vertex_payload_group_sha256']
 for w in au['leaf_anchor_witnesses']:
  o=organ(w);leaf[o.name]=rec(o,channels(o))
  if o.data.name not in donors:donors[o.data.name]=geom(o.data)
 assert len(wood)==802 and len(leaf)==6128 and len(donors)==7
 wd=digest_rows(wood);ld=digest_rows(leaf);md=digest_rows(donors)
 assert wd==pv['new_actor_semantic_group_sha256']['wood']==pv['old_actor_semantic_group_sha256']['wood']
 assert ld==pv['new_actor_semantic_group_sha256']['leaf']==pv['old_actor_semantic_group_sha256']['leaf']
 assert md==pv['exact_shared_native_organ_donor_group_sha256']['leaf']
 r.update(actual_native_original_wood_absolute_key_payloads_byte_equal_count=key_count,actual_native_wood_key_group_sha256=hashkeys.hexdigest(),actual_native_wood_curve_owner_digest_sha256=wd,actual_native_leaf_actor_count=len(leaf),actual_native_leaf_curve_owner_digest_sha256=ld,actual_native_leaf_donor_geometry_digest_sha256=md,actual_native_shared_leaf_donors=len(donors),exact_v31_supported_leaf_and_owner_inputs_unchanged_and_stock_reopened=True,actual_existing_parent_aware_v33_forecast_input_exact=True)
else:
 fl={};fr={};fmd={};rmd={};ows={};flower_first={};fruit={};actors={}
 for w in au['flower_anchor_witnesses']:
  o=organ(w);c=channels(o);fl[o.name]=rec(o,c)
  if o.data.name not in fmd:fmd[o.data.name]=geom(o.data)
  i=w['axis']
  if i not in ows:ows[i]=owner(nodes[i])
  f=first(mass(c,ows[i]),.06)
  if f is not None:flower_first[i]=min(f,flower_first.get(i,999))
 for w in au['fruit_anchor_witnesses']:
  o=organ(w);c=channels(o);fr[o.name]=rec(o,c);i=w['axis']
  if i not in ows:ows[i]=owner(nodes[i])
  if o.data.name not in rmd:rmd[o.data.name]=geom(o.data)
  z=mass(c,ows[i]);f=first(z);assert f is not None
  fruit[o.name]=dict(first=f,eff=z,gate=gate(c),cur=c,dry=bool(w['dry']),row=w);actors[o.name]=o
 assert len(fl)==2644 and len(fr)==320
 fd=digest_rows(fl);rd=digest_rows(fr);fm=digest_rows(fmd);rm=digest_rows(rmd)
 assert fd==pv['old_actor_semantic_group_sha256']['flower']==pv['new_actor_semantic_group_sha256']['flower']
 assert rd==pv['new_actor_semantic_group_sha256']['fruit']
 assert fm==pv['exact_shared_native_organ_donor_group_sha256']['flower']and rm==pv['exact_shared_native_organ_donor_group_sha256']['fruit']
 affected=[];anc=[];chron=crop['actual_source_capsule_site_chronology']
 for q in chron:
  g,d=fruit[q['green_actor']],fruit[q['dry_actor']]
  assert not g['dry']and d['dry'] and g['first']==q['actual_green_first_live_frame']
  assert d['first']>g['first']>q['meaningful_existing_flower_first_live_frame']
  assert q['meaningful_existing_flower_first_live_frame']==flower_first[q['existing_flowering_axis']]
  if not q['direct_bearing_axis_has_real_flower']:anc.append([q['axis'],q['existing_flowering_axis']])
  if q['removed_previous_unshown_crop_nonzero_keys']:
   affected.append(q['dry_actor']);assert np.max(d['eff'][:510])==0. and not np.any(d['gate'][:510])
 assert len(chron)==160 and len(affected)==118 and len(anc)==3 and digest_rows({x:x for x in affected})==pv['changed_dry_actor_names_sha256']
 assert min(q['first']for q in fruit.values()if q['dry'])==pv['actual_first_current_crop_dry_live_source_frame_min']
 poses={}
 # Mature exact stock keys, same original geometry ownership. Actual evaluated
 # parent surface/ring coordinates are sampled from the existing native mesh.
 with np.load(oldkeys,allow_pickle=False)as old:
  needed={w['axis']for w in au['fruit_anchor_witnesses']}
  rings={i:old['axis_%04d_rings'%i].shape[1:3]for i in needed}
 for f in (451,510,594,774,822):
  S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();visible=hidden=0;maxseat=0.;maxmatrix=0.;curvecenters={}
  for name,q in fruit.items():
   o=actors[name];w=q['row'];i=w['axis'];c=q['cur'];ow=ows[i];a=fruit[name]['eff'][f-1]
   act=o.animation_data.action
   native_visible=act.fcurves.find('hide_render',index=0).evaluate(float(f))<.5
   assert native_visible==(act.fcurves.find('hide_viewport',index=0).evaluate(float(f))<.5)==bool(q['gate'][f-1])
   if not native_visible:
    s=np.asarray([act.fcurves.find('scale',index=k).evaluate(float(f))for k in range(3)])
    assert np.max(np.abs(s*ow[0][f-1]))<1.e-10 and a==0.;hidden+=1;continue
   e=o.evaluated_get(dg);p=nodes[i].evaluated_get(dg)
   assert not e.hide_render and not e.hide_viewport and ow[1][f-1]
   if i not in curvecenters:
    n,k=rings[i];v=cols(p.data.vertices,'co',3);assert len(v)==n*k
    curvecenters[i]=v.reshape(n,k,3).astype('f8').mean(axis=1)
   v=curvecenters[i];u=float(w['station'])*(len(v)-1);k=min(len(v)-2,int(u));loc=v[k]*(1-u+k)+v[k+1]*(u-k)
   err=(e.matrix_world.translation-p.matrix_world@Vector(loc)).length
   mx=float(np.max(np.abs(np.asarray(e.matrix_world,dtype='f8')-np.asarray(p.matrix_world@e.matrix_basis,dtype='f8'))))
   maxseat=max(maxseat,err);maxmatrix=max(maxmatrix,mx);assert err<5.e-5 and mx<3.e-6
   visible+=1
  assert visible+hidden==320
  if f in (451,510):assert visible==0 and hidden==320
  else:
   src=crop['actual_native_capsule_witnesses'][str(f)]
   assert visible==src['actual_later_visible_native_capsule_matrices']==160 and hidden==src['actual_later_hidden_zero_size_count']==160
  poses[str(f)]=dict(actual_visible_native_crop_actors=visible,actual_hidden_true_zero_native_crop_actors=hidden,actual_maximum_visible_owner_station_residual_m=maxseat,actual_maximum_visible_parent_matrix_residual=maxmatrix)
 r.update(actual_native_flower_actors=len(fl),actual_native_capsule_pairs=len(chron),actual_native_flower_semantic_digest_sha256=fd,actual_native_current_crop_semantic_digest_sha256=rd,actual_native_flower_donor_digest_sha256=fm,actual_native_crop_donor_digest_sha256=rm,actual_prior_unshown_dry_crop_actor_count_hidden_and_zero=118,actual_first_current_crop_green_live_frame=pv['actual_first_current_crop_green_live_source_frame_min'],actual_first_current_crop_dry_live_frame=pv['actual_first_current_crop_dry_live_source_frame_min'],three_actual_nearest_flowering_ancestor_only_sites=anc,actual_native_crop_pose_checks=poses,all_new_current_crop_actions_match_actual_pure_source_audit=True,all_native_existing_bloom_and_crop_donors_match_actual_source=True)
S.frame_set(entry);bpy.context.view_layer.update()
assert len(S.objects)==9914 and cam_sha(S)==camera and sha(P)==M and sha(AP)==A and sha(IP)==I
with out.open('x',encoding='utf-8')as f:f.write(json.dumps(r,ensure_ascii=False,indent=2)+'\n')
print('EXACT V3.2 INDEPENDENT STOCK',phase,sha(out),flush=True)
