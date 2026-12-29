"""Actual new locally qualified Silk measured basal mesh material. Old
upper original 132 bark field points unchanged; actual radius and grade
root field. No geometry or original merged-root recovery claim."""
import json,sys
from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 H=D/'dec29-silk-mature-measured-root-shoulder-v3';h=need(H/'silk-mature-measured-root-shoulder.npz','9b93a6db25ec4c7f6fa1b40cc4e8f490c0f337f16fd7ffee1d548db878b3a95a');hr=need(H/'silk-mature-measured-root-shoulder-receipt.json','1e2c679bf70d856f4738b1aa2440f5d8bfaad48768093722c70e6ce59887c39d');hc=need(D/'dec29-silk-mature-measured-root-shoulder-contacts-v3/silk-mature-measured-root-shoulder-contact-receipt.json','dd2cc3f3c8f11e506d47aabde1bceb93648972a63607651ac5f93924147dce18')
 M=D/'dec29-silk-mature-actual-bole-bark-field-v1';m=need(M/'silk-mature-actual-bole-bark-field.npz','d3f2752e3172dedd9bb4c964df27bdb1c1f5733bca8209442f5dc22d6b0938e1')
 G=need(D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3/fresh-silk-complete-adult-seasonal-source-assembly.npz','2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32')
 C=need(D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1/fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9')
 X=np.load(h,allow_pickle=False);A=np.load(m,allow_pickle=False);Q=np.load(G,allow_pickle=False);Z=np.load(C,allow_pickle=False);assert json.loads(hc.read_bytes())['actual_changed_basal_scope_pass']
 W=X['vertices'].astype('f8');u=12*11;v0=Z['actual_wood_ring_world'][0];o=Z['actual_wood_ring_offsets'];sh=Z['actual_wood_ring_shapes'];roots=[v0[o[i]:o[i+1]].reshape(*sh[i],3).astype('f8')for i in range(7)];assert np.array_equal(W[:u],roots[0][1:].reshape(-1,3))
 cent=[];r0=[]
 for v in roots:
  mid=v.mean(1);cent.extend(mid);r0.extend(np.linalg.norm(v-mid[:,None],axis=2).mean(1))
 cent=np.asarray(cent);r0=np.asarray(r0);d=((W[:,None]-cent[None,:])**2).sum(2);radius=r0[d.argmin(1)];V=Q['exact_original_ground_selected_world'][0];grade=LinearNDInterpolator(V[:,:2],V[:,2]);height=W[:,2]-grade(W[:,:2]);assert np.isfinite(height).all()
 def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
 x,y,z=W.T;age=smooth((radius-.002)/.07);patch=np.clip(.55+.18*np.sin(5*x+1.7*y+.6*z)+.14*np.cos(7*y-2.1*x+.37*z)+.09*np.sin(11*x+9*y+1.1*z),0,1);damp=smooth((.055-height)/.09)
 young=np.array([.115,.109,.065]);older=np.array([.167,.142,.109]);cc=(young[None,:]*(1-age[:,None])+older[None,:]*age[:,None])*(.81+.32*patch[:,None]);cc*=1-.28*damp[:,None];rough=np.clip(.56+.24*age+.06*patch-.07*damp,.48,.88);relief=np.minimum(radius*.04,.000075+.001225*age)
 data=dict(color_linear=cc.astype('f4'),roughness=rough.astype('f4'),relief_m=relief.astype('f4'),old_cortex_weight=age.astype('f4'),above_grade_m=height.astype('f4'))
 for k,v in data.items():v[:u]=A['wood_'+k][0,11:143];assert np.array_equal(v[:u],A['wood_'+k][0,11:143])
 # Area-weighted true connected outer surface normals computed from
 # actual source triangles; use as continuous native corner normals on
 # the transition fans, removing the old flat triangle discontinuity.
 f=[]
 for a,b in zip(X['face_offsets'][:-1],X['face_offsets'][1:]):
  row=X['faces_flat'][a:b];f.extend((row[0],row[i],row[i+1])for i in range(1,len(row)-1))
 f=np.asarray(f,dtype='i4');q=W[f];nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);acc=np.zeros_like(W)
 for i in range(3):np.add.at(acc,f[:,i],nn)
 norms=np.linalg.norm(acc,axis=1);assert np.all(norms>1e-12);data['actual_continuous_vertex_normals']=(acc/norms[:,None]).astype('f4')
 assert not out.exists();out.mkdir();p=out/'silk-mature-measured-root-bark.npz';np.savez_compressed(p,**data);r=out/'silk-mature-measured-root-bark-receipt.json';r.write_text(json.dumps(dict(scope='Exact physical root local qualified material; original upper bark field byte exact. Root source grade contact and actual radius, no geometry changes, actual connected area-weighted smooth transition normals included, previous root candidate preserved.',source_hashes={str(v.relative_to(R)):sha(v)for v in(h,hr,hc,m,G,C)},actual_source_pass=True,actual_old_upper_132_material_points_exact=True,actual_new_root_material_vertices=len(W)-u,actual_relief_range_m=[float(data['relief_m'].min()),float(data['relief_m'].max())],actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in data.items()}),indent=2)+'\n');print(sha(r),sha(p),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
