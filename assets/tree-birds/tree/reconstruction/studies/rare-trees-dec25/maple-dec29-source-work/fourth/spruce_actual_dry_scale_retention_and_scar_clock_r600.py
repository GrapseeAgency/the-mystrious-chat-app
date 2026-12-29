"""Species-grounded modeled dry scale retention then persistent scar.
Picea pungens bud scales persist several years, not indefinitely:
Trees and Shrubs Online species morphology, Michigan State Extension
documented spruce annual bud-scale scars after scale fall.
Durations are authored model (not measured species constants). Every scar
literal prior physical root identity. Detached motion remains an explicit
pending geometry state, no arbitrary invisible old paper claim."""
import argparse,base64,hashlib,json,zlib
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return(json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(renew,season,gated,p1,p2,p3,out):
 paths=[renew,season,gated,p1,p2,p3];h=[H(p.read_bytes())for p in paths];assert h==['05af6a84b1d6b60f8c1c835b14c3177094bf6e2350b2161e6c5a9712870f3aef','690caa3d5ec3adf720ce56b99b83251775a31864acc37c39b1a55d7a57c7a680','90d65979a4ca7f1e070ee50cbbd4f35c8aec6e86348f2b0753402312934ac467','08e0a231fa465dd83dbeafca80e7f0f21e308b31d1b198373ff940e46738708e','63567f1cd9f96800549d518a9b698872da873ea5be63d421b39f8c0800983bf2','d1e8bdfe0bb93ddf83541b55868a671a7a533f10a4bc30c783df30a7ee3f45a2'];W,S,G,A,B,C=[json.loads(p.read_bytes())for p in paths];state=np.frombuffer(zlib.decompress(base64.b64decode(G['actual_state_i32_zlib_base64'])),'<i4').reshape(-1,4);assert H(state.tobytes())==G['actual_state_i32_sha256'];clocks={(r['host'],r['site']):r for r in W['original_site_clocks']};assert len(clocks)==5488
 refs=[{},{}]
 for version,rows,key in ((5931,A,'actual_admitted_dry_scales'),(594,B,'actual_new_admitted_dry_scales'),(597,C,'actual_new_admitted_dry_scales')):
  for r in rows:
   va,host,g=r['variant'],r['host'],r['generation']
   for z in r[key]:
    _,j,k=z['actual_scale_id'];i=(host,g,j,k,version);refs[va][i]=z
 arrays=[];template=[]
 for va,T in enumerate(G['actual_template_references']):
  packets=[]
  for n in T:
   id=tuple(n);r=refs[va][id];assert len(r['actual_new_exact_root_vertices'])==3 and len(r['actual_source_ring_edge_coords'])==3;host,g,j,k,version=n
   # Explicit model range 3.0–5.0 years following successor spring,
   # varied by original scale identities, not a measured timing constant.
   lifetime=3.+2.*((host*97+g*53+j*31+k*17+va*23)%997)/996.
   packets.append([host,g,j,k,version,lifetime]);assert len(r['actual_dry_scale_geometry_sha256'])==64
  template.append(packets);arrays.append(np.asarray(packets,'f8'))
 states=[];stats={};total=np.zeros(3,'i8')
 for r,z in zip(S,state):
  va,last,active,held=map(int,z);a=arrays[va];assert va==r['variant'];key=(r['host'],r['site']);c=clocks[key];first=float(c['first_successor_spring_year']);now=float(r['source_calendar_time']);gen=a[:,1];support=gen<=last;assert int(np.sum(support))==active
  # Same literal physical scale root/geometry retained while attached.
  # Release begins after several modeled years; until flight is physically
  # qualified retain explicit pending state, never claim an animated drop.
  started=first+gen+1+.11;release=started+a[:,5];delta=now-release;attached=support&(delta<0);pending=support&(delta>=0)&(delta<.12);scar=support&(delta>=.12);n=[int(attached.sum()),int(pending.sum()),int(scar.sum())];assert sum(n)==active;total+=n;states.append([va,last,*n,held]);k=str(r['age'])+'/'+str(r['day']);q=stats.setdefault(k,dict(sites=0,actual_attached_dry_scale_instances=0,actual_detached_geometry_pending_instances=0,actual_scar_only_model_instances=0,actual_held_instances=0));q['sites']+=1
  for name,num in zip(('actual_attached_dry_scale_instances','actual_detached_geometry_pending_instances','actual_scar_only_model_instances','actual_held_instances'),n+[held]):q[name]+=num
 Z=np.asarray(states,'<i4');e=base64.b64encode(zlib.compress(Z.tobytes(),9)).decode('ascii');assert np.array_equal(np.frombuffer(zlib.decompress(base64.b64decode(e)),'<i4').reshape(-1,6),Z);out.mkdir(exist_ok=False)
 # Numeric lifetime is reconstructed deterministically from existing exact
 # physical source template IDs. Store only typed compact state fields.
 q=dict(scope='Actual supported dry scales, modelled several-year retention followed by explicit detached motion pending and persistent scar identity. No exact observed lifetime or native/global claim.',botanical_reference_urls=['https://www.treesandshrubsonline.org/articles/picea/picea-pungens/','https://msu-prod.dotcms.cloud/news/a_tip_for_dealing_with_the_help_my_spruce_are_dying_requests'],actual_input_sha256=h,actual_model_retention_years_range=[3.,5.],actual_model_detachment_transition_years=.12,actual_exact_physical_source_root_references_unchanged=True,actual_state_columns=['variant','last_supported_completed_bud_generation','attached_count','detached_geometry_pending_count','scar_only_model_count','held_count'],actual_state_rows=len(states),actual_state_i32_sha256=H(Z.tobytes()),actual_state_i32_zlib_base64=e,actual_source_template_references_in_R5991=True,actual_template_retention_formula='3+2*((host*97+g*53+j*31+k*17+variant*23)%997)/996',actual_release_time_formula='first_successor_spring_year+g+1+.11+retention')
 b=raw(q);(out/'spruce-actual-dry-scale-retention-scar-clock-r600-source.json').write_bytes(b);p=dict(scope=q['scope'],actual_source_sha256=H(b),actual_source_bytes=len(b),actual_source_template_refs=8663,actual_state_rows=len(states),actual_attached_pending_scar_totals_across_sample_rows=total.tolist(),actual_exact_original_root_refs_preserved=True,actual_per_stage_statistics=stats,prior_global_hold_preserved=True);(out/'spruce-actual-dry-scale-retention-scar-clock-r600-proof.json').write_bytes(raw(p));print(json.dumps(p,indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('renew','season','gated','p1','p2','p3','out')];a=p.parse_args();main(a.renew,a.season,a.gated,a.p1,a.p2,a.p3,a.out)
