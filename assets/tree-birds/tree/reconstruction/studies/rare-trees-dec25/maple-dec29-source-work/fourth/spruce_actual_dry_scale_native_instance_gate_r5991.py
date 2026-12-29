"""Native-ready compact per-site retained dry bud scale stage gate. Exact
physical admitted template identities R5931/R594/R597 and actual R587
support clocks; never show a future dry scale before its complete actual
successor annual wood exists. Previous source untouched, global contacts,
true continuous detachment and native optics not yet qualified."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(renew,season,prior1,prior2,prior3,buds,out):
 paths=[renew,season,prior1,prior2,prior3,buds];h=[H(p.read_bytes())for p in paths];assert h==['05af6a84b1d6b60f8c1c835b14c3177094bf6e2350b2161e6c5a9712870f3aef','690caa3d5ec3adf720ce56b99b83251775a31864acc37c39b1a55d7a57c7a680','08e0a231fa465dd83dbeafca80e7f0f21e308b31d1b198373ff940e46738708e','63567f1cd9f96800549d518a9b698872da873ea5be63d421b39f8c0800983bf2','d1e8bdfe0bb93ddf83541b55868a671a7a533f10a4bc30c783df30a7ee3f45a2','75be299cf89bb3dd16330ce4de24aaeb7789e21d3a78110371be5b9cd97d61f6'];W,S,A,B,C,D=[json.loads(p.read_bytes())for p in paths]
 G={(r['variant'],r['actual_stem_id'],r['actual_completed_generation']):r for r in D};assert len(G)==448 and len(S)==34932
 A0={(r['variant'],r['host'],r['generation']):r for r in A};B0={(r['variant'],r['host'],r['generation']):r for r in B};C0={(r['variant'],r['host'],r['generation']):r for r in C};assert len(A0)==len(B0)==len(C0)==434 and set(A0)==set(B0)==set(C0)
 templates=[[],[]];held=[[],[]];counts=np.zeros((2,32),'i4')
 for key,r in A0.items():
  va,host,g=key;a0=r['actual_admitted_dry_scales'];b0=B0[key]['actual_new_admitted_dry_scales'];c0=C0[key]['actual_new_admitted_dry_scales'];hold=C0[key]['actual_held_dry_scales'];ids=[z['actual_scale_id']for z in a0+b0+c0];assert len(set(tuple(x)for x in ids))==len(ids) and len(ids)+len(hold)==20;assert all(z[0]==g for z in ids)
  for version,z in ((5931,a0),(594,b0),(597,c0)):
   for x in z:
    assert x['actual_new_host_start_ring']==W['templates'][va][host]['segments'][g+1]['start_ring'];templates[va].append([host,*x['actual_scale_id'],version]);counts[va,g]+=1
  held[va].extend([host,g,x[0],x[1]]for x in hold)
 assert [sum(len(z)for z in templates),sum(len(z)for z in held)]==[8663,17]
 # All prior physically cleared dry scale templates retained, without
 # inventing older desiccation retirement or unsupported current cap pose.
 table=np.cumsum(counts,axis=1);states=[];stats={};total=0;holdtotal=0
 for r in S:
  va=r['variant'];gen=r['current_terminal_generation'];extent=float(r['current_terminal_extension_open_fraction']);assert -2<=gen<=31 and 0<=extent<=1
  assert extent==r['actual_true_current_wood_extent'];complete=gen if extent>=1-1e-12 else gen-1;last=complete-1;assert -4<=last<=30
  # Dry scale generation g is on actual next stem g+1. Only a completely
  # existing successor extent allows exact previously checked source geometry.
  active=int(table[va,last])if last>=0 else 0;pending=sum(x[1]<=last for x in held[va])if last>=0 else 0
  assert active+pending==20*7*max(0,last+1)
  states.append([va,last,active,pending]);total+=active;holdtotal+=pending;k=str(r['age'])+'/'+str(r['day']);z=stats.setdefault(k,dict(sites=0,actual_supported_dry_scale_instances=0,actual_residual_held_instances=0,actual_current_partial_wood_sites=0));z['sites']+=1;z['actual_supported_dry_scale_instances']+=active;z['actual_residual_held_instances']+=pending;z['actual_current_partial_wood_sites']+=int(0<extent<1)
 A1=np.asarray(states,'<i4');enc=base64.b64encode(zlib.compress(A1.tobytes(),9)).decode('ascii');assert np.array_equal(np.frombuffer(zlib.decompress(base64.b64decode(enc)),'<i4').reshape(-1,4),A1)
 # Source refs only: exact geometry reconstructed from pinned earlier actual
 # source recipe/records, no compressed arbitrary split or native assertion.
 out.mkdir(exist_ok=False);q=dict(scope='Actual supported dry scale stage instance gate. Exact actual admitted physical template references and R587 per-site complete successor conditions. No early unsupported cap or fabricated final14 source, no global/continuous/native claim.',actual_input_sha256=h,actual_template_id_schema=['host','completed_generation','scale_row','scale_sector','source_version'],actual_template_references=templates,actual_held_references=held,actual_state_columns=['variant','last_supported_completed_bud_generation','active_dry_count','held_dry_count'],actual_state_count=len(states),actual_state_i32_zlib_base64=enc,actual_state_i32_sha256=H(A1.tobytes()));b=raw(q);(out/'spruce-actual-supported-dry-scale-instance-gate-r5991-source.json').write_bytes(b);P=dict(scope=q['scope'],actual_input_sha256=h,actual_seeded_source_templates=8663,actual_held_source_templates=17,actual_source_state_rows=len(states),actual_supported_dry_scale_instances_across_sample_rows=total,actual_held_dry_scale_instances_across_sample_rows=holdtotal,actual_source_sha256=H(b),actual_source_bytes=len(b),actual_state_i32_sha256=H(A1.tobytes()),actual_per_stage_statistics=stats,prior_global_hold_preserved=True);(out/'spruce-actual-supported-dry-scale-instance-gate-r5991-proof.json').write_bytes(raw(P));print(json.dumps(P,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('renew','season','prior1','prior2','prior3','buds','out')];a=p.parse_args();main(a.renew,a.season,a.prior1,a.prior2,a.prior3,a.buds,a.out)
