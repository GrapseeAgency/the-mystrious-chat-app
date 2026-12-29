"""Exact actual mature new qualified Jac basal root compound material.
Old upper rings1–12 exact field retained, root candidate's new vertices
based on actual old section radii and original pressure grade. No
geometry change or original historical merged source claim."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 H=D/'dec29-jac-mature-measured-root-shoulder-v3';h=need(H/'jac-mature-measured-root-shoulder.npz','9d3b486c20e0afc636d70142afad98c44370dce17296eaba38f232ccc0bd0533');hr=need(H/'jac-mature-measured-root-shoulder-receipt.json','294561799249c7fb2a28b612ee2993558c93fbe2f3e79213c434bd17261b2d9e');hc=need(D/'dec29-jac-mature-measured-root-shoulder-contacts-v3-unique-v1/jac-mature-measured-root-shoulder-contact-receipt.json','3756f02360117d9a317a2af34d5e0b453577012d1b80b0f6a40542c1fd18adee')
 M=D/'dec29-jac-fresh-mature-whole-specimen-source-v1';m=need(M/'fresh-jac-mature-whole-specimen-source.npz','3da08d91419e8973bf87980a9b08714864cf90145d748c8f07fa2ceec39b33f9')
 G=need(D/'dec28-jac-fresh-mature-actual-grade-root-v1/fresh-jac-mature-actual-grade-root.npz','c4ee70e1485351318b3f80aa67d1a03117c287b663091495d3b70837cd703f7f')
 X=np.load(h,allow_pickle=False);A=np.load(m,allow_pickle=False);Q=np.load(G,allow_pickle=False);assert json.loads(hc.read_bytes())['actual_changed_basal_scope_pass']
 W=X['vertices'].astype('f8');u=12*11;raw=Q['axis_0000_raw_exact_rings'].astype('f8');assert np.array_equal(W[:u],raw[1:].reshape(-1,3))
 roots=[raw]+[Q[f'axis_{i:04d}_raw_exact_rings'].astype('f8')for i in range(1,7)];cent=[];r0=[]
 for v in roots:
  mid=v.mean(1);cent.extend(mid);r0.extend(np.linalg.norm(v-mid[:,None],axis=2).mean(1))
 cent=np.asarray(cent);r0=np.asarray(r0);d=((W[:,None]-cent[None,:])**2).sum(2);radius=r0[d.argmin(1)];V=Q['actual_ground_f451'];grade=LinearNDInterpolator(V[:,:2],V[:,2]);height=W[:,2]-grade(W[:,:2]);assert np.isfinite(height).all()
 def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
 age=smooth((radius-.003)/.07);damp=smooth((.045-height)/.09);patch=np.clip(.55+.2*np.sin(4*W[:,0]+1.3*W[:,1]+.45*W[:,2])+.16*np.cos(5*W[:,1]-.8*W[:,0]+.6*W[:,2]),0,1)
 cc=np.array([.12,.088,.047])[None,:]*(1-age[:,None])+np.array([.20,.174,.143])[None,:]*age[:,None];cc*=((.83+.27*patch)*(1-.30*damp))[:,None];relief=np.minimum(radius*.035,.000065+.0011*age);rough=.57+.21*age+.06*patch-.07*damp
 y=dict(actual_wood_bark_color_linear=cc.astype('f4'),actual_wood_roughness=rough.astype('f4'),actual_wood_relief_cap_m=relief.astype('f4'),actual_wood_old_cortex_weight=age.astype('f4'))
 for k,v in y.items():
  v[:u]=A[k][11:143];assert np.array_equal(v[:u],A[k][11:143])
 # Actual coherent source smooth vertex normals, weighted real
 # face area, preserving exact prior upper material. No flat seam fans.
 faces=[]
 for a,b in zip(X['face_offsets'][:-1],X['face_offsets'][1:]):
  row=X['faces_flat'][a:b];faces.extend((row[0],row[i],row[i+1])for i in range(1,len(row)-1))
 faces=np.asarray(faces,dtype='i4');tri=W[faces];nn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);acc=np.zeros_like(W)
 for i in range(3):np.add.at(acc,faces[:,i],nn)
 norm=np.linalg.norm(acc,axis=1);assert np.all(norm>1e-12);y['actual_continuous_vertex_normals']=(acc/norm[:,None]).astype('f4')
 HC=need(D/'dec29-jac-mature-graded-patchy-herbaceous-habitat-v1/fresh-jac-mature-graded-patchy-habitat.npz','fd96930383de1987bca2768d699f359559914d6de6e6144757fd9bc1a7ee37db');g=np.load(HC,allow_pickle=False)['actual_grass_vertices'][0].reshape(-1,28,3);low=W[W[:,2]<float(g[:,:,2].max())+.05];lo=low.min(0);hi=low.max(0);over=np.all(g.max(1)>=lo,axis=1)&np.all(g.min(1)<=hi,axis=1);assert not over.any()
 assert not out.exists();out.mkdir();p=out/'jac-mature-measured-root-bark.npz';np.savez_compressed(p,**y);r=out/'jac-mature-measured-root-bark-receipt.json';r.write_text(json.dumps(dict(scope='Exact proven mature local new basal geometry material only. Original upper trunk rings1–12 exact prior numeric field, new root/collar physically radius-calibrated material and grade contact, no geometry changes.',source_hashes={str(v.relative_to(R)):sha(v)for v in(h,hr,hc,m,G,HC)},actual_source_pass=True,actual_f451_grass_root_broad_overlap_count=int(over.sum()),actual_f451_grass_count=len(g),actual_old_upper_132_material_points_exact=True,actual_new_root_material_vertices=len(W)-u,actual_relief_range_m=[float(y['actual_wood_relief_cap_m'].min()),float(y['actual_wood_relief_cap_m'].max())],actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in y.items()}),indent=2)+'\n');print(sha(r),sha(p),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
