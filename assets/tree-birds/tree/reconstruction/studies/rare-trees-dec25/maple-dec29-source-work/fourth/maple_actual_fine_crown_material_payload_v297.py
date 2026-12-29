"""Actual V295 mature source with independently recomputed actual V296
canopy exposure on every 4800 physical actors. All other geometry, habitat,
source identities and clocks byte exact. No photometric lab/native/art claim.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(prior,exposure,proof,out):
    p=(prior/'maple-coherent-mature-payload-v295-proof.json').read_bytes();assert H(p)=='f66278b70b990482f51a8af8d36b5372a1cfb709c0b5a157816f1120f86e64dc';P=json.loads(p);b=exposure.read_bytes();pr=proof.read_bytes();assert H(b)=='4146ac5bae101393fd77572eb111bed5021243f5dcf99b84b85cd6d7567579f9' and H(pr)=='c89ee8b330b0621db04ffbff8c2e395568516d626b1db12770a02348bdadf229' and H(b)==json.loads(pr)['actual_source_sha256'];E=json.loads(b);ep=json.loads(pr);assert ep['actual_source_actor_count']==4800 and ep['actual_same_geometry_hashes_preserved'] and ep['actual_v295_payload_sha256']==H(p)
    a0=(prior/'leaf-actor-records.json').read_bytes();R=json.loads(a0);assert len(E)==len(R)==4800 and all(i==x['id']==r['id'] and x['original_geometry_sha256']==r['source_vertex_sha256']for i,(x,r)in enumerate(zip(E,R)))
    a=np.frombuffer((prior/'leaf-actor.i32').read_bytes(),'<i4');fields=np.asarray([x['source_material_factors']for x in E],'<f4');assert np.all(a>=0)and np.all(a<4800);data=fields[a].tobytes();old=(prior/'leaf-inherited-model-pigment.f32').read_bytes();assert len(data)==len(old)
    out.mkdir(exist_ok=False);files={};changed={}
    for name,r in P['source_files'].items():
        b=(prior/name).read_bytes();assert H(b)==r['sha256']and len(b)==r['bytes'];new=data if name=='leaf-inherited-model-pigment.f32'else b;f=out/name;f.write_bytes(new);assert H(f.read_bytes())==H(new);files[name]=dict(bytes=len(new),sha256=H(new))
        if new!=b:changed[name]=dict(previous_sha256=H(b),new_sha256=H(new))
    assert len(changed)==1
    q=dict(P);q.update(scope='Actual V297 exact V295 coherent fine mature source plus actual V296 full physical source exposure for all 4800 actors. Geometry, grade/litter exact. Source physiology modeled, incomplete new-to-whole crown/native/lifecycle/artist held.',actual_prior_V295_payload_source_sha256=H(p),actual_V296_exposure_source_sha256=ep['actual_source_sha256'],actual_V296_exposure_proof_sha256=H(pr),actual_source_full_crown_exposure_actor_count=4800,actual_current_source_full_crown_exposure_pending=False,actual_environment_material_field_changes=changed,actual_all_other_source_files_byte_exact=True,source_files=files)
    (out/'maple-coherent-mature-payload-v297-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='source_files'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('prior','exposure','proof','out')];a=p.parse_args();main(a.prior,a.exposure,a.proof,a.out)
