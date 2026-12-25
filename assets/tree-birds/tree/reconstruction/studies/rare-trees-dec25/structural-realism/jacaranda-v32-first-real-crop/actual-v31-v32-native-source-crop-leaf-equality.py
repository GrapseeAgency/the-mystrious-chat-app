"""Pure exact V3.1→actual V3.2 native source leaf/crop equality.
Read two pinned masters sequentially, no native execution or writes.
Semantic FCurve knot+interpolation and existing immutable donor payload hashes,
not byte-equivalence of entire changed Blender file."""
from pathlib import Path
import ast,hashlib,json,math,sys,re,struct,resource,gc
import zstandard as z
import numpy as np
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
base=Path(sys.argv[1]);st=base/'cerrado-jacaranda-study';helper=base/'neutral_factory_ui.py'
PINS=[
('v31-supported-emergence-clean-native-source/cerrado-jacaranda-native-v31-supported-emergence.blend','1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb','f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e'),
('v32-first-life-capsule-author-attempt1/cerrado-jacaranda-native-v32-first-life-capsules.blend','f3a86df2129fc18ffa45463e61b7c95bf28f3c7fdf7c76ab6f956aba8a9fea7d','5b69a6c440b57d015897ec11518b4718c798f8bf2fc5799ddc3141cb6e25678b')]
def h(x):return hashlib.sha256(x).hexdigest()
def j(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def fd(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert fd(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
sel=[n for n in ast.parse(helper.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in {'blocks','dnabytes','sdna','seek_unpack'}];assert len(sel)==4
ns=dict(struct=struct,math=math,re=re,z=z)
exec(compile(ast.Module(body=sel,type_ignores=[]),'pinned-pure-sdna-parser','exec'),ns)
groups=('wood','leaf','flower','fruit')
exclude={'scale','hide_render','hide_viewport'}
dates=np.arange(1,841,dtype='f8')
def scan(pin):
 rel,master,author=pin;p=st/rel;ap=p.with_suffix('.author.json')
 assert fd(p)==master and fd(ap)==author
 a=json.loads(ap.read_text());assert a['sha256']==master and a['species']=='Jacaranda cuspidifolia Mart.' and 'Provisional' in a['status']
 raw,_=ns['seek_unpack'](p.read_bytes());bs=ns['blocks'](raw);T={x['type']:x for x in ns['sdna'](ns['dnabytes'](raw,bs))};by={b['addr']:b for b in bs if b['addr']}
 ID,OB,ME,AD,AC,FC,CD,CL,KEY,KB=(T[k]for k in ('ID','Object','Mesh','AnimData','bAction','FCurve','CustomData','CustomDataLayer','Key','KeyBlock'))
 def val(b,t,k,fmt='<Q',shift=0):return struct.unpack_from(fmt,raw,b['off']+shift+t['fields'][k]['offset'])[0]
 def txt(b,t,k,shift=0):
  q=t['fields'][k];i=b['off']+shift+q['offset'];return bytes(raw[i:i+q['bytes']]).split(b'\0',1)[0].decode('utf-8')
 def iv(b,t,k,shift=0):
  return val(b,t,k,{'int':'<i','short':'<h','char':'<b','unsigned int':'<I','ushort':'<H'}[t['fields'][k]['ctype']],shift)
 def name(b):return txt(b,ID,'name[66]')[2:]
 def seq(first,t):
  seen=set()
  while first:
   assert first not in seen;seen.add(first);q=by[first];yield q;first=val(q,t,'*next')
 def payload(b):return memoryview(raw)[b['off']:b['off']+b['length']]
 objs={name(b):b for b in bs if b['index']==OB['index'] and b['code']==b'OB\0\0'}
 assert len(objs)==9914
 bz=T['BezTriple'];assert bz['sdna_size']==72 and bz['fields']['vec[3][3]']['offset']==0 and bz['fields']['ipo']['offset']==48
 dt=np.dtype({'names':['co','ipo'],'formats':[('<f4',2),'u1'],'offsets':[12,48],'itemsize':72})
 def channels(o):
  act=by[val(by[val(o,OB,'*adt')],AD,'*action')]
  rows={}
  for c in seq(val(act,AC,'curves'),FC):
   q=by[val(c,FC,'*rna_path')];path=bytes(payload(q)).split(b'\0',1)[0].decode()
   ix=iv(c,FC,'array_index');n=iv(c,FC,'totvert');b=by[val(c,FC,'*bezt')]
   assert b['length']==n*72
   v=np.frombuffer(raw,dtype=dt,count=n,offset=b['off']);co=v['co'].copy();ipo=v['ipo'].copy()
   assert np.isfinite(co).all()and np.all(np.diff(co[:,0])>0)and np.all(np.isin(ipo,[0,1,2]))
   rows[path,ix]=(co,ipo)
  return rows
 def csig(r,exc=()):
  return [[p,i,h(co.tobytes()),h(ipo.tobytes())] for (p,i),(co,ipo) in sorted(r.items()) if p not in exc]
 def record(o,cur,exc=()):
  data=by[val(o,OB,'*data')];parent=val(o,OB,'*parent')
  return [name(o),name(data),name(by[parent])if parent else None,csig(cur,exc)]
 def layer(m,dom,field,typ):
  sh=ME['fields'][dom]['offset'];n=iv(m,CD,'totlayer',sh);b=by[val(m,CD,'*layers',shift=sh)]
  found=[]
  for i in range(n):
   j0=i*CL['sdna_size']
   if txt(b,CL,'name[68]',j0)==field:
    assert iv(b,CL,'type',j0)==typ
    found.append(by[val(b,CL,'*data',shift=j0)])
  assert len(found)==1,(name(m),dom,field)
  return found[0]
 def geom(m):
  n,e,f,l=[iv(m,ME,k)for k in('totvert','totedge','totpoly','totloop')]
  layout=[]
  for dom,field,typ,extent in [('vdata','position',48,12*n),('edata','.edge_verts',46,8*e),('pdata','material_index',11,4*f),('ldata','.corner_vert',11,4*l)]:
   q=layer(m,dom,field,typ);assert q['length']==extent
   layout.append(h(payload(q)))
  b=by[val(m,ME,'*poly_offset_indices')];assert b['length']==4*(f+1);layout.append(h(payload(b)))
  cols=iv(m,ME,'totcol');mb=by[val(m,ME,'**mat')];assert mb['length']==cols*8
  materials=[name(by[struct.unpack_from('<Q',raw,mb['off']+i*8)[0]])for i in range(cols)]
  return [name(m),n,e,f,l,materials,layout]
 def cv(c):
  co,ipo=c
  if np.all(ipo==0):return co[np.clip(np.searchsorted(co[:,0],dates,side='right')-1,0,len(co)-1),1]
  assert np.all(ipo==1);return np.interp(dates,co[:,0],co[:,1])
 def gate(c):
  h=cv(c['hide_render',0])<.5;assert np.array_equal(h,cv(c['hide_viewport',0])<.5);return h
 def mass(c,owner):
  g,v=owner
  sc=np.max(np.column_stack([cv(c['scale',i])for i in range(3)]),axis=1)
  return np.where(gate(c)&v,sc*g,0.)
 records={k:{}for k in groups};donors={k:{}for k in ('leaf','flower','fruit')};owners={};fruit={};flower_first={};wood_a=a['stable_axis_history']
 assert len(wood_a)==802
 # Exact absolute native wood key-block source data, semantic names/coordinates.
 keys_h=hashlib.sha256();key_count=0
 for i,w in enumerate(wood_a):
  assert i==w['id'];o=objs[w['native_object']];m=by[val(o,OB,'*data')];cur=channels(o);r=record(o,cur);assert r[2]is None
  records['wood'][r[0]]=r
  g=cv(cur['scale',0])if ('scale',0)in cur else np.ones(840)
  if ('scale',0)in cur:assert all(np.array_equal(g,cv(cur['scale',k]))for k in (1,2))
  owners[i]=(g,gate(cur))
  key=by[val(m,ME,'*key')]
  for kb in seq(val(key,KEY,'block'),KB):
   n=iv(kb,KB,'totelem');b=by[val(kb,KB,'*data')];assert b['length']==n*12
   key_count+=1;keys_h.update(j([i,txt(kb,KB,'name[64]'),n,h(payload(b))]))
 assert key_count==31427
 for grp,field in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
  for w in a[field]:
   o=objs[w['name']];m=by[val(o,OB,'*data')];cur=channels(o);r=record(o,cur)
   assert r[2]==wood_a[w['axis']]['native_object']
   records[grp][r[0]]=r
   if r[1]not in donors[grp]:
    assert val(m,ME,'*key')==0
    donors[grp][r[1]]=geom(m)
   if grp=='flower':
    live=np.flatnonzero(mass(cur,owners[w['axis']])>.06)
    if len(live):flower_first[w['axis']]=min(int(live[0]+1),flower_first.get(w['axis'],999))
   if grp=='fruit':
    s=np.column_stack([cur['scale',i][0][:,1]for i in range(3)]).astype('f4')
    f=cur['scale',0][0][:,0].astype('i4')
    assert np.array_equal(f,a['physical_pose_frames'])and all(np.array_equal(cur['scale',i][0][:,0],f)for i in range(3))
    live=np.flatnonzero(mass(cur,owners[w['axis']])>0.)
    assert len(live)
    fruit[w['name']]=dict(axis=w['axis'],station=w['station'],dry=w['dry'],first=int(live[0]+1),scale=s.tolist(),gate=cur['hide_render',0][0].tolist(),other_record=record(o,cur,exclude))
 assert list(map(len,[records[k]for k in groups]))==[802,6128,2644,320]
 assert len(donors['leaf'])==7
 return dict(meta=a,records=records,donors=donors,wood_keys_sha256=keys_h.hexdigest(),wood_key_count=key_count,fruit=fruit,flower_first=flower_first)
old=scan(PINS[0]);gc.collect()
new=scan(PINS[1]);gc.collect()
assert set(new['meta'])-set(old['meta'])=={'first_displayed_reproductive_crop_revision'}
assert [k for k in old['meta']if old['meta'][k]!=new['meta'][k]]==['status','master','sha256','nbytes']
assert old['wood_keys_sha256']==new['wood_keys_sha256']and old['wood_key_count']==new['wood_key_count']==31427
assert old['donors']==new['donors']and old['flower_first']==new['flower_first']
for k in ('wood','leaf','flower'):assert old['records'][k]==new['records'][k]
crop=new['meta']['first_displayed_reproductive_crop_revision'];chron=crop['actual_source_capsule_site_chronology']
phys=np.array(new['meta']['physical_pose_frames'],dtype='i4');changed=[]
for q in chron:
 g,d=q['green_actor'],q['dry_actor'];go,gn=old['fruit'][g],new['fruit'][g];do,dn=old['fruit'][d],new['fruit'][d]
 assert go==gn and old['records']['fruit'][g]==new['records']['fruit'][g]
 assert go['first']==q['actual_green_first_live_frame'] and do['first']==q['actual_prior_dry_first_live_frame']
 assert dn['first']>gn['first']>q['meaningful_existing_flower_first_live_frame']
 assert do['other_record']==dn['other_record']
 assert q['meaningful_existing_flower_first_live_frame']==old['flower_first'][q['existing_flowering_axis']]
 if q['removed_previous_unshown_crop_nonzero_keys']:
  lo,hi=q['removed_previous_unshown_crop_nonzero_keys'];inside=(phys>=lo)&(phys<=hi)
  x=np.asarray(do['scale'],dtype='f4');y=np.asarray(dn['scale'],dtype='f4')
  assert np.array_equal(x[~inside],y[~inside])and np.all(y[inside]==0.)and np.max(x[inside])>0.
  assert do['first']<go['first'] and old['records']['fruit'][d]!=new['records']['fruit'][d]
  changed.append(d)
 else:assert do==dn and old['records']['fruit'][d]==new['records']['fruit'][d]
 assert int(np.min(phys[np.max(np.asarray(dn['scale']),axis=1)>0]))==q['candidate_later_dry_first_positive_source_key']
assert len(changed)==118 and len(chron)==160
def digest_rows(d):
 return h(b'\n'.join(j(v)for _,v in sorted(d.items()))+b'\n')
res=dict(scope='Actual read-only native SDNA semantic knot/geometry comparison V3.1→V3.2. Exact source leaf, owner and flower input/geometry, actual later dry crop source knots and genuine chronology. Independent stock V3.2 native proof still separate.',exact_old_master_sha256=PINS[0][1],exact_old_author_sha256=PINS[0][2],exact_new_master_sha256=PINS[1][1],exact_new_author_sha256=PINS[1][2],actual_native_scene_objects=9914,actual_wood_axes=802,actual_absolute_wood_key_count=31427,actual_exact_wood_key_name_and_vertex_payload_group_sha256=old['wood_keys_sha256'],actual_exact_all_original_wood_actions=True,actual_exact_all_original_leaf_actions_and_owner_bindings=True,actual_exact_all_original_flower_actions_and_owner_bindings=True,actual_exact_all_shared_organ_donor_geometry_material_assignments=True,actual_leaf_actor_count=6128,actual_native_flower_count=2644,actual_capsule_pairs=160,actual_only_inherited_first_dry_crop_runs_zeroed=len(changed),actual_other_green_dry_later_original_action_signatures_equal=True,actual_old_and_new_author_all_unchanged_fields_except_status_master_size_and_sha=True,old_actor_semantic_group_sha256={k:digest_rows(old['records'][k])for k in groups},new_actor_semantic_group_sha256={k:digest_rows(new['records'][k])for k in groups},exact_shared_native_organ_donor_group_sha256={k:digest_rows(v)for k,v in new['donors'].items()},changed_dry_actor_names_sha256=digest_rows({x:x for x in changed}),actual_first_current_crop_dry_live_source_frame_min=min(x['first']for x in new['fruit'].values()if x['dry']),actual_first_current_crop_green_live_source_frame_min=min(x['first']for x in new['fruit'].values()if not x['dry']),same_native_leaf_and_owner_digest_proves_existing_parent_aware_leaf_forecast_source_is_exactly_unchanged=True)
print(json.dumps(res,ensure_ascii=False,indent=2))
