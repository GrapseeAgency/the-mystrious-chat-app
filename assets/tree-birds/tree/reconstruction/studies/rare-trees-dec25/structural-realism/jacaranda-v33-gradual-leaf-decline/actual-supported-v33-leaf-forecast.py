from pathlib import Path
import ast,hashlib,json,struct,math,re,sys,resource,collections,importlib.util
import zstandard as z
import numpy as np
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
base=Path(sys.argv[1]);slug=sys.argv[2]
pins={
 'persian-silk-tree':('v42-supported-emergence-clean-native-source','persian-silk-tree-native-v42-supported-emergence.blend','032dba48367072f39d36aa38fe823fb241e38f541e82c518d517db0cda25bb57','191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8',576),
 'cerrado-jacaranda-study':('v31-supported-emergence-clean-native-source','cerrado-jacaranda-native-v31-supported-emergence.blend','1bcf2534e417d1e4ac2075964548362deed63402fd801a970e63cfb85b8d91eb','f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e',802)}
folder,name,M,A,n=pins[slug];p=base/slug/folder/name;ap=p.with_suffix('.author.json');helper=base/'neutral_factory_ui.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(p)==M and sha(ap)==A and sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
author=json.loads(ap.read_text());W=author['stable_axis_history'];assert len(W)==n
ns={'blocks','dnabytes','sdna','seek_unpack'};sel=[x for x in ast.parse(helper.read_text()).body if isinstance(x,ast.FunctionDef)and x.name in ns];assert len(sel)==4
exec(compile(ast.Module(body=sel,type_ignores=[]),'pinned-pure-sdna','exec'))
raw,_=seek_unpack(p.read_bytes());bs=blocks(raw);T={t['type']:t for t in sdna(dnabytes(raw,bs))};by={b['addr']:b for b in bs if b['addr']}
def val(b,t,k,fmt='<Q',shift=0):return struct.unpack_from(fmt,raw,b['off']+shift+t['fields'][k]['offset'])[0]
def txt(b,t,k,shift=0):
 f=t['fields'][k];o=b['off']+shift+f['offset'];return raw[o:o+f['bytes']].split(b'\0',1)[0].decode('utf-8')
def intfield(b,t,k,shift=0):
 tp=t['fields'][k]['ctype'];return val(b,t,k,{'int':'<i','short':'<h','char':'<b','unsigned int':'<I','ushort':'<H'}[tp],shift)
def seq(first,t,nextkey='*next'):
 s=set()
 while first:
  assert first not in s;s.add(first);b=by[first];yield b;first=val(b,t,nextkey)
ID,OB,ME,MA,AD,AC,FC,CD,CL,NT,ND,SO,NL=(T[k]for k in ('ID','Object','Mesh','Material','AnimData','bAction','FCurve','CustomData','CustomDataLayer','bNodeTree','bNode','bNodeSocket','bNodeLink'))
objs={txt(b,ID,'name[66]')[2:]:b for b in bs if b['index']==OB['index']and b['code']==b'OB\0\0'}
assert slug=='cerrado-jacaranda-study'
# Exact actual supported V3.1 source; current future V3.2 crop not authored yet.
# All actual local leaf source action values are read, not reconstructed from V2.
leafkernel=base/'structural-realism/jacaranda-v33-gradual-leaf-decline/jac_staggered_abscission_kernel.py'
assert sha(leafkernel)=='2a981be16d3152f10e66856811af42697660e37772faec622b1137923c5fbe4b'
spec=importlib.util.spec_from_file_location('exact_staggered_kernel',leafkernel);assert spec and spec.loader
L=importlib.util.module_from_spec(spec);spec.loader.exec_module(L)
BZ=T['BezTriple'];assert BZ['sdna_size']==72 and BZ['fields']['vec[3][3]']['offset']==0 and BZ['fields']['ipo']['offset']==48
F=np.arange(1,841,dtype='f8');phys=np.asarray(author['physical_pose_frames'],dtype='i4');assert len(phys)==55
def action_curves(o):
 ad=by[val(o,OB,'*adt')];act=by[val(ad,AD,'*action')]
 out={}
 for fc in seq(val(act,AC,'curves'),FC):
  x=by[val(fc,FC,'*rna_path')];path=raw[x['off']:x['off']+x['length']].split(b'\0',1)[0].decode()
  if path not in ('scale','rotation_euler','hide_render','hide_viewport'):continue
  n=intfield(fc,FC,'totvert');b=by[val(fc,FC,'*bezt')];assert b['length']==n*72
  ks=np.array([(*struct.unpack_from('<ff',raw,b['off']+j*72+12),int(raw[b['off']+j*72+48]))for j in range(n)],dtype='f8')
  out[path,intfield(fc,FC,'array_index')]=ks
 return out
def cv(c):
 if np.all(c[:,2]==0):return c[np.clip(np.searchsorted(c[:,0],F,side='right')-1,0,len(c)-1),1]
 assert np.all(c[:,2]==1)
 return np.interp(F,c[:,0],c[:,1])
