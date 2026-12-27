#!/usr/bin/env python3
"""Stage only exact readable source roster from a checked-out immutable
GitHub revision into a new independent root. No native assets, no raw,
no cache, no download, no workflow actions. Run plan-only from stage."""
import argparse,hashlib,json,shutil
from pathlib import Path
ROSTER='redbud-copper-root-reconstruction-feec6f/COLD-SPECIES-RECIPE-SOURCE-ROSTER-V4.json'
PIN='dccf16b1481406b28aedeb7967206890762bbef2662abe28cd55724755df0684'
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 p=argparse.ArgumentParser();p.add_argument('--checkout-rare-tree-root',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 src=a.checkout_rare_tree_root.resolve();out=a.out.resolve();need(src.is_dir() and not out.exists() and src!=out and not out.is_relative_to(src),'separate fresh source-only stage outside source checkout')
 manifest=src/ROSTER;need(manifest.is_file() and not manifest.is_symlink() and H(manifest)==PIN,'exact cold roster')
 x=json.loads(manifest.read_text());paths=set()
 for r in x['members']:
  rel=Path(r['path']);need(not rel.is_absolute() and '..' not in rel.parts and rel not in paths,'exact safe path');paths.add(rel)
  q=src/rel;need(q.resolve().is_relative_to(src) and q.is_file() and not q.is_symlink() and q.stat().st_size==r['bytes'] and H(q)==r['sha256'],'missing/mismatched checkout source '+str(rel));q.read_text(encoding='utf-8')
 out.mkdir(mode=0o700)
 for r in x['members']:
  rel=Path(r['path']);q=out/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src/rel,q);need(H(q)==r['sha256'],'staged source readback '+str(rel))
 q=out/ROSTER;shutil.copyfile(manifest,q);need(H(q)==PIN,'exact staged roster')
 present={p.relative_to(out) for p in out.rglob('*') if p.is_file()};need(present==paths|{Path(ROSTER)},'source-only exact roster, no native/raw/cache')
 receipt={'kind':'Fresh source-only independent checkout staging, no native or optical claim','source_roster_sha256':PIN,'exact_readable_members':len(paths),'exact_readable_bytes':x['total_readable_source_bytes'],'extra_native_cache_or_raw_files':0,'native_started':False}
 print(json.dumps(receipt,sort_keys=True,indent=2))
if __name__=='__main__':main()
