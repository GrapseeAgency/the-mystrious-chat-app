"""Actual Silk fruit source design: old paired green/dry actors are exact
identical native legume geometry at each of118 real branch stations but
old separate color actors overlap and 95 pairs have different rotation.
One actual persistent body uses original normalized total physical scale,
continuous blended local orientation and monotone dry pigment on each
positive cohort, preserve both old source actors/clock records archived.
Full body/neighbor-contact, native and optical acceptance held."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(out):
 assert not out.exists();out.mkdir();p=D/'actual-silk-native-fruit-pair-actions-pure-v1/actual-silk-fruit-pair-source-actions-receipt.json';assert sha(p)=='ddeaa3282a1e67e1eecf9f728c4709123457bd0f9523562147f98da6c04810a7';P=json.loads(p.read_bytes());n=p.parent/'actual-silk-fruit-pair-source-actions.npz';assert sha(n)==P['actual_source_archive_sha256'];z=np.load(n);sp=D/'actual-rebuilt-supported-emergence-silk-v1/actual-distinct-supported-emergence-author-receipt.json';assert sha(sp)=='ffe4c91aa0e418a1d836eb089d86cddb5bab88e7fd919119a64f6b00eda5d9eb';S=json.loads(sp.read_bytes());sup={w['actor']:w for w in S['organ_rows']if w['kind']=='fruit'};assert len(sup)==236;don=P['donors'];pairs={};arr={};rows=[];maxold=0.;maxnew=0.
 for j,r in enumerate(P['rows']):
  G,D0=r['green'],r['dry'];g=don[G['donor']];d=don[D0['donor']];gk=g['tag'];dk=d['tag'];assert G['axis']==D0['axis']==r['axis']and G['station']==D0['station']==r['station'];assert g['counts']==d['counts']and all(g[k]==d[k]for k in ('positions_sha256','corner_sha256','face_offset_sha256','actual_face_material_index_sha256'))and all(np.array_equal(z[gk+'_'+k],z[dk+'_'+k])for k in ('v','corner','off','mat'));pairs[G['donor']]=D0['donor']
  q=[]
  for a in (G,D0):
   s=sup[a['actor']];assert s['axis']==r['axis']and s['mesh']==a['donor'];C=a['actual_native_curves'];w={};dates=None
   for path in ('location','rotation_euler','scale'):
    cols=[]
    for i in range(3):
     x=z[C[f'{path}:{i}']['array']];assert hd(x)==C[f'{path}:{i}']['sha256']
     if dates is None:dates=x[:,0]
     else:assert np.array_equal(dates,x[:,0])
     cols.append(x[:,1])
    w[path]=np.column_stack(cols).astype('f8')
   gate=z[C['hide_render:0']['array']];assert np.array_equal(gate,z[C['hide_viewport:0']['array']]);
   if s['new_visibility_gate']:assert np.array_equal(gate,np.asarray(s['new_visibility_gate'],dtype='f4'))
   else:assert hd(gate)==s['old_visibility_float32_sha256']
   mask=gate[np.clip(np.searchsorted(gate[:,0],dates,'right')-1,0,len(gate)-1),1]<.5;assert not np.any((~mask)&(w['scale'].max(1)>1e-8));w['dates']=dates;w['gate']=gate;w['scale'][~mask]=0;q.append(w)
  a,b=q;D1=a['dates'];assert np.array_equal(D1,b['dates'])and len(D1)==55 and np.array_equal(a['location'],b['location'])and np.max(np.abs(a['rotation_euler']-b['rotation_euler']))<np.pi;rotgap=float(np.max(np.abs(a['rotation_euler']-b['rotation_euler'])));maxold=max(maxold,rotgap);sg=a['scale'];sd=b['scale'];pg=max(.001,float(sg.max()));pd=max(.001,float(sd.max()));gfrac=sg.max(1)/pg;dfrac=sd.max(1)/pd;sumfrac=gfrac+dfrac;assert sumfrac.max()<=1.000001;active=sumfrac>1e-8;age=np.divide(dfrac,sumfrac,out=np.zeros_like(sumfrac),where=active);assert not np.any(active[1:]&active[:-1]&(np.diff(age)<-1e-7));
  # Preserve hidden phase normalization using next active cohort first
  # age where there is no actual pod; no finite color change when visible.
  ids=np.flatnonzero(active)
  for k in np.flatnonzero(~active):
   m=ids[np.searchsorted(ids,k)]if np.searchsorted(ids,k)<len(ids)else ids[-1];age[k]=age[m]
  scale=sg+sd;assert scale.max()<=max(pg,pd)+1e-6;assert abs(scale.max()-max(pg,pd))<1e-6
  rot=(1-age[:,None])*a['rotation_euler']+age[:,None]*b['rotation_euler'];assert np.all(np.isfinite(rot));effective=scale.max(1)>0.;gate_on=effective|np.r_[effective[1:],False];switch=np.flatnonzero(gate_on[1:]!=gate_on[:-1])+1;assert np.all(scale[switch].max(1)==0.)
  gate=np.asarray([(float(D1[0]),float(not gate_on[0]))]+[(float(D1[i]),float(not gate_on[i]))for i in switch],dtype='f4');tag=f'pair_{j:03d}';arr[tag+'_dates']=D1;arr[tag+'_location']=a['location'].astype('f4');arr[tag+'_rotation']=rot.astype('f4');arr[tag+'_scale']=scale.astype('f4');arr[tag+'_dry_age']=age.astype('f4');arr[tag+'_gate']=gate;arr[tag+'_old_green_scale']=sg.astype('f4');arr[tag+'_old_dry_scale']=sd.astype('f4')
  maxnew=max(maxnew,float(np.max(np.abs(np.diff(rot,axis=0)))));rows.append(dict(axis=r['axis'],actual_original_site_station=r['station'],green_actor=G['actor'],dry_actor=D0['actor'],green_donor=G['donor'],dry_donor=D0['donor'],actual_new_single_pod_archive=tag,actual_original_green_dry_geometry_and_station_exact=True,actual_original_max_rotation_difference_rad=rotgap,actual_old_overlap_positive_key_count=int(np.count_nonzero((gfrac>0)&(dfrac>0))),actual_visible_cohort_dry_age_monotone=True,actual_original_peak_local_size=max(pg,pd),actual_unified_peak_local_size=float(scale.max()),actual_new_gate_zero_hinges=len(switch)))
 assert len(rows)==118 and len(pairs)==2 and sum(r['actual_original_max_rotation_difference_rad']>0 for r in rows)==95
 a=out/'actual-silk-persistent-pod-single-body-source-v1.npz';np.savez_compressed(a,**arr);r=out/'actual-silk-persistent-pod-single-body-source-receipt-v1.json';r.write_text(json.dumps(dict(scope='Actual single persistent native Silk flattened legume per exact118 rooted original branch sites, two exact green/dry geometry variants identical. Existing old normalized combined size used as one continuous body, same peak, source location exact, actual old rotations blended through monotone real drying; visibility changes at exact zero-size hinges. Old 236 paired actors/source actions to be archived, new native age material and body/neighbor clearance/native/optical held.',actual_original_native_pair_source_sha256=sha(p),actual_original_support_source_sha256=sha(sp),actual_original_green_dry_geometry_variant_pairs=pairs,actual_single_physical_pod_sites=len(rows),actual_original_paired_actor_count=236,actual_original_green_dry_rotation_mismatched_pairs=95,actual_max_original_pair_rotation_difference_rad=maxold,actual_max_new_adjacent_source_rotation_key_change_rad=maxnew,actual_all_visible_pod_age_cohorts_monotone=True,actual_all_new_gate_hinges_exact_zero_size=True,actual_new_source_numeric_sha256=sha(a),actual_body_contact_native_optic_held=True,rows=rows),indent=2)+'\n');print(sha(r),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve())
