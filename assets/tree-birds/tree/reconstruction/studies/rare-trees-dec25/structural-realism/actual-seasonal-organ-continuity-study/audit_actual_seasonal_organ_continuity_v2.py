"""Actual native source all-age existing reproductive/leaf trajectories.
Read exact native stored FCurves, gates, existing actor/donor identity,
same-site paired fruit geometry and source pose. No Blender, changes or
claims of simulated pollination, actual projected leaf area or photos.
"""
from pathlib import Path
import hashlib,json,sys,collections,struct,numpy as np
assert len(sys.argv)==3
B=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
root=B/'structural-realism'
p=root/'actual-temporal-periderm-source-study/audit_actual_wood_periderm_temporal_source_v4.py'
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(v):return hashlib.sha256(np.ascontiguousarray(v).tobytes()).hexdigest()
def hs(v):return hashlib.sha256(json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
assert sha(p)=='aadc1cb612b2c63a357df1a9761de0841f6475b4441fb16bf8ba11caa2e1d937'
text=p.read_text();sep='\nrows=[];assign=collections.Counter()';assert text.count(sep)==1
N={'__name__':'exact_native_rna_and_old_source_preflight_only'};sys.argv=[str(p),str(B),slug];exec(compile(text.split(sep)[0],p.name,'exec'),N)
F=N['F'];raw=N['raw'];by=N['by'];val=N['val'];iv=N['iv'];seq=N['seq'];txt=N['txt'];O=N['O'];ID=N['ID'];ME=N['ME'];AD=N['AD'];AC=N['AC'];FC=N['FC'];MA=N['MA'];objs=N['objs'];T=N['T'];CD=T['CustomData'];CL=T['CustomDataLayer'];au=N['a'];W=N['W']
def action(o,paths):
 ac=by[val(by[val(o,O,'*adt')],AD,'*action')];out={};payload={};s=[]
 for fc in seq(val(ac,AC,'curves'),FC):
  b=by[val(fc,FC,'*rna_path')];p=raw[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode();i=iv(fc,FC,'array_index');n=iv(fc,FC,'totvert');b=by[val(fc,FC,'*bezt')];assert b['length']==n*72
  xy=np.ndarray((n,2),dtype='<f4',buffer=raw,offset=b['off']+12,strides=(72,4)).astype('f8');ipo=np.ndarray((n,),dtype='u1',buffer=raw,offset=b['off']+48,strides=(72,)).copy()
  assert np.all(np.diff(xy[:,0])>0)and np.isfinite(xy).all()
  s.append([p,i,n,hd(xy.astype('f4')),hd(ipo)])
  if p not in paths:continue
  if np.all(ipo==0):v=xy[np.clip(np.searchsorted(xy[:,0],F,side='right')-1,0,n-1),1]
  else:assert np.all(ipo==1),(p,i,ipo.tolist());v=np.interp(F,xy[:,0],xy[:,1])
  out[p,i]=v;payload[p,i]=[xy,ipo]
 return out,payload,hs(sorted(s))
def vis(c):
 v=c['hide_render',0]<.5;assert np.array_equal(v,c['hide_viewport',0]<.5);return v
def comps(c,p,n=3):return np.stack([c[p,j]for j in range(n)],axis=1)
def runs(m):
 d=np.diff(np.r_[False,m,False].astype('i1'));return list(zip((np.flatnonzero(d==1)+1).tolist(),np.flatnonzero(d==-1).tolist()))
def layer(m,dom,name,kind,dt,n):
 q0=ME['fields'][dom]['offset'];b=by[val(m,CD,'*layers',shift=q0)]
 for j in range(iv(m,CD,'totlayer',q0)):
  k=j*CL['sdna_size']
  if txt(b,CL,'name[68]',k)!=name:continue
  assert iv(b,CL,'type',k)==kind;a=by[val(b,CL,'*data',shift=k)]
  assert a['length']==(n*np.dtype(dt).itemsize+3)//4*4
  return np.frombuffer(raw,dtype=dt,count=n,offset=a['off'])
 raise AssertionError((name,dom))
donors={}
def donor(o):
 m=by[val(o,O,'*data')];name=txt(m,ID,'name[66]')[2:]
 if name in donors:return donors[name],m
 nv,nf,nl=[iv(m,ME,k)for k in ('totvert','totpoly','totloop')]
 v=layer(m,'vdata','position',48,'<f4',nv*3).reshape(-1,3);l=layer(m,'ldata','.corner_vert',11,'<i4',nl);b=by[val(m,ME,'*poly_offset_indices')]
 off=np.frombuffer(raw,dtype='<i4',count=nf+1,offset=b['off'])
 ptr=by[val(m,ME,'**mat')];mats=[]
 for j in range(iv(m,ME,'totcol')):mats.append(txt(by[struct.unpack_from('<Q',raw,ptr['off']+8*j)[0]],ID,'name[66]')[2:])
 assert not val(m,ME,'*key')
 d=dict(name=name,positions_sha256=hd(v),corner_sha256=hd(l),face_offset_sha256=hd(off),counts=[nv,nf,nl],native_material_names=mats,actual_local_bounds_m=[v.min(0).tolist(),v.max(0).tolist()],actual_native_mesh_no_shape_keys=True,actual_local_max_vertex_radius_m=float(np.linalg.norm(v.astype('f8'),axis=1).max()))
 donors[name]=d;return d,m
owner={}
for w in W:
 o=objs[w['native_object']];c,k,h=action(o,('scale','hide_render','hide_viewport','location','rotation_euler'))
 g=c.get(('scale',0),np.ones(len(F)));assert all(np.array_equal(g,c.get(('scale',i),np.ones(len(F))))for i in (1,2))
 owner[w['id']]=(g,vis(c),c)
allkind={};fruit={};marks=[30,150,283,390,426,451,474,486,510,534,550,570,594,612,633,650,666,685,702,714,726,738,750,762,774,786,798,810,822,835,840]
for kind,field in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
 agg=np.zeros(len(F));agg2=np.zeros(len(F));count=np.zeros(len(F),dtype='i4');jump=[];step_sizes=[];disappear=[];appear=[];motion=[];positive_runs=[]
 for w in au[field]:
  o=objs[w['name']];assert val(o,O,'*parent')==objs[W[w['axis']]['native_object']]['addr']
  c,k,h=action(o,('scale','hide_render','hide_viewport','location','rotation_euler')if kind=='fruit'else('scale','hide_render','hide_viewport'))
  g,v,oc=owner[w['axis']];lv=vis(c);scale=comps(c,'scale');assert np.min(scale)>=0.
  local=scale.max(1);world=np.where(lv&v,local*g,0.);agg+=world;agg2+=world**2;count+=world>.06
  delta=np.diff(world);den=max(float(world.max()),1e-10)
  k0=int(np.argmax(np.abs(delta)));step_sizes.append(float(abs(delta[k0])/den))
  if abs(delta[k0])/den>.1:
   jump.append(dict(actor=w['name'],axis=w['axis'],from_frame=k0+1,to_frame=k0+2,actual_world_scale=[float(world[k0]),float(world[k0+1])],actual_relative_jump_to_actor_peak=float(abs(delta[k0])/den),actual_gate_before_after=[bool((lv&v)[k0]),bool((lv&v)[k0+1])]))
  # Count truly visible-sized disappearance at a hide gate, not gradual
  # change or old latent tiny geometry. .06 is a proxy scale threshold.
  a=np.flatnonzero((lv&v)[:-1]&~(lv&v)[1:]&(world[:-1]>.06))
  b=np.flatnonzero(~(lv&v)[:-1]&(lv&v)[1:]&(world[1:]>.06))
  disappear.extend(dict(actor=w['name'],frame=int(j+2),actual_prior_world_scale=float(world[j]))for j in a)
  appear.extend(dict(actor=w['name'],frame=int(j+2),actual_next_world_scale=float(world[j+1]))for j in b)
  if kind=='fruit':
   d,m=donor(o);assert iv(o,O,'rotmode')==1
   loc=comps(c,'location');rot=comps(c,'rotation_euler');assert np.isfinite(scale).all()
   # Actual old root anchor positions and all source original keys. Keep
   # later separate candidate pair transport strictly on existing actors.
   fruit[w['name']]=dict(w=w,d=d,c=c,k=k,h=h,loc=loc,rot=rot,scale=scale,world=world,visible=lv&v,owner_scale=g,owner_visible=v,owner_curves=oc)
  positive_runs.append(runs(world>.06))
 def win(flag,st,en,L):
  rows=[]
  for f in range(st,en-L+1):
   x=agg2[f-1];y=agg2[f+L-1];d=(y-x)*flag
   rows.append((d,f,f+L,float(x),float(y)))
  dd,f,e,x,y=max(rows)
  return dict(frame_start=f,frame_end=e,scale_squared_proxy_change=float(dd),relative_to_actual_peak=float(dd/max(agg2)),source_values=[x,y])
 allkind[kind]=dict(actual_actor_count=len(positive_runs),actual_visible_size_proxy_dates=[[f,float(agg[f-1]),float(agg2[f-1]),int(count[f-1])]for f in marks],actual_visible_squared_proxy_peak=float(agg2.max()),actual_worst_one_frame_scale_jump_quantiles=np.quantile(step_sizes,[0,.1,.5,.9,.99,1]).tolist(),actual_largest_single_source_gate_jumps=sorted(jump,key=lambda z:-z['actual_relative_jump_to_actor_peak'])[:12],actual_visible_nontrivial_gate_disappear_count=len(disappear),actual_visible_nontrivial_gate_appear_count=len(appear),actual_largest_nontrivial_gate_disappear=sorted(disappear,key=lambda z:-z['actual_prior_world_scale'])[:12],actual_largest_nontrivial_gate_appear=sorted(appear,key=lambda z:-z['actual_next_world_scale'])[:12],actual_seasonal_worst_absolute_growth_and_decline=[dict(start=st,end=en,window_frames=w,largest_growth=win(1,st,en,w),largest_decline=win(-1,st,en,w))for st,en in [(1,450),(451,625),(626,840)]for w in [1,12,24]])
pairs=collections.defaultdict(dict)
for name,row in fruit.items():
 w=row['w'];key=(w['axis'],w['station']);assert w['dry']not in pairs[key];pairs[key][w['dry']]=row
def matrot(x):
 a,b,c=np.moveaxis(x,-1,0);sa,ca=np.sin(a),np.cos(a);sb,cb=np.sin(b),np.cos(b);sc,cc=np.sin(c),np.cos(c)
 return np.stack([cc*cb,cc*sb*sa-sc*ca,cc*sb*ca+sc*sa,sc*cb,sc*sb*sa+cc*ca,sc*sb*ca-cc*sa,-sb,cb*sa,cb*ca],axis=-1).reshape(len(x),3,3)
pairrows=[]
for pair,p in pairs.items():
 assert set(p)=={False,True};g,d=p[False],p[True];v,w=g['world'],d['world'];over=(v>.06)&(w>.06);same=(g['d']['positions_sha256'],g['d']['corner_sha256'],g['d']['face_offset_sha256'],g['d']['counts'])==(d['d']['positions_sha256'],d['d']['corner_sha256'],d['d']['face_offset_sha256'],d['d']['counts'])
 # Actual mature fruit peer rotations can differ even at exactly same
 # owner material station: this is not two separately supported sites.
 delta=np.linalg.norm(g['loc']-d['loc'],axis=1);a=matrot(g['rot']);b=matrot(d['rot']);r=np.einsum('fij,fij->f',a,b);angle=np.rad2deg(np.arccos(np.clip((r-1)/2,-1,1)))
 first=np.flatnonzero(v>.06)
 assert len(first)>0
 live=(v>.06)|(w>.06);dates=np.flatnonzero(live)+1
 # Mature date handoff already independently proven native owner identity
 # (actual source V33 >=474, Silk >=451); verify actual owner curves.
 if live.any():
  c=g['owner_curves'];assert np.all(g['owner_scale'][live]==1.)and np.all(g['owner_visible'][live])and all(np.all(c.get(('location',j),np.zeros(len(F)))[live]==0.)and np.all(c.get(('rotation_euler',j),np.zeros(len(F)))[live]==0.)for j in range(3))
 pairrows.append(dict(axis=int(pair[0]),station=float(pair[1]),green_actor=g['w']['name'],dry_actor=d['w']['name'],same_actual_native_mesh_position_topology=same,green_donor=g['d']['name'],dry_donor=d['d']['name'],actual_green_owner_channel_sha256=g['h'],actual_dry_owner_channel_sha256=d['h'],actual_same_site_max_green_dry_origin_difference_in_visible_overlap_m=float(delta[over].max())if over.any()else None,actual_same_site_max_green_dry_rotation_difference_deg=float(angle[over].max())if over.any()else None,actual_double_visible_dates=int(over.sum()),actual_double_visible_dates_runs=runs(over),actual_green_positive_size_dates_runs=runs(v>.06),actual_dry_positive_size_dates_runs=runs(w>.06),actual_green_native_max_scale_component_spread=float(np.max(np.ptp(g['scale'],axis=1))),actual_dry_native_max_scale_component_spread=float(np.max(np.ptp(d['scale'],axis=1))),actual_green_peak_world_scale=float(v.max()),actual_dry_peak_world_scale=float(w.max()),actual_last_green_dry_state_scales=[float(v[-1]),float(w[-1])],actual_same_site_nontrivial_sources_at_landmarks=[[f,float(v[f-1]),float(w[f-1]),float(angle[f-1]),float(delta[f-1])]for f in marks if live[f-1]],actual_original_actor_parent_identity_same=True))
out=dict(scope='Actual stored native all 840 integer source owner-aware leaf/flower/fruit visibility/scale/gate census. Squared scale is proxy, not actual projected area. Same intact fruit donor position/topology and actual same-site overlap and owner origin pose are directly measured. No native render, geometry change, botanical pollination simulation or species certification.',source_master_sha256=N['M'],source_author_sha256=N['A'],species=au['species'],species_slug=slug,actual_organ_class_witness=allkind,actual_paired_existing_fruit_sites=len(pairrows),actual_exact_same_native_position_topology_fruit_pair_sites=sum(r['same_actual_native_mesh_position_topology']for r in pairrows),actual_double_nontrivial_visible_fruit_pair_sites=sum(r['actual_double_visible_dates']>0 for r in pairrows),actual_double_nontrivial_visible_fruit_site_dates=sum(r['actual_double_visible_dates']for r in pairrows),actual_old_pair_sites=pairrows,actual_old_fruit_donor_geometries=donors,actual_no_native_execution=True)
print(json.dumps(out,ensure_ascii=False,sort_keys=True,separators=(',',':')))
