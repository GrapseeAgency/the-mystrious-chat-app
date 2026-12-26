#!/usr/bin/env python3
"""Independent G V3 native static/lifecycle scope binding, original
G V5.1 reopen guard caps retained via exact V3 author supervisor.
No native launch."""
import argparse,hashlib
from pathlib import Path
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("--ginkgo-author-guard",type=Path,required=True);p.add_argument("--paired-stock-guard",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 if sha(a.ginkgo_author_guard)!="7f5e32fe785f6f3abb43cd9b1e931ed2e53a617c4240affd2a6d6950423c500f" or sha(a.paired_stock_guard)!="a0315813fd37241e6fa1284ef6fc742ee6897c3046d3284a4b838fdec6b3d960":raise RuntimeError("exact bound guard input")
 s=a.ginkgo_author_guard.read_text();s=s[:s.index("def main():")]
 t=a.paired_stock_guard.read_text();t=t[t.index("STOCK_SOURCE_SHA="):]
 for o,n in [
 ("9486d5cb84b4efad76a93200bf9799bf91269695d14eb63b2a6ac74726d3ae06","9ed7a8e7e642e8a83839f3c51eb932edd164de0c8c1afbbb3cbcf9e6c215e4bb"),
 ("native_reconstructed_sweetgum_stock.py","native_reconstructed_ginkgo_stock.py"),
 ("ROOT_GRANTED_SWEETGUM_RECONSTRUCTED_BASAL_ROOTS_V1_INDEPENDENT_STOCK_ONLY","ROOT_GRANTED_GINKGO_RECONSTRUCTED_BASAL_ROOTS_V3_INDEPENDENT_STOCK_ONLY"),
 ("native-source-reconstruction-basal-roots-v1","native-source-reconstruction-basal-roots-v3-ginkgo"),
 ("anuxeve.sweetgum.reconstructed-basal-roots-v1.native-author-guard","anuxeve.ginkgo.reconstructed-basal-roots-v3.native-author-guard"),
 ("anuxeve.sweetgum.reconstructed-basal-roots-v1.native-stock-guard","anuxeve.ginkgo.reconstructed-basal-roots-v3.native-stock-guard"),
 ("552,566,585","552,572,585"),("290461","529990"),("598868","1102832"),
 ("Sweetgum-Reconstructed-Native-","Ginkgo-Reconstructed-Native-"),('"sweetgum"','"ginkgo"')]:
  if o not in t:raise RuntimeError("actual paired stock guard source anchor "+o)
  t=t.replace(o,n)
 s+=t;compile(s,str(a.out),"exec")
 with a.out.open("x") as f:f.write(s)
 print(sha(a.out))
if __name__=="__main__":main()
