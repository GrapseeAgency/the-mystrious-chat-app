"""Ordinary source exact new compact composition closure; no native run."""
import hashlib,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent;E=D/'ap3-integrated-engine-source';sys.path.insert(0,str(E))
from plant_graph import graph,depth_fraction,source_mounted_tracks
from vascular_skin_final import Skin
from floral_ap3_rhodo_distal_v2_native_f115_source_dec28 import expected,phash,fhash,topology,FIT,PINS
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class Mats(dict):
 def __missing__(self,k):self[k]=len(self);return self[k]
cfg,axes,sites=graph('rhododendron-arboreum');skin=Skin(cfg,axes,'rhododendron-arboreum');raw=skin.positions(115);tracks=source_mounted_tracks(skin,axes,sites,skin.slug,[115])
root,exp=expected(E,skin,raw,tracks,sites,Mats(),cfg['base_radius']*depth_fraction(axes[0],115))
assert len(exp)==17
out=D/'floral-ap3-rhodo-distal-v2-native-composed-source-dec28-proof.json';assert not out.exists()
report=dict(scope='actual distinct f115 juvenile co-growth source composition, exact source world arrays, local gates only; no native or full art',pins=PINS,source_sha256=sha(D/'floral_ap3_rhodo_distal_v2_native_f115_source_dec28.py'),audit_sha256=sha(Path(__file__)),new_root_raw_sha256=phash(root.points),new_root_faces_sha256=fhash(root.faces),new_root_topology=topology(root),actual_compound_actor_geometry=[dict(name=n,vertex_count=len(v['points']),face_count=len(v['faces']),raw_f32_hash=phash(v['points']),faces_sha256=fhash(v['faces']))for n,v in exp.items()],exact_previous_matched_camera=FIT,native_or_continuous_acceptance=False)
out.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n');print(sha(out),report['new_root_raw_sha256'],report['new_root_topology'],flush=True)
