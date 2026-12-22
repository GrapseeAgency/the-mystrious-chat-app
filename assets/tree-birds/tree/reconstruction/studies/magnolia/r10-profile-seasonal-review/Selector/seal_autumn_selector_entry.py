"""Bind the compact autumn asset to the same guarded local renderer."""
import hashlib,json,sys
from pathlib import Path
p=Path(__file__).resolve().parent
r=json.loads((p/'f9825-autumn-transport.meshbin.receipt.json').read_bytes())
assert r['frame']==9825 and r['draws']==124 and r['triangles']==5879031 and r['actors']==29177
assert r['gzip_bytes']<=16000000 and r['decoded_bytes']<=27000000
s=(p/'seal_summer_preview.py').read_text()
for a,b in {
'12922073':str(r['gzip_bytes']),'18624672':str(r['decoded_bytes']),'18610676':str(r['gpu_bytes']),
'6447793':'5879031','34044':'29177','134':'124','263':str((r['gzip_bytes']+49151)//49152),'9721':'9825',
'1f02bce9e2e600ca9aa14791c4eae9bdc604092cbc868f4301ec2600d6eccf95':r['gzip_sha256'],
'6eb51d1745ffa7c0c9fe0c3b4f38465dd725421efb7bd83bb9bb5f9e90c49b9f':r['decoded_sha256'],
"['source_archive_sha256']=='682611e7b9a6d717dd1f9ecd6dccfdc6999f8bd0ea67d9e8cf9a48e8738b1165'":"['canonical_archive_sha256']=='ab3eea6da68bef15e0dde66340800b04938c87976405d41250892fde2ea30351'",
'Summer canopy':'Autumn canopy','29,570':'24,719','18_000_000':'22_000_000'
}.items():
 assert a in s,a
 if a in ('134','263'):
  import re;s=re.sub(r'(?<![A-Fa-f0-9])'+a+r'(?![A-Fa-f0-9])',b,s)
 else:s=s.replace(a,b)
exec(compile(s,'pinned-autumn-local-transport','exec'),{'__name__':'__main__','__file__':__file__})
