"""One narrow read-only actual native donor/flower action extraction.
Read/decompress exact existing source once, then extract only six actual
shared flower donor mesh surfaces and real flower/owner scale+gate source
keys. Verify actual earlier native donor coordinate hashes, preserve all
native IDs and old materials. No Blender, existing-source mutation or
whole scene render. Outputs are additive readable data only.
"""
from pathlib import Path
import hashlib,json,sys,ast,struct,resource,collections,math,re
import numpy as np
import zstandard as z
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
assert len(sys.argv)==4
base=Path(sys.argv[1]);slug=sys.argv[2];out=Path(sys.argv[3]);assert slug in ('jac','silk')
def sha(p):
 assert p.is_file()and not p.is_symlink()
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def hs(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
pins={
 'jac':dict(path='cerrado-jacaranda-study/v33-supported-gradual-decline-efficient-clean-native-source/cerrado-jacaranda-native-v33-supported-gradual-decline-efficient.blend',M='78b422c538f52d7237bd308cad5acda455b692a526fca1fc025a83ae20599369',A='cd026dba5f98526952739596fe51a24d4b3b91f0961d88b503ace3e9fc74b51f',stock='e11b78772eca8fa5cf9123976f39f13835081a813890284ad5b38026d1beb03e',pairs='06e88f39bb830304204b28778dec1de08453fbe81107af5e4150bc7c574439b5',n=2644,axes=802),
 'silk':dict(path='persian-silk-tree/v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.blend',M='032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57',A='191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',stock='2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3',pairs='4a8ec2ae027e58acad26c3f85a34dd024f7e57ddb077d7d35ba78745a1bcbf60',n=1290,axes=576)}
b=pins[slug];p=base/b['path'];ap=p.with_suffix('.author.json');assert sha(ap)==b['A']
stock=p.parent/('independent-stock-v33-leaf-wood-attempt1/native-v33-leaf-wood-reopen.json'if slug=='jac'else'independent-stock-v42-season-attempt1/native-v42-season-reopen.json');assert sha(stock)==b['stock']
prior=base/'structural-realism/actual-mature-organ-wood-seat-study/actual-mature-terminal-donor-support-attempt1'/(slug+'-actual-mature-terminal-donor-support.json');assert sha(prior)==b['pairs']
old=json.loads(prior.read_text());assert old['source_master_sha256']==b['M'];orig=old['actual_native_rooted_leaf_flower_donor_rows']
helper=base/'neutral_factory_ui.py';assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
sel=[x for x in ast.parse(helper.read_text()).body if isinstance(x,ast.FunctionDef)and x.name in ('blocks','dnabytes','sdna','seek_unpack')];assert len(sel)==4
exec(compile(ast.Module(body=sel,type_ignores=[]),'pinned-actual-source-sdna','exec'))
f=p.read_bytes();assert hashlib.sha256(f).hexdigest()==b['M'];print('Actual source bytes exact, one unpack only',slug,flush=True,file=sys.stderr)
raw,_=seek_unpack(f);del f
bs=blocks(raw);T={t['type']:t for t in sdna(dnabytes(raw,bs))};by={q['addr']:q for q in bs if q['addr']}
ID,O,ME,MA,AD,AC,FC,CD,CL=(T[k]for k in ('ID','Object','Mesh','Material','AnimData','bAction','FCurve','CustomData','CustomDataLayer'))
def val(b,t,k,fmt='<Q',shift=0):return struct.unpack_from(fmt,raw,b['off']+shift+t['fields'][k]['offset'])[0]
def txt(b,t,k,shift=0):
 x=t['fields'][k];o=b['off']+shift+x['offset'];return raw[o:o+x['bytes']].split(b'\0',1)[0].decode('utf-8')
def iv(b,t,k,shift=0):
 v=t['fields'][k]['ctype'];return val(b,t,k,{'int':'<i','short':'<h','char':'<b','unsigned int':'<I','ushort':'<H','uchar':'<B'}[v],shift)
def seq(first,t,nextkey='*next'):
 seen=set()
 while first:
  assert first not in seen;seen.add(first);b=by[first];yield b;first=val(b,t,nextkey)
def layer(m,dom,name,kind,dt,n):
 off=ME['fields'][dom]['offset'];lb=by[val(m,CD,'*layers',shift=off)]
 for j in range(iv(m,CD,'totlayer',off)):
  k=j*CL['sdna_size']
  if txt(lb,CL,'name[68]',k)!=name:continue
  assert iv(lb,CL,'type',k)==kind;b=by[val(lb,CL,'*data',shift=k)]
  assert b['length']==(n*np.dtype(dt).itemsize+3)//4*4
  return np.frombuffer(raw,dtype=dt,count=n,offset=b['off']).copy()
 raise AssertionError((name,dom))
objs={txt(q,ID,'name[66]')[2:]:q for q in bs if q['index']==O['index']and q['code']==b'OB\0\0'}
ma={txt(q,ID,'name[66]')[2:]:q for q in bs if q['index']==ME['index']and q['code']==b'ME\0\0'}
author=json.loads(ap.read_text());W=author['stable_axis_history'];flowers=author['flower_anchor_witnesses'];assert len(W)==b['axes']and len(flowers)==b['n']
assert out.parent.is_dir()and not out.exists()and not out.is_symlink();out.mkdir(mode=0o700)
def write(path,data):
 with path.open('x',encoding='utf-8')as f:json.dump(data,f,ensure_ascii=False,separators=(',',':'))
donors={};donor_files=[]
for v in range(6):
 name='Actual flowering anatomy variant '+str(v);m=ma[name];assert not val(m,ME,'*key')
 nv,ne,nf,nl=[iv(m,ME,k)for k in ('totvert','totedge','totpoly','totloop')]
 V=layer(m,'vdata','position',48,'<f4',nv*3).reshape(-1,3);E=layer(m,'edata','.edge_verts',46,'<i4',ne*2).reshape(-1,2)
 L=layer(m,'ldata','.corner_vert',11,'<i4',nl);M=layer(m,'pdata','material_index',11,'<i4',nf);db=by[val(m,ME,'*poly_offset_indices')];assert db['length']==4*(nf+1)
 F=np.frombuffer(raw,dtype='<i4',count=nf+1,offset=db['off']).copy()
 assert hd(V)==orig[name]['actual_mesh_vertex_sha256'] and np.array_equal(V[:6],np.asarray(orig[name]['actual_root_ring_xyz_m'],dtype='f4'))
 # Actual existing donor materials, not new species colors.
 mb=by[val(m,ME,'**mat')];names=[txt(by[struct.unpack_from('<Q',raw,mb['off']+8*j)[0]],ID,'name[66]')[2:]for j in range(iv(m,ME,'totcol'))]
 q=dict(scope='Exact extracted existing original native flower donor body, no new geometry. Prior actual native donor position and basal ring bytes matched.',species_slug=slug,source_master_sha256=b['M'],source_author_sha256=b['A'],variant=v,native_mesh_name=name,actual_native_source_position_sha256=hd(V),actual_native_edge_vertices_sha256=hd(E),actual_native_corner_sha256=hd(L),actual_native_face_offsets_sha256=hd(F),actual_native_face_material_sha256=hd(M),actual_native_material_slots=names,actual_vertices_xyz_float32_m=V.tolist(),actual_native_edge_vertices=E.tolist(),actual_native_corner_vertices=L.tolist(),actual_native_face_offsets=F.tolist(),actual_native_face_material_index=M.tolist())
 f=out/('donor-%02d.json'%v);write(f,q);donors[name]=v;donor_files.append(dict(variant=v,path=f.name,sha256=sha(f),bytes=f.stat().st_size,actual_native_source_position_sha256=hd(V)))
 print('Exact native flower donor extracted',slug,v,hd(V),flush=True,file=sys.stderr)
def curves(o):
 ac=by[val(by[val(o,O,'*adt')],AD,'*action')];out={};all=[]
 for fc in seq(val(ac,AC,'curves'),FC):
  b=by[val(fc,FC,'*rna_path')];p=raw[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode();j=iv(fc,FC,'array_index');n=iv(fc,FC,'totvert');b=by[val(fc,FC,'*bezt')];assert b['length']==72*n
  xy=np.ndarray((n,2),dtype='<f4',buffer=raw,offset=b['off']+12,strides=(72,4)).copy();ipo=np.ndarray((n,),dtype='u1',buffer=raw,offset=b['off']+48,strides=(72,)).copy()
  assert np.all(np.diff(xy[:,0])>0)
  all.append([p,j,n,hd(xy),hd(ipo)])
  if p in ('scale','hide_render','hide_viewport'):
   assert np.all(ipo==(1 if p=='scale' else 0));out[p,j]=xy
 return out,hs(sorted(all))
parents={}
for w in W:
 o=objs[w['native_object']];c,d=curves(o);g=[c.get(('scale',j),np.array([[1.,1.]],dtype='f4')).tolist()for j in range(3)]
 assert g[0]==g[1]==g[2]and np.array_equal(c['hide_render',0],c['hide_viewport',0])
 parents[str(w['id'])]=dict(axis=w['id'],native_actor=w['native_object'],actual_native_owner_action_source_sha256=d,actual_shared_uniform_owner_scale_keys=g[0],actual_owner_hide_constant_keys=c['hide_render',0].tolist())
pf=out/'actual-owner-visibility-scale-source.json';write(pf,dict(source_master_sha256=b['M'],source_author_sha256=b['A'],actual_source_owners=parents))
print('Native flower parents extracted',len(parents),flush=True,file=sys.stderr)
rows=[];members=[];cnt=collections.Counter()
for i,w in enumerate(flowers):
 o=objs[w['name']];assert val(o,O,'*parent')==objs[W[w['axis']]['native_object']]['addr'];m=by[val(o,O,'*data')];n=txt(m,ID,'name[66]')[2:];assert n in donors;v=donors[n];c,d=curves(o)
 assert np.array_equal(c['hide_render',0],c['hide_viewport',0]);cnt[v]+=1
 rows.append(dict(actor_ordinal=i,actor=w['name'],axis=w['axis'],material_station=w['station'],variant=v,native_donor_name=n,actual_native_old_actor_action_sha256=d,actual_owner_action_source_sha256=parents[str(w['axis'])]['actual_native_owner_action_source_sha256'],actual_existing_native_scale_xyz_keys=[c['scale',j].tolist()for j in range(3)],actual_existing_native_visibility_gate_constant_keys=c['hide_render',0].tolist()))
 if len(rows)==512 or i==len(flowers)-1:
  lo=i-len(rows)+1;f=out/('flower-actors-%04d-%04d.json'%(lo,i))
  write(f,dict(scope='Exact prior actual flower actor/source owner scale and original visibility curves, no actor transforms or source changes',source_master_sha256=b['M'],source_author_sha256=b['A'],exact_native_owner_source_sha256=sha(pf),actual_existing_actor_ordinals=[lo,i],actual_existing_native_flower_actor_rows=rows))
  members.append(dict(range=[lo,i],path=f.name,sha256=sha(f),bytes=f.stat().st_size));rows=[]
  print('Exact native flower actor chunk',slug,lo,i,flush=True,file=sys.stderr)
assert sum(cnt.values())==b['n']
q=dict(scope='One verified read-only original native source donor and flower/owner scale/gate inputs; prior actual donor position and basal ring hashes exact. Additive source data only. Native source remains untouched.',species_slug=slug,source_master_sha256=b['M'],source_author_sha256=b['A'],exact_source_stock_receipt_sha256=b['stock'],exact_prior_actual_source_donor_position_witness_sha256=sha(prior),actual_six_original_native_donors=donor_files,actual_native_owner_source_path=pf.name,actual_native_owner_source_sha256=sha(pf),actual_native_existing_flower_actor_count=b['n'],actual_native_flower_actors_by_variant=dict(cnt),actual_native_flower_actor_readable_members=members,actual_source_original_geometry_unchanged=True)
rp=out/'actual-native-flower-donor-and-actor-inputs-receipt.json';write(rp,q);print('Exact native source flowering input extraction complete',slug,sha(rp),flush=True)
