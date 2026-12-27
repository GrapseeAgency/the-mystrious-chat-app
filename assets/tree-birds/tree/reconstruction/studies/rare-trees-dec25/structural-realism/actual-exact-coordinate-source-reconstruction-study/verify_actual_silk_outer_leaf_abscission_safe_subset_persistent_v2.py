"""Provisional exact original Silk outer leaf abscission source, actual old
wood + original old daylit leaves + all other falling candidate donor body
triangles. Half-date samples, two original face fans and strict closest
witness. Release same original pose may preserve pre-existing contact only
at release; after release no detached body overlap accepted. Native held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from root_source_triangle_closest_witness_v1 import closest
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def faces(c,o,fan):
 out=[]
 for j in range(len(o)-1):
  a=c[o[j]:o[j+1]].tolist();a=a if fan==0 else a[1:]+a[:1];out.extend([a[0],a[k],a[k+1]]for k in range(1,len(a)-1))
 return np.asarray(out,dtype='i4')
def main(base,plan,expected,out):
 assert not out.exists() and sha(plan)==expected
 p=json.loads(plan.read_bytes());num=plan.parent/'actual-silk-outer-leaf-abscission-safe-subset-v2.npz';assert sha(num)==p['actual_numeric_archive_sha256']
 op=D/'actual-silk-existing-leaf-actions-pure-v1/actual-silk-existing-leaf-source-actions-receipt.json';oz=op.parent/'actual-silk-existing-leaf-source-actions.npz'
 ep=D/'actual-silk-native-organ-donor-numeric-pure-v3/actual-silk-organ-donor-source-numeric-receipt.json';ez=ep.parent/'actual-silk-organ-donor-source-numeric.npz'
 assert sha(op)==p['actual_original_leaf_actions_receipt_sha256'] and sha(ep)==p['actual_original_donor_receipt_sha256']
 assert sha(oz)=='3d5a3acbdce202c3489815cf68d9749c4031c05af6b92bbec432daec19924fa1'and sha(ez)=='21d71f6d4172076d386f26510491e493aa5fa8b3f5a1b07d82e043be7a35387d'
 OP=json.loads(op.read_bytes());EX=json.loads(ep.read_bytes());E=orig.binding(base,'silk');K=E['K'];owner=orig.owner_path(base,'silk');assert sha(owner)==orig.OWNER_PINS['silk']['owner_archive_sha']
 donors={};wood={};owners={};top={}
 with np.load(ez,allow_pickle=False)as z:
  for r in EX['rows']:
   if not r['donor'].startswith('Native twice-divided'):continue
   k=r['archive_tag'];v=z[k+'_positions'];assert hd(v)==r['actual_original_position_sha256'];c=z[k+'_corners'];o=z[k+'_offsets'];donors[r['donor']]=(v.astype('f8'),[faces(c,o,f)for f in (0,1)],float(np.linalg.norm(v,axis=1).max()))
 with np.load(E['arr'],allow_pickle=False)as z,np.load(owner,allow_pickle=False)as o:
  for i in range(orig.RING_PINS['silk']['total_axes']):
   k=f'axis_{i:04d}';d=z[k+'_dates'];v=E['combined'].get(i,z[k+'_rings']);wood[i]=(d,v);top[i]=[K['indices'](*v.shape[1:3],f)for f in (0,1)]
   if i>=7:owners[i]=(o[k+'_dates'],o[k+'_uniform_scale'],o[k+'_location'])
 fall=[];release={}
 with np.load(num,allow_pickle=False)as z:
  for i,r in enumerate(p['rows']):
   k=f'leaf_{i:02d}';d=z[k+'_dates'];q=z[k+'_location'];m=z[k+'_quaternion_xyzw'];sc=z[k+'_scale'];assert hd(q)==r['actual_motion_location_sha256']and hd(m)==r['actual_motion_quaternion_xyzw_sha256']
   assert d[0]==r['actual_source_date']and d[-1]==r['actual_landing_date'];fall.append((r,d,q,Rotation.from_quat(m).as_matrix(),sc));release[r['actor']]=r['actual_source_date']
 times=np.arange(min(release.values()),840.01,.5)
 old=[]
 with np.load(oz,allow_pickle=False)as z:
  for r in OP['rows']:
   C=r['actual_native_curves'];q={}
   for a in ('location','rotation_euler','scale','hide_render','hide_viewport'):
    cols=[]
    for j in range(1 if a.startswith('hide')else 3):
     v=z[C[a+':'+str(j)]['array']];assert hd(v)==C[a+':'+str(j)]['sha256']
     cols.append(v[np.clip(np.searchsorted(v[:,0],times,'right')-1,0,len(v)-1),1]if a.startswith('hide')else np.interp(times,v[:,0],v[:,1]))
    q[a]=np.column_stack(cols)
   i=r['axis'];assert np.array_equal(q['hide_render'],q['hide_viewport'])
   if i<7:g=np.ones(len(times));l=np.zeros((len(times),3));own=np.ones(len(times),bool)
   else:
    d,s,v=owners[i];g=np.interp(times,d,s);l=np.column_stack([np.interp(times,d,v[:,j])for j in range(3)]);own=times>=d[1]
   vis=(q['hide_render'][:,0]<.5)&own&(q['scale'].max(1)*g>.03)
   if r['actor']in release:
    rel=release[r['actor']];h=z[C['hide_render:0']['array']]
    native_resume=h[(h[:,0]>rel)&(h[:,1]<.5),0];assert len(native_resume)==1
    vis &= ~((times>=rel)&(times<native_resume[0]))
   old.append((r,q['location']*g[:,None]+l,q['scale']*g[:,None],Rotation.from_euler('xyz',q['rotation_euler']).as_matrix(),vis))
 def contacts(a,b):
  al=a.min(1);ah=a.max(1);bl=b.min(1);bh=b.max(1);A=np.flatnonzero(np.all((al<=bh.max(0)+K['TOL'])&(ah>=bl.min(0)-K['TOL']),axis=1));B=np.flatnonzero(np.all((bl<=ah.max(0)+K['TOL'])&(bh>=al.min(0)-K['TOL']),axis=1))
  n=0;hits=[]
  if not len(A)or not len(B):return n,hits
  for j in range(0,len(A),256):
   aa=A[j:j+256];ii,jj=np.nonzero(np.all((al[aa,None,:]<=bh[B][None,:,:]+K['TOL'])&(bl[B][None,:,:]<=ah[aa,None,:]+K['TOL']),axis=2));ix=aa[ii];jx=B[jj];n+=len(ix)
   if not len(ix):continue
   m=K['sat'](a[ix],b[jx])
   for i,k in zip(ix[m],jx[m]):
    d,_,_=closest(a[i],b[k])
    if d<=K['TOL']+1.e-10:hits.append((int(i),int(k),float(d)))
  return n,hits
 summary={r['actor']:dict(actual_active_pose_dates=0,actual_narrow_triangle_pairs=0,actual_exact_release_preexisting_contact_pairs=0,actual_held_contact_pairs=0,actual_first_held_rows=[])for r in p['rows']}
 for k,f in enumerate(times):
  W={}
  for i,(d,v)in wood.items():
   x=E['sample'](d,v,f).reshape(-1,3)
   if i in owners:
    d,g,l=owners[i];s=np.interp(f,d,g)
    if s==0:continue
    x=x*s+np.array([np.interp(f,d,l[:,j])for j in range(3)])
   W[i]=(x,x.min(0),x.max(0))
  F={}
  for r,d,q,m,sc in fall:
   if f<d[0]:continue
   j=min(int(round((f-d[0])*2)),len(d)-1);v,ti,_=donors[r['donor']];x=(v*sc)@m[j].T+q[j];F[r['actor']]=(r,x,ti)
  for name,(r,x,ti)in F.items():
   u=summary[name];u['actual_active_pose_dates']+=1;lo=x.min(0);hi=x.max(0)
   def check(y,yi,label,exactrel):
    for fan in (0,1):
     n,h=contacts(x[ti[fan]],y[yi[fan]]);u['actual_narrow_triangle_pairs']+=n
     if not h:continue
     if exactrel:u['actual_exact_release_preexisting_contact_pairs']+=len(h);continue
     u['actual_held_contact_pairs']+=len(h)
     if len(u['actual_first_held_rows'])<20:u['actual_first_held_rows'].append(dict(frame=float(f),other=label,fan=fan,actual_true_contact_pairs=len(h),actual_first_witnesses=h[:3]))
   for i,(y,ylo,yhi)in W.items():
    if np.any(lo>yhi+K['TOL'])or np.any(ylo>hi+K['TOL']):continue
    check(y,top[i],f'wood axis {i}',f==r['actual_source_date'])
   for ro,l,sc,rr,vis in old:
    if not vis[k]:continue
    v,yi,rad=donors[ro['source_donor']];center=l[k];radius=rad*float(sc[k].max())
    if np.any(center+radius<lo-K['TOL'])or np.any(center-radius>hi+K['TOL']):continue
    y=(v*sc[k])@rr[k].T+center
    if np.any(y.max(0)<lo-K['TOL'])or np.any(y.min(0)>hi+K['TOL']):continue
    check(y,yi,ro['actor'],f==r['actual_source_date'])
   for other,(rr,y,yi)in F.items():
    if other==name or np.any(y.max(0)<lo-K['TOL'])or np.any(y.min(0)>hi+K['TOL']):continue
    check(y,yi,other,False)
 report=dict(scope='Actual seasonal source four safe outer release trajectories, eight rejected actors restored; exact old wood, other original daylit leaves and new falling donor source half-date sample contacts. Existing release pose contacts disclosed (same unchanged old pose); all later contacts held. Persistent ground source through actual next spring f840 tested; native and visual held.',actual_source_plan_sha256=expected,actual_halfdate_global_samples=len(times),actual_source_candidate_rows=summary,actual_clear_candidate_actors=[n for n,r in summary.items()if not r['actual_held_contact_pairs']],actual_held_candidate_actors=[n for n,r in summary.items()if r['actual_held_contact_pairs']])
 out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='actual_source_candidate_rows'}))
 if report['actual_held_candidate_actors']:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),sys.argv[3],Path(sys.argv[4]).resolve())
