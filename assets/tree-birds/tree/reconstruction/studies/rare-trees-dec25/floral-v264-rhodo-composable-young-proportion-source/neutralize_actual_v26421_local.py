"""Future root exact V2642 local neutral source custody; known UI-only
preservation, no native launch or binary transfer, original untouched."""
import argparse,json,shutil
from pathlib import Path
import zstandard as z
from v26421_exact_actual_local_custody import SPEC,ORIG,AR,GR,CLEAN,NAME,GUARD as GPIN,need,sha,author as actual_author,neutral as actual_neutral,stream,factory_value,PATHLIKE
from neutralize_actual_v26411_local import raw,locate,digest
def main():
 p=argparse.ArgumentParser();p.add_argument('--species',choices=[SPEC],required=True)
 for n in ('input','sha256','author-receipt-sha256','author-guard-sha256','output-dir'):p.add_argument('--'+n,required=True)
 a=p.parse_args();src=Path(a.input).absolute();out=Path(a.output_dir).absolute();need(src==ORIG and out==CLEAN.parent and not out.exists()and not out.is_symlink(),'exact actual new native source and fresh local neutral destination only');r,g=actual_author(a.sha256,a.author_receipt_sha256,a.author_guard_sha256);before=raw(src);need(before[:12]==b'BLENDER-v403','actual local raw Blender format differs');expected=factory_value()
 if not any(x in before for x in PATHLIKE):
  kind='Already neutral actual source, exact byte-identical local derivative';after=before;off=None;n=0
 else:
  need(before.count(b'/workspace/')==1 and before.count(expected)==1 and not any(x in before for x in PATHLIKE[1:]),'actual original source has unexpected local path; hold')
  off=locate(before,expected);n=len(expected);after=before[:off]+b'\0'*n+before[off+n:];need(len(before)==len(after)and before[:off]==after[:off]and before[off+n:]==after[off+n:]and not any(x in after for x in PATHLIKE),'actual original native data differs beyond exact UI field');kind='Only exact known factory UI FileSelectParams.dir neutralized'
 out.mkdir(mode=0o700);target=out/NAME
 if n:
  with target.open('xb')as f:f.write(z.ZstdCompressor(level=5,write_content_size=True,write_checksum=True).compress(after))
 else:
  with src.open('rb')as f,target.open('xb')as w:shutil.copyfileobj(f,w,1024*1024)
 back=raw(target);need(back==after and sha(src)==a.sha256,'actual derivative decode differs or original changed');rec=dict(species=SPEC,operation=kind,source_file=NAME,source_bytes=src.stat().st_size,source_sha256=a.sha256,source_raw_bytes=len(before),source_raw_sha256=digest(before),derivative_file=NAME,derivative_bytes=target.stat().st_size,derivative_sha256=sha(target),derivative_raw_bytes=len(back),derivative_raw_sha256=digest(back),sdna_structure='FileSelectParams'if n else None,sdna_field='char dir[1090]'if n else None,field_offset=96 if n else None,field_size=1090 if n else None,absolute_raw_offset=off,cleared_value_bytes=n,raw_equal_outside_exact_value=True,original_retained=True,private_path_scan_clear=True,native_reopen_pending=True,scope='Actual local complete all319 original old-clock source derivative exact known UI only; no native reopen, optical, dense clock or remote transfer.',local_only=True,remote_readback_verified=False,original_author_receipt_sha256=a.author_receipt_sha256,original_author_guard_receipt_sha256=a.author_guard_sha256,native_source_guard_sha256=GPIN)
 mr=out/'metadata-neutralization-receipt.json';mr.write_text(json.dumps(rec,indent=2)+'\n');m,r,g=actual_neutral(a.sha256,a.author_receipt_sha256,a.author_guard_sha256,rec['derivative_sha256'],sha(mr));proof=stream(m);print('SEALED_NEUTRAL_METADATA_SOURCE '+json.dumps(rec));print('LOCAL_INDEPENDENT_DECODE_EQUALITY '+json.dumps(proof))
if __name__=='__main__':main()
