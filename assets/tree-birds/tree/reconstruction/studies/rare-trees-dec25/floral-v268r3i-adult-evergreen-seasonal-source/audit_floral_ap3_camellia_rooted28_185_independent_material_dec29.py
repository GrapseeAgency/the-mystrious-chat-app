"""Reconstruct complete 185-material JSON byte-for-byte from ordinary
source recipes and original donor geometry. Does not read original
full 256860-byte generated proof. Compact independent receipt only;
not splitting or transferring generated large material file."""
import hashlib,json
from pathlib import Path
from floral_ap3_camellia_rooted28_185_material_dec29 import material
D=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
p=material();b=(json.dumps(p,sort_keys=True,indent=2)+'\n').encode()
assert len(b)==256860 and sha(b)=='7a27cc881c888c4adcb287d1a223be1abcf4479acbfb5e9f5ba917730d5f849b'
out=dict(scope='Independent reconstruction of complete ordinary generated source material JSON from recipe, not file fragments or binary publication. Exact full bytes and every actor row verified; no native/visual claim.',actual_generated_file_bytes=len(b),actual_generated_file_sha256=sha(b),actual_actors=len(p['actual_actors']),actual_original_blades=sum(x['actual_original_blade_count']for x in p['actual_actors']),actual_row_hashes=[dict(name=x['name'],sha256=sha(json.dumps(x,sort_keys=True,separators=(',',':')).encode()))for x in p['actual_actors']],actual_wood_world_sha256=p['world_sha256'],actual_wood_faces_sha256=p['faces_sha256'])
o=D/'floral-ap3-camellia-rooted28-185-independent-material-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(sha(o.read_bytes()),len(p['actual_actors']),out['actual_generated_file_sha256'])
