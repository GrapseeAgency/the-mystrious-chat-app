"""Static root-only adapter source preflight against independently
reconstructed temporary packs. No Blender process or binary upload."""
import sys,hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
from floral_ap3_camellia_typed_crown_native_adapter_dec29 import prepare
from floral_ap3_camellia_typed_lossless_source_pack_dec29 import raw64
from floral_ap3_camellia_peer_limited_crown_native_source_dec28 import phash,fhash
p=Path(sys.argv[1]);V,F,att,actors,rows,P,A,B=prepare(p)
out=dict(scope='Static root-only adapter exact source and material provenance verification against independently reconstructed packs; no Blender launch or optical/full life claim',world_sha256=phash(V),world_float64_sha256=raw64(V),faces_sha256=fhash(F),actual_actors=len(actors),actual_original_blades=sum(x['actual_original_blade_count']for x in rows.values()),actual_native_point_field_count=len(att),actual_source_material_face_recipes=len(rows),actual_source_attribute_provenance=A['actual_detail'],actual_diagnostic_not_whole_master=True,native_acceptance=False)
o=D/'floral-ap3-camellia-typed-native-adapter-source-dec29-proof.json';assert not o.exists();o.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(hashlib.sha256(o.read_bytes()).hexdigest(),out,flush=True)
