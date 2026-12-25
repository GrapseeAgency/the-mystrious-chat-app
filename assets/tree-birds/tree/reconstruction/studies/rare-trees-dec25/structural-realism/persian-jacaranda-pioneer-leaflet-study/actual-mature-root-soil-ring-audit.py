from pathlib import Path
import json,hashlib,sys,math
import numpy as np
base=Path(sys.argv[1]);P=base/'structural-realism/persian-jacaranda-reviewed-v4-v3'
spec=[('persian-silk-tree','v42-supported-emergence-clean-native-source','persian-silk-tree-native-v42-supported-emergence.author.json','191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8','independent-stock-v42-season-attempt1/native-v42-season-reopen.json','2a083f2fe5e18e204f32fe49c10c330d4defcd83efb6e20910fbc753cfb34af3','persian-v4-offline-precompute-attempt1','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a',534),('cerrado-jacaranda-study','v31-supported-emergence-clean-native-source','cerrado-jacaranda-native-v31-supported-emergence.author.json','f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e','independent-stock-v31-season-attempt1/native-v31-season-reopen.json','6c55cf7603c9bc79021be485f017a2647e2eff02a0e5e0e212233e35d4d1926d','jacaranda-v3-offline-precompute-attempt1','1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849',510)]
def h(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sample(d,v,f):
 j=int(np.searchsorted(d,f,side='right'))
 if j==0:return v[0].astype('f8')
 if j==len(d):return v[-1].astype('f8')
 u=(f-d[j-1])/(d[j]-d[j-1]);return v[j-1].astype('f8')*(1-u)+v[j].astype('f8')*u
out=[]
for slug,folder,afile,ah,rfile,rh,npz,nh,f in spec:
 root=base/slug/folder;a=root/afile;r=root/rfile;n=P/npz/'corrected-native-ring-arrays.npz'
 assert h(a)==ah and h(r)==rh and h(n)==nh
 A=json.loads(a.read_text());R=json.loads(r.read_text());W=A['stable_axis_history'];author=A['supported_juvenile_emergence_revision']
 assert author['maximum_actual_adult_world_matrix_difference']==0.
 actual=R['actual_reopened_native_pose_checks'][str(f)]['actual_native_root_soil'];soil={x['axis']:x for x in actual['actual_root_toes']}
 rows=[]
 with np.load(n,allow_pickle=False)as z:
  for i,w in enumerate(W):
   if 'root toe'not in w['native_object']:continue
   d=z[f'axis_{i:04d}_dates'];v=sample(d,z[f'axis_{i:04d}_rings'],f);c=v.mean(axis=1);rr=np.sqrt(np.mean(np.sum((v-c[:,None,:])**2,axis=2),axis=1));dr=c[-1]-c[0]
   rows.append(dict(axis=i,root_direction_deg=(math.degrees(math.atan2(dr[1],dr[0]))+360)%360,root_horizontal_reach_mm=1000*float(np.linalg.norm(dr[:2])),centerline_arc_mm=1000*float(np.linalg.norm(np.diff(c,axis=0),axis=1).sum()),root_base_radius_mm=1000*float(rr[0]),root_distal_radius_mm=1000*float(rr[-1]),actual_midroot_top_clearance_mm=1000*soil[i]['midroot_top_clearance_m'],actual_distal_top_burial_mm=-1000*soil[i]['distal_top_clearance_m']))
 assert len(rows)==6 and len(soil)==6
 ang=sorted(x['root_direction_deg']for x in rows);gaps=[ang[j+1]-ang[j]for j in range(5)]+[360+ang[0]-ang[-1]]
 out.append(dict(species=slug,actual_mature_root_frame=f,actual_author_sha256=ah,actual_independent_season_receipt_sha256=rh,actual_wood_key_archive_sha256=nh,foot_center_burial_mm=1000*actual['foot_center_burial_m'],root_angle_gaps_deg=gaps,all_six_actual_root_toes=rows))
print(json.dumps(dict(scope='Exact mature stored root ring geometry with actual independently stock-reopened native soil BVH clearance witnesses; no render or claim root visual silhouettes naturally read. Root radial spacing intentionally approximate and actual lengths/girth vary.',species=out),ensure_ascii=False,indent=2))
