"""Actual original provisional Cerrado grade and new genuine herbaceous
tuft neighborhoods: illustrative mineral/organic/moisture pigment,
exact outer edge field continuation. No grade geometry alteration."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 H=D/'dec29-jac-mature-graded-patchy-herbaceous-habitat-v1';h=need(H/'fresh-jac-mature-graded-patchy-habitat.npz','fd96930383de1987bca2768d699f359559914d6de6e6144757fd9bc1a7ee37db');hr=need(H/'fresh-jac-mature-graded-patchy-habitat-receipt.json','d0a30eeaa7ac81dd46a8b681902535daf58aabdb45d3f08a32656b1423ce154a')
 G=need(D/'dec28-jac-fresh-mature-actual-grade-root-v1/fresh-jac-mature-actual-grade-root.npz','c4ee70e1485351318b3f80aa67d1a03117c287b663091495d3b70837cd703f7f')
 C=need(D/'dec28-jac-fresh-mature-static-canopy-seasonal-v3/fresh-jac-mature-static-canopy-seasonal-source.npz','5a66fdd6077f9d450cd1822ebb696dd606e4640fb386d7162f9f9ef002d96c5c')
 P=need(D/'dec29-jac-fresh-mature-whole-specimen-source-v1/fresh-jac-mature-whole-specimen-source.npz','3da08d91419e8973bf87980a9b08714864cf90145d748c8f07fa2ceec39b33f9')
 A=np.load(G,allow_pickle=False);B=np.load(h,allow_pickle=False);Z=np.load(C,allow_pickle=False);X=np.load(P,allow_pickle=False);assert json.loads(hr.read_bytes())['actual_source_pass'];V=A['actual_ground_f451'].astype('f8');ap=X['actual_apron_vertices'].astype('f8');edge=X['actual_perimeter_indices'];assert np.array_equal(ap[:len(edge)].astype('f4'),V[edge].astype('f4'))
 grass=B['actual_tuft_centres'].astype('f8');loc=Z['source_actor_world_locations'][:,:2];lens=Z['source_actor_donor_lengths'];gate=Z['source_actor_gate'];assert len(grass)==1400
 def proxy(p,cent,r,scale):
  out=[]
  for i in range(0,len(p),96):
   d=((p[i:i+96,None,:2]-cent[None,:,:])**2).sum(2);out.extend((1-np.exp(-np.sum(np.exp(-d/(2*r**2)),axis=1)*scale)).tolist())
  return np.asarray(out)
 near=proxy(V,grass,.35,.25);x,y=V[:,:2].T;patch=np.clip(.5+.22*np.sin(.82*x+.31*y)+.17*np.cos(1.13*y-.42*x)+.10*np.sin(2.6*x-1.3*y),0,1);depression=np.clip((.01-V[:,2])/.045,0,1);rad=np.linalg.norm(V[:,:2],axis=1);root_organic=np.exp(-rad**2/(2*2.1**2));shades=[];hues=[];rough=[];aps=[];apr=[];rows=[]
 # Warm weathered mineral soil plus dark organic fragments near
 # actual shaded crown/tussocks. No painted grass substitute.
 red=np.array([.235,.126,.065]);mineral=np.array([.30,.211,.125]);organic=np.array([.078,.049,.029]);wetvals=(.5,.25,.62,.37,.14,.51)
 for fi,wet in enumerate(wetvals):
  active=gate[fi]>0;shade=proxy(V,loc[active],lens[active]*.9+.20,.07)if active.any()else np.zeros(len(V));shades.append(shade)
  hum=np.clip(.10+.30*wet+.18*depression+.17*near+.18*shade,0,1);mix=np.clip(.20+.32*patch,0,1);col=red[None,:]*(1-mix[:,None])+mineral[None,:]*mix[:,None];org=np.clip(.14*root_organic+.30*near+.22*shade,0,.64);col=col*(1-org[:,None])+organic[None,:]*org[:,None];col*=1-.26*hum[:,None];ru=np.clip(.88-.23*hum+.03*patch,.55,.91)
  ec=col[edge];er=ru[edge];cc=[ec];rr=[er]
  for i in range(1,4):
   xy=ap[i*len(edge):(i+1)*len(edge),:2];t=i/3;f=np.clip(.5+.19*np.sin(.17*xy[:,0]+.08*xy[:,1])+.16*np.cos(.11*xy[:,1]-.08*xy[:,0]),0,1);far=(red[None,:]*(1-f[:,None])+mineral[None,:]*f[:,None])*(1-.18*wet);cc.append(ec*(1-t)+far*t);rr.append(er*(1-t)+(.80+.04*f)*t)
  ac=np.concatenate(cc);ar=np.concatenate(rr);assert np.array_equal(ac[:len(edge)],ec)and np.array_equal(ar[:len(edge)],er);hues.append(col.astype('f4'));rough.append(ru.astype('f4'));aps.append(ac.astype('f4'));apr.append(ar.astype('f4'));rows.append(dict(frame=int(Z['source_frames'][fi]),color_min=col.min(0).tolist(),color_max=col.max(0).tolist(),roughness_min=float(ru.min()),roughness_max=float(ru.max()),actual_apron_source_seam_material_exact=True))
 q=dict(source_frames=Z['source_frames'],actual_ground_base_color_linear=np.asarray(hues),actual_ground_roughness=np.asarray(rough),actual_apron_base_color_linear=np.asarray(aps),actual_apron_roughness=np.asarray(apr),actual_ground_canopy_shade_proxy=np.asarray(shades,dtype='f4'),actual_herbaceous_tuft_neighborhood=near.astype('f4'))
 assert not out.exists();out.mkdir();p=out/'fresh-jac-mature-mineral-habitat-field.npz';np.savez_compressed(p,**q);r=out/'fresh-jac-mature-mineral-habitat-field-receipt.json';r.write_text(json.dumps(dict(scope='Actual new generic herbaceous habitat source and true original Cerrado grade; warm natural mineral/organic pigment patches and roughness, exact outer edge continuation. Illustrative color not measured local site, no geometry changes/native or optic acceptance.',source_hashes={str(x.relative_to(R)):sha(x)for x in(h,hr,G,C,P)},actual_source_pass=True,actual_source_ground_vertex_count=len(V),actual_source_apron_vertex_count=len(ap),actual_rows=rows,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in q.items()}),indent=2)+'\n');print(sha(r),sha(p),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