def vis(c):
 h=cv(c['hide_render',0])<.5;assert np.array_equal(h,cv(c['hide_viewport',0])<.5);return h
parent={}
for i,w in enumerate(W):
 c=action_curves(objs[w['native_object']]);a=cv(c['scale',0])if ('scale',0)in c else np.ones(len(F))
 if ('scale',0)in c:assert all(np.array_equal(a,cv(c['scale',j]))for j in (1,2))
 parent[i]=(a,vis(c))
rows=[];oldgates={};oldworld=np.zeros(len(F));newworld=np.zeros(len(F));oldvis=np.zeros(len(F),dtype='i4');newvis=np.zeros(len(F),dtype='i4')
for w in author['leaf_anchor_witnesses']:
 o=objs[w['name']];c=action_curves(o);v=vis(c);g,vg=parent[w['axis']]
 sc=np.column_stack([c['scale',j][:,1]for j in range(3)]).astype('f4')
 rot=np.column_stack([c['rotation_euler',j][:,1]for j in range(3)]).astype('f4')
 assert all(np.array_equal(c[k,j][:,0],phys)and np.all(c[k,j][:,2]==1)for k in ('scale','rotation_euler')for j in range(3))
 assert np.all(c['hide_render',0][:,2]==0)and np.array_equal(c['hide_render',0],c['hide_viewport',0])
 oldgates[w['name']]=c['hide_render',0][:,:2].astype('f4')
 row=dict(name=w['name'],axis=w['axis'],station=w['station'],first=w['first'],dates=phys,scale=sc,rotation=rot);rows.append(row)
 world=np.where(v&vg,np.max(L.interp_dates(phys,sc,F),axis=1)*g,0.);oldworld+=world;oldvis+=world>.06
assert len(rows)==6128
plan=L.windows_plan(rows);extra=changed=retained=0
for row in rows:
 i=row['axis'];g,vg=parent[i];d,sc,rot=L.leaf_trajectory(row,plan[row['name']]);og=oldgates[row['name']]
 ng=np.asarray(L.visibility_points(d,sc,W[i]['born'],og),dtype='f4')
 changed+=int(not np.array_equal(og,ng));extra+=len(d)-len(phys)
 for j,f in enumerate(phys):
  if not any(a<f<b for a,b in L.WINDOWS):
   k=int(np.flatnonzero(d==f)[0]);assert np.array_equal(sc[k],row['scale'][j])and np.array_equal(rot[k],row['rotation'][j]);retained+=1
 gates=ng[np.clip(np.searchsorted(ng[:,0],F,side='right')-1,0,len(ng)-1),1]<.5
 world=np.where(gates&vg,np.max(L.interp_dates(d,sc,F),axis=1)*g,0.);newworld+=world;newvis+=world>.06
out=dict(scope='Actual V3.1 supported parent-aware leaf native-action source preview using exact reviewed V3.3 staggered cohort kernel. Pure forecast only; no native V3.2/V3.3, visual or physical leaf detachment/area claim. V3.2 real crop must reverify unchanged leaf source before actual V3.3.',actual_native_v31_sha256=M,actual_native_author_sha256=A,exact_existing_stagger_kernel_sha256=sha(leafkernel),actual_leaf_actor_count=len(rows),actual_unchanged_outside_scale_rotation_source_knots=retained,additional_sparse_dates=extra,actual_proposed_changed_gate_curves=changed,selected_source_dates=[],decline_windows=[])
for f in (446,451,462,474,486,498,510,534,558,594,666,702,714,726,738,750,762,774,786,798,822):
 out['selected_source_dates'].append([f,round(float(oldworld[f-1]),6),round(float(newworld[f-1]),6),int(oldvis[f-1]),int(newvis[f-1])])
for lo,hi in L.WINDOWS:
 a=oldworld[lo-1:hi];b=newworld[lo-1:hi]
 assert a[0]==b[0]and a[-1]==b[-1]
 d=dict(window=[lo,hi],same_initial_aggregate=float(a[0]),same_dry_endpoint=float(a[-1]),old_peak_single_frame_decline=float(np.max(-np.diff(a))),new_peak_single_frame_decline=float(np.max(-np.diff(b))),new_retained_fraction_23_dates=float(b[23]/b[0]))
 assert d['new_peak_single_frame_decline']<.70*d['old_peak_single_frame_decline'],d
 out['decline_windows'].append(d)
assert .40<newworld[473]/newworld[450]<.85
outside=np.ones(len(F),dtype=bool)
for a,b in L.WINDOWS:outside&=~((F>a)&(F<b))
assert np.array_equal(oldworld[outside],newworld[outside]) and np.array_equal(oldvis[outside],newvis[outside])
print(json.dumps(out,ensure_ascii=False,indent=2),flush=True)
