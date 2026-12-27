"""First physical seasonal leaf-drop source candidate: 12 actual outer adult
leaf actors selected across 12 azimuth sectors during actual original 2%
decline onset. Release uses exact old visible world transform, whole original
compound donor retained at actual release dimensions, physical outward
wind/descending drift/settling on actual mature triangulated ground. Native
visibility handoff, inter-organ collision and optics must be proved separately."""
from pathlib import Path
import json,sys,hashlib
import numpy as np
from scipy.spatial.transform import Rotation,Slerp
from scipy.spatial import cKDTree
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
SELECTION=['Silk V3 • truly seated compound frond 2965','Leaf 0960 • 343 axis actual station','Leaf 1046 • 372 axis actual station','Silk V3 • truly seated compound frond 3077','Leaf 1260 • 447 axis actual station','Silk V3 • truly seated compound frond 2674','Leaf 0177 • 066 axis actual station','Leaf 0126 • 048 axis actual station','Silk V3 • truly seated compound frond 2770','Silk V3 • truly seated compound frond 2851','Leaf 0665 • 240 axis actual station','Leaf 0681 • 245 axis actual station']
def main(base,out):
 assert not out.exists();out.mkdir()
 ap=D/'actual-silk-existing-leaf-actions-pure-v1/actual-silk-existing-leaf-source-actions-receipt.json';az=ap.parent/'actual-silk-existing-leaf-source-actions.npz'
 ep=D/'actual-silk-native-organ-donor-numeric-pure-v3/actual-silk-organ-donor-source-numeric-receipt.json';ez=ep.parent/'actual-silk-organ-donor-source-numeric.npz'
 gp=D.parent/'actual-welded-lateral-root-emergence-source-study/exact-original-ground-payload-attempt1/silk.json'
 assert sha(ap)=='e7076f892dc1f5b7d2f026b74c26b275f16805b9c2fb91fa72fde8713ab2250c'and sha(az)=='3d5a3acbdce202c3489815cf68d9749c4031c05af6b92bbec432daec19924fa1'
 assert sha(ep)=='055261f74962297983f1f8e93fd70f3ffffe64b8e1ee21707e913b20e50c6f23'and sha(ez)=='21d71f6d4172076d386f26510491e493aa5fa8b3f5a1b07d82e043be7a35387d'and sha(gp)=='20448fd302cd2aa0de44dceb1103298c34cbc2f42b66f2b8ee54135adeb516aa'
 A=json.loads(ap.read_bytes());E=json.loads(ep.read_bytes());G=json.loads(gp.read_bytes());owner=orig.owner_path(base,'silk');assert sha(owner)==orig.OWNER_PINS['silk']['owner_archive_sha']
 V=np.asarray(G['actual_original_ground_relative_pressure_xyz'],dtype='f4').astype('f8');c=np.asarray(G['actual_original_ground_corner_vertices'],dtype='i4');off=np.asarray(G['actual_original_ground_face_offsets'],dtype='i4')
 assert hd(V.astype('f4'))==G['actual_old_ground_relative_shape_key_rows'][1]['positions_sha256']and hd(c)==G['actual_original_ground_corner_vertices_sha256']and hd(off)==G['actual_original_ground_face_offsets_sha256']
 # Exact mature ground pressure is constant one after f451, old geometry
 # unchanged. Both native face fan triangulations are conservatively used.
 assert G['actual_old_ground_pressure_bezier_control_points'][-2][1][:2]==[451.0,1.0]and all(a[1]==1. for a in G['actual_old_ground_pressure_bezier_control_points'][-1])
 tris=[]
 for fan in (0,1):
  for i in range(len(off)-1):
   a=c[off[i]:off[i+1]].tolist();a=a if fan==0 else a[1:]+a[:1];tris.extend([a[0],a[j],a[j+1]]for j in range(1,len(a)-1))
 T=V[np.asarray(tris,dtype='i4')];cent=T[:,:,:2].mean(1);rad=np.max(np.linalg.norm(T[:,:,:2]-cent[:,None],axis=2),axis=1);tree=cKDTree(cent);maxr=float(rad.max())+1e-8
 def ground(xy):
  # Exact conservative upper ground height at every requested x/y for both
  # real face fans. Triangle centroid radius guarantees no omitted triangle.
  ans=np.full(len(xy),-np.inf)
  for k,ids in enumerate(tree.query_ball_point(xy,maxr)):
   a=T[ids];u=a[:,1,:2]-a[:,0,:2];v=a[:,2,:2]-a[:,0,:2];w=xy[k]-a[:,0,:2];den=u[:,0]*v[:,1]-u[:,1]*v[:,0];ok=np.abs(den)>1.e-12
   if not np.any(ok):continue
   a,u,v,w,den=a[ok],u[ok],v[ok],w[ok],den[ok]
   b=(w[:,0]*v[:,1]-w[:,1]*v[:,0])/den;d=(u[:,0]*w[:,1]-u[:,1]*w[:,0])/den;m=(b>=-1e-9)&(d>=-1e-9)&(b+d<=1+1e-9)
   if np.any(m):ans[k]=np.max(a[m,0,2]+b[m]*(a[m,1,2]-a[m,0,2])+d[m]*(a[m,2,2]-a[m,0,2]))
  assert np.isfinite(ans).all()
  return ans
 rows=[];arrays={}
 with np.load(az,allow_pickle=False)as a,np.load(ez,allow_pickle=False)as e,np.load(owner,allow_pickle=False)as o:
  for ix,name in enumerate(SELECTION):
   r=next(x for x in A['rows']if x['actor']==name);i=r['axis'];C=r['actual_native_curves'];tag=f'axis_{i:04d}';d=o[tag+'_dates'];g=o[tag+'_uniform_scale'];l=o[tag+'_location']
   def cv(p,j):
    x=a[C[p+':'+str(j)]['array']];assert hd(x)==C[p+':'+str(j)]['sha256'];return x
   sc=cv('scale',0);peak=float(np.max(sc[(sc[:,0]>=580)&(sc[:,0]<=630),1]));dd=np.arange(630,675);rel=int(dd[np.interp(dd,sc[:,0],sc[:,1])<peak*.98][0])-1
   def val(p):return np.array([np.interp(rel,cv(p,j)[:,0],cv(p,j)[:,1])for j in range(3)])
   z=float(np.interp(rel,d,g));ownerloc=np.array([np.interp(rel,d,l[:,j])for j in range(3)]);q0=val('location')*z+ownerloc;size=val('scale')*z;R0=Rotation.from_euler('xyz',val('rotation_euler'))
   h=cv('hide_render',0);assert h[np.searchsorted(h[:,0],rel,'right')-1,1]<.5 and q0[2]>4. and np.linalg.norm(q0[:2])>2.
   theta=float(np.arctan2(q0[1],q0[0]));sector=int((theta+np.pi)/(2*np.pi)*12)%12;assert sector==ix
   w=next(x for x in E['rows']if x['donor']==r['source_donor']);donor=e[w['archive_tag']+'_positions'];assert hd(donor)==w['actual_original_position_sha256'];v=donor.astype('f8')*size
   # Fall through air at compressed seasonal clock with outward wind and
   # lightly damped rotation; final orientation retains entire donor shape.
   drift=1.18+.12*(ix%4);heading=theta+(.09 if ix%2 else -.12);radial=np.array([np.cos(heading),np.sin(heading)]);side=np.array([-radial[1],radial[0]])
   xyend=q0[:2]+radial*drift;Rf=Rotation.from_euler('z',theta+.35+ix*.17);xf=Rf.apply(v);groundz=ground(xf[:,:2]+xyend);zland=float(max(groundz-xf[:,2])+.0002)
   duration=int(round((q0[2]-zland)*16/1.45));landing=rel+duration;assert 675<=landing<=716
   dates=np.arange(rel,landing+.01,.5);t=(dates-rel)/duration
   sq=Slerp([0.,1.],Rotation.concatenate([R0,Rf]));q=[];quats=[];checks=[];seat_adjust=[]
   for j,u in enumerate(t):
    smooth=u*u*(3-2*u);xy=q0[:2]+radial*drift*(u*.7+smooth*.3)+side*.11*np.sin(u*3*np.pi)*np.sin(np.pi*u)
    wav=np.sin(2*np.pi*u)*np.sin(np.pi*u)*.42;R=sq([smooth])[0]*Rotation.from_euler('y',wav);xyz=R.apply(v)
    zc=q0[2]+(zland-q0[2])*(u**1.26)
    # AABB global ground upper easy for aerial poses. Exact two-fan ray all
    # original donor vertices for settling poses within terrain elevation.
    safe=zc+float(xyz[:,2].min())-float(V[:,2].max());adjust=0.
    if safe<.10:
     gz=ground(xyz[:,:2]+xy);want=float(max(gz-xyz[:,2])+.0002);adjust=max(0.,want-zc);zc+=adjust;safe=float(np.min(xyz[:,2]+zc-gz))
    assert safe>=.00019999
    q.append([*xy,zc]);quats.append(R.as_quat());checks.append(safe);seat_adjust.append(adjust)
   q=np.asarray(q,dtype='f4');quats=np.asarray(quats,dtype='f4')
   for j in range(1,len(quats)):
    if np.dot(quats[j-1],quats[j])<0.:quats[j]*=-1
   re=Rotation.from_quat(quats[0]);assert np.max(np.abs(re.as_matrix()-R0.as_matrix()))<2e-7 and np.max(np.abs(q[0].astype('f8')-q0))<3e-7
   assert max(seat_adjust)<.003
   k=f'leaf_{ix:02d}';arrays[k+'_dates']=dates.astype('f4');arrays[k+'_location']=q;arrays[k+'_quaternion_xyzw']=quats;arrays[k+'_scale']=size.astype('f4')
   rows.append(dict(actor=name,axis=i,donor=r['source_donor'],actual_source_date=rel,actual_landing_date=landing,actual_source_sector=sector,actual_source_old_actor_action_sha256=r['actual_original_baseline_actor_native_action_sha256'],actual_release_original_xyzm=q0.tolist(),actual_release_actual_scale_xyz=size.tolist(),actual_landing_xyzm=q[-1].tolist(),actual_mature_soil_min_clearance_m=float(min(checks)),actual_max_additive_sediment_seat_adjust_m=float(max(seat_adjust)),actual_pose_dates=len(dates),actual_motion_location_sha256=hd(q),actual_motion_quaternion_xyzw_sha256=hd(quats)))
 p=out/'actual-silk-outer-leaf-abscission-source-v1.npz';np.savez_compressed(p,**arrays);j=out/'actual-silk-outer-leaf-abscission-source-receipt.json';j.write_text(json.dumps(dict(scope='Provisional actual original Silk adult outer leaf release/whole donor ground settling candidate. Actual release exact old actor world pose; actual mature terrain source both fans, all sampled leaf vertices clearance. Old branches/other leaves, interstitial below sampled dates, and native author/optics explicitly not yet passed.',actual_original_leaf_actions_receipt_sha256=sha(ap),actual_original_donor_receipt_sha256=sha(ep),actual_ground_source_sha256=sha(gp),actual_selected_leaf_sites=len(rows),actual_pose_count=sum(x['actual_pose_dates']for x in rows),actual_numeric_archive_sha256=sha(p),actual_numeric_archive_bytes=p.stat().st_size,actual_contact_and_native_held=True,rows=rows),indent=2)+'\n');print(sha(j))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
