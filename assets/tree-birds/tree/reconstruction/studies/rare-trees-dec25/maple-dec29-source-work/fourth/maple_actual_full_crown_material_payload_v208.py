"""Actual V206 mature source with independently recomputed actual V207
canopy exposure on every 3414 physical actors. All other geometry, habitat,
source identities and clocks byte exact. No photometric lab/native/art claim.
"""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()
def main(prior,exposure,proof,out):
    p=(prior/'maple-coherent-mature-payload-v206-proof.json').read_bytes();assert H(p)=='a2574060f77aecbbecf6f0e4564cc20ec7f23321318869b4158ddd6c94fa8a0c';P=json.loads(p);b=exposure.read_bytes();pr=proof.read_bytes();assert H(b)=='ead78d9bab64597f1421a4bd2a2daad60a0f02b2f8a42d92beabb9dd06475e4f'and H(pr)=='63031314b307cba2da958e18970e9942b334eba4b1e110260681faf79b1a6cd0';E=json.loads(b);ep=json.loads(pr);assert ep['actual_source_actor_count']==3414 and ep['actual_same_geometry_hashes_preserved']
    a0=(prior/'leaf-actor-records.json').read_bytes();R=json.loads(a0);assert len(E)==len(R)==3414 and all(i==x['id']==r['id'] and x['original_geometry_sha256']==r['source_vertex_sha256']for i,(x,r)in enumerate(zip(E,R)))
    a=np.frombuffer((prior/'leaf-actor.i32').read_bytes(),'<i4');fields=np.asarray([x['source_material_factors']for x in E],'<f4');assert np.all(a>=0)and np.all(a<3414);data=fields[a].tobytes();old=(prior/'leaf-inherited-model-pigment.f32').read_bytes();assert len(data)==len(old)
    out.mkdir(exist_ok=False);files={};changed={}
    for name,r in P['source_files'].items():
        b=(prior/name).read_bytes();assert H(b)==r['sha256']and len(b)==r['bytes'];new=data if name=='leaf-inherited-model-pigment.f32'else b;f=out/name;f.write_bytes(new);assert H(f.read_bytes())==H(new);files[name]=dict(bytes=len(new),sha256=H(new))
        if new!=b:changed[name]=dict(previous_sha256=H(b),new_sha256=H(new))
    assert len(changed)==1
    q=dict(P);q.update(scope='Actual V206 coherent deeper mature geometry plus V207 actual full crown source exposure factors on all 3414 source actors. Geometry, old woodland grade and physical litter exact. Source-only physiological pigment model; full lifecycle/native/optical/art acceptance held.',actual_prior_V206_payload_source_sha256=H(p),actual_V207_exposure_source_sha256=ep['actual_source_sha256'],actual_V207_exposure_proof_sha256=H(pr),actual_source_full_crown_exposure_actor_count=3414,actual_environment_material_field_changes=changed,actual_all_other_source_files_byte_exact=True,source_files=files)
    (out/'maple-coherent-mature-payload-v208-proof.json').write_bytes(raw(q));print(json.dumps({k:v for k,v in q.items()if k!='source_files'},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();[p.add_argument(x,type=Path)for x in ('prior','exposure','proof','out')];a=p.parse_args();main(a.prior,a.exposure,a.proof,a.out)
