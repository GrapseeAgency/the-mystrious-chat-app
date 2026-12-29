"""Actual V228 mature source with independently recomputed actual V230
canopy exposure on every 3880 physical actors. All other geometry, habitat,
source identities and clocks byte exact. No photometric lab/native/art claim.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(prior,exposure,proof,out):
    p=(prior/'maple-coherent-mature-payload-v228-proof.json').read_bytes();assert H(p)=='0b77f9fe9ebaa7d7daaf9df93935639185c1cac59588c697a0cdd8810b12bd9e';P=json.loads(p);b=exposure.read_bytes();pr=proof.read_bytes();assert H(b)=='ed5d0cc4456ec75b04b3a403cf3e6ba6e96c8ed675d56e6b32464c79269ecdc1'and H(pr)=='80580d2e772ef0846f343615eff4ac360b6700d3c40a1c2a507978e5c241c536';E=json.loads(b);ep=json.loads(pr);assert ep['actual_source_actor_count']==3880 and ep['actual_same_geometry_hashes_preserved'] and ep['actual_v228_payload_sha256']==H(p)
    a0=(prior/'leaf-actor-records.json').read_bytes();R=json.loads(a0);assert len(E)==len(R)==3880 and all(i==x['id']==r['id'] and x['original_geometry_sha256']==r['source_vertex_sha256']for i,(x,r)in enumerate(zip(E,R)))
    a=np.frombuffer((prior/'leaf-actor.i32').read_bytes(),'<i4');fields=np.asarray([x['source_material_factors']for x in E],'<f4');assert np.all(a>=0)and np.all(a<3880);data=fields[a].tobytes();old=(prior/'leaf-inherited-model-pigment.f32').read_bytes();assert len(data)==len(old)
    out.mkdir(exist_ok=False);files={};changed={}
    for name,r in P['source_files'].items():
        b=(prior/name).read_bytes();assert H(b)==r['sha256']and len(b)==r['bytes'];new=data if name=='leaf-inherited-model-pigment.f32'else b;f=out/name;f.write_bytes(new);assert H(f.read_bytes())==H(new);files[name]=dict(bytes=len(new),sha256=H(new))
        if new!=b:changed[name]=dict(previous_sha256=H(b),new_sha256=H(new))
    assert len(changed)==1
    q=dict(P);q.update(scope='Actual V231 exact V228 coherent fine mature source plus actual V230 full physical source exposure for all 3880 actors. Geometry, grade/litter exact. Source physiology modeled, incomplete new-to-whole crown/native/lifecycle/artist held.',actual_prior_V228_payload_source_sha256=H(p),actual_V230_exposure_source_sha256=ep['actual_source_sha256'],actual_V230_exposure_proof_sha256=H(pr),actual_source_full_crown_exposure_actor_count=3880,actual_current_source_full_crown_exposure_pending=False,actual_environment_material_field_changes=changed,actual_all_other_source_files_byte_exact=True,source_files=files)
    (out/'maple-coherent-mature-payload-v231-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='source_files'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('prior','exposure','proof','out')];a=p.parse_args();main(a.prior,a.exposure,a.proof,a.out)
