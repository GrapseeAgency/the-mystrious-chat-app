"""Ginkgo's recovered V5 donor has a two-argument signature, unlike Sweetgum V4.
Retain that exact donor for nursery and adult, as the original V5 author did.
"""
import argparse,sys,json,hashlib,resource
from pathlib import Path
from living_material_crown import ROOT,SOURCE_DIR,MaterialFrameCrown

def main():
    a=argparse.ArgumentParser();a.add_argument('--out',required=True,type=Path);z=a.parse_args()
    if z.out.exists():raise RuntimeError('preserve existing audit')
    resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
    resource.setrlimit(resource.RLIMIT_CPU,(240,245));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    sys.path.insert(0,str(ROOT/SOURCE_DIR['ginkgo']))
    from cambial_geometry import CambialPlant
    from botanical_geometry import lamina
    from botanical_presets import SPEC
    p=CambialPlant(dict(SPEC['ginkgo']))
    m=MaterialFrameCrown(p,'ginkgo',lambda species,variant,nursery=False:lamina(species,variant))
    r=m.audit()
    r['source_adapter_sha256']=hashlib.sha256((Path(__file__).parent/'living_material_crown.py').read_bytes()).hexdigest()
    r['ginkgo_signature_adapter_sha256']=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    r['ginkgo_nursery_donor_exact_original_v5']=True
    r['all_visible_original_source_frames_valid']=all(q['visible_invalid_frame_count']==0 for q in r['stages'])
    r['all_visible_attached_material_radial_dot_above_half']=all(q['actual_outward_dot_min'] is None or q['actual_outward_dot_min']>.5 for q in r['stages'])
    z.out.write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
    print('ginkgo',len(m.rows),r['actual_original_inward_or_tangent_actor_count'],r['stages'],flush=True)
if __name__=='__main__':main()
