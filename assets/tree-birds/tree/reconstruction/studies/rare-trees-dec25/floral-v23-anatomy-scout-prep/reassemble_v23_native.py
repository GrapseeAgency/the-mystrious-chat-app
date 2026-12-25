"""Reconstruct exact downloaded ordered native source parts only, with full decode
verification. No native executable, no network, no modification of raw parts.
"""
import argparse,hashlib,json,re
from pathlib import Path
import zstandard as z
PART=6*1024**2;FILE=96*1024**2;RAW=256*1024**2
NAMES={'camellia-japonica':'Camellia-Japonica-Winter-Rose-v2.3-Root-Ribs.blend','rhododendron-arboreum':'Rhododendron-Arboreum-Crimson-Corymb-v2.3-Root-Ribs.blend'}
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,m):
 if not x:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--parts-dir',type=Path,required=True);p.add_argument('--parts-manifest-sha',required=True);p.add_argument('--clean-sha',required=True);p.add_argument('--output-dir',type=Path,required=True);a=p.parse_args()
 need(all(re.fullmatch('[a-f0-9]{64}',x) for x in (a.parts_manifest_sha,a.clean_sha)) and a.parts_dir.is_dir() and a.output_dir.parent.is_dir() and not a.output_dir.exists(),'exact input pins and fresh output required')
 mp=a.parts_dir/'scene-parts.manifest.json';need(mp.is_file() and not mp.is_symlink() and sha(mp)==a.parts_manifest_sha,'downloaded manifest hash differed');m=json.loads(mp.read_bytes());name=NAMES[m['species']]
 need(name==m['file'] and m['sha256']==a.clean_sha and m['local_reassembly_sha256']==a.clean_sha and 1000<m['size_bytes']<FILE and 0<m['reassembled_decoded_bytes']<=RAW and m['reassembled_decode_matches_exact_clean_derivative'] is True,'clean source manifest incorrect')
 rows=m['parts'];need(1<=len(rows)<=FILE//PART and [x['file'] for x in rows]==[name+'.part-%03d'%i for i in range(1,len(rows)+1)] and sum(x['size_bytes'] for x in rows)==m['size_bytes'],'ordered exact part table incorrect')
 for r in rows:
  q=a.parts_dir/r['file'];need(q.is_file() and not q.is_symlink() and 0<r['size_bytes']<=PART and q.stat().st_size==r['size_bytes'] and sha(q)==r['sha256'],'downloaded native part readback mismatch')
 need(set(x.name for x in a.parts_dir.iterdir())=={'scene-parts.manifest.json',*[r['file'] for r in rows]},'unexpected part directory entries')
 a.output_dir.mkdir(mode=0o700);out=a.output_dir/name
 with out.open('xb') as f:
  for r in rows:f.write((a.parts_dir/r['file']).read_bytes())
 need(out.stat().st_size==m['size_bytes'] and sha(out)==a.clean_sha,'remote-part master concatenation mismatch')
 h=hashlib.sha256();n=0
 with out.open('rb') as f,z.ZstdDecompressor().stream_reader(f) as r:
  while True:
   b=r.read(1024*1024)
   if not b:break
   n+=len(b);need(n<=RAW,'decoded source data cap');h.update(b)
 need(n==m['reassembled_decoded_bytes'] and h.hexdigest()==m['reassembled_decoded_sha256'],'remote-part master decoded equality mismatch')
 receipt=dict(species=m['species'],parts_manifest_sha256=a.parts_manifest_sha,whole_clean_file=name,whole_clean_sha256=a.clean_sha,whole_clean_bytes=out.stat().st_size,decoded_bytes=n,decoded_sha256=h.hexdigest(),parts_count=len(rows),scope='Exact ordered downloaded native source parts reconstructed and decoded readback; independent native reopen not executed.')
 (a.output_dir/'reassembly-readback-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
if __name__=='__main__':main()
