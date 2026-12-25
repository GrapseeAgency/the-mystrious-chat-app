#!/usr/bin/env python3
"""Reversible Git transport of exact one-file stock Blender native C1.
Parts are raw byte ranges, never a render or separate native scene. Only the
reconstructed single .blend is an editable stock Blender file.
"""
import argparse,hashlib,json,struct
from pathlib import Path
import zstandard as z
D=Path(__file__).resolve().parents[1];N='Rising-Sun-Redbud-Cambial-Continuity-C1';BASE=N+'.portable.blend';P=D/'compressed-portable-v1';S=P/'parts-v1';R=P/(N+'.split-receipt.json')
COMPACT='5210907fd7784192a04bab2b36f44ae6bca265a1876a5784519144ac9424f457';CB=27670580
RAW='62f4cbc8f00805ea89b76c47abe2eb32f28bd8771044c4fc8838695ef7d1a4d1';RB=58970722;ORIGINAL='0b5ea84244cbde7dfb7d3df9411b4625e4d8e93fe06ad9a39261ea1b243632e4'
PACK='b7b24eaabaadbb28b39abfc3a5d74d71dff60994448dd58a42aac5a888081e9d';META='c5e3e3665c812624fdd359e2fc6c888112d1e90265557b4a064e7251efeb6eb2';PART=6*1024**2;SRC='e7ff0485096240f97cb6ebb43f7086828335ab4447d87d9378554a99eb5fbbd5'
ZMAGIC=b'\x28\xb5\x2f\xfd';SKIP=0x184D2A5E;SEEK=0x8F92EAB1

def need(b,m):
 if not b:raise RuntimeError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):
 need(p.is_file() and not p.is_symlink(),'regular exact file required');return p.read_bytes()
def decoded(b):
 # Exact stock single data frame + standard 25-byte seekable native table.
 need(len(b)==CB and sha(b)==COMPACT and b.startswith(ZMAGIC),'wrong compact bytes')
 n,flags,magic=struct.unpack_from('<IBI',b,len(b)-9);skip,size,cb,rb=struct.unpack_from('<IIII',b,len(b)-25)
 need((n,flags,magic,skip,size,cb,rb)==(1,0,SEEK,SKIP,17,CB-25,RB),'exact Blender seek table mismatch')
 raw=z.ZstdDecompressor().decompress(b[:cb],max_output_size=RB,allow_extra_data=False);need(len(raw)==RB and sha(raw)==RAW and raw.startswith(b'BLENDER-v403'),'exact decoded neutral hash mismatch')
 return raw

def verified_parts():
 need(S.is_dir() and not S.is_symlink(),'ordered parts folder')
 names=[BASE+f'.part{i:02d}' for i in range(1,(CB+PART-1)//PART+1)];need(sorted(q.name for q in S.iterdir())==names,'exact part names only')
 rows=[];blocks=[];off=0
 for i,n in enumerate(names,1):
  b=read(S/n);size=min(PART,CB-off);need(len(b)==size and 0<size<=PART,'exact part size')
  rows.append({'name':n,'order':i,'offset':off,'bytes':size,'sha256':sha(b)});off+=size;blocks.append(b)
 joined=b''.join(blocks);need(off==CB and sha(joined)==COMPACT,'exact complete byte reassembly failed');raw=decoded(joined)
 return joined,raw,rows

def main():
 p=argparse.ArgumentParser();p.add_argument('operation',choices=('split','verify','reconstruct'));p.add_argument('--output',type=Path);a=p.parse_args()
 need(D.name=='revision-c1-cambial' and D.parent.name=='rising-sun-redbud' and z.__version__=='0.25.0','exact stock source/codec')
 need(sha(read(D/'SOURCE-CHECKPOINT-C1.json'))==SRC and sha(read(P/(N+'.compression-only.json')))==PACK and sha(read(D/'sanitized-v1'/(N+'.metadata-only.json')))==META,'source receipts changed')
 if a.operation=='split':
  need(a.output is None and S.is_dir() and not S.is_symlink() and not any(S.iterdir()) and not R.exists() and not R.is_symlink(),'fresh split only')
  compact=read(P/BASE);raw=read(D/'sanitized-v1'/BASE);orig=read(D/'deliver'/(N+'.blend'));need(len(compact)==CB and sha(compact)==COMPACT and len(raw)==RB and sha(raw)==RAW and len(orig)==31159187 and sha(orig)==ORIGINAL,'exact current original and neutral inputs')
  need(decoded(compact)==raw,'decoded compact must be byte-identical to full neutral file')
  for i,k in enumerate(range(0,CB,PART),1):
   with (S/(BASE+f'.part{i:02d}')).open('xb') as f:f.write(compact[k:k+PART])
  b,r,rows=verified_parts();need(b==compact and r==raw,'complete raw-byte reassembly and decoded equality')
  need(sha(read(P/BASE))==COMPACT and sha(read(D/'sanitized-v1'/BASE))==RAW and sha(read(D/'deliver'/(N+'.blend')))==ORIGINAL,'prior sources changed')
  rec={'format':'ordered raw byte parts of one stock Blender-native seekable ZSTD file; parts themselves are NOT editable scenes','sourceManifestSHA256':SRC,'compressionOnlyReceiptSHA256':PACK,'metadataOnlyReceiptSHA256':META,'originalPrivateNativeSHA256':ORIGINAL,'canonicalCompactSHA256':COMPACT,'canonicalCompactBytes':CB,'neutralDecodedSHA256':RAW,'neutralDecodedBytes':RB,'maximumPartBytes':PART,'parts':rows,'fullPackedByteReassemblyEqualsExactExistingCompact':True,'fullNativeDecodedByteEqualityToExistingNeutralRaw':True,'nativeReopenAlreadyVerifiedSeparately':True,'originalCompactNeutralRawAndPrivateMasterPreserved':True,'noFullBlendPublicationClaim':True}
  with R.open('x') as f:json.dump(rec,f,sort_keys=True,indent=2);f.write('\n')
 else:
  b,r,rows=verified_parts();rec=json.loads(read(R));need(rec['parts']==rows and rec['canonicalCompactSHA256']==COMPACT and rec['neutralDecodedSHA256']==RAW and rec['canonicalCompactBytes']==CB and rec['neutralDecodedBytes']==RB and rec['sourceManifestSHA256']==SRC and rec['compressionOnlyReceiptSHA256']==PACK and rec['metadataOnlyReceiptSHA256']==META and rec['fullNativeDecodedByteEqualityToExistingNeutralRaw'] is True,'split receipt mismatch')
  if a.operation=='reconstruct':
   q=a.output;need(q and q.is_absolute() and q.name==BASE and q.parent.is_dir() and not q.parent.is_symlink() and not q.exists() and not q.is_symlink() and q.parent.resolve()!=P.resolve() and q.parent.resolve()!=S.resolve(),'fresh isolated reconstruction location only')
   with q.open('xb') as f:f.write(b)
   need(read(q)==b and decoded(read(q))==r,'reconstructed stock file byte and decoded identity')
  else:need(a.output is None,'verify read-only')
 print(json.dumps(rec,sort_keys=True))
if __name__=='__main__':main()
