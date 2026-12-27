"""Lower-cost exact physical root chart materialization for G V47 and S V231.
Read independently source-proved actual prior V46/V22 four chart arrays by
exact hash, rederive only one new actual adult geometry/source chart pass,
preserve every nonroot original chart row. G output must reproduce earlier
full cold V47 chart source proof byte-for-byte; S yields actual V231 chart
proof. No native and no global lifecycle/triangle scan."""
import argparse,json,sys
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parent.parent
from ginkgo_root_taper_v41_monotone import sha,digest,need
PINS={'ginkgo':{'cache':'def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a','stage':'5097c42924ba67e92829f7cdb4a5298147c1c33821a0a88412d2310eabbbd24f','layout':'0de9202069b7f86899fbea67449ff683c17341a73495bf0ca8dc5ae7718ba1c1','oldroot':'e8dd21f1cff029a1ed1023a7219b99bf352f85e5d00151819597f5986c625416','oldchart':'5a3c48ff635474246cbe81d087644894e85fbbeeaa757a89ea8626d73fc41339','newroot':'2dd6f05ac4e61fd26e6ffd3fcc4d89e7913cc16d88c358c42f94ab7e82df073f','newchart':'9c01abf390c1b4a6f2a7d4223dba879673bde8a72c0755e240652050f35fbd73'},'sweetgum':{'cache':'6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb','stage':'90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb','layout':'21576fa2a5ff5d6cbef6de9aac5ca1a05ecb44fe533a064a631908e6e12c6091','oldroot':'a016ebb876939f687cdbac58fb98b14452425b4349c871b685a383b090d2af7b','oldchart':'1986eb3ed893f9bbc72de45b76d3848a38916be2fc8cce3e41127cacf12e73c1','newroot':'3162a30af83b102a113c8f4ea65d1c71f197089bc03f9b8120491aa86b803f6f'}}
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=tuple(PINS),required=True)
 for n in ('cache','stage','layout','oldroot','oldchart','newroot','prior-cache','out','receipt'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--expected-newchart',type=Path)
 a=p.parse_args();pin=PINS[a.species];need(not a.out.exists()and not a.receipt.exists(),'fresh actual derived source charts')
 for f,h in ((a.layout,pin['layout']),(a.oldroot,pin['oldroot']),(a.oldchart,pin['oldchart']),(a.newroot,pin['newroot']),(a.cache/'Reconstructed-Cambial-Source-Cache.json',pin['cache']),(a.stage/'source-stage-manifest.json',pin['stage'])):need(sha(f)==h,'exact previous actual source '+f.name)
 if a.species=='ginkgo':
  from ginkgo_root_taper_v41_monotone import transform
  from ginkgo_v46_rounded_root_shoulder_source import correct,domains
  from ginkgo_v47_gradual_root_grade_recession_source import recess
  oldk='source_v46_full_sha256';newk='source_v47_full_sha256';oldchartkey='new_v46_sha256'
 else:
  sys.path.insert(0,str(R/'sweetgum-visible-root-taper-v2'));from root_taper_source import transform
  from sweetgum_v22_rounded_root_shoulder_source import correct,domains
  from sweetgum_v231_gradual_root_grade_recession_source_after_v34 import recess
  oldk='source_v22_full_sha256';newk='source_v23_full_sha256';oldchartkey='new_sha256'
 cm=json.loads((a.cache/'Reconstructed-Cambial-Source-Cache.json').read_text());old=json.loads(a.oldroot.read_text());new=json.loads(a.newroot.read_text());oc=json.loads(a.oldchart.read_text());roots=json.loads(a.layout.read_text())['root_plan'];m=json.loads((a.cache/'Source-Geometry-Metadata.json').read_text());nv=cm['expected_source_counts'][0]
 for n in ('Source-Geometry-Metadata.json','Dense-Vertex-Map.i32le','Face-Offsets.i32le','Face-Indices.i32le','Face-Material-Roles.i32le','Original-Organ-Rows.json','Wood-Age-1p000.f32le'):need(sha(a.cache/n)==cm['members'][n]['sha256'],'exact actual original raw source '+n)
 dense=np.fromfile(a.cache/'Dense-Vertex-Map.i32le',dtype='<i4');trunk=m['axes'][0];tr=dense[:trunk['rings']*trunk['sides']].reshape(trunk['rings'],trunk['sides'])[:8];tid=np.unique(tr[tr>=0]);rid=np.unique(np.concatenate([np.asarray(r['ring']).ravel()for r in roots]+[np.asarray(r['collars']).ravel()for r in roots]));tr0,trids,rootids=domains(a.cache,roots,np.unique(np.r_[tid,rid]));need(np.array_equal(tr,tr0)and np.array_equal(tid,trids)and np.array_equal(rid,rootids),'actual exact source root/basal vertex domain')
 V=np.memmap(a.cache/'Wood-Age-1p000.f32le',dtype='<f4',mode='r',shape=(nv,3));B=correct(transform(V,1.,roots),1.,roots,tr,trids);need(digest(B)==old['source_key_rows'][-1][oldk],'actual exact prior mature root mother');adult=recess(B,1.,roots);need(digest(adult)==new['source_key_rows'][-1][newk]and not new['held_new_root_crossings_or_floating'],'actual new mature recessed source geometry exact')
 mask=np.ones(nv,bool);mask[rootids]=False;need(int(mask.sum())==new['actual_original_nonroot_vertices_unchanged'],'actual exact all nonroot source rows retained')
 for f,h in (('grounded_bark.py','7e8cb59282257299da83ac7bde98e584d997e09fcb89720c506ec68f00f4407b'),('paired_root_r4_curvilinear_grain.py','f39342d52b52463b57912994b6886e8fa8e5911d385e089de8953e0d21c6e001')):need(sha(a.stage/f)==h,'exact original physical chart source')
 sys.path.insert(0,str(a.stage));from grounded_bark import fields as age_fields
 from paired_root_r4_curvilinear_grain import fields as metric_fields
 off=np.fromfile(a.cache/'Face-Offsets.i32le',dtype='<i4');flat=np.fromfile(a.cache/'Face-Indices.i32le',dtype='<i4');roles=np.fromfile(a.cache/'Face-Material-Roles.i32le',dtype='<i4')
 rest,flow,birth=age_fields(m,dense,adult);(radial,ax),_=metric_fields(m,dense,off,flat,roles,adult);stats={};out={}
 need({f.name for f in a.prior_cache.iterdir()}=={'Flow.f32le','Birth.f32le','Radial.f32le','Axial.f32le'},'exact previous original four derived source chart cache roster')
 for n,k,v in (('Flow.f32le',3,flow),('Birth.f32le',1,birth),('Radial.f32le',3,radial),('Axial.f32le',1,ax)):
  f=a.prior_cache/n;need(f.is_file()and not f.is_symlink()and sha(f)==oc['actual_charts'][n][oldchartkey],'actual prior physical native chart cache member '+n);prev=np.fromfile(f,dtype='<f4').reshape(-1,k);q=v.reshape(-1,k).copy();q[mask]=prev[mask];need(np.array_equal(q[mask],prev[mask])and np.isfinite(q).all(),'actual complete unchanged nonroot source material chart');out[n]=q;num=int(np.count_nonzero(np.any(q!=prev,axis=1)))
  if a.species=='ginkgo':stats[n]={'old_v46_sha256':digest(prev),'new_v47_sha256':digest(q),'actual_changed_basal_chart_rows':num,'actual_nonbasal_chart_rows_unchanged':int(mask.sum())}
  else:stats[n]={'old_v22_sha256':digest(prev),'new_v231_sha256':digest(q),'actual_changed_root_rows':num,'actual_nonroot_chart_rows_unchanged':int(mask.sum())}
 if a.species=='ginkgo':
  receipt={'schema':'anuxeve.ginkgo.v47-recessed-root-physical-chart-source','source_prior_actual_v46_chart_proof_sha256':pin['oldchart'],'source_actual_v47_root_geometry_proof_sha256':pin['newroot'],'actual_new_v47_adult_sha256':digest(adult),'actual_nonbasal_chart_rows_unchanged':int(mask.sum()),'actual_charts':stats,'scope':'Exact actual V46 root and bole flare material chart recalc; all other original chart rows retained byte-identical. Native/optics separate.'}
  need(a.expected_newchart is not None and sha(a.expected_newchart)==pin['newchart']and receipt==json.loads(a.expected_newchart.read_text()),'actual lower-cost source chart replay reproduces prior full cold proof exactly')
 else:receipt={'schema':'anuxeve.sweetgum.v231-actual-recessed-root-physical-chart-source','actual_prior_v22_chart_proof_sha256':pin['oldchart'],'actual_new_v231_root_geometry_proof_sha256':pin['newroot'],'actual_new_v231_adult_sha256':digest(adult),'actual_nonroot_chart_rows_unchanged':int(mask.sum()),'actual_charts':stats,'scope':'Exact true source chart rederived from physically recessed V231 root/collar and original adult whole mother. Actual V22 inherited basal trunk, other branch and twig material fields byte-exact. Native/optical separate.'}
 a.out.mkdir()
 for n,q in out.items():
  f=a.out/n;q.astype('<f4',copy=False).tofile(f);need(sha(f)==stats[n]['new_v47_sha256'if a.species=='ginkgo'else'new_v231_sha256'],'actual derived source chart cache bytes')
 a.receipt.write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(a.species,sha(a.receipt),stats,flush=True)
if __name__=='__main__':main()
