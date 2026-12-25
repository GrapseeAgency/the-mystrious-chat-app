from pathlib import Path
import hashlib,json,sys,math
import numpy as np
base=Path(sys.argv[1]);P=base/'structural-realism/persian-jacaranda-reviewed-v4-v3'
specs=[('persian-silk-tree','v42-supported-emergence-clean-native-source/persian-silk-tree-native-v42-supported-emergence.author.json','191a0d70629dd2462cd555c424f7ee885858551a5980b383bd2b899d56bb05a8','persian-v4-offline-precompute-attempt1','2fdeae9a0ceaec88ea91b452a6b3d4fcd6ac3dc7f20628e41bec87e900a6203a',534,451),('cerrado-jacaranda-study','v31-supported-emergence-clean-native-source/cerrado-jacaranda-native-v31-supported-emergence.author.json','f3db85a35eed432a3cafd66c814d1d17f86523b0de605353dc1c795f77b42e8e','jacaranda-v3-offline-precompute-attempt1','1a7a9cc556120b3955de5448dfd9f109b86901be4668e6556b785244cc0be849',510,474)]
def sha(p):
 with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def sample(d,v,f):
 j=int(np.searchsorted(d,f,side='right'))
 if j==0:return v[0].astype('f8')
 if j==len(d):return v[-1].astype('f8')
 u=(f-d[j-1])/(d[j]-d[j-1]);return v[j-1].astype('f8')*(1-u)+v[j].astype('f8')*u
def at(x,t):
 u=t*(len(x)-1);j=min(len(x)-2,int(u));return x[j]*(1-u+j)+x[j+1]*(u-j)
def angle(a,b):
 a=a/max(np.linalg.norm(a),1.e-12);b=b/max(np.linalg.norm(b),1.e-12)
 return math.degrees(math.acos(float(np.clip(a@b,-1,1))))
def rms(r):
 c=r.mean(axis=1);return c,np.sqrt(np.mean(np.sum((r-c[:,None,:])**2,axis=2),axis=1))
out=[]
for slug,auth,ah,folder,nh,f,handoff in specs:
 a=base/slug/auth;n=P/folder/'corrected-native-ring-arrays.npz'
 assert sha(a)==ah and sha(n)==nh
 A=json.loads(a.read_text());v=A['supported_juvenile_emergence_revision'];assert v['maximum_actual_adult_world_matrix_difference']==0 and f>=handoff
 W=A['stable_axis_history'];depth={};rows={}
 with np.load(n,allow_pickle=False)as z:
  for i,w in enumerate(W):
   depth[i]=0 if i==0 else depth[w['parent']]+1
   d=z[f'axis_{i:04d}_dates'];r=sample(d,z[f'axis_{i:04d}_rings'],f);c,rad=rms(r);rows[i]=(r,c,rad)
 trunk,tc,tr=rows[0]
 assert trunk.shape[1]==11
 main=[]
 for i,w in enumerate(W):
  if depth[i]!=1 or 'root toe'in w['native_object']:continue
  r,c,rad=rows[i];q=w['parent'];p,pc,pr=rows[q];t=float(w['parent_station'])
  u=t*(len(pc)-1);j=min(len(pc)-2,int(u));sp=at(pc,t);sr=float(at(pr,t))
  child=c[1]-c[0];parent=pc[j+1]-pc[j];baseerr=float(np.linalg.norm(c[0]-sp))
  bends=[angle(c[k]-c[k-1],c[k+1]-c[k])for k in range(1,len(c)-1)]
  main.append(dict(axis=i,parent=q,station=t,parent_station_rms_radius_mm=1000*sr,child_base_rms_radius_mm=1000*float(rad[0]),child_next_radius_mm=1000*float(rad[1]),child_base_to_parent_radius=float(rad[0]/sr),collar_base_to_next_radius=float(rad[0]/rad[1]),child_first_ring_center_offset_mm=1000*baseerr,inside_parent_centerline_radius_margin_mm=1000*(sr-baseerr),initial_tangent_to_parent_angle_deg=angle(child,parent),highest_internal_centerline_bend_deg=max(bends),highest_internal_centerline_bend_ring_index=1+int(np.argmax(bends)),first_segment_length_mm=1000*float(np.linalg.norm(child))))
 out.append(dict(species=slug,actual_author_sha256=ah,structural_key_archive_sha256=nh,mature_source_frame=f,exact_adult_source_transform_handoff=handoff,actual_axis_count=len(W),primary_nonroot_forks=len(main),trunk_ring_count=len(tr),trunk_ring_sides=trunk.shape[1],trunk_root_rms_radius_mm=1000*float(tr[0]),trunk_mid_rms_radius_mm=1000*float(tr[len(tr)//2]),circle_polygon_sagitta_proxy_at_root_mm=1000*float(tr[0])*(1-math.cos(math.pi/trunk.shape[1])),maximum_collar_ratio_candidates=sorted(main,key=lambda x:x['child_base_to_parent_radius'],reverse=True)[:4],maximum_centerline_bend_candidates=sorted(main,key=lambda x:x['highest_internal_centerline_bend_deg'],reverse=True)[:4],primary_all_rows=main))
print(json.dumps(dict(scope='Actual exact adult stored ring geometry from independently audited structural archives and unchanged mature native transforms; source-centered junction/curvature metrics, not joined surface topology or rendered visual realism. Circle sagitta is a polygon-resolution proxy, not actual mesh surface error. Parent/child actors remain separate original topology.',species=out),ensure_ascii=False,separators=(',',':')))
