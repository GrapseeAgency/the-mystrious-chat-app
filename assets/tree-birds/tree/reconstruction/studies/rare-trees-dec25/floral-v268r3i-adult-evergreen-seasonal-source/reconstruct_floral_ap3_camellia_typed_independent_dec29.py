"""Rebuild typed material purely from ordinary source recipes and original
proof JSON, WITHOUT reading any existing NPZ. Independent process per
group; compare every literal float64/uint32 input array hash and legacy
source coordinate/face hash to ordinary trusted receipt. Archive held in
caller-provided temporary output only, not a GitHub binary dependency."""
import sys,json,hashlib,shutil
from pathlib import Path
D=Path(__file__).resolve().parent
import floral_ap3_camellia_typed_lossless_source_pack_dec29 as pack
def sh(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def reconstruct(group,out):
 out=Path(out).resolve();out.mkdir(parents=True,exist_ok=True)
 expected=json.load(open(D/f'floral-ap3-camellia-typed-{group}-dec29-receipt.json'))
 proof=D/expected['source_proof'];assert sh(proof)==expected['source_proof_sha256'];needed=[proof]
 if group in('parent163','parent193'):needed.append(D/f'floral-ap3-camellia-{group}-crown-v1-f188-dec29-proof.json')
 for p in needed:
  q=out/p.name
  if q.exists():assert sh(q)==sh(p)
  else:shutil.copyfile(p,q)
 pack.D=out
 pack.materialize(group)
 actual=json.load(open(out/f'floral-ap3-camellia-typed-{group}-dec29-receipt.json'))
 keys=['source_proof_sha256','coordinate_float64_sha256','world_sha256','faces_sha256','patch_faces_sha256','source_arrays','actors']
 if group!='rooted14':keys += ['base_coordinate_float64_sha256','base_world_sha256','base_faces_sha256','material_faces_replaced']
 assert all(actual[k]==expected[k]for k in keys),('independent typed actual mismatch',group,[k for k in keys if actual[k]!=expected[k]])
 # NPZ is merely temporary compression; same deterministic archive
 # bytes on this exact environment are also verified, not relied on.
 assert actual['pack_sha256']==expected['pack_sha256'] and actual['pack_bytes']==expected['pack_bytes']
 result=dict(scope='Independent ordinary source reconstruction with no previous NPZ input; archive and every actual source array coordinate/index byte hash exact',group=group,expected_receipt_sha256=sh(D/f'floral-ap3-camellia-typed-{group}-dec29-receipt.json'),independent_receipt_sha256=sh(out/f'floral-ap3-camellia-typed-{group}-dec29-receipt.json'),independent_archive_sha256=actual['pack_sha256'],archive_bytes=actual['pack_bytes'],source_array_count=len(actual['source_arrays']),actor_count=len(actual['actors']),all_actual_array_hashes_exact=True,all_actual_actor_float64_and_faces_exact=True,actual_source_proof_sha256=actual['source_proof_sha256'])
 target=out/f'floral-ap3-camellia-independent-{group}-dec29-proof.json';assert not target.exists();target.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print('independent',group,sh(target),result,flush=True)
if __name__=='__main__':reconstruct(sys.argv[1],sys.argv[2])
