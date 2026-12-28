"""Continuous actual age-.236 Ginkgo correction transport, not a fade to
uncorrected growth. Preserve exact source material displacement while
the original authenticated age evaluator supplies each growing position.
No new clock, source node or interpolation of dormant shapes. At exact
.236/.290/.345/.404/.460 mother keys compare every existing source axis and host.
A separate local wood/leaf crossing proof remains required at later keys;
native/continuous physical acceptance is not asserted by this receipt.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from derive_ginkgo_dec28_actual_young236_rounded_root_shoulder import sha,need,BASE
KEY='0e9bfb6030ec4e283d5c54b03c2485c66700fd9365781bed650c19ad7697ac12'
PROOF='8fddc736a6376d248f6f7356cc39eea7f50f8e7b345e9e8097a0af8ecb7d5aca'
OLDER='fd45a2261524c60e4d110e7949be673fccad06c8eb789218c2fd80fc01057ea1'
AGES=(.236,.290,.345,.404,.460);TAGS=('0p236','0p290','0p345','0p404','0p460')
PRIOR='a574b1cc42ba7009e581083eb62273d433969e933e7fe284d942ed39416c6385'
def apply_transport(original_evaluated_positions,original_anchor,corrected_anchor,age):
 """The actual original source must evaluate the requested age. This
 additive stationary material field has zero temporal derivative, so
 corrected velocities equal source velocities (do not extrapolate or
 interpolate positions across individual branch birth)."""
 need(.236<=age<=.46,'bound to actual reviewed early age range')
 V=np.asarray(original_evaluated_positions,dtype='<f4');A=np.asarray(original_anchor,dtype='<f4');B=np.asarray(corrected_anchor,dtype='<f4')
 need(V.shape==A.shape==B.shape==(529990,3),'exact dense material domain')
 return np.asarray(V.astype(np.float64)+(B.astype(np.float64)-A.astype(np.float64)),dtype='<f4')
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','anchor','out','keys'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();D=Path(__file__).resolve().parent;mf=a.cache/'Reconstructed-Cambial-Source-Cache.json'
 need(not a.out.exists() and not a.keys.exists() and sha(mf)==BASE and sha(a.anchor)==KEY and sha(D/'Ginkgo-Dec28-Actual-Young236-Final-Leader-Dormant29-Fan9-Source-Clearance.json')==PROOF and sha(D/'Ginkgo-Dec28-Actual-Older345-Primary-Extension-Sites-Source.json')==OLDER and sha(D/'Ginkgo-Dec28-Actual-0236-0290-0345-Continuous-Material-Transport-Source.json')==PRIOR,'actual exact source anchor/custody');j=json.loads(mf.read_bytes())
 def read(n,t=None):
  pp=a.cache/n;need(sha(pp)==j['members'][n]['sha256'],'exact original cache member');return np.fromfile(pp,dtype=t)if t else json.loads(pp.read_bytes())
 original=[read(f'Wood-Age-{t}.f32le','<f4').reshape(-1,3)for t in TAGS];C=np.fromfile(a.anchor,'<f4').reshape(-1,3);delta=C.astype(float)-original[0]
 md=read('Source-Geometry-Metadata.json');d=read('Dense-Vertex-Map.i32le','<i4');L,R=read('Original-Organ-Rows.json')
 axes=md['axes'];offset=np.asarray([md['offset'][q['id']]for q in axes],np.int32);need(len(axes)==19092 and offset[0]==0 and np.all(np.diff(offset)>0),'actual original axis material range')
 hosts=np.asarray([r['host']for r in L+R],np.int32);need(len(hosts)==83128,'actual original organ host domain')
 def rings(i):
  q=axes[i];k=md['offset'][i];return d[k:k+q['rings']*q['sides']].reshape(q['rings'],q['sides'])
 def centre(V,rr):
  return np.array([V[z[z>=0]].astype(float).mean(0)for z in rr])
 # Dense axis ring domain excludes appended collar rows. Each source actor
 # remains pinned to exact original dense material host; no coordinate
 # remapping occurs. All truly dormant source shaft extents checked.
 dense_valid=d>=0;actual=np.zeros((len(d),3),float)
 def extents(V):
  actual[dense_valid]=V[d[dense_valid]]
  low=np.minimum.reduceat(np.where(dense_valid[:,None],actual,np.inf),offset,axis=0)
  high=np.maximum.reduceat(np.where(dense_valid[:,None],actual,-np.inf),offset,axis=0)
  # Current dense map may have appended collar storage, so last segment
  # restrict to actual last shaft, not later collar rows.
  q=axes[-1];rr=rings(q['id']);vv=V[rr[rr>=0]];low[-1]=vv.min(0);high[-1]=vv.max(0)
  return np.linalg.norm(high-low,axis=1)
 # Exact mother keys are never modified.
 corrected=[];rows=[];held=[];birth=np.array([q['start']for q in axes]);main=rings(0);leader_ids=[r['host']for r in L if r['branch']==0 and r['spur']==-1];need(len(leader_ids)==10,'actual existing leader node sequence')
 a.keys.mkdir()
 for age,t,V in zip(AGES,TAGS,original):
  W=apply_transport(V,original[0],C,age)
  if age==.236:need(np.array_equal(W,C),'actual exact .236 anchor')
  if age<=.345:
   prev=json.loads((D/'Ginkgo-Dec28-Actual-0236-0290-0345-Continuous-Material-Transport-Source.json').read_bytes());need(hashlib.sha256(W.tobytes()).hexdigest()==next(x['actual_candidate_key_sha256']for x in prev['actual_source_rows']if x['age']==age),'exact immutable already qualified earlier correction key')
  e0=extents(V);e1=extents(W);dormant=birth>age;bad=np.flatnonzero(dormant&(e1-e0>2e-6))
  main0=centre(V,main);main1=centre(W,main);z0=np.diff(main0[:,2]);z1=np.diff(main1[:,2]);active=[]
  for i,q in enumerate(axes):
   if q['order']<0 or q['start']>=age:continue
   rr=rings(i);a0=centre(V,rr);a1=centre(W,rr);l0=np.linalg.norm(np.diff(a0,axis=0),axis=1);l1=np.linalg.norm(np.diff(a1,axis=0),axis=1)
   fail=np.flatnonzero((l0>1e-7)&(l1<=1e-7))
   if len(fail):held.append({'age':age,'axis':i,'collapsed_living_segments':fail.tolist()})
   active.append({'axis':i,'source_birth':q['start'],'actual_original_length_m':float(l0.sum()),'actual_corrected_length_m':float(l1.sum()),'actual_corrected_min_segment_m':float(l1.min()),'actual_corrected_radius_extent_m':float(e1[i]),'root_source_exempt':False})
  if len(bad):held.append({'age':age,'actual_excess_dormant_axis_ids':bad.tolist()})
  if np.any(z1<=0):held.append({'age':age,'actual_nonmonotonic_main_ring_ids':np.flatnonzero(z1<=0).tolist()})
  name=f'Ginkgo-Dec28-Actual-Transport-Age-{t}.f32le';file=a.keys/name
  with file.open('xb')as fp:fp.write(W.tobytes())
  corrected.append(W);rows.append({'age':age,'actual_original_key_sha256':j['members'][f'Wood-Age-{t}.f32le']['sha256'],'actual_candidate_key':name,'actual_candidate_key_sha256':sha(file),'actual_candidate_key_bytes':file.stat().st_size,'actual_original_height_m':float(V[:,2].max()),'actual_corrected_height_m':float(W[:,2].max()),'actual_original_leader_gap_m':np.diff(V[leader_ids,2].astype(float)).tolist(),'actual_corrected_leader_gap_m':np.diff(W[leader_ids,2].astype(float)).tolist(),'actual_min_monotonic_leader_ring_z_m':float(z1.min()),'actual_dormant_axis_count':int(dormant.sum()),'actual_dormant_excess_count':len(bad),'actual_living_axis_rows':active})
 # Preservation of source physical displacement increments across exact
 # mother ages and all material organ host positions. This is algebraic
 # source continuity, not a claim that original source is globally C1 or
 # an animation contact screen.
 transitions=[]
 for i in range(len(AGES)-1):
  b0,b1=original[i:i+2];w0,w1=corrected[i:i+2];diff=(w1.astype(float)-w0)-(b1.astype(float)-b0);err=float(np.max(np.abs(diff)));hosterr=float(np.max(np.abs(diff[hosts])))
  need(err<2e-6 and hosterr<2e-6,'actual exact source material velocity increment retained')
  p0={r['axis']:r['actual_corrected_length_m']for r in rows[i]['actual_living_axis_rows']};p1={r['axis']:r['actual_corrected_length_m']for r in rows[i+1]['actual_living_axis_rows']};shrunk=[(k,p0[k],p1[k])for k in p0 if p1[k]+2e-6<p0[k]]
  if shrunk:held.append({'interval':[AGES[i],AGES[i+1]],'actual_source_living_axis_length_reversals':shrunk})
  transitions.append({'interval':[AGES[i],AGES[i+1]],'actual_max_material_increment_error_m':err,'actual_all_original_organ_host_increment_max_error_m':hosterr,'actual_original_organ_host_count':len(hosts),'actual_living_axis_count_common':len(p0),'actual_living_axis_length_reversals':shrunk,'actual_source_apex_growth_m':rows[i+1]['actual_corrected_height_m']-rows[i]['actual_corrected_height_m']})
 out={'schema':'anuxeve.ginkgo.dec28.actual_0236_0290_0345_0404_0460_continuous_material_transport','actual_prior_earlier_transport_sha256':PRIOR,'actual_prior_final_anchor_sha256':KEY,'actual_prior_final_anchor_physical_sha256':PROOF,'actual_original_cache_manifest_sha256':BASE,'actual_older345_distinct_source_proof_sha256':OLDER,'actual_fixed_material_displacement_sha256':hashlib.sha256(np.ascontiguousarray(delta,dtype='<f8').tobytes()).hexdigest(),'actual_displaced_source_rows':int(np.any(delta!=0,axis=1).sum()),'actual_correction_field_scope':'Constant additive original material displacement, evaluated only on actual source age positions, no geometry key fade or authored clock changes. Its time derivative is zero; original age velocity is conserved by construction. Outside .236–.460 held. .404/.460 candidate only; prior .236/.290/.345 keys exact.','actual_source_rows':rows,'actual_mother_transition_rows':transitions,'actual_growth_structure_holds':held,'actual_scoped_growth_structure_qualified':not held,'actual_later_local_wood_and_leaf_contact_held_until_separate_screen':True,'scope':'Exact original .236/.290/.345/.404/.460 source mother keys and exact .236 corrected anchor, new deterministic later corrected candidate geometry. Axis collapse, growth structure, original stable host increments only. No unprovided intermediate source evaluation, native or artistic acceptance; later physical contact and root grade not qualified.'}
 with a.out.open('x')as fp:json.dump(out,fp,indent=2,sort_keys=True);fp.write('\n')
 print(sha(a.out),[(r['age'],r['actual_candidate_key_sha256'],r['actual_corrected_height_m'],r['actual_dormant_excess_count'])for r in rows],len(held),flush=True)
if __name__=='__main__':main()
