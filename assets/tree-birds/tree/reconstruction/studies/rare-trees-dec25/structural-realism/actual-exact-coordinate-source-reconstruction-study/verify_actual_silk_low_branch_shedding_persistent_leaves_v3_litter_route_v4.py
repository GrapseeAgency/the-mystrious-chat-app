"""Actual V3 detached distal primary/secondary branch body, both face fans
against all retained living wood, source integrated root V5 and each other.
First exact fracture frame intended root seam only; later strict no contact,
including detached ground settlement through f840 and all old daylit leaves. No native authority."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from root_source_triangle_closest_witness_v1 import closest
from verify_actual_silk_integrated_root_crown_all_halfdate_seating_v1 import triangulate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main(base,plan,out):
 assert not out.exists()and sha(plan)=='21db398f5c0cb02652997dabf5d6e6da933fa2d4d1a0496cd441ebe15ceb2c10'
 P=json.loads(plan.read_bytes());n=plan.parent/'actual-silk-low-branch-shedding-source-v4.npz';assert sha(n)==P['actual_candidate_numeric_sha256']
 zpath=D/'actual-silk-integrated-root-crown-all-age-source-v5/actual-silk-integrated-root-crown-all-age-arrays-v5.npz';assert sha(zpath)==P['actual_source_integrated_root_crown_v5_numeric_sha256']
 z=np.load(zpath);dd=z['dates'];V=z['vertices'];flat=z['faces_flat'];off=z['face_offsets'];F=[flat[off[j]:off[j+1]].tolist()for j in range(len(off)-1)]
 E=orig.binding(base,'silk');K=E['K'];owner=orig.owner_path(base,'silk');assert sha(owner)==orig.OWNER_PINS['silk']['owner_archive_sha']
 W={0:(dd,V)};T={0:[triangulate(F,f)for f in(0,1)]};O={}
 with np.load(E['arr'],allow_pickle=False)as a,np.load(owner,allow_pickle=False)as o:
  for i in range(7,orig.RING_PINS['silk']['total_axes']):
   k=f'axis_{i:04d}';d=a[k+'_dates'];x=E['combined'].get(i,a[k+'_rings']);W[i]=(d,x);O[i]=(o[k+'_dates'],o[k+'_uniform_scale'],o[k+'_location']);T[i]=[K['indices'](*x.shape[1:3],f)for f in(0,1)]
 def contact(a,b):
  al=a.min(1);ah=a.max(1);bl=b.min(1);bh=b.max(1);A=np.flatnonzero(np.all((al<=bh.max(0)+K['TOL'])&(ah>=bl.min(0)-K['TOL']),axis=1));B=np.flatnonzero(np.all((bl<=ah.max(0)+K['TOL'])&(bh>=al.min(0)-K['TOL']),axis=1))
  if not len(A)or not len(B):return 0,[]
  ii,jj=np.nonzero(np.all((al[A,None,:]<=bh[B][None,:,:]+K['TOL'])&(bl[B][None,:,:]<=ah[A,None,:]+K['TOL']),axis=2));ix=A[ii];jx=B[jj]
  hits=[]
  if len(ix):
   m=K['sat'](a[ix],b[jx])
   for i,j in zip(ix[m],jx[m]):
    d,_,_=closest(a[i],b[j])
    if d<=K['TOL']+1e-10:hits.append([int(i),int(j),float(d)])
  return len(ix),hits
 B={};retire={}
 with np.load(n,allow_pickle=False)as z:
  for j,r in enumerate(P['rows']):
   k=f'branch_{j:02d}';p=z[k+'_primary_cut_world_vertices'];s=z[k+'_secondary_world_vertices'];v=np.concatenate([p.reshape(-1,3),s.reshape(-1,3)]);assert v.dtype==np.float32
   t=[[np.asarray(K['indices'](*p.shape[:2],f)),np.asarray(K['indices'](*s.shape[:2],f))+p.shape[0]*p.shape[1]]for f in(0,1)]
   t=[np.concatenate(x)for x in t];d=z[k+'_dates'];q=z[k+'_location'];m=Rotation.from_quat(z[k+'_quaternion_xyzw']).as_matrix();c=z[k+'_center']
   B[r['axis']]=(d,q,m,v-c,t,p.shape[0]*p.shape[1]);retire[r['axis']]=retire[r['secondary_axis']]=d[0]
 # Existing source original leaf actor curves and actual shared raw mesh donors.
 lp=D/'actual-silk-existing-leaf-actions-pure-v1/actual-silk-existing-leaf-source-actions-receipt.json';ln=lp.parent/'actual-silk-existing-leaf-source-actions.npz'
 ep=D/'actual-silk-native-organ-donor-numeric-pure-v3/actual-silk-organ-donor-source-numeric-receipt.json';en=ep.parent/'actual-silk-organ-donor-source-numeric.npz'
 assert sha(lp)=='e7076f892dc1f5b7d2f026b74c26b275f16805b9c2fb91fa72fde8713ab2250c'and sha(ln)=='3d5a3acbdce202c3489815cf68d9749c4031c05af6b92bbec432daec19924fa1'
 assert sha(ep)=='055261f74962297983f1f8e93fd70f3ffffe64b8e1ee21707e913b20e50c6f23'and sha(en)=='21d71f6d4172076d386f26510491e493aa5fa8b3f5a1b07d82e043be7a35387d'
 import verify_actual_silk_outer_leaf_abscission_safe_subset_persistent_v2 as leaf
 donors={}
 def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
 with np.load(en,allow_pickle=False)as z:
  for r in json.loads(ep.read_bytes())['rows']:
   if not r['donor'].startswith('Native twice-divided'):continue
   k=r['archive_tag'];v=z[k+'_positions'];assert hd(v)==r['actual_original_position_sha256'];c=z[k+'_corners'];o=z[k+'_offsets'];donors[r['donor']]=(v.astype('f8'),[leaf.faces(c,o,f)for f in(0,1)],float(np.linalg.norm(v,axis=1).max()))
 times=np.arange(498,840.01,.5);old=[]
 with np.load(ln,allow_pickle=False)as z:
  for r in json.loads(lp.read_bytes())['rows']:
   if r['axis'] in retire:continue  # twenty proven source leaves completely senesced by 451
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
    d,s,v=O[i];g=np.interp(times,d,s);l=np.column_stack([np.interp(times,d,v[:,j])for j in range(3)]);own=times>=d[1]
   vis=(q['hide_render'][:,0]<.5)&own&(q['scale'].max(1)*g>.03)
   if not vis.any():continue
   old.append((r,q['location']*g[:,None]+l,q['scale']*g[:,None],Rotation.from_euler('xyz',q['rotation_euler']).as_matrix(),vis))
 rows=[];held=[]
 for ti,f in enumerate(times):
  live={};fall={}
  for i,(d,x)in W.items():
   if i in retire and f>=retire[i]:continue
   if i in O:
    od,g,l=O[i];scale=float(np.interp(f,od,g))
    if f<od[1]or scale<=1e-8:continue
    y=E['sample'](d,x,f).reshape(-1,3)*scale+np.array([np.interp(f,od,l[:,j])for j in range(3)])
   else:y=E['sample'](d,x,f).reshape(-1,3)
   live[i]=(y,y.min(0),y.max(0),T[i])
  for i,(d,q,m,v,t,nprimary)in B.items():
   if f<d[0]:continue
   j=min(int(round((f-d[0])*2)),len(d)-1);y=v@m[j].T+q[j];fall[i]=(y,y.min(0),y.max(0),t)
  for i,(x,lo,hi,t)in fall.items():
   tests=0;seam=0;bad=[]
   for k,(y,yl,yh,u)in (list(live.items())+[(j,a)for j,a in fall.items()if j!=i]):
    if np.any(lo>yh+K['TOL'])or np.any(yl>hi+K['TOL']):continue
    for fan in(0,1):
     n,h=contact(x[t[fan]],y[u[fan]]);tests+=n
     for a,b,dist in h:
      # Only the primary newly cut ring and adjacent first axial band can
      # meet original parent outer shell at the exact release instant.
      if f==retire[i]and k==0 and np.all(t[fan][a]<22):seam+=1
      else:bad.append([k,fan,a,b,dist])
   for ro,l,sc,rr,vis in old:
    if not vis[ti]:continue
    v,u,rad=donors[ro['source_donor']];center=l[ti];radius=rad*float(sc[ti].max())
    if np.any(center+radius<lo-K['TOL'])or np.any(center-radius>hi+K['TOL']):continue
    y=(v*sc[ti])@rr[ti].T+center
    if np.any(y.max(0)<lo-K['TOL'])or np.any(y.min(0)>hi+K['TOL']):continue
    for fan in(0,1):
     n,h=contact(x[t[fan]],y[u[fan]]);tests+=n
     for a,b,dist in h:bad.append([ro['actor'],fan,a,b,dist])
   rows.append(dict(frame=f,branch=i,narrow_triangle_pairs=tests,intended_exact_release_root_seam_pairs=seam,held_pairs=len(bad),first_held=bad[:20]))
   held.extend([float(f),i,*h]for h in bad)
 R=dict(scope='Actual detached Silk low branch V3 first release through next spring f840; all living source wood, original daylit leaves and other detached twig, both fans, strict contact witness. Only exact cut rim same-date parent seam intentionally contact. Old source checked unchanged; no reproductive donor/native proof.',source_sha256=sha(plan),actual_halfdates=len(set(r['frame']for r in rows)),actual_narrow_triangle_pairs=sum(r['narrow_triangle_pairs']for r in rows),actual_held_count=len(held),actual_held_first=held[:100],actual_pass=not held,rows=rows)
 out.write_text(json.dumps(R,indent=2)+'\n');print(json.dumps({k:v for k,v in R.items()if k!='rows'}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve(),Path(sys.argv[3]).resolve())
