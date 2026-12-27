"""Actual Jac early tiny bud local offset and actual structural-reseated leaf source.
Every changed halfdate before f22, strict both-fan old trunk self, actual
root0 positive leaf donor physical body contact (actual published living
scale/pose and new source true emergence), actual original material station
centerline. Check source and new physical height transform. No new wood
active before f31 by exact owner archive. Native/optical held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from scipy.spatial.transform import Rotation
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from root_source_triangle_closest_witness_v1 import closest
from verify_actual_jac_integrated_root_crown_all_halfdate_seating_v1 import triangulate
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(base,out):
 assert not out.exists()
 pp=D/'actual-jac-early-apical-latent-microtip-source-v3/actual-jac-early-apical-latent-microtip-source-v3.json';assert sha(pp)=='15edf84572b2671037501455cccf5bcbd9683300daa485942c7d0ac93fcfca6a';P=json.loads(pp.read_bytes());pn=pp.parent/'actual-jac-early-apical-latent-microtip-delta-v3.npz';assert sha(pn)==P['actual_source_delta_archive_sha256']
 basez=D/'actual-jac-integrated-root-crown-all-age-source-v1/actual-jac-integrated-root-crown-all-age-arrays-v1.npz';assert sha(basez)==P['actual_source_integrated_root_crown_sha256'];z=np.load(basez);d=z['dates'];V=z['vertices'];F=[z['faces_flat'][z['face_offsets'][j]:z['face_offsets'][j+1]].tolist()for j in range(len(z['face_offsets'])-1)];top=[triangulate([a for a in F if max(a)<132],s)for s in(0,1)]
 q=np.load(pn);dd=q['dates'];delta=q['deltas'];assert hd(delta)==P['actual_source_delta_float32_sha256']
 ep=D/'actual-jac-early-original-leaf-source-actions-pure-v2/actual-jac-early-original-leaf-source-actions-receipt-v2.json';assert sha(ep)=='2b1497c48739c95df4ab4b475c7db415110d0cd32b55a8bf4723ed01f9caef4c';R=json.loads(ep.read_bytes());en=ep.parent/'actual-jac-early-original-leaf-source-actions-v2.npz';assert sha(en)==R['actual_numeric_archive_sha256']
 lp=D/'actual-jac-early-structural-leaf-source-actions-v1/actual-jac-early-structural-leaf-source-actions-receipt-v1.json';assert sha(lp)=='ff392ebbcf7dc9941d40f16e0cb1f1a4cf92506b16411f004b801094aa580359';L=json.loads(lp.read_bytes());ln=lp.parent/'actual-jac-early-structural-leaf-source-actions-v1.npz';assert sha(ln)==L['actual_numeric_archive_sha256']
 gp=D/'actual-jac-young-vertical-growth-field-v1.json';assert sha(gp)==P['actual_young_height_source_sha256'];G=json.loads(gp.read_bytes());clock=np.asarray(G['actual_positive_monotone_growth_clock'],dtype='f4');plane=G['actual_fixed_initial_original_ground_plane_m']
 E=orig.binding(base,'jac');K=E['K'];owner=orig.owner_path(base,'jac');assert sha(owner)==orig.OWNER_PINS['jac']['owner_archive_sha']
 with np.load(owner,allow_pickle=False)as o:assert min(float(o[f'axis_{i:04d}_dates'][1])for i in range(7,802))==31.
 m=D/'actual-jac-merged-grounded-root-upper-host-source-v1/actual-jac-merged-grounded-root-upper-host-targets-v1.npz';assert sha(m)=='c5f01ca1edaa8ab45ee2048b7539ad94f272a30abd8a2b501252f1e419c990c3'
 with np.load(m,allow_pickle=False)as q:ds=q['axis_0000_dates'];raw=q['axis_0000_rings']
 donors={};leaves=[]
 with np.load(en,allow_pickle=False)as z:
  for x in R['donors']:
   k=x['archive_tag'];v=z[k+'_living_v2'];a=z[k+'_corners'];o=z[k+'_offsets'];assert hd(v)==x['actual_exact_living_v2_recipe_xy_position_sha256']and hd(a)==x['actual_original_corners_sha256']and hd(o)==x['actual_original_offsets_sha256'];faces=[a[o[j]:o[j+1]].tolist()for j in range(len(o)-1)];donors[x['donor']]=(v.astype('f8'),[triangulate(faces,s)for s in(0,1)])
 with np.load(ln,allow_pickle=False)as z:
  for r in L['rows']:
   if r['axis']!=0:continue
   C={}
   for k,x in r['actual_native_source_curves'].items():
    a=z[x['array']];assert hd(a)==x['sha256'];C[k]=a
   leaves.append((r,C))
 assert len(leaves)==11
 rp=D/'actual-jac-microtip-leaf0004-material-reseat-source-v1.json';assert sha(rp)=='ea680cb4497c0da8e159ef009f7aaf6fc9ca27adb8fa23ea14240690cd33cd41';RP=json.loads(rp.read_bytes())
 for r,C in leaves:
  if r['actor']!=RP['actor']:continue
  for j in range(3):C['original_location:'+str(j)]=C['location:'+str(j)];C['location:'+str(j)]=np.asarray(RP['actual_new_location_xyz_curves'][j],dtype='f4')

 def cx(x,y,ix,jx):
  if not len(ix):return []
  m=K['sat'](x[ix],y[jx]);hits=[]
  for i,j in zip(ix[m],jx[m]):
   d,_,_=closest(x[i],y[j])
   if d<=K['TOL']+1e-10:hits.append((int(i),int(j),float(d)))
  return hits
 def pair(a,b):
  l=a.min(1);h=a.max(1);L=b.min(1);H=b.max(1);ii,jj=np.nonzero(np.all((l[:,None,:]<=H[None,:,:]+K['TOL'])&(L[None,:,:]<=h[:,None,:]+K['TOL']),axis=2));return len(ii),cx(a,b,ii,jj)
 rows=[];held=[]
 for f in np.arange(1.,15.5,.25):
  old=E['sample'](d,V,f).astype('f8');de=E['sample'](dd,delta,f).astype('f8');v=old+de;assert not np.any(de[132:])
  changed=np.any(de[:132]!=0,axis=1);assert np.any(changed)
  center=np.concatenate([E['sample'](ds,raw,f).astype('f8')[0:1],v[:132].reshape(12,11,3)],axis=0).mean(1);c0=np.concatenate([E['sample'](ds,raw,f).astype('f8')[0:1],old[:132].reshape(12,11,3)],axis=0).mean(1)
  tests=0;fail=[];anchor=0;maxseat=0.;seated=0
  L0=[]
  for r,C in leaves:
   def val(p):return np.array([np.interp(f,C[p+':'+str(j)][:,0],C[p+':'+str(j)][:,1])for j in range(3)])
   s=val('scale');gate=C['hide_render:0'];visible=gate[np.clip(np.searchsorted(gate[:,0],f,'right')-1,0,len(gate)-1),1]<.5
   if not visible or s.max()<=1e-8:continue
   q=float(r['actual_source_station'])*12;j=min(11,int(q));u=q-j;aa=(1-u)*center[j]+u*center[j+1];bb=(1-u)*c0[j]+u*c0[j+1];correction=val('location')-val('original_location')if r['actor']==RP['actor']else np.zeros(3);err=float(np.linalg.norm(aa-bb-correction));anchor+=1;maxseat=max(maxseat,err)
   if err>2e-6:fail.append(dict(actor=r['actor'],reason='actual positive old leaf source material centerline moved',error=err))
   u,ind=donors[r['actual_native_donor']];pos=(u*s)@Rotation.from_euler('xyz',val('rotation_euler')).as_matrix().T+val('location');L0.append((r,pos,ind))
  h=float(np.interp(f,clock[:,0],clock[:,1]));assert np.min(v[:132,2])>plane
  for physical in (False,True):
   def transform(x):
    if not physical:return x
    x=x.copy();x[:,2]=plane+np.minimum(x[:,2]-plane,0.)+h*np.maximum(x[:,2]-plane,0.);return x
   vv=transform(v[:132])
   for fan,ind in enumerate(top):
    A=vv[ind];ch=np.flatnonzero(np.any(changed[ind],axis=1));l=A.min(1);hi=A.max(1)
    ii,jj=np.nonzero(np.all((l[ch,None,:]<=hi[None,:,:]+K['TOL'])&(l[None,:,:]<=hi[ch,None,:]+K['TOL']),axis=2));ix=ch[ii];jx=jj
    common=np.any(ind[ix,:,None]==ind[jx,None,:],axis=(1,2));dup=np.any(changed[ind[jx]],axis=1)&(jx<ix);mask=~(common|dup);ix=ix[mask];jx=jx[mask];tests+=len(ix);hit=cx(A,A,ix,jx)
    if hit:fail.append(dict(physical_height=physical,fan=fan,reason='new apex self contact',actual_contact_count=len(hit),witness=hit[:10]))
    B=A[ch];lo=B.min((0,1));hi=B.max((0,1))
    for r,y,yt in L0:
     y=transform(y)
     if np.any(y.max(0)<lo-K['TOL'])or np.any(y.min(0)>hi+K['TOL']):continue
     n,hit=pair(B,y[yt[fan]]);tests+=n
     # Only actual old first two petiole ring source triangles (indices0..9)
     # may overlap as rooted attachment, not donor leaf blade body.
     bad=[x for x in hit if int(np.max(yt[fan][x[1]]))>=10];seated+=len(hit)-len(bad)
     if bad:fail.append(dict(physical_height=physical,fan=fan,actor=r['actor'],reason='new apex positive old leaf body contact',actual_contact_count=len(bad),witness=bad[:10]))
  rows.append(dict(frame=float(f),actual_old_positive_leaf_station_checks=anchor,actual_source_max_station_error_m=maxseat,actual_strict_narrow_checks=tests,actual_intentional_original_proximal_petiole_contact_pairs=seated,actual_held=fail));held.extend(dict(frame=float(f),**x)for x in fail)
 R=dict(scope='Actual Jac latent upper ring microtip correction with exact archived structural-reseated leaf actor clock: exact old active material stations, actual old reviewed donor/scale pose, both strict source fan contacts at all quarterdates before and after physically contracted young height. Only original proximal petiole root seating contacts classified, all nonproximal donor or self held. No native/optical.',actual_bud_source_sha256=sha(pp),actual_archived_structural_reseated_leaf_source_sha256=sha(lp),actual_leaf0004_barycentric_local_reseat_source_sha256=sha(rp),actual_height_source_sha256=sha(gp),actual_changed_halfdates=len(rows),actual_original_true_positive_leaf_station_checks=sum(x['actual_old_positive_leaf_station_checks']for x in rows),actual_max_original_station_error_m=max(x['actual_source_max_station_error_m']for x in rows),actual_strict_narrow_checks=sum(x['actual_strict_narrow_checks']for x in rows),actual_intentional_proximal_petiole_contacts=sum(x['actual_intentional_original_proximal_petiole_contact_pairs']for x in rows),actual_held_count=len(held),actual_held_rows=held,actual_pass=not held,rows=rows)
 out.write_text(json.dumps(R,indent=2)+'\n');print(json.dumps({k:v for k,v in R.items()if k not in ('rows','actual_held_rows')}))
 if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
