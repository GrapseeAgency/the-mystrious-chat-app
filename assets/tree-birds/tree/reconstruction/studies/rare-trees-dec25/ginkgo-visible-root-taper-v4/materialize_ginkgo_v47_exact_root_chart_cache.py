"""Pure source-only derived four chart arrays; no native use."""
import argparse,json
from pathlib import Path
from ginkgo_v47_recomputed_recessed_root_chart import regenerate,sha,need
PROOF='9c01abf390c1b4a6f2a7d4223dba879673bde8a72c0755e240652050f35fbd73'
def main():
 p=argparse.ArgumentParser()
 for n in ('cache','bark','stage','oldproof','oldchart','roundedproof','roundedchart','newproof','proof','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(not a.out.exists()and sha(a.proof)==PROOF,'fresh derived actual chart cache and exact verified V47 chart source')
 charts,receipt=regenerate(a.cache,a.bark,a.stage,a.oldproof,a.oldchart,a.roundedproof,a.roundedchart,a.newproof);need(receipt==json.loads(a.proof.read_text()),'actual physical source chart fully rederived');a.out.mkdir()
 for n,v in charts.items():
  f=a.out/n;v.astype('<f4',copy=False).tofile(f);need(sha(f)==receipt['actual_charts'][n]['new_v47_sha256'],'exact actual source derived chart cache '+n)
 print([(n,sha(a.out/n))for n in sorted(charts)])
if __name__=='__main__':main()
