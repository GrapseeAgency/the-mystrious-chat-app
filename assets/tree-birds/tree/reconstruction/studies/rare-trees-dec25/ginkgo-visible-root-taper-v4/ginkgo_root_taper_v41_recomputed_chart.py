"""Pure exact actual root V2 chart recalculation from the transformed adult
source mesh; all nonroot chart fields retained byte-for-byte."""
import argparse,sys,hashlib,json
from pathlib import Path
import numpy as np
from ginkgo_root_taper_v41_monotone import setup,transform,digest,sha,need,CACHE
AUDIT='0de9202069b7f86899fbea67449ff683c17341a73495bf0ca8dc5ae7718ba1c1'
def regenerate(cache,bark,stage,audit):
 need(sha(audit)==AUDIT,'exact passed physical source audit');a=json.loads(audit.read_text());need(not a['held_samples'],'passed source geometry')
 roots,ages,keys,*_=setup(cache);need(roots==a['root_plan'],'actual recomputed root plan')
 adult=transform(keys[-1],1.,roots);need(digest(adult)==a['changed_rows'][-1]['new_full_sha256'],'exact transformed adult')
 for f,h in (('grounded_bark.py','7e8cb59282257299da83ac7bde98e584d997e09fcb89720c506ec68f00f4407b'),('paired_root_r4_curvilinear_grain.py','f39342d52b52463b57912994b6886e8fa8e5911d385e089de8953e0d21c6e001')):
  need(sha(stage/f)==h,'exact prior chart source '+f)
 sys.path.insert(0,str(stage));from grounded_bark import fields as age_fields
 from paired_root_r4_curvilinear_grain import fields as metric_fields
 meta=json.loads((cache/'Source-Geometry-Metadata.json').read_text());dense=np.fromfile(cache/'Dense-Vertex-Map.i32le',dtype='<i4');off=np.fromfile(cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(cache/'Face-Indices.i32le',dtype='<i4');roles=np.fromfile(cache/'Face-Material-Roles.i32le',dtype='<i4')
 rest,flow,birth=age_fields(meta,dense,adult);(radial,ax),w=metric_fields(meta,dense,off,flat,roles,adult)
 touched=np.unique(np.concatenate([np.array(r['ring']).ravel()for r in roots]+[np.array(r['collars']).ravel()for r in roots]));mask=np.ones(len(adult),bool);mask[touched]=False
 out={};metrics={}
 for name,k,v in (('Flow.f32le',3,flow),('Birth.f32le',1,birth),('Radial.f32le',3,radial),('Axial.f32le',1,ax)):
  old=np.fromfile(bark/name,dtype='<f4').reshape(-1,k);q=v.reshape(-1,k).copy();candidate_outside_diff=int(np.sum(np.any(q[mask]!=old[mask],axis=1)))
  # Recalculate only actual seven root chart domains and collar charts;
  # retain exact original nonroot materials/flow, including every branch.
  q[mask]=old[mask];need(np.array_equal(q[mask],old[mask]) and np.isfinite(q).all(),'all outside original root chart stable')
  out[name]=q;metrics[name]={'old_sha256':digest(old),'new_sha256':digest(q),'changed_root_chart_rows':int(np.sum(np.any(q!=old,axis=1))),'raw_recalc_nonroot_diff_before_exact_preservation':candidate_outside_diff}
 return out,{'schema':'anuxeve.ginkgo.visible-root-taper-v41-actual-curvilinear-chart-source','geometry_audit_sha256':AUDIT,'new_adult_sha256':digest(adult),'retained_nonroot_vertices':int(mask.sum()),'root_domain_vertices':len(touched),'actual_charts':metrics,'scope':'Pure recalculation of rooted source material chart from exact new adult geometry. Outside root domain byte-identical. Native and optics pending.'}
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','bark','stage','audit','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh chart proof')
 _,j=regenerate(a.cache,a.bark,a.stage,a.audit);a.out.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n');print(sha(a.out),j['actual_charts'],flush=True)
if __name__=='__main__':main()
