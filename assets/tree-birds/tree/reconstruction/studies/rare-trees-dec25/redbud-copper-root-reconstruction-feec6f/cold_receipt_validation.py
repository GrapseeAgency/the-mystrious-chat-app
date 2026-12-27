"""Validate a fresh cold-rebuild source receipt without pretending that
native compressed bytes, process addresses, or timing are historical bytes.
Entire immutable semantic receipt compared except named custody/time keys;
current actual native, stock, raw, and cache contents separately hash-bound.
No file mutation, renderer, connector, or network.
"""
import json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={
 'redbud-leaf':('REDBUD-LEAF-FIELD-REPLAY.json','48a9dc3915f1d7efe5fad6018985856ae68c64870d6eeb72fe15c059e2f267fa',
 {'actualFreshNativeSHA256','actualCurrentNativeStockSHA256','actualDecodedLocalNativeRawSHA256','actualDecodedLocalNativeRawBytes','wallSeconds'}),
 'copper-leaf':('COPPER-DETACHED-FIELD-REPLAY.json','cf4090072e5dbd50532954c7c8f343147b595188b96529996ad26f694eb0385b',
 {'actualFreshNativeSHA256','actualFreshNativeAuthorSHA256','actualFreshNativeStockSHA256','actualDecodedLocalNativeRawSHA256','actualDecodedLocalNativeRawBytes','wallSeconds'}),
 'adaptive':('REDBUD-NEW-PRIMARY-ADAPTIVE-MATERIAL-SOURCE.json','7c4a35481777b245fd5aa61c7b1f89e01ddb1adf80a1bcbb4067f08a4207888b',
 {'actualFreshNativeLeafSourceReplaySHA256','wallSeconds'})}
def H(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def J(p):return json.loads(Path(p).read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def same(kind,receipt):
 n,h,volatile=PINS[kind];q=HERE/n;need(H(q)==h,'immutable reference proof '+kind)
 a=J(receipt);b=J(q)
 need(set(a)==set(b),'new receipt schema differs '+kind)
 for k,v in b.items():
  if k not in volatile:need(a[k]==v,'immutable source predicate mismatch '+kind+':'+k)
 return a
def leaf(kind,receipt,raw=None,master=None,stock=None,author=None):
 need(kind in ('redbud-leaf','copper-leaf'),'exact receipt kind')
 q=Path(receipt);a=same(kind,q)
 raw=Path(raw) if raw else q.parent/'private-current-reconstructed-native.raw.blend'
 need(raw.is_file() and not raw.is_symlink() and H(raw)==a['actualDecodedLocalNativeRawSHA256'] and raw.stat().st_size==a['actualDecodedLocalNativeRawBytes'] and raw.stat().st_size<=512*1024*1024,'fresh actual decoded native raw custody')
 with raw.open('rb') as f:need(f.read(12)==b'BLENDER-v403','official native SDNA format')
 if master is not None:need(H(master)==a['actualFreshNativeSHA256'],'fresh actual master custody')
 sk='actualCurrentNativeStockSHA256' if kind=='redbud-leaf' else 'actualFreshNativeStockSHA256'
 if stock is not None:
  s=J(stock);need(H(stock)==a[sk] and s['actualNativeLoaded'] and not s['nativeRendered'] and s['sourceUnchanged'] and s['actualSceneSHA256']==a['actualFreshNativeSHA256'] and s['stage']=='root-refined','fresh actual independent root stock custody')
 if author is not None:need(kind=='copper-leaf' and H(author)==a['actualFreshNativeAuthorSHA256'] and J(author)['nativeSceneSHA256']==a['actualFreshNativeSHA256'],'fresh copper actual native author custody')
 tab=a['actualLocalNumericTables' if kind=='redbud-leaf' else 'actualAllFieldFixtures']
 for g,v in tab.items():
  p=q.parent/v['actualFixtureSourcePath'];need(p.resolve().parent==q.parent.resolve()/'field-fixtures' and p.is_file() and not p.is_symlink() and p.stat().st_size==v['actualFixtureSourceBytes'] and H(p)==v['actualFixtureSourceSHA256'],'fresh exact numeric field fixture '+g)
 return a
def adaptive(receipt,replay):
 a=same('adaptive',receipt);need(a['actualFreshNativeLeafSourceReplaySHA256']==H(replay),'actual adaptive source current leaf replay link');leaf('redbud-leaf',replay)
 q=Path(receipt).parent
 for n,k in (('NEW-JUVENILE-ADAPTIVE-MATERIAL-KEYS.csv','actualRelativeCSV_SHA256'),('NEW-JUVENILE-PRIMARY-DETACHED-FIELDS.csv','actualNewFieldCSV_SHA256')):
  p=q/n;need(p.is_file() and not p.is_symlink() and H(p)==a[k],'actual adaptive full exact CSV '+n)
 return a
