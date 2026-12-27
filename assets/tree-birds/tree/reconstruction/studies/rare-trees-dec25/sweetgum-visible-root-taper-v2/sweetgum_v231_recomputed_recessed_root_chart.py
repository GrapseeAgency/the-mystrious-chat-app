"""Actual physical material chart from exact V231 recessed root adult.
Only source root/collar chart rederived; inherited V22 basal trunk/other
living twig/branch chart fields remain byte-exact. Physical source only."""
import argparse,json,sys
from pathlib import Path
import numpy as np
from root_taper_source import setup,transform,digest,sha,need
from sweetgum_v22_rounded_root_shoulder_source import domains,correct
from sweetgum_v22_recomputed_basal_chart import regenerate as prior_chart,AUDIT,V22
from sweetgum_v231_gradual_root_grade_recession_source_after_v34 import recess
V231='3162a30af83b102a113c8f4ea65d1c71f197089bc03f9b8120491aa86b803f6f'
V22CH='1986eb3ed893f9bbc72de45b76d3848a38916be2fc8cce3e41127cacf12e73c1'
def regenerate(cache,bark,stage,audit,oldroot,oldchart,newroot):
 need(sha(audit)==AUDIT and sha(oldroot)==V22 and sha(oldchart)==V22CH and sha(newroot)==V231,'actual exact source prior/new root chart proofs');j=json.loads(newroot.read_text());need(not j['held_new_root_crossings_or_floating'],'actual positive V231 source root strict bounds')
 old,receipt=prior_chart(cache,bark,stage,audit,oldroot);need(receipt==json.loads(oldchart.read_text()),'actual inherited V22 source physical chart exact')
 roots,ages,keys,used,*_=setup(cache);tr,trids,rootids=domains(cache,roots,used);adult=recess(correct(transform(keys[-1],1.,roots),1.,roots,tr,trids),1.,roots);need(digest(adult)==j['source_key_rows'][-1]['source_v23_full_sha256'],'actual exact recessed source adult')
 mask=np.ones(len(adult),bool);mask[rootids]=False
 for f,h in (('grounded_bark.py','7e8cb59282257299da83ac7bde98e584d997e09fcb89720c506ec68f00f4407b'),('paired_root_r4_curvilinear_grain.py','f39342d52b52463b57912994b6886e8fa8e5911d385e089de8953e0d21c6e001')):need(sha(stage/f)==h,'actual exact original source physical chart dependency')
 sys.path.insert(0,str(stage));from grounded_bark import fields as age_fields
 from paired_root_r4_curvilinear_grain import fields as metric_fields
 m=json.loads((cache/'Source-Geometry-Metadata.json').read_text());dense=np.fromfile(cache/'Dense-Vertex-Map.i32le',dtype='<i4');off=np.fromfile(cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(cache/'Face-Indices.i32le',dtype='<i4');roles=np.fromfile(cache/'Face-Material-Roles.i32le',dtype='<i4')
 rest,flow,birth=age_fields(m,dense,adult);(radial,ax),_=metric_fields(m,dense,off,flat,roles,adult);out={};stats={}
 for n,k,v in (('Flow.f32le',3,flow),('Birth.f32le',1,birth),('Radial.f32le',3,radial),('Axial.f32le',1,ax)):
  q=v.reshape(-1,k).copy();p=old[n];need(digest(p)==receipt['actual_charts'][n]['new_sha256'],'actual previous exact V22 physical chart');q[mask]=p[mask];need(np.array_equal(q[mask],p[mask])and np.isfinite(q).all(),'actual source whole outside root chart exact');out[n]=q;stats[n]={'old_v22_sha256':digest(p),'new_v231_sha256':digest(q),'actual_changed_root_rows':int(np.count_nonzero(np.any(q!=p,axis=1))),'actual_nonroot_chart_rows_unchanged':int(mask.sum())}
 return out,{'schema':'anuxeve.sweetgum.v231-actual-recessed-root-physical-chart-source','actual_prior_v22_chart_proof_sha256':V22CH,'actual_new_v231_root_geometry_proof_sha256':V231,'actual_new_v231_adult_sha256':digest(adult),'actual_nonroot_chart_rows_unchanged':int(mask.sum()),'actual_charts':stats,'scope':'Exact true source chart rederived from physically recessed V231 root/collar and original adult whole mother. Actual V22 inherited basal trunk, other branch and twig material fields byte-exact. Native/optical separate.'}
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','bark','stage','audit','oldroot','oldchart','newroot','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists(),'fresh exact actual physical source chart');_,j=regenerate(a.cache,a.bark,a.stage,a.audit,a.oldroot,a.oldchart,a.newroot);a.out.write_text(json.dumps(j,sort_keys=True,indent=2)+'\n');print(sha(a.out),flush=True)
if __name__=='__main__':main()
