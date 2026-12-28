"""Fresh reference-stage cotyledon physical microcurvature and membrane
venation source, preserving exact petioles, distal bilobed outlines, other
fresh source organs and corrected underground collar. Not arbitrary
thickening or historical actor recovery. No native."""
from pathlib import Path
import json,sys
import numpy as np
from compose_dec28_jac_fresh_opposite_cotyledon_protophyll_stage_v1 import D,need,sha,hd,pairs,K,unit,smooth,terrain,faces,faces2tris
def main(out):
 p=need(D/'dec28-jac-fresh-buried-tapered-root-collar-source-v2/fresh-jac-buried-tapered-root-collar-source.npz','3aa9158018e1ebf516d2c9fba1566842e5a7853cb233fdc1eb0f50046d267da8')
 j=need(p.parent/'fresh-jac-buried-tapered-root-collar-source-receipt.json','98e8b9c92411471cbd626385cf99a5aedbd8c63fae2ceeddb171cd6db20521de')
 r=need(D/'dec28-jac-fresh-opposite-cotyledon-protophyll-stage-v1/fresh-jac-cotyledon-protophyll-stage-source-receipt.json','be27efef34a6369cb58e07f62c85e9307351c9efb4d8f991f7a202c7715d42c0')
 H=need(D/'dec28-jac-fresh-cotyledon-native-source-input-v1/fresh-jac-cotyledon-native-source-input-receipt.json','289e1a45df69b8e07e65a57d38c9a4339ba35b6b79558465f64b9c94cd08a462')
 J=json.loads(j.read_bytes());R=json.loads(r.read_bytes());B=json.loads(H.read_bytes());assert J['actual_new_source_pass']and R['actual_new_static_biological_source_pass']
 Z=dict(np.load(p,allow_pickle=False));Q={};exec(compile(K.read_bytes(),K.name,'exec'),Q);host=Z['fresh_rooted_stem_world'].astype('f8')[Z['fresh_rooted_stem_triangles']];ground=Z['original_ground_basis'].astype('f8')+B['source_true_ground_pressure']*(Z['original_ground_pressure'].astype('f8')-Z['original_ground_basis'].astype('f8'));gt=[faces2tris(faces(Z['original_ground_corners'],Z['original_ground_offsets']),f)for f in(0,1)]
 actors=[(Z[f'fresh_organ_{i}_world'].astype('f8'),Z[f'fresh_organ_{i}_triangles'])for i in range(4)];rows=[];held=[]
 prior=R['actual_source_both_fans'][0]['actual_four_fresh_organ_checks']
 for i in(2,3):
  P,T=actors[i];w=prior[i];L=w['physical_blade_length_m'];W=w['physical_blade_width_m'];th=w['physical_membrane_thickness_m'];rp=w['physical_petiole_radius_m'];d=unit(P[19]-P[18]);ray=np.asarray(w['actual_source_petiole_radial_direction']);tan=unit(d-ray*(d@ray));u=unit(np.cross(tan,d));n=unit(np.cross(d,u));base=P[19]-d*rp*.2;N=(len(P)-20)//2;assert 2*N+20==len(P)and N==321
  top=P[20:20+N];bot=P[20+N:];mid=(top+bot)*.5;delta=mid-base;x=np.clip(delta@u/(W*.5),-1.,1.);s=np.clip(delta@d/L,0.,1.)
  # A membrane with shallow cup/asymmetric lobe curl, fine central
  # tissue ridge and branching reticulation. The base's entire first
  # ~.08 L and petiole remain exact. Physically plausible sub-mm relief,
  # not making cotyledons into thick plastic.
  fade=smooth((s-.08)/.16);midrib=np.exp(-(x/.085)**2)*smooth(s/.12)*(1-smooth((s-.64)/.11))
  vein=np.zeros(N)
  for k,a in enumerate((.21,.36,.50,.61)):
   center=a+.20*np.abs(x);branch=np.exp(-((s-center)/.025)**2)*np.abs(x)*(1-np.abs(x))
   vein=np.maximum(vein,branch)
  vein=np.maximum(midrib,.75*vein);cup=(.025*x*x*np.sin(np.pi*s)+.012*x*np.sin(2*np.pi*s+(.4 if i==2 else -.4))+.010*x*x*np.sin(5*np.pi*s))*W
  displacement=fade*(cup+.000034*vein);extra=fade*.00004*midrib
  assert np.max(abs(displacement))<.05*W and extra.max()<.35*th
  V=P.copy();V[20:20+N]+=n*(displacement+extra*.5)[:,None];V[20+N:]+=n*(displacement-extra*.5)[:,None];V=V.astype('f4')
  assert np.array_equal(V[:20],P[:20].astype('f4'));M=np.zeros(len(V),dtype='f4');M[20:20+N]=M[20+N:]=(vein*fade).astype('f4');TW=np.ones(len(V),dtype='f4');TW[20:20+N]=TW[20+N:]=np.clip((np.linalg.norm(top-bot,axis=1)+extra)/th,.05,1.3).astype('f4')
  # Retain the actual prior source membrane thickness: central rib adds
  # at most40um; no ornamental thick rim. All old outline XY coordinates
  # exactly retained under leaf-normal displacement to float32 precision.
  oldx=(P[20:20+N]-base)@u;newx=(V[20:20+N].astype('f8')-base)@u;oldy=(P[20:20+N]-base)@d;newy=(V[20:20+N].astype('f8')-base)@d;err=max(float(np.max(abs(oldx-newx))),float(np.max(abs(oldy-newy))));assert err<1e-7
  tt=V.astype('f8')[T];n0,h=pairs(tt[36:],tt[36:],Q);aa=h[:,0]+36;bb=h[:,1]+36;ok=(aa<bb)&~np.any(T[aa,:,None]==T[bb,None,:],axis=(1,2));bad=h[ok]
  selfcount=len(bad)
  if selfcount:held.append([i,'new lamina self',selfcount])
  n1,h=pairs(tt,host,Q);ok=h[:,0]<36;bad=h[~ok]
  if not ok.any()or len(bad):held.append([i,'new host seat',len(bad)])
  for fan,t in enumerate(gt):
   _,h0=pairs(tt,ground[t],Q)
   if len(h0):held.append([i,fan,'new ground'])
   rt=Q['indices'](3,11,fan)
   for k,R0 in enumerate(Z['six_actual_roots_world'],1):
    _,h0=pairs(tt,R0.astype('f8')[rt],Q)
    if len(h0):held.append([i,fan,k,'new root'])
  for k,(W0,T0) in enumerate(actors):
   if k==i:continue
   _,h0=pairs(tt,W0[T0],Q)
   if len(h0):held.append([i,k,'new neighboring leaf',len(h0)])
  actors[i]=(V.astype('f8'),T);Z[f'fresh_organ_{i}_world']=V;Z[f'fresh_organ_{i}_vein_mask']=M;Z[f'fresh_organ_{i}_membrane_thickness_weight']=TW
  rows.append(dict(actor=i,actual_old_membrane_thickness_m=th,actual_max_shared_normal_displacement_m=float(np.max(abs(displacement))),actual_extra_midrib_tissue_thickness_m=float(extra.max()),actual_old_outline_plane_max_error_m=err,actual_old_petiole_world_sha256=hd(P[:20].astype('f4')),actual_new_petiole_world_sha256=hd(V[:20]),actual_new_lamina_self_narrow_pairs=n0,actual_new_lamina_self_pairs=selfcount,actual_new_host_narrow_pairs=n1,actual_new_finite_petiole_contacts=int(ok.sum()),actual_new_distal_contacts=len(bad),actual_new_world_sha256=hd(V),actual_vein_mask_sha256=hd(M),actual_membrane_thickness_weight_sha256=hd(TW)))
 result=dict(scope='Fresh provisional Jac cotyledon geometry normal microcurvature with central tissue and reticulate relief. UNESP reference calls cotyledons membranous, not thick waxy cutouts; actual old compound true leaf source already has clear acuminate vein geometry. All existing source petiole vertices and old projected bilobed outline exact, only subtle leaf-normal curvature; added native material attribute fields for later actual translucent green shader, no material/optic native claim. New buried collar and other source organs unchanged.',source_hashes={str(x.relative_to(D)):sha(x)for x in(p,j,r,H)},actual_new_source_pass=not held,actual_held=held,actual_cotyledon_rows=rows)
 assert not out.exists();out.mkdir()
 if not held:
  ar=out/'fresh-jac-cotyledon-membrane-microrelief-source.npz';np.savez_compressed(ar,**Z);result.update(actual_source_archive_sha256=sha(ar),actual_source_archive_bytes=ar.stat().st_size,actual_source_array_hashes={k:hd(v)for k,v in Z.items()})
 rec=out/'fresh-jac-cotyledon-membrane-microrelief-source-receipt.json';rec.write_text(json.dumps(result,indent=2)+'\n');print(sha(rec),held,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
