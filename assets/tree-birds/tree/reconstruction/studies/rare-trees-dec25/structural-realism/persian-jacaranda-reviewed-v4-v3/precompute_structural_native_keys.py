"""Offline exact prior Blender KeyBlock readback and corrected-ring precompute.
No Blender, no native launch, no source write. One new output array archive + receipt only.
"""
from pathlib import Path
import ast,hashlib,struct,math,re,json,time,gc,sys
import zstandard as z
import numpy as np
import living_structural_axes as K
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def h(b):return hashlib.sha256(b).hexdigest()
assert sha(Path(__file__).with_name('living_structural_axes.py'))=='3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4'
PIN={
 'persian-silk-tree':('846b6d42d5de0778e64668da617f6cc09e4498b41cd52569b291b74d638e3dd3','cdfaf6f0f9ad16931fbb8b7934738618f596e28d642c6d51a2ea48b3c2204583',576,22731),
 'cerrado-jacaranda-study':('99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7','539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3',802,31427)
}
assert len(sys.argv)==5 and sys.argv[1]in PIN
slug=sys.argv[1];parent=Path(sys.argv[2]);helper=Path(sys.argv[3]);out=Path(sys.argv[4])
assert not out.exists()and out.parent.is_dir()
assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
defs=[v for v in ast.parse(helper.read_text()).body if isinstance(v,ast.FunctionDef)and v.name in ('blocks','dnabytes','sdna','seek_unpack')]
assert len(defs)==4
exec(compile(ast.Module(body=defs,type_ignores=[]),'pure-pinned-sdna-helper','exec'),globals())
def extract(p,expected,ap_expected):
 a=p.with_suffix('.author.json')
 assert hashlib.sha256(p.read_bytes()).hexdigest()==expected and hashlib.sha256(a.read_bytes()).hexdigest()==ap_expected
 A=json.loads(a.read_text());raw,ch=seek_unpack(p.read_bytes());bs=blocks(raw);T={v['type']:v for v in sdna(dnabytes(raw,bs))}
 byaddr={b['addr']:b for b in bs if b['addr']};ID,OB,ME,KK,KB=(T[t]for t in ('ID','Object','Mesh','Key','KeyBlock'))
 def val(b,t,field,fmt):return struct.unpack_from(fmt,raw,b['off']+t['fields'][field]['offset'])[0]
 def nm(b,t,field):x=t['fields'][field];return bytes(raw[b['off']+x['offset']:b['off']+x['offset']+x['bytes']]).split(b'\0')[0].decode('utf-8')
 objs={nm(b,ID,'name[66]')[2:]:b for b in bs if b['index']==OB['index']and b['code']==b'OB\0\0'}
 nodes={};oldkeys={};count=0
 for w in A['stable_axis_history']:
  i=w['id'];dep=0 if w['parent']is None else nodes[w['parent']]['depth']+1
  n=13 if dep<=2 else 9;k=11 if dep<=1 else 7
  nodes[i]=dict(id=i,parent=w['parent'],parent_station=w['parent_station'],born=w['born'],root='root toe' in w['native_object'],depth=dep)
  o=objs[w['native_object']];m=byaddr[val(o,OB,'*data','<Q')];key=byaddr[val(m,ME,'*key','<Q')]
  ptr=struct.unpack_from('<Q',raw,key['off']+KK['fields']['block']['offset'])[0];total=val(key,KK,'totkey','<i');assert val(key,KK,'elemsize','<i')==12 and val(key,KK,'type','<b')==0
  fs=[];poses=[]
  for j in range(total):
   kb=byaddr[ptr];count_v=val(kb,KB,'totelem','<i');d=byaddr[val(kb,KB,'*data','<Q')]
   assert count_v==n*k and d['length']==count_v*12 and d['code']==b'DATA'
   label=nm(kb,KB,'name[64]');f=1 if j==0 else int(label.rsplit(' ',1)[-1])
   assert (label=='Persistent topology • seed frame'if j==0 else label.startswith('Native continuity | '))and val(kb,KB,'type','<h')==0
   fs.append(f);poses.append(np.frombuffer(raw,dtype='<f4',count=3*count_v,offset=d['off']).reshape(n,k,3).copy())
   ptr=val(kb,KB,'*next','<Q')
  assert ptr==0 and len(fs)==total
  oldkeys[i]=(np.array(fs,dtype='i4'),np.asarray(poses,dtype='f4'));count+=total
 return A,nodes,oldkeys,count

