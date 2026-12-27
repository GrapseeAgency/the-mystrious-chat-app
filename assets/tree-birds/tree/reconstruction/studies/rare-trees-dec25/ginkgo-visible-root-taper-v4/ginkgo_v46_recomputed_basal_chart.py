"""Exact actual source material chart recalc after physically rounded V46
root shoulders and basal bole lobes. New geometry drives actual chart,
all living branch and nonbasal original fields remain byte-identical.
"""
import argparse,json,sys
from pathlib import Path
import numpy as np
from ginkgo_root_taper_v41_monotone import setup,transform,digest,sha,need
from ginkgo_root_taper_v41_recomputed_chart import regenerate as prior_chart
from ginkgo_v46_rounded_root_shoulder_source import domains,correct
V41='0de9202069b7f86899fbea67449ff683c17341a73495bf0ca8dc5ae7718ba1c1'
V41CH='99e8c0d94f09cb86c9b7bc61463f0f62615b835824fccadbc730680b1abc35c8'
V46='e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416'
def regenerate(cache,bark,stage,oldproof,oldchart,newproof):
 need(sha(oldproof)==V41 and sha(oldchart)==V41CH and sha(newproof)==V46,'exact actual positive original/new source proof');new=json.loads(newproof.read_text());need(not new['held_new_root_crossings_or_floating'],'actual rounded-root source pass')
 old,oc=prior_chart(cache,bark,stage,oldproof);need(oc==json.loads(oldchart.read_text()),'same actual V41 true chart independently regenerated')
 roots,ages,keys,used,*_=setup(cache);tr,trids,rootids=domains(cache,roots,used);orig=transform(keys[-1],1.,roots);adult=correct(orig,1.,roots,tr,trids);need(digest(adult)==new['source_key_rows'][-1]['source_v46_full_sha256'],'exact actual rounded adult source')
 mask=np.ones(len(adult),bool);mask[np.r_[trids,rootids]]=False
 for f,h in (('grounded_bark.py','7e8cb59282257299da83ac7bde98e584d997e09fcb89720c506ec68f00f4407b'),('paired_root_r4_curvilinear_grain.py','f39342d52b52463b57912994b6886e8fa8e5911d385e089de8953e0d21c6e001')):need(sha(stage/f)==h,'exact original chart dependency')
 sys.path.insert(0,str(stage));from grounded_bark import fields as age_fields
 from paired_root_r4_curvilinear_grain import fields as metric_fields
 md=json.loads((cache/'Source-Geometry-Metadata.json').read_text());dense=np.fromfile(cache/'Dense-Vertex-Map.i32le',dtype='<i4');off=np.fromfile(cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(cache/'Face-Indices.i32le',dtype='<i4');roles=np.fromfile(cache/'Face-Material-Roles.i32le',dtype='<i4')
 rest,flow,birth=age_fields(md,dense,adult);(radial,ax),w=metric_fields(md,dense,off,flat,roles,adult)
 out={};metrics={}
 for n,k,v in (('Flow.f32le',3,flow),('Birth.f32le',1,birth),('Radial.f32le',3,radial),('Axial.f32le',1,ax)):
  q=v.reshape(-1,k).copy();prior=old[n];need(digest(prior)==oc['actual_charts'][n]['new_sha256'],'exact old V41 native chart source');q[mask]=prior[mask];need(np.array_equal(q[mask],prior[mask])and np.isfinite(q).all(),'entire nonbasal old physical material chart unchanged')
  out[n]=q;metrics[n]={'old_v41_sha256':digest(prior),'new_v46_sha256':digest(q),'actual_changed_basal_chart_rows':int(np.count_nonzero(np.any(q!=prior,axis=1))),'actual_nonbasal_chart_rows_unchanged':int(mask.sum())}
 return out,{'schema':'anuxeve.ginkgo.v46-rounded-basal-root-physical-chart-source','source_prior_actual_v41_chart_proof_sha256':V41CH,'source_actual_v46_root_geometry_proof_sha256':V46,'actual_new_v46_adult_sha256':digest(adult),'actual_nonbasal_chart_rows_unchanged':int(mask.sum()),'actual_charts':metrics,'scope':'Exact actual V46 root and bole flare material chart recalc; all other original chart rows retained byte-identical. Native/optics separate.'}
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','bark','stage','oldproof','oldchart','newproof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh actual chart source');_,j=regenerate(a.cache,a.bark,a.stage,a.oldproof,a.oldchart,a.newproof);a.out.write_text(json.dumps(j,indent=2,sort_keys=True)+'\n');print(sha(a.out))
if __name__=='__main__':main()
