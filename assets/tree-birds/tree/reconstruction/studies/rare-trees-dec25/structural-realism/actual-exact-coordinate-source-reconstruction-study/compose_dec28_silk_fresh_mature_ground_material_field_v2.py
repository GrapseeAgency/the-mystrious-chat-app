"""Actual exact mature habitat source ground material field. Stable
organic/humidity/grass neighborhood proxies based on real grade and
crown poses, not an image or painted leaf/root shapes."""
import json,sys
from pathlib import Path
import numpy as np
from measure_dec28_silk_actual_early_station_support_v1 import D,R,need,sha,hd
def main(out):
 A=D/'dec28-silk-fresh-complete-adult-seasonal-source-assembly-v3';a=need(A/'fresh-silk-complete-adult-seasonal-source-assembly.npz','2e07498581d99240b83be56bc81f0987ebae4f6ad33a14f9aeee4972164aff32')
 C=D/'dec28-silk-fresh-adult-canopy-original-terminal-recovery-v1';c=need(C/'fresh-silk-adult-canopy-original-terminal-recovery.npz','ace1c6a06327d3a08828ec56fd2bdae58639cfb405370f1bd6e9aaf5ff7d45b9')
 H=D/'dec28-silk-fresh-mature-graded-habitat-v4';h=need(H/'fresh-silk-mature-graded-habitat.npz','c8b7609a42df5374c657c1c4232f976966d6233e5b0f5a9f01e9e6979ca02c3a');hr=need(H/'fresh-silk-mature-graded-habitat-receipt.json','976614db647d2b040871c18be106b06876fc06736985edcbe0eccf28fac29f82')
 X=np.load(a,allow_pickle=False);Z=np.load(c,allow_pickle=False);W=np.load(h,allow_pickle=False);P=json.loads(hr.read_bytes());g=X['exact_original_ground_selected_world'];assert np.all(g==g[0]);G=g[0].astype('f8');edge=W['exact_ground_edge_indices'];ap=W['fresh_distant_apron_vertices'].astype('f8');assert np.array_equal(G[edge].astype('f4'),ap[:len(edge)].astype('f4'))
 pos=W['fresh_grass_tuft_positions'].astype('f8');leaf=Z['source_actor_world_locations'];lens=Z['source_actor_donor_lengths'];gate=Z['source_actor_gate'];assert len(pos)==1250 and leaf.shape[:2]==(5,2835)
 def canopy(p,fi):
  active=gate[fi]>0;loc=leaf[fi,active,:2];L=lens[active]*.9+.20;R=[]
  if not len(loc):return np.zeros(len(p))
  for i in range(0,len(p),128):
   d=((p[i:i+128,None,:2]-loc[None,:,:])**2).sum(2);R.extend((1-np.exp(-np.sum(np.exp(-d/(2*L[None,:]**2)),axis=1)*.11)).tolist())
  return np.asarray(R)
 def grass(p):
  R=[]
  for i in range(0,len(p),128):
   d=((p[i:i+128,None,:2]-pos[None,:,:])**2).sum(2);R.extend((1-np.exp(-np.sum(np.exp(-d/(2*.16**2)),axis=1)*.32)).tolist())
  return np.asarray(R)
 sh=np.asarray([canopy(G,fi)for fi in range(5)]);near=grass(G);organic=np.maximum(sh[0]*.78,near*.28)
 # Actual grade depressions and stable low-frequency terrestrial patches
 # modulate soil moisture/pigment. Source environmental illustration, not
 # measured site humidity. No green paint pretending to be new blades.
 relief=np.clip((.008-G[:,2])/.05,0,1);xy=G[:,:2];patch=.5+.22*np.sin(xy[:,0]*2.3+xy[:,1]*.6)+.16*np.cos(xy[:,1]*1.8-xy[:,0]*.8)+.12*np.sin((xy[:,0]+xy[:,1])*3.1);patch=np.clip(patch,0,1)
 dry=np.array([.19,.128,.075]);loam=np.array([.082,.055,.031]);deep=np.array([.044,.035,.021]);hues=[];rough=[];apc=[];apr=[];rows=[]
 for fi,wet in enumerate((.55,.42,.22,.35,.60)):
  mo=np.clip(.12+.42*wet+.23*relief+.18*organic+.08*sh[fi],0,1)
  mix=organic*.52+patch*.32;col=dry[None,:]*(1-mix[:,None])+loam[None,:]*mix[:,None];col=col*(1-mo[:,None]*.38)+deep[None,:]*(mo[:,None]*.38);# natural diffuse soil linear reflectance
  # Very small stable local organic hue around existing tuft bases,
  # not fake moss/albedo carpet as no new physical turf has been built.
  col[:,0]*=1-.07*near;col[:,1]*=1+.03*near
  ru=np.clip(.86-.28*mo+.04*patch,.50,.90)
  # Actual distant continuation inherits exact prior outer ring pigment,
  # transitions gradually to muted soil, not uniform brown flat plane.
  ec=col[edge];er=ru[edge];cc=[ec.copy()];aa=[er.copy()]
  for ring in range(1,4):
   U=ap[ring*len(edge):(ring+1)*len(edge)];t=ring/3;v=.5+.20*np.sin(.12*U[:,0]+.08*U[:,1])+.22*np.cos(.10*U[:,1]-.04*U[:,0]);v=np.clip(v,0,1);far=dry[None,:]*(1-v[:,None]*.40)+loam[None,:]*(v[:,None]*.40);far*=1-.20*wet;cc.append(ec*(1-t)+far*t);aa.append(er*(1-t)+(.76+.06*v)*t)
  a0=np.concatenate(cc);r0=np.concatenate(aa);assert np.array_equal(a0[:len(edge)],ec);hues.append(col.astype('f4'));rough.append(ru.astype('f4'));apc.append(a0.astype('f4'));apr.append(r0.astype('f4'));rows.append(dict(source_frame=float(Z['source_frames'][fi]),actual_ground_col_min=col.min(0).tolist(),actual_ground_col_max=col.max(0).tolist(),actual_ground_roughness_range=[float(ru.min()),float(ru.max())],actual_apron_edge_material_exact=True,actual_canopy_shade_proxy_range=[float(sh[fi].min()),float(sh[fi].max())]))
 Q=dict(source_frames=Z['source_frames'],actual_ground_base_color_linear=np.asarray(hues),actual_ground_roughness=np.asarray(rough),actual_distant_apron_base_color_linear=np.asarray(apc),actual_distant_apron_roughness=np.asarray(apr),actual_ground_projected_canopy_shade_proxy=sh.astype('f4'),actual_ground_organic_neighborhood_proxy=organic.astype('f4'),actual_ground_existing_grass_neighborhood_proxy=near.astype('f4'))
 assert not out.exists();out.mkdir();p=out/'fresh-silk-mature-ground-material-field.npz';np.savez_compressed(p,**Q);r=out/'fresh-silk-mature-ground-material-field-receipt.json';r.write_text(json.dumps(dict(scope='Fresh actual mature source grade material-field only, exact old terrain unchanged, old canopy projected shade proxy and real grass neighborhood, continuous organic soil tone and roughness over five source stages, exact outer seam material matching. Illustrative moisture/pigment, not empirical sample reflectance. Fine native shader may add true-scale aggregate normal (8–40mm physical noise, ≤1mm amplitude), no visible turf claim or native render.',source_hashes={str(x.relative_to(R)):sha(x)for x in(a,c,h,hr)},actual_source_pass=True,actual_old_ground_vertices=len(G),actual_apron_vertices=len(ap),actual_original_outer_edge_count=len(edge),actual_source_rows=rows,actual_archive_sha256=sha(p),actual_archive_bytes=p.stat().st_size,actual_array_hashes={k:hd(v)for k,v in Q.items()}),indent=2)+'\n');print(sha(r),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
