"""Read-only actual V2 to reviewed V3 source prediction of staggered Jac dry leaf decline. No native/save. Future actual supported Jac source must be read and recalculated independently."""
from pathlib import Path
import ast,hashlib,struct,math,re,json,sys
import zstandard as z
import numpy as np
def sha(p):
 with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert len(sys.argv)==5
P=Path(sys.argv[1]);helper=Path(sys.argv[2]);kernel=Path(sys.argv[3]);author=P.with_suffix('.author.json')
assert sha(kernel)=='3912406d2b2e5060c4e4bcabcfcb1d62c250b9c3e0981550eadf49f021a8c2c4'
import importlib.util
spec=importlib.util.spec_from_file_location('actual_reviewed_structural_kernel',kernel);assert spec and spec.loader;K=importlib.util.module_from_spec(spec);spec.loader.exec_module(K)
leafkernel=Path(sys.argv[4]);assert sha(leafkernel)=='2a981be16d3152f10e66856811af42697660e37772faec622b1137923c5fbe4b'
spec2=importlib.util.spec_from_file_location('actual_staggered_leaf_kernel',leafkernel);assert spec2 and spec2.loader;L=importlib.util.module_from_spec(spec2);spec2.loader.exec_module(L)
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

rows=[];oldgates={};oldtotal=np.zeros(len(F));newtotal=np.zeros(len(F));oldvis=np.zeros(len(F),dtype='i4');newvis=np.zeros(len(F),dtype='i4')
for ordinal,w in enumerate(A['leaf_anchor_witnesses']):
 o=objs[w['name']];c=allcurves(o)
 ss=[c['scale',i]for i in range(3)];rr=[c['rotation_euler',i]for i in range(3)]
 assert all(np.array_equal(x[:,0],Fphys)and np.all(x[:,2]==1)for x in ss+rr)
 old=np.column_stack([x[:,1]for x in ss]);rot=np.column_stack([x[:,1]for x in rr])
 if ('hide_render',0)in c:vis=cv(c['hide_render',0],Fphys)<.5
 else:assert val(o,OB,'restrictflag','<h')==0;vis=np.ones(len(Fphys),dtype=bool)
 sc=K.organ_scales('leaf',False,Fphys,old,vis,int(w['first']),ordinal).astype('f4')
 if int(w['first'])<75:
  growth=K.ramp(Fphys,int(w['first'])-1,int(w['first'])+30)
  fade=1-K.ramp(Fphys,110,175);sign=-1. if ordinal%2 else 1.
  rot[:,0]+=fade*(.31*(1-growth)+.12)*sign;rot[:,1]+=fade*.15*(1-growth)*math.sin(ordinal*1.618)
 rot=rot.astype('f4')
 row=dict(name=w['name'],axis=w['axis'],station=w['station'],first=w['first'],dates=Fphys,scale=sc,rotation=rot);rows.append(row)
 live=np.max(sc,axis=1)>0.;on=live|np.r_[live[1:],False]
 oldgate=np.asarray([(int(Fphys[0]),float(not on[0]))]+[(int(Fphys[j]),float(not on[j]))for j in range(1,len(Fphys))if on[j]!=on[j-1]],dtype='f4')
 oldgates[row['name']]=oldgate
 oldscale=np.max(L.interp_dates(Fphys,sc,F),axis=1);oldtotal+=oldscale;oldvis+=(oldscale>.06)
assert len(rows)==6128
plan=L.windows_plan(rows);extra=0;gate_changes=0;original_arrays_retained_outside=0
for row in rows:
 d,sc,rot=L.leaf_trajectory(row,plan[row['name']])
 expected=oldgates[row['name']]
 new_gate=L.visibility_points(d,sc,W[row['axis']]['born'],expected)
 gate_changes+=int(not np.array_equal(np.asarray(new_gate,dtype='f4'),expected))
 extra+=len(d)-len(row['dates'])
 for j,f in enumerate(row['dates']):
  if not any(lo<f<hi for lo,hi in L.WINDOWS):
   k=int(np.flatnonzero(d==f)[0]);assert np.array_equal(sc[k],row['scale'][j])and np.array_equal(rot[k],row['rotation'][j]);original_arrays_retained_outside+=1
 newscale=np.max(L.interp_dates(d,sc,F),axis=1);newtotal+=newscale;newvis+=(newscale>.06)
report={'scope':'Pure read-only exact V2 source native action input through reviewed V3 local leaf scale algorithm and candidate staggered dry-season abscission. No actual new V3/V3.1/V3.2 native scene or visual acceptance. Existing attached leaf donors and owner/axis/station identities unchanged; source aggregate local scale metric is not projected leaf area or physical detachment.',
 'exact_v2_source_sha256':MASTER,'exact_v2_author_sha256':AUTHOR,'exact_structural_kernel_sha256':sha(kernel),'exact_new_leaf_kernel_sha256':sha(leafkernel),
 'existing_actual_leaf_actors':len(rows),'outside_preserved_scale_rotation_source_knots':original_arrays_retained_outside,'additional_sparse_leaf_dates_total':extra,'actual_predicted_leaf_gate_curves_changed':gate_changes,
 'selected_source_frame_predicted_local_scale':{},'window_decline_comparison':{}}
for f in (425,446,451,462,474,486,498,510,534,558,594,666,702,714,726,738,750,762,774,786,798,822):
 report['selected_source_frame_predicted_local_scale'][str(f)]=dict(old_aggregate=round(float(oldtotal[f-1]),6),new_aggregate=round(float(newtotal[f-1]),6),old_visible_above_06=int(oldvis[f-1]),new_visible_above_06=int(newvis[f-1]))
for a,b in L.WINDOWS:
 old=oldtotal[a-1:b];new=newtotal[a-1:b];assert old[0]==new[0] and old[-1]==new[-1]
 comparisons=dict(old_endpoint=float(old[0]),new_endpoint=float(new[0]),exact_end=float(new[-1]),old_max_single_integer_frame_decline=float(np.max(-np.diff(old))),new_max_single_integer_frame_decline=float(np.max(-np.diff(new))),new_fraction_at_12_frames=float(new[12]/new[0]),new_fraction_at_23_frames=float(new[23]/new[0]))
 assert comparisons['new_max_single_integer_frame_decline']<comparisons['old_max_single_integer_frame_decline']*.70
 report['window_decline_comparison'][str(a)+'-'+str(b)]=comparisons
assert .40<newtotal[473]/newtotal[450]<.85 and newtotal[509]==oldtotal[509]
print(json.dumps(report,ensure_ascii=False,indent=2),flush=True)
assert sha(P)==MASTER and sha(author)==AUTHOR
