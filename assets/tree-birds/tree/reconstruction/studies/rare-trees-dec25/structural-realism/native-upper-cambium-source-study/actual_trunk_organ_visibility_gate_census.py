"""Read-only focal actual native trunk organ gate census from exact source.
No native execution, no writable outputs. Each leaf actually attached to
axis zero; inspect true native scale/hide channel source and all 840 days.
"""
from pathlib import Path
import hashlib,json,sys,struct
import numpy as np
assert len(sys.argv)==3
base=Path(sys.argv[1]);slug=sys.argv[2];assert slug in ('jac','silk')
folder=base/'structural-realism/jacaranda-v33-opaque-continued-bed-study';src=folder/'audit_actual_bed_and_camera_rays.py';kernel=folder/'opaque_continued_bed_kernel.py'
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(src)=='72b7c76049735709b3a8254a69934b513cc594f91cab6cbd807c9e3e7572ff8c'
s=src.read_text();split="\nauth=json.loads(ap.read_text());g=objs[ground]";assert s.count(split)==1
sys.argv=[str(src),str(base),slug,str(kernel)];G={};exec(compile(s.split(split)[0],src.name,'exec'),G)
raw=G['raw'];by=G['by'];val=G['val'];iv=G['ints'];seq=G['seq'];objs=G['objs'];O,AD,AC,FC=(G['T'][k]for k in ('Object','AnimData','bAction','FCurve'));au=json.loads(G['ap'].read_text())
def curves(o):
 ac=by[val(by[val(o,O,'*adt')],AD,'*action')];out={}
 for fc in seq(val(ac,AC,'curves'),FC):
  b=by[val(fc,FC,'*rna_path')];path=raw[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode()
  ind=iv(fc,FC,'array_index');n=iv(fc,FC,'totvert');a=by[val(fc,FC,'*bezt')];assert a['length']==n*72
  xy=np.array([struct.unpack_from('<2f',raw,a['off']+j*72+12)for j in range(n)],dtype='f4');ipo=np.array([raw[a['off']+j*72+48]for j in range(n)],dtype='u1')
  assert np.isfinite(xy).all()and np.all(np.diff(xy[:,0])>0)
  out[path,ind]=(xy,ipo)
 return out
dates=np.arange(1,841)
def interp(c):
 xy,p=c
 if np.all(p==0):return xy[np.clip(np.searchsorted(xy[:,0],dates,side='right')-1,0,len(xy)-1),1]
 assert np.all(p==1),p;return np.interp(dates,xy[:,0],xy[:,1])
parent=objs[au['stable_axis_history'][0]['native_object']];parent_curves=curves(parent);assert not any(k[0]=='scale'for k in parent_curves)
assert np.all(interp(parent_curves['hide_render',0])==0.)and np.all(interp(parent_curves['hide_viewport',0])==0.)
rows=[]
for w in au['leaf_anchor_witnesses']:
 if w['axis']!=0:continue
 o=objs[w['name']];assert val(o,O,'*parent')==parent['addr']
 cs=curves(o);sc=np.max(np.column_stack([interp(cs['scale',i])for i in range(3)]),axis=1);g=interp(cs['hide_render',0])<.5;assert np.array_equal(g,interp(cs['hide_viewport',0])<.5)
 assert np.min(sc)>=0;active=np.flatnonzero(g&(sc>0))
 hidden=np.flatnonzero(~g&(sc>0))
 assert len(hidden)==0 or float(sc[hidden].max())<1.e-6
 rows.append(dict(native_leaf=w['name'],station=w['station'],actual_normalized_bracket=[int(w['station']*12),int(w['station']*12)+1],active_dates=[int(x+1)for x in active],nonzero_active_count_at_425_840=int(np.sum(g[424:]&(sc[424:]>0))),maximum_visible_scale_at_425_840=float(np.max(np.where(g[424:],sc[424:],0.))),actual_native_scale_and_gate_channel_sha256={f'{k[0]}:{k[1]}':hashlib.sha256(v[0].tobytes()+v[1].tobytes()).hexdigest()for k,v in cs.items()if k[0]in ('scale','hide_render','hide_viewport')}))
assert len(rows)==11 and not any(w['axis']==0 for w in au['flower_anchor_witnesses']+au['fruit_anchor_witnesses'])
print(json.dumps(dict(scope='Exact raw native axis-zero leaf attachment and integer scale/visibility gate census. No native render or changed source.',source_master_sha256=G['M'],source_author_sha256=G['A'],species=au['species'],actual_direct_trunk_leaf_rows=rows,actual_11_direct_leaf_active_after_425=sum(x['nonzero_active_count_at_425_840']>0 for x in rows),actual_no_direct_trunk_flowers_or_fruits=True),ensure_ascii=False,separators=(',',':')))