def verify_geometry(nodes,old,new,silk):
 F=[1,30,175,380,451,534 if silk else 510,738 if silk else 774,822]
 metrics={};root_exposed=0;root_buried=0;max_gap=0.;major=0.;ratio=0.
 for f in F:
  a=K.sample(new[0],f);o=K.sample(old[0],f);rr=K.radii(a);r0=K.radii(o)
  d=dict(base_rms_diameter_mm=2000*float(rr[0]),prior_base_rms_diameter_mm=2000*float(r0[0]),foot_z_m=float(K.centers(a)[0,2]),tip_z_m=float(K.centers(a)[-1,2]),max_parent_surface_gap_m=0.,active_axes=0)
  assert np.linalg.norm(K.centers(a)[-1]-K.centers(o)[-1])<2.e-5
  for i,n in nodes.items():
   if i==0 or f<n['born']:continue
   x=K.sample(new[i],f);c=K.centers(x);al=K.arc(c)[1]
   if al<.001:continue
   q=K.sample(new[n['parent']],f);s,pr,_=K.seat(q,0 if n['root']else n['parent_station']);gap=max(0.,float(np.linalg.norm(c[0]-s))-pr)
   max_gap=max(max_gap,gap);d['max_parent_surface_gap_m']=max(d['max_parent_surface_gap_m'],gap);d['active_axes']+=1
   ratio=max(ratio,float(K.radii(x)[0])/max(1.e-7,pr))
   if n['depth']==1 and not n['root']and f>=451:major=max(major,float(np.max(np.linalg.norm(c-K.centers(K.sample(old[i],f)),axis=1))))
   if n['root']and f==(534 if silk else 510):
    tops=x[:,:,2].max(axis=1);ground=np.array([K.ground_z(z[0],z[1])for z in c])
    root_exposed+=int(np.max(tops[2:-3]-ground[2:-3])>.002);root_buried+=int(tops[-1]<ground[-1]-.006)
  metrics[str(f)]=d
 adult=str(534 if silk else 510)
 assert metrics['30']['base_rms_diameter_mm']<18 and metrics['175']['base_rms_diameter_mm']>metrics['30']['base_rms_diameter_mm']
 assert metrics[adult]['base_rms_diameter_mm']>1.18*metrics[adult]['prior_base_rms_diameter_mm']
 assert metrics[adult]['foot_z_m']<-.015 and root_exposed>=4 and root_buried>=5 and max_gap<.035 and major<.65
 return dict(actual_stored_key_geometry_date_witnesses=metrics,root_middle_exposed=root_exposed,root_distal_buried=root_buried,maximum_parent_surface_gap_m=max_gap,maximum_primary_center_displacement_m=major,maximum_child_to_parent_rms_radius_ratio=ratio)
began=time.time();master_sha,author_sha,axis_count,key_count=PIN[slug]
A,nodes,old,count=extract(parent,master_sha,author_sha);gc.collect()
assert len(nodes)==axis_count and count==key_count and sum(n['root']for n in nodes.values())==6
print('EXACT PRIOR NATIVE KEY PAYLOAD',slug,axis_count,count,flush=True)
new,actual_count=K.correct_tree(nodes,old,slug=='persian-silk-tree');assert actual_count==count
proof=verify_geometry(nodes,old,new,slug=='persian-silk-tree')
print('ACTUAL FULL STORED-KEY GEOMETRY GATES',json.dumps(proof,ensure_ascii=False),flush=True)
rows=[];arrays={}
for i in sorted(nodes):
 oldF,oldV=old[i];F,V=new[i];assert np.array_equal(oldF,F)and oldV.shape==V.shape and np.isfinite(V).all()
 F=np.asarray(F,dtype='<i4');oldV=np.asarray(oldV,dtype='<f4');V=np.asarray(V,dtype='<f4')
 key='axis_%04d'%i;arrays[key+'_dates']=F;arrays[key+'_rings']=V
 rows.append(dict(axis=i,native_object=A['stable_axis_history'][i]['native_object'],frames=F.tolist(),shape=list(V.shape),date_bytes_sha256=h(F.tobytes()),exact_old_coordinate_bytes_sha256=h(oldV.tobytes()),corrected_coordinate_bytes_sha256=h(V.tobytes()),parent=nodes[i]['parent'],station=nodes[i]['parent_station']))
out.mkdir(mode=0o700);archive=out/'corrected-native-ring-arrays.npz'
with archive.open('xb')as f:np.savez(f,**arrays)
with np.load(archive,allow_pickle=False)as x:
 assert set(x.files)==set(arrays)
 for n,v in arrays.items():assert np.array_equal(x[n],v)
receipt=dict(scope='Source-only exact prior compressed native Blender actual KeyBlock arrays. All existing key block identities/order/topology retained and corrected in pure offline precompute. Independent native author must verify original native key array bytes and use exact corrected arrays; this is not a saved native scene, rendered image or photographic realism claim.',slug=slug,source_master_sha256=master_sha,source_author_sha256=author_sha,source_kernel_sha256=sha(Path(__file__).with_name('living_structural_axes.py')),precompute_script_sha256=sha(Path(__file__)),array_archive_filename=archive.name,array_archive_sha256=sha(archive),array_archive_bytes=archive.stat().st_size,original_axes=axis_count,original_stored_key_blocks=count,key_space_geometry_checks=proof,axes=rows)
r=out/'structural-precompute-receipt.json'
with r.open('x')as f:f.write(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
assert sha(parent)==master_sha
print('EXACT OFFLINE PRECOMPUTE SEALED',slug,archive.stat().st_size,sha(archive),sha(r),'elapsed_s',round(time.time()-began,2),flush=True)
