"""Read-only exact Jac V2 native-action -> reviewed Jac V3 organ-clock preview. No native/save. Predicted V3 source action values only, no actual V3 or full structural precompute produced."""
from pathlib import Path
import ast,hashlib,struct,math,re,json,sys
import zstandard as z
import numpy as np
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==4
P=Path(sys.argv[1]);helper=Path(sys.argv[2]);kernel=Path(sys.argv[3]);author=P.with_suffix('.author.json')
assert sha(kernel)=='3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4'
import importlib.util
spec=importlib.util.spec_from_file_location('actual_reviewed_structural_kernel',kernel);assert spec and spec.loader;K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
MASTER='99de668b649a7b37f149dc301c6acaae73b92b2a52477fc4821f5ce01a94afa7'
AUTHOR='539a4c6aabd79b877c3fb2915fd41cd50673c32e545f7c31eb651651fd06abd3'
assert sha(P)==MASTER and sha(author)==AUTHOR and sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
A=json.loads(author.read_text());assert A['species']=='Jacaranda cuspidifolia Mart.'and 'Provisional' in A['status']
W=A['stable_axis_history'];assert len(W)==802 and A['summary']==dict(owned_wood_axis_count=802,real_compound_leaf_count=6128,native_flowering_cohorts=2644,native_persistent_and_green_fruit_actors=320)
sel=[n for n in ast.parse(helper.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in ('blocks','dnabytes','sdna','seek_unpack')]
assert len(sel)==4;exec(compile(ast.Module(body=sel,type_ignores=[]),'pure-pinned-sdna-helper','exec'))
raw,_=seek_unpack(P.read_bytes());bs=blocks(raw);T={v['type']:v for v in sdna(dnabytes(raw,bs))}
byaddr={b['addr']:b for b in bs if b['addr']}
def val(b,t,f,fmt='<Q'):return struct.unpack_from(fmt,raw,b['off']+t['fields'][f]['offset'])[0]
def name(b,t,field):
 x=t['fields'][field];return bytes(raw[b['off']+x['offset']:b['off']+x['offset']+x['bytes']]).split(b'\0')[0].decode('utf8')
OB,ID,AD,AC,FC,BZ,ME,KK,KB=(T[k]for k in ('Object','ID','AnimData','bAction','FCurve','BezTriple','Mesh','Key','KeyBlock'))
objs={name(b,ID,'name[66]')[2:]:b for b in bs if b['index']==OB['index']and b['code']==b'OB\0\0'}
assert BZ['sdna_size']==72 and BZ['fields']['vec[3][3]']['offset']==0 and BZ['fields']['ipo']['offset']==48
def allcurves(o):
 assert val(o,OB,'*parent')==0
 ad=byaddr[val(o,OB,'*adt')];act=byaddr[val(ad,AD,'*action')];assert val(act,AC,'layer_array_num','<i')==0
 ptr=val(act,AC,'curves');r={}
 while ptr:
  fc=byaddr[ptr];path=byaddr[val(fc,FC,'*rna_path')];s=bytes(raw[path['off']:path['off']+path['length']]).split(b'\0')[0].decode()
  num=val(fc,FC,'totvert','<i');b=byaddr[val(fc,FC,'*bezt')];assert b['length']==num*BZ['sdna_size']
  ks=np.array([(*struct.unpack_from('<ff',raw,b['off']+j*72+12),float(raw[b['off']+j*72+48]))for j in range(num)],dtype='f8')
  r[(s,val(fc,FC,'array_index','<i'))]=ks;ptr=val(fc,FC,'*next')
 return r
F=np.arange(1,841,dtype='f8')
def cv(c,f=F):
 if np.all(c[:,2]==0):return c[np.clip(np.searchsorted(c[:,0],f,side='right')-1,0,len(c)-1),1]
 assert np.all(c[:,2]==1)
 return np.interp(f,c[:,0],c[:,1])
def lerp(x,t):
 r=t*(x.shape[1]-1);j=min(x.shape[1]-2,int(r));return x[:,j]*(1-(r-j))+x[:,j+1]*(r-j)

Fphys=np.asarray(A['physical_pose_frames'],dtype='i4');assert len(Fphys)==55
actual_old_wood={}
for i,w in enumerate(W):
 o=objs[w['native_object']];c=allcurves(o);vis=cv(c['hide_render',0])<.5
 assert np.array_equal(vis,F>=w['born']);actual_old_wood[i]=vis
prepared={};order={};kinds={}
for kind,key in [('leaf','leaf_anchor_witnesses'),('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
 for ordinal,w in enumerate(A[key]):
  o=objs[w['name']];c=allcurves(o)
  ss=[c['scale',i]for i in range(3)]
  assert all(np.array_equal(x[:,0],Fphys)and np.all(x[:,2]==1)for x in ss)
  loc=[c['location',i]for i in range(3)]
  assert all(np.array_equal(x[:,0],Fphys)and np.all(x[:,2]==1)for x in loc)
  old=np.column_stack([x[:,1]for x in ss])
  if ('hide_render',0)in c:visible=cv(c['hide_render',0],Fphys)<.5
  else:
   assert val(o,OB,'restrictflag','<h')==0
   visible=np.ones(len(Fphys),dtype=bool)
  new=K.organ_scales(kind,False,Fphys,old,visible,int(w.get('first',W[w['axis']]['born'])),ordinal)
  assert np.isfinite(new).all()and np.min(new)>=0.
  prepared[w['name']]=(kind,w,new,old,visible)
  kinds[kind]=kinds.get(kind,0)+1
assert kinds==dict(leaf=6128,flower=2644,fruit=320)
pairs={}
for w in A['fruit_anchor_witnesses']:
 q=pairs.setdefault((w['axis'],round(w['station'],8)),{});assert bool(w['dry']) not in q;q[bool(w['dry'])]=w['name']
paired=0
for pair in pairs.values():
 if set(pair)!={False,True}:continue
 g=prepared[pair[False]][2];d=prepared[pair[True]][2]
 peak_g=max(.001,float(np.max(g)));peak_d=max(.001,float(np.max(d)))
 total=np.max(g,axis=1)/peak_g+np.max(d,axis=1)/peak_d;factor=np.maximum(1.,total)
 g[:]/=factor[:,None];d[:]/=factor[:,None];paired+=1
dates=(30,175,338,380,425,446,451,474,510,534,558,594,666,738,774,822,840)
witness={f:{k:dict(active_any=0,active_gt_06=0,aggregate_scale=0.,unsupported_nonzero=0)for k in kinds}for f in dates}
premature={k:dict(actors=0,frames=0,max_scale=0.)for k in kinds};hcount={k:0 for k in kinds}
earliest={k:841 for k in kinds}
for name,(kind,w,new,old,oldvisible)in prepared.items():
 live=np.max(new,axis=1)>0;on=live|np.r_[live[1:],False]
 transitions=[(int(Fphys[0]),not bool(on[0]))]+[(int(Fphys[i]),not bool(on[i]))for i in range(1,len(Fphys))if on[i]!=on[i-1]]
 for i in range(1,len(Fphys)):
  if on[i]!=on[i-1]:assert np.max(new[i])==0. or(not live[i-1]and not on[i-1])
 hcount[kind]+=len(transitions)
 t=np.asarray(transitions,dtype='f8')
 active_vis=t[np.clip(np.searchsorted(t[:,0],F,side='right')-1,0,len(t)-1),1]<.5
 # Actual authored native action data written as f32 in structural author.
 new=new.astype('f4')
 s=np.max(np.column_stack([np.interp(F,Fphys,new[:,j])for j in range(3)]),axis=1)
 active=active_vis&(s>0.)
 if np.any(active):earliest[kind]=min(earliest[kind],int(np.flatnonzero(active)[0]+1))
 bad=active&~actual_old_wood[w['axis']]
 if np.any(bad):
  q=premature[kind];q['actors']+=1;q['frames']+=int(np.count_nonzero(bad));q['max_scale']=max(q['max_scale'],float(s[bad].max()))
 for f in dates:
  q=witness[f][kind];i=f-1
  q['active_any']+=int(active[i]);q['active_gt_06']+=int(active[i]and s[i]>.06);q['aggregate_scale']+=float(s[i])if active[i]else 0.
  q['unsupported_nonzero']+=int(bad[i])
for q in witness.values():
 for x in q.values():x['aggregate_scale']=round(x['aggregate_scale'],6)
print(json.dumps(dict(scope='Read-only prediction from exact native V2 action input plus reviewed V3 organ_scales, fruit pair normalization and visibility hinge source. V3 native actor actions not saved/reopened. Structural wood visibility remains old actual source; therefore exposed ownership faults require future correction. Provisional Jacaranda cuspidifolia reference only.',prior_native_master_sha256=MASTER,prior_author_sha256=AUTHOR,actual_native_kernel_sha256=sha(kernel),actual_organ_count=kinds,paired_existing_legume_or_woody_capsule_sites=paired,all_actual_organ_native_action_dates=len(Fphys),predicted_actual_float32_visibility_hinge_counts=hcount,predicted_first_nonzero_native_dates=earliest,predicted_premature_visible_nonzero_organ_on_original_hidden_wood=premature,actual_source_date_predicted_v3_phenology=witness),ensure_ascii=False,indent=2))
assert sha(P)==MASTER and sha(author)==AUTHOR
