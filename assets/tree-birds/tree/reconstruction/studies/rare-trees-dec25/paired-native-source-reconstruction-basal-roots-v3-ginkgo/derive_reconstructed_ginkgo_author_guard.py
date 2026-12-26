#!/usr/bin/env python3
"""Preserve exact original G V5.1 native supervisor and caps; derive only
the current root-coordinated author binding to actual V3 source/cache/bark.
No Blender launch."""
import argparse,hashlib
from pathlib import Path
G_OLD="93d2de174cb758be182f2f371297b57d1189a1e76e1fa7ae0ae56470635791d8"
S_GUARD="91fe84d58bd52eefd2f5ff593d36ab7ae2807567be5e2e3adc9a8aec1ff0b6e1"
RUNTIME="/workspace/shared/magnolia-r10-f9645-f9671-native/runtime/blender-4.3.2-linux-x64/blender"
NATIVE="23fa8e83d8152f11246d7172819baa5a00e8e1e706dbc204cc85912db3f368c4"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--stock-guard",type=Path,required=True);p.add_argument("--source-paired-author-guard",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 if sha(a.stock_guard)!=G_OLD or sha(a.source_paired_author_guard)!=S_GUARD:raise RuntimeError("exact source guard inputs")
 old=a.stock_guard.read_text();base=old[:old.index("def main():")]
 for o,n in [('0dfe9af0f3e67643ecf15327fa5e14e7315f61d1a81afdcafe76a71b1918e2b4',NATIVE),('S=Path("/usr/bin/blender")','S=Path('+repr(RUNTIME)+')'),('cmd[0]=="/usr/bin/blender"','cmd[0]==str(S)')]:
  if base.count(o)!=1:raise RuntimeError("unique stock guard source anchor")
  base=base.replace(o,n)
 tail=a.source_paired_author_guard.read_text();tail=tail[tail.index('STAGE_SHA='):]
 pairs=[
 ('90be7489da8dcb5c5b2dd5763491ea86b28f24059553744da936e503ddde91bb','a190bd0ef238646f1b26edfe518d0b7eb5213d6ea7697ba1890d491ef0a506f9'),
 ('6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb','def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a'),
 ('608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240','392aaab5e268dcc068efab3384ef5916785edb138fff62f3fd72892baaec0756'),
 ('04c88419ed25c3d063aa9b8fa1b01dd0deba52bad0af1ad5c97a920a0bfcbeb9','856e2edfc74fcde780650de17bcbbe2f2ffb9724a73d0465fa2450dd5ba5e443'),
 ('b54e63198f4b21943db837cfee8efa762e951448f68c3281a08d4295f3073d72','e5b16c7e8995ecba83bd2da6f15a284a2e74a819e3f40e5e082384e8079f2009'),
 ('American-Sweetgum-Rooted-Reconstruction-v1.blend','Autumn-Gold-Ginkgo-Rooted-Reconstruction-v3.blend'),
 ('ROOT_GRANTED_SWEETGUM_RECONSTRUCTED_BASAL_ROOTS_V1_AUTHOR_ONLY','ROOT_GRANTED_GINKGO_RECONSTRUCTED_BASAL_ROOTS_V3_AUTHOR_ONLY'),
 ('anuxeve.sweetgum.rooted-reconstruction-v1.native-source-stage','anuxeve.ginkgo.rooted-reconstruction-v3.native-source-stage'),
 ('290461,308409,5865,49737,396','529990,572844,19092,82374,754'),('290461','529990'),('308409','572844'),('5864','19091'),('49737','82374'),
 ('native-source-reconstruction-basal-roots-v1','native-source-reconstruction-basal-roots-v3-ginkgo'),
 ('anuxeve.sweetgum.reconstructed-basal-roots-v1.native-author-guard','anuxeve.ginkgo.reconstructed-basal-roots-v3.native-author-guard'),
 ('Sweetgum-Reconstructed-Native-Author-Guard.json','Ginkgo-Reconstructed-Native-Author-Guard.json'),('Sweetgum exact','Ginkgo exact'),('"sweetgum"','"ginkgo"')]
 for o,n in pairs:
  if o not in tail:raise RuntimeError("actual pair source anchor missing "+o)
  tail=tail.replace(o,n)
 s=base+tail;compile(s,str(a.out),"exec")
 with a.out.open("x") as f:f.write(s)
 print(sha(a.out))
if __name__=="__main__":main()
