"""Actual early Silk living apical bud source strict proof before native.
Every changed upper-old-trunk triangle nonadjacent self and old active wood,
actual visible original root0 leaf donor physical bodies, all active root0
old branch/leaf material centerline station locations. Both source fans,
exact SAT+closest. New juvenile leader leaf source starts f115 unchanged."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from root_source_triangle_closest_witness_v1 import closest
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(base,plan,expected,out):
 assert not out.exists()and sha(plan)==expected;p=json.loads(plan.read_bytes());zpath=next(plan.parent.glob('*.npz'));assert sha(zpath)==p['actual_candidate_numeric_sha256']
 z=np.load(zpath);dates=z['dates'];V=z['vertices'];flat=z['faces_flat'];off=z['face_offsets'];F=[flat[off[j]:off[j+1]].tolist()for j in range(len(off)-1)];top=[triangulate([a for a in F if max(a)<132],f)for f in(0,1)]
 basez=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(basez)=='9fe76871b10e261839c0bcd5a2178e01e88bed0674906506da89b7d8be37179a';o0=np.load(basez);assert np.array_equal(dates,o0['dates'])and np.array_equal(V[:,132:],o0['vertices'][:,132:]);oldv=o0['vertices']
 E=orig.binding(base,'silk');K=E['K'];owner=orig.owner_path(base,'silk');assert sha(owner)==orig.OWNER_PINS['silk']['owner_archive_sha'];Q={};Own={};T={}
 A=json.loads((D/'actual-silk-root-upper-diagnostic-native-v1/Persian-Silk-Rebuilt-Root-Upper-Diagnostic-v1.author.json').read_bytes());hist=A['stable_axis_history'];rootleaves={x['name']:x for x in A['leaf_anchor_witnesses']if x['axis']==0};assert len(rootleaves)==11
 with np.load(E['arr'],allow_pickle=False)as a,np.load(owner,allow_pickle=False)as o:
  for i in range(7,orig.RING_PINS['silk']['total_axes']):
   k=f'axis_{i:04d}';dd=o[k+'_dates'];g=o[k+'_uniform_scale'];l=o[k+'_location']
   if dd[1]>115.:continue
   d=a[k+'_dates'];x=E['combined'].get(i,a[k+'_rings']);Q[i]=(d,x);Own[i]=(dd,g,l);T[i]=[K['indices'](*x.shape[1:3],f)for f in(0,1)]
 ep=D/'actual-silk-native-organ-donor-numeric-pure-v3/actual-silk-organ-donor-source-numeric-receipt.json';ez=ep.parent/'actual-silk-organ-donor-source-numeric.npz';op=D/'actual-silk-existing-leaf-actions-pure-v1/actual-silk-existing-leaf-source-actions-receipt.json';oz=op.parent/'actual-silk-existing-leaf-source-actions.npz'
 assert sha(ep)=='055261f74962297983f1f8e93fd70f3ffffe64b8e1ee21707e913b20e50c6f23'and sha(op)=='e7076f892dc1f5b7d2f026b74c26b275f16805b9c2fb91fa72fde8713ab2250c'
 EX=json.loads(ep.read_bytes());OP=json.loads(op.read_bytes());donors={};leaves=[]
 with np.load(ez,allow_pickle=False)as q:
  for r in EX['rows']:
   if not r['donor'].startswith('Native twice-divided'):continue
   k=r['archive_tag'];v=q[k+'_positions'];assert hd(v)==r['actual_original_position_sha256'];a=q[k+'_corners'];o=q[k+'_offsets'];F=[a[o[j]:o[j+1]].tolist()for j in range(len(o)-1)];donors[r['donor']]=(v.astype('f8'),[triangulate(F,s)for s in(0,1)])
 with np.load(oz,allow_pickle=False)as q:
  for r in OP['rows']:
   if r['actor'] not in rootleaves:continue
   C=r['actual_native_curves'];curves={}
   for k,x in C.items():
    a=q[x['array']];assert hd(a)==x['sha256'];curves[k]=a
   leaves.append((r,curves))
 def cx(x,y,ix,jx):
  if not len(ix):return []
  m=K['sat'](x[ix],y[jx]);hits=[]
  for i,j in zip(ix[m],jx[m]):
   d,_,_=closest(x[i],y[j])
   if d<=K['TOL']+1e-10:hits.append((int(i),int(j),float(d)))
  return hits
 def pair(a,b):
  l=a.min(1);h=a.max(1);L=b.min(1);H=b.max(1);ii,jj=np.nonzero(np.all((l[:,None,:]<=H[None,:,:]+K['TOL'])&(L[None,:,:]<=h[:,None,:]+K['TOL']),axis=2));return len(ii),cx(a,b,ii,jj)
 ds,raw=E['original'][0];raw=E['combined'].get(0,raw);rows=[];held=[]
 for f in np.arange(1.,115.01,.5):
  v=E['sample'](dates,V,f).astype('f8')[:132];old=E['sample'](dates,oldv,f).astype('f8')[:132];delta=np.any(v!=old,axis=1)
  if not np.any(delta):continue
  center=np.concatenate([E['sample'](ds,raw,f).astype('f8')[0:1],v.reshape(12,11,3)],axis=0).mean(1);c0=np.concatenate([E['sample'](ds,raw,f).astype('f8')[0:1],old.reshape(12,11,3)],axis=0).mean(1)
  tests=0;fail=[];anchor=0;amax=0.;W={}
  def seat(st):
   nonlocal anchor,amax
   q=float(st)*12;j=min(11,int(q));u=q-j;z=(1-u)*center[j]+u*center[j+1];y=(1-u)*c0[j]+u*c0[j+1];e=float(np.linalg.norm(z-y));anchor+=1;amax=max(amax,e)
   return e
  for i,(d,x)in Q.items():
   dd,g,l=Own[i];s=float(np.interp(f,dd,g))
   if f<dd[1]or s<1e-8:continue
   y=E['sample'](d,x,f).reshape(-1,3)*s+np.array([np.interp(f,dd,l[:,j])for j in range(3)]);W[i]=y
   if hist[i]['parent']==0:
    e=seat(hist[i]['parent_station'])
    if e>2.e-6:fail.append(dict(axis=i,reason='actual active branch material centerline moved',error=e))
  L=[]
  for r,C in leaves:
   def val(p):return np.array([np.interp(f,C[p+':'+str(j)][:,0],C[p+':'+str(j)][:,1])for j in range(3)])
   g=C['hide_render:0'];vis=g[np.clip(np.searchsorted(g[:,0],f,'right')-1,0,len(g)-1),1]<.5;s=val('scale')
   if not vis or s.max()<=.03:continue
   e=seat(rootleaves[r['actor']]['station'])
   if e>2.e-6:fail.append(dict(actor=r['actor'],reason='actual visible old leaf material centerline moved',error=e))
   u,ind=donors[r['source_donor']];q=(u*s)@Rotation.from_euler('xyz',val('rotation_euler')).as_matrix().T+val('location');L.append((r,q,ind))
  for fan,ind in enumerate(top):
   A=v[ind];ch=np.flatnonzero(np.any(delta[ind],axis=1));l=A.min(1);h=A.max(1)
   ii,jj=np.nonzero(np.all((l[ch,None,:]<=h[None,:,:]+K['TOL'])&(l[None,:,:]<=h[ch,None,:]+K['TOL']),axis=2));ix=ch[ii];jx=jj
   common=np.any(ind[ix,:,None]==ind[jx,None,:],axis=(1,2));dup=(np.any(delta[ind[jx]],axis=1))&(jx<ix);m=~(common|dup);ix=ix[m];jx=jx[m];tests+=len(ix);hit=cx(A,A,ix,jx)
   if hit:fail.append(dict(fan=fan,reason='new apex self contact',actual_contact_count=len(hit),witness=hit[:8]))
   B=A[ch];lo=B.min((0,1));hi=B.max((0,1))
   for i,y in W.items():
    if np.any(y.max(0)<lo-K['TOL'])or np.any(y.min(0)>hi+K['TOL']):continue
    n,hit=pair(B,y[T[i][fan]]);tests+=n
    if hit:fail.append(dict(fan=fan,axis=i,reason='new apex old other wood contact',actual_contact_count=len(hit),witness=hit[:8]))
   for r,y,yi in L:
    if np.any(y.max(0)<lo-K['TOL'])or np.any(y.min(0)>hi+K['TOL']):continue
    n,hit=pair(B,y[yi[fan]]);tests+=n
    bad=[x for x in hit if int(np.max(yi[fan][x[1]]))>=10]
    if bad:fail.append(dict(fan=fan,actor=r['actor'],reason='new apex old visible leaf body contact',actual_contact_count=len(bad),witness=bad[:8]))
  rows.append(dict(frame=float(f),actual_old_active_branch_or_leaf_centerline_checks=anchor,actual_source_max_centerline_seat_error_m=amax,actual_changed_triangle_narrow_checks=tests,actual_held_rows=fail));held.extend(dict(frame=float(f),**x)for x in fail)
 result=dict(scope='Actual early growing Silk tip candidate every changed source halfdate through f115; old trunk upper source active centerline, visible old root0 donor leaves, and all old existing living wood both actual native fans. New bud strict contacts and source organ support. Optical and native held.',actual_source_plan_sha256=expected,actual_changed_source_halfdates=len(rows),actual_old_active_organ_station_checks=sum(x['actual_old_active_branch_or_leaf_centerline_checks']for x in rows),actual_max_old_station_seat_error_m=max(x['actual_source_max_centerline_seat_error_m']for x in rows),actual_strict_narrow_triangle_checks=sum(x['actual_changed_triangle_narrow_checks']for x in rows),actual_new_apical_bud_source_pass=not held,actual_held_rows=held,rows=rows)
 out.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in ('actual_held_rows','rows')}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],Path(sys.argv[4]).resolve())
