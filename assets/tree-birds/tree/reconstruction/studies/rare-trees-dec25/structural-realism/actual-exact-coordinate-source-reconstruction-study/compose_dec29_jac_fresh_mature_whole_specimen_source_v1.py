"""Provisional J. cuspidifolia static mature leafy diagnostic source.
Preserve exact raw, non-welded mature stems, exact original pressure grade,
all 5,304 selected leaves and held actors. Actual bark physical size and
ground extension; no native, original blended master or art claim."""
from pathlib import Path
import json,sys,collections
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd,unit
from scipy.interpolate import LinearNDInterpolator
def main(out):
 C=D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3';c=need(C/'fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c');cr=need(C/'fresh-jac-mature-static-canopy-seasonal-source-receipt.json','1700de9cb638cacff6055ad0ef5f744f0387be3869bbb63046ffcc2df927cd6d')
 G=D/'dec28-jac-fresh-mature-actual-grade-root-v1';g=need(G/'fresh-jac-mature-actual-grade-root.npz','c4ee70e1485351318b3f80aa67d1a03117c287b663091495d3b70837cd703f7f');gr=need(G/'fresh-jac-mature-actual-grade-root-receipt.json','f5b49967c3be2424686ba4a9f9a91b5f6caf96069615e475a2d702ef24a38c39')
 P=D/'dec28-jac-fresh-mature-leaf-instancing-partition-v1';p=need(P/'fresh-jac-mature-leaf-instancing-partition.npz','a874f34cd3042a554a32a8ab43e2ff41285936fc6a774284be62001717cead92');pr=need(P/'fresh-jac-mature-leaf-instancing-partition-receipt.json','1be6948ffea391a5f07fa96cbd09cd7e6e6c020e412787f4efc0807e6f3a8df9')
 Z=np.load(c,allow_pickle=False);T=np.load(g,allow_pickle=False);L=np.load(p,allow_pickle=False);J=json.loads(cr.read_bytes());X=json.loads(gr.read_bytes());K=json.loads(pr.read_bytes());assert X['actual_raw_wood_root_axes_exact']and K['actual_source_pass']and len(Z['source_actor_ids'])==5304 and int(Z['static_scaffold_source_frame'])==451
 W=Z['actual_wood_ring_world'];O=Z['actual_wood_ring_offsets'];S=Z['actual_wood_ring_shapes'];V=T['actual_ground_f451'];co=T['actual_ground_corners'];off=T['actual_ground_offsets'];F=[co[off[i]:off[i+1]].tolist()for i in range(len(off)-1)];assert len(S)==802
 for i in range(7):assert np.array_equal(W[O[i]:O[i+1]].reshape(*S[i],3),T[f'axis_{i:04d}_raw_exact_rings'])
 assert int(Z['source_frames'][0])==451 and Z['source_actor_gate'][0].sum()==5304 and np.all(Z['source_actor_open_fraction'][0]==1)
 # Whole crown bounds include actual oriented distal donor vertices,
 # not just centre positions or exaggerated arbitrary foliage radius.
 mins=[W.min(0)];maxs=[W.max(0)];rot=Z['source_actor_world_basis'];pos=Z['source_actor_world_locations']
 for k in range(2,7):
  d=L[f'donor_{k}_distal_vertices'].astype('f8');lo=d.min(0);hi=d.max(0);corn=np.asarray([[x,y,z]for x in(lo[0],hi[0])for y in(lo[1],hi[1])for z in(lo[2],hi[2])]);ids=np.flatnonzero(Z['source_actor_donor_variants']==k);w=np.einsum('kij,pj->kpi',rot[ids],corn)+pos[ids,None,:];mins.append(w.min((0,1)));maxs.append(w.max((0,1)))
 lo=np.min(mins,axis=0);hi=np.max(maxs,axis=0)
 margin=.68;aim=(lo+hi)*.5;aim[2]=(max(0.,lo[2])+hi[2])*.5
 # Actual metric ground-safe camera: 19° down, selected diagonal
 # avoids placing root silhouette directly under an overlapping branch.
 yaw=np.radians(155.);pitch=np.radians(19.);back=unit(np.array([np.cos(yaw)*np.cos(pitch),np.sin(yaw)*np.cos(pitch),np.sin(pitch)]));right=unit(np.cross(np.array([0.,0.,1.]),back));up=unit(np.cross(back,right));C0=np.column_stack((right,up,back));bounds=np.asarray([[x,y,z]for x in(lo[0],hi[0])for y in(lo[1],hi[1])for z in(max(0.,lo[2]),hi[2])]);xy=(bounds-aim)@C0;scale=max((np.max(abs(xy[:,0]))+margin)*2*682/384,(np.max(abs(xy[:,1]))+margin)*2);cam=np.eye(4);cam[:3,:3]=C0;cam[:3,3]=aim+back*(scale+10.)
 # Extend exact original perimeter, common edge not overlapping plane.
 e=collections.Counter(tuple(sorted((a,b)))for face in F for a,b in zip(face,face[1:]+face[:1]));ed={x for x,n in e.items()if n==1};idx=np.asarray(sorted({i for x in ed for i in x}),dtype='i4');idx=idx[np.argsort(np.arctan2(V[idx,1],V[idx,0]))];assert {tuple(sorted((int(a),int(b))))for a,b in zip(idx,np.roll(idx,-1))}==ed
 E=V[idx].astype('f8');N=len(E);rs=[E]
 for sc in (1.5,2.5,4.5):
  ext=E.copy();ext[:,:2]*=sc;t=(sc-1)/3.5;ext[:,2]+=t*t*(.025*np.sin(ext[:,0]*.13)+.027*np.cos(ext[:,1]*.17));rs.append(ext)
 apron=np.concatenate(rs).astype('f4');ff=[]
 for i in range(3):
  for j in range(N):
   k=(j+1)%N;ff.extend(((i*N+j,(i+1)*N+j,(i+1)*N+k),(i*N+j,(i+1)*N+k,i*N+k)))
 rays=[]
 for x in(-1,0,1):
  for y in(-1,0,1):
   orig=cam[:3,3]+right*x*scale*.5*384/682+up*y*scale*.5;time=orig[2]/back[2];point=orig-time*back;assert orig[2]>.25 and np.linalg.norm(point[:2])<np.linalg.norm(apron[-N:,:2],axis=1).min()-.1;rays.append([x,y,float(orig[2]),float(np.linalg.norm(point[:2]))])
 assert np.array_equal(apron[:N],V[idx])
 # Distinct provisional Jac source material. Avoid uniform original
 # overly deep 18mm bump; actual physical radius sets maximum relief.
 radius=np.empty(len(W))
 for i,(nr,ns) in enumerate(S):
  s,t=O[i:i+2];w=W[s:t].reshape(nr,ns,3).astype('f8');center=w.mean(1);radius[s:t]=np.repeat(np.linalg.norm(w-center[:,None],axis=2).mean(1),ns)
 def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
 grade=LinearNDInterpolator(V[:,:2],V[:,2]);height=W[:,2]-grade(W[:,:2]);assert np.isfinite(height).all()
 age=smooth((radius-.003)/.07);damp=smooth((.045-height)/.09);patch=np.clip(.55+.2*np.sin(4*W[:,0]+1.3*W[:,1]+.45*W[:,2])+.16*np.cos(5*W[:,1]-.8*W[:,0]+.6*W[:,2]),0,1)
 # Thin gray-brown, warmer young twigs, older subdued pale gray; source
 # illustration not measured optical reflectance.
 cc=np.array([.12,.088,.047])[None,:]*(1-age[:,None])+np.array([.20,.174,.143])[None,:]*age[:,None];cc*=((.83+.27*patch)*(1-.30*damp))[:,None]
 relief=np.minimum(radius*.035,.000065+.0011*age);rough=(.57+.21*age+.06*patch-.07*damp)
 q=dict(actual_camera_world=cam.astype('f8'),actual_camera_ortho=np.asarray(scale),actual_perimeter_indices=idx,actual_apron_vertices=apron,actual_apron_triangles=np.asarray(ff,dtype='i4'),actual_wood_bark_color_linear=cc.astype('f4'),actual_wood_roughness=rough.astype('f4'),actual_wood_relief_cap_m=relief.astype('f4'),actual_wood_old_cortex_weight=age.astype('f4'))
 assert not out.exists();out.mkdir();a=out/'fresh-jac-mature-whole-specimen-source.npz';np.savez_compressed(a,**q);r=out/'fresh-jac-mature-whole-specimen-source-receipt.json';r.write_text(json.dumps(dict(scope='First whole mature static pre-affine diagnostic source for PROVISIONAL J. cuspidifolia reference. Actual 802 corrected raw wood axes, 5304 selected source compound leaves, exact original grade, not recovered merged root/host or native. New physical bark scale and perimeter ground completion, no old geometry changed; camera projections retain whole actual source bounds. Global old coverage/root/continuous/optical holds retained.',source_hashes={str(x.relative_to(R)):sha(x)for x in(c,cr,g,gr,p,pr)},actual_source_pass=True,actual_source_canopy_actor_count=5304,actual_exact_raw_wood_axes=802,actual_exact_original_grade_preserved=True,actual_original_merged_root_missing=True,actual_donor_envelope_conservative_world_bounds=[lo.tolist(),hi.tolist()],actual_camera_ground_safe_rays=rays,actual_bark_relief_cap_min_max_m=[float(relief.min()),float(relief.max())],actual_apron_exact_edge_count=N,actual_archive_sha256=sha(a),actual_archive_bytes=a.stat().st_size,actual_array_hashes={k:hd(v)for k,v in q.items()}),indent=2)+'\n');print(sha(r),sha(a),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
