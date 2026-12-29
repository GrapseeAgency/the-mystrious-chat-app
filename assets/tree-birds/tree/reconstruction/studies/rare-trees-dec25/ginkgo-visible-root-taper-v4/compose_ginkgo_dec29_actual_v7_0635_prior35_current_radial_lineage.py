"""Compact current .635 radial material source patch over exact full 8041
actor bank. Reconstruct corrected actors and entire camera coverage from
actual donor, material clock and complete existing wood source."""
import argparse,hashlib,itertools,json
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dig(A,t='<f4'):return hashlib.sha256(np.ascontiguousarray(A,dtype=t).tobytes()).hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def pin(p,h):need(sha(p)==h,'exact '+p.name);return json.loads(p.read_bytes())
def main():
 p=argparse.ArgumentParser();p.add_argument('--workspace',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();W=a.workspace;need(not a.out.exists(),'fresh actual source patch')
 bank=pin(D/'Ginkgo-Dec29-Actual-V7-0635-Living-Anatomical-Crown-Source.json','bf4a314318f56f53a5f2c2350c79ae965b4d6d60969f1174e4346b65adbfa95b');native=pin(D/'Ginkgo-Dec29-Actual-V7-0635-Living-Native-Source.json','ee82521454c7130ba05d4c3d8e5162bafdfe0631776d1244a408e05037489050');prev=pin(D/'Ginkgo-Dec29-Actual-V7-0576-Current-Prior35-Physical-Lineage-Source.json','faac2c6ad9797378d247efeea48ff871d4b139f9b8120253dd6cf64891c9e8e0')
 bankh=sha(D/'Ginkgo-Dec29-Actual-V7-0635-Living-Anatomical-Crown-Source.json');nativeh=sha(D/'Ginkgo-Dec29-Actual-V7-0635-Living-Native-Source.json')
 audits=[];targets=set();wh=set();ph=set()
 for i in range(7):
  p0=[D/f'Ginkgo-Dec29-Actual-V7-0635-Prior35-Transported-Crown-Contacts-P{i}-D{d}.json'for d in (0,1)];v=[json.loads(x.read_bytes())for x in p0]
  need(v[0]['actual_target_ids']==v[1]['actual_target_ids'] and v[0]['wood_held']==v[1]['wood_held'] and v[0]['peer_held']==v[1]['peer_held'] and all(q['source_bank_sha256']==bankh and q['source_native_sha256']==nativeh and q['actual_all_actor_count']==8041 for q in v),'actual independent both diagonals exact source and scope')
  need(all(z['intentional']>0 for q in v for z in q['actual_wood']),'actual all current scoped actor true root contact')
  targets.update(v[0]['actual_target_ids']);wh.update(v[0]['wood_held']);ph.update(tuple(x)for x in v[0]['peer_held']);audits.append({'partition':i,'actual_source_receipt_sha256s':[sha(x)for x in p0],'actual_source_ids':v[0]['actual_target_ids'],'actual_wood_held_ids':v[0]['wood_held'],'actual_peer_held_pairs':v[0]['peer_held']})
 need(targets==set(prev['actual_current_scoped_physical_qualified_ids'])and len(targets)==35,'all exact prior current physically qualified source actor IDs preserved')
 initialwh=set(wh);initialph=set(ph);actor={q['source_id']:q for q in bank['actual_current_actor_rows']};need(len(actor)==8041,'all current identities')
 def rd(root,j,n,t):p=root/n;need(sha(p)==j['members'][n]['sha256'],'exact '+n);return np.fromfile(p,t)
 R=W/'ginkgo-dec29-actual-v7-0635-living-native-source';V=rd(R,native,'WoodVertices.f32le','<f4').reshape(-1,3);q0=W/'ginkgo-dec29-actual-v7-0635-living-anatomical-crown';ids=rd(q0,bank,'ActualId.i32le','<i4');B=rd(q0,bank,'ActualMaterialBodyBounds.f32le','<f4').reshape(-1,2,3).copy();L={int(i):j for j,i in enumerate(ids)};donors={}
 for q in bank['actual_current_donor_rows']:
  k=q['source_donor_key'];v=rd(W/q['source_payload_root']/k,q,'Vertices.f64le','<f8').reshape(-1,3);need(dig(v,'<f8')==q['actual_source_geometry_sha256'],'actual current donor geometry exact');donors[k]=v
 reports=[]
 for pp in D.glob('Ginkgo-Dec29-Actual-V7-0635-P*-Actor*-Radial-Source.json'):
  q=json.loads(pp.read_bytes());need(q['actual_source_bank_sha256']==bankh and q['actual_target_id']in targets,'actual old same-stage correction source');reports.append((len(q['actual_prior_correction_sha256s']),q['actual_target_id'],pp,q))
 accepted=[];seen=[];held=[]
 for _,i,pp,q in sorted(reports):
  hh=sha(pp)
  if q['actual_held']:held.append({'source_id':i,'source_receipt_sha256':hh});continue
  need(set(q['actual_prior_correction_sha256s'])<=set(seen),'actual prior accepted source dependency closure');need(len(q['actual_accepted_source_rows'])==1,'one exact corrected original actor')
  z=q['actual_accepted_source_rows'][0];a0=actor[i];need(z['source_id']==i and z['actual_original_birth']==a0['actual_source_original_birth'] and z['actual_original_phase']==a0['actual_source_original_phase'] and z['actual_unchanged_weight']==a0['actual_source_weight'],'same original source clock/weight')
  Vd=donors[a0['actual_source_donor_key']];need(dig(Vd,'<f8')==z['actual_donor_source_sha256'],'exact original donor unchanged');rest=np.asarray(z['actual_new_rest']);P=Vd*z['actual_unchanged_weight']@rest.T+V[z['actual_new_host']];need(dig(P)==z['actual_new_source_world_sha256'],'actual current corrected exact world source')
  check=q['actual_candidate_attempts'][-1]['actual_results'];need(all(not(r['actual_wood_held']or r['actual_peer_held'])and r['actual_intentional_host_contact']>0 for r in check),'actual complete current strict contact source')
  B[L[i]]=[P.min(0),P.max(0)];accepted.append({'source_receipt_sha256':hh,'actual_source_correction':z,'actual_complete_current_contact_rows':check});seen.append(hh);wh.discard(i);ph={p0 for p0 in ph if i not in p0}
 finalheld=wh|{i for pair in ph for i in pair if i in targets};qualified=sorted(targets-finalheld)
 # Camera actual complete current changed/source-body AABB and actual full
 # packed current wood. No omitted leaf or crop trick.
 ff=B.copy();ff[:,0]=np.nextafter(ff[:,0],np.float32(-np.inf));ff[:,1]=np.nextafter(ff[:,1],np.float32(np.inf));corners=np.array([[q[k,i]for i,k in enumerate(bits)]for q in ff for bits in itertools.product((0,1),repeat=3)])
 direction=np.array([2.8,-3.6,1.4]);direction/=np.linalg.norm(direction);right=np.cross(-direction,[0.,0.,1.]);right/=np.linalg.norm(right);up=np.cross(right,-direction);lens=52.;sensor=36.;tv=sensor/(2*lens);th=tv*360/540;fraction=.88
 X=np.vstack((V,corners));center=(X.min(0)+X.max(0))*.5;T=X-center;x=T@right;y=T@up;z=T@direction;dist=float(np.max(np.maximum(z+np.abs(x)/(th*fraction),z+np.abs(y)/(tv*fraction))));loc=center+dist*direction;ndc=np.c_[x/((dist-z)*th),y/((dist-z)*tv)];need(np.min(dist-z)>0 and np.max(np.abs(ndc))<=fraction+1e-12,'actual full current tree portrait')
 out={'schema':'anuxeve.ginkgo.actual.0635.prior35.current_radial_lineage_compact','actual_original_full_actor_bank_sha256':bankh,'actual_original_full_actor_count':len(actor),'actual_current_packed_wood_source_sha256':nativeh,'actual_previous_0576_prior35_source_sha256':sha(D/'Ginkgo-Dec29-Actual-V7-0576-Current-Prior35-Physical-Lineage-Source.json'),'actual_current_prior35_raw_audit_rows':audits,'actual_current_original_known_wood_holds':sorted(initialwh),'actual_current_original_known_peer_holds':sorted(initialph),'actual_current_accepted_radial_material_source_rows':accepted,'actual_preserved_other_original_actor_count':len(actor)-len(accepted),'actual_current_failed_candidate_rows':held,'actual_current_contact_qualified_ids':qualified,'actual_current_remaining_wood_holds':sorted(wh),'actual_current_remaining_peer_holds':sorted(ph),'actual_current_remaining_scoped_held_ids':sorted(finalheld),'actual_full_current_source_bounds_m':[X.min(0).tolist(),X.max(0).tolist()],'actual_complete_current_camera':{'location_m':loc.tolist(),'target_m':center.tolist(),'lens_mm':lens,'sensor_height_mm':sensor,'actual_complete_normalized_screen_bounds_ppb':[np.floor(ndc.min(0)*1e9-1e-6).astype(np.int64).tolist(),np.ceil(ndc.max(0)*1e9+1e-6).astype(np.int64).tolist()]},'scope':'Compact material correction layer on all 8041 exact original current actor records. Only explicitly physically qualified actual same-ring radial rests altered; all other actors and all known holds retained. Scope current 35 later material actors vs all current peers; no full global contact, native or production acceptance.'}
 a.out.open('x').write(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(a.out),len(accepted),len(qualified),len(finalheld),len(ph))
if __name__=='__main__':main()
