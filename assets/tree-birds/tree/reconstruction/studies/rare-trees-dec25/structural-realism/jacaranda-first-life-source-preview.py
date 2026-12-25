"""Read-only actual V2-to-reviewed-V3 first reproductive life capsule preview. No native/save. Distinguishes older unshown prior crop from this actual timeline. V3.1 real source still required."""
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
for kind,key in [('flower','flower_anchor_witnesses'),('fruit','fruit_anchor_witnesses')]:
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
assert kinds==dict(flower=2644,fruit=320)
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

def integer_max(a):
 q=a.astype('f4')
 return np.max(np.column_stack([np.interp(F,Fphys,q[:,j])for j in range(3)]),axis=1)
def first_positive(s,threshold=0.):
 q=np.flatnonzero(s>threshold);return int(F[q[0]])if len(q)else None
def positive_runs(s):
 b=np.max(s,axis=1)>0;inds=np.flatnonzero(b)
 if not len(inds):return []
 cuts=np.r_[0,np.flatnonzero(np.diff(inds)>1)+1,len(inds)]
 return [(int(inds[a]),int(inds[c-1]))for a,c in zip(cuts[:-1],cuts[1:])]
floral={}
for kind,w,new,*_ in prepared.values():
 if kind!='flower':continue
 f=first_positive(integer_max(new),.06)
 if f is not None:floral.setdefault(w['axis'],[]).append(f)
rows=[];old_crop_count=0;old_crop_frames=0;old_crop_max=0.;old_crop_before_green_end=0.;unproven_direct=[];bad_green=[]
for (i,station),pair in sorted(pairs.items()):
 assert set(pair)=={False,True}
 gn,dn=pair[False],pair[True];g=prepared[gn][2].astype('f4');d=prepared[dn][2].astype('f4')
 gd=integer_max(g);dd=integer_max(d);gf=first_positive(gd);assert gf is not None
 dr=positive_runs(d);assert dr
 onset=first_positive(dd);assert onset is not None
 direct=min(floral[i])if i in floral else None
 ancestor=i
 while ancestor not in floral and W[ancestor]['parent']is not None:ancestor=W[ancestor]['parent']
 assert ancestor in floral
 upstream=min(floral[ancestor]);kind='direct bearing axis'if direct is not None else 'closest bearing ancestor only'
 if direct is None:unproven_direct.append(dict(capsule_axis=i,ancestor_flowering_axis=ancestor,station=station))
 if gf<=upstream:bad_green.append(dict(axis=i,green_first=gf,floral_opening_first=upstream))
 d2=d.copy();removed=[]
 if onset<gf:
  # The source labels the early first-run dry actors as retained older
  # capsules. The depicted seed-to-first-adult life has no proven old fruit crop.
  # Require an actual zero-separated later capsule run before gating only
  # the original first run; do not rewrite the genuine after-bloom crop.
  assert len(dr)>=2,(i,dr)
  a,b=dr[0];nxt=dr[1][0];assert b+1<nxt
  assert np.max(d[b+1:nxt])==0.
  assert int(Fphys[b])<gf and int(Fphys[nxt])>gf
  d2[a:b+1]=0.;removed=[int(Fphys[a]),int(Fphys[b])]
  old_crop_count+=1
  old_crop_frames+=int(np.count_nonzero((dd>0.)&(F<gf)))
  old_crop_max=max(old_crop_max,float(np.max(dd[F<gf])))
  old_crop_before_green_end=max(old_crop_before_green_end,float(F[np.flatnonzero((dd>0.)&(F<gf))[-1]]))
  assert np.array_equal(d2[nxt:],d[nxt:])
 assert first_positive(integer_max(d2))>=gf,(i,gf,first_positive(integer_max(d2)))
 # Build exact source hide gate from actual candidate local scale. At each
 # transition geometry is zero; no hiding a finite dry fruit to fake timing.
 live=np.max(d2,axis=1)>0.;on=live|np.r_[live[1:],False]
 for j in range(1,len(on)):
  if on[j]!=on[j-1]:assert np.max(d2[j])==0. or(not live[j-1]and not on[j-1])
 rows.append(dict(axis=i,station=station,green_actor=gn,dry_actor=dn,old_first_dry_nonzero_frame=onset,actual_green_first_nonzero_frame=gf,source_predicted_supported_flower_meaningful_first_frame=upstream,flowering_axis=ancestor,floral_basis=kind,old_dry_source_run_keys=removed,candidate_first_dry_nonzero_frame=first_positive(integer_max(d2))))
assert len(rows)==160
report=dict(scope='Read-only source prediction using exact Jac V2 native actor actions plus reviewed V3 organ-scale/capsule pair source only. Proposed first displayed crop gate; actual V3/V3.1 native actions and attachment, visual reproductive continuity and pollination not verified. Provisional Jacaranda cuspidifolia reference interpretation only.',
 exact_v2_master_sha256=MASTER,exact_v2_author_sha256=AUTHOR,exact_structural_kernel_sha256=sha(kernel),actual_capsule_pairs=160,
 candidate_prior_unshown_crop_dry_actors=old_crop_count,candidate_prior_unshown_dry_actor_integer_frames=old_crop_frames,max_existing_pre_green_dry_scale=old_crop_max,last_existing_pre_green_dry_frame=old_crop_before_green_end,
 same_axis_real_flower_actor_support_count=160-len(unproven_direct),ancestor_only_real_flower_basis=unproven_direct,green_before_meaningful_flower_or_equal=bad_green,
 first_green_dates=[min(x['actual_green_first_nonzero_frame']for x in rows),max(x['actual_green_first_nonzero_frame']for x in rows)],
 original_prior_dry_first_dates=[min(x['old_first_dry_nonzero_frame']for x in rows),max(x['old_first_dry_nonzero_frame']for x in rows)],
 candidate_first_dry_dates=[min(x['candidate_first_dry_nonzero_frame']for x in rows),max(x['candidate_first_dry_nonzero_frame']for x in rows)],
 all_later_dry_runs_exact_retained=True,all_current_green_capsule_scales_untouched=True,source_pair_rows=rows)
# Keep output full exact pure payload; caller may derive a compact witness.
print(json.dumps(report,ensure_ascii=False,indent=2))
assert sha(P)==MASTER and sha(author)==AUTHOR
