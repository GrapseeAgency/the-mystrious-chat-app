#!/usr/bin/env python3
"""Derive independent G V3 static/lifecycle stock from exact earlier G V5.1
stock and proved paired static-source procedure. No bpy or launch."""
import argparse,hashlib
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--stock",type=Path,required=True);p.add_argument("--paired-new-stock",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 if sha(a.stock)!="ef75a99357d8b895aa9d723b11d6b46a2f94684f5d8008d71a888cb70149788c" or sha(a.paired_new_stock)!="9486d5cb84b4efad76a93200bf9799bf91269695d14eb63b2a6ac74726d3ae06":raise RuntimeError("exact native stock source inputs")
 old=a.stock.read_text();s=old[:old.index("def main():")]
 for o,n in [("Autumn-Gold-Ginkgo-Cambial-Crown-v5.1.blend","Autumn-Gold-Ginkgo-Rooted-Reconstruction-v3.blend"),("Autumn Gold Ginkgo | Cambial Crown V5.1","Autumn Gold Ginkgo | Rooted Reconstruction V3"),("529964","529990"),('note["edition"]=="native-v5.1"','note["edition"]=="native-source-reconstruction-basal-roots-v3-ginkgo"'),("572794","572844"),("1102756","1102832")]:
  if s.count(o)!=1:raise RuntimeError("unique original G stock anchor "+o)
  s=s.replace(o,n)
 tail=a.paired_new_stock.read_text();tail=tail[tail.index('CACHE_SHA='):]
 for o,n in [("6fd14674c54216f47101f4df4838010f16abbfa81db5b733e71275784d241ceb","def3f09abc1a1358c6ea6cb9e690f29174df01df7db9214a0a8b7b97cd4f941a"),("608278db77b4e19b77473f2577f994232822e31ecf044a4c2229ae3256fa7240","392aaab5e268dcc068efab3384ef5916785edb138fff62f3fd72892baaec0756"),("290461","529990"),("308409","572844"),("598868","1102832"),("native-source-reconstruction-basal-roots-v1","native-source-reconstruction-basal-roots-v3-ginkgo")]:
  if o not in tail:raise RuntimeError("actual pair stock source anchor "+o)
  tail=tail.replace(o,n)
 s+=tail;compile(s,str(a.out),"exec")
 with a.out.open("x") as f:f.write(s)
 print(sha(a.out))
if __name__=="__main__":main()
