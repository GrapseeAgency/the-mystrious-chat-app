"""Pure actual critical sibling overlap screen on exact preserved candidate.
No native scene, no file modifications to existing masters. A failed
screen is evidence not an allowed author. Full whole-tree checks separate.
"""
from pathlib import Path
import hashlib,json,sys
import numpy as np
assert len(sys.argv)==5
base=Path(sys.argv[1]);slug=sys.argv[2];variant=sys.argv[3];phase=sys.argv[4]
assert slug in ('jac','silk') and variant in ('v3','v4','v5')and phase in ('interstage','mature')
root=base/'structural-realism/native-upper-cambium-source-study'
pins={'v3':'2fb7a0552ae902d2b54e50dfd037cadf30c31e4fd6c071ff6d6daef36b7288ca','v4':'78192f660196e89bb83ccda6c170426da8ceeb068276283b8adc3b1dbd5492aa','v5':'58ca2ce99c75fec7b8d6202f029f73c0f61e5b8442cb8d657176f5e249e1c5c6'}
p=root/('plan_verify_actual_upper_cambium_stagger_'+variant+'.py')
assert p.is_file()and not p.is_symlink() and hashlib.sha256(p.read_bytes()).hexdigest()==pins[variant]
s=p.read_text();sep="\nif mode=='plan':";assert s.count(sep)==1
sys.argv=[str(p),str(base),slug,'witness'];exec(compile(s.split(sep)[0],p.name,'exec'))
def shellpts(pts,parent):
 x=parent.reshape(-1,3);n,k=parent.shape[:2];return np.maximum(*[dist(pts,x[idx])for idx in topidx[(n,k)]])
check_pairs=[(75,137),(393,439)]if slug=='jac'else [(7,376)]
lo,hi=(339,450)if phase=='interstage'else (451,840)
fail=[];total=conceal=0
for f in range(lo,hi+1):
 trunk=sample(arrays[0][0],targets[0],f)
 for i,j in check_pairs:
  oi=get(i,f);oj=get(j,f);ni=sample(arrays[i][0],targets[i],f);nj=sample(arrays[j][0],targets[j],f)
  for fan in (0,1):
   A=K['Mesh'](oi,ni,topidx[ni.shape[:2]][fan],np.any(oi!=ni,axis=2));B=K['Mesh'](oj,nj,topidx[nj.shape[:2]][fan],np.any(oj!=nj,axis=2))
   rows,n=K['new_pairs'](A,B);total+=1
   if len(rows)==0:continue
   pp=[K['contact_points'](A.tri[ii],B.tri[jj])for ii,jj in rows]
   nz=[p for p in pp if len(p)];s=shellpts(np.concatenate(nz),trunk)if nz else np.empty(0);offset=0
   for ids,p0 in zip(rows,pp):
    n0=len(p0);clear=float(np.max(s[offset:offset+n0]))if n0 else None;offset+=n0
    if clear is not None and clear<-.0002:conceal+=1
    else:fail.append(dict(frame=f,axes=[i,j],fan=fan,tri_ids=ids.tolist(),actual_max_parent_shell_contact_clearance_m=clear))
print(json.dumps(dict(scope='Actual narrow all-integer candidate critical sibling screen only; full scene, cap, area and other organ gates separate.',source_master_sha256=M,source_plan_sha256=plan_hash,source_variant=variant,source_interval=[lo,hi],actual_two_fan_critical_sibling_checks=total,actual_concealed_contacts=conceal,actual_uncovered_failure_count=len(fail),actual_failure_rows=fail),separators=(',',':')))
