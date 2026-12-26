#!/usr/bin/env python3
"""Exact per-date sparse source representation. Previous 53MiB union CSV
remains private, never published. Restore each full source key from exact
actual stock parent and per-date changed rows, not geometry simplification."""
from pathlib import Path
import json,hashlib,struct,mmap
import numpy as np
Q=Path(__file__).resolve().parent;D=Q.parent;B=D.parent
def H(p):
 with p.open('rb') as h:return hashlib.file_digest(h,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
p=D/'src/ACTUAL-C311-LOCAL-WOOD-BARK-FASCICLE-FIXTURES.json';assert H(p)=='1df0e865edd8034a815430b2407a84a1b6f1c05790feb55bea35c2664ce0e612';r=json.loads(p.read_text());n=r['actualOriginalWoodSourceRows'];idx=np.asarray(r['actualChangedWoodSourceRows'],int);dates=r['actualOriginalSourceDates'];v=D/'src'/r['actualSparseWoodCSV'];assert H(v)==r['actualSparseWoodCSVSHA256'];t=np.loadtxt(v,dtype='<f4',delimiter=',',ndmin=2).reshape(len(dates),len(idx),3);assert F(t)==r['actualSparseWoodCoordinatesSHA256']
raw=next((B/'revision-c3-10-1-l-2-exact-l2-material-retained-root-crest/sanitized-v1').glob('*.blend'));assert H(raw)==r['actualCurrentExactNativeRawSHA256'];want={h:int(k) for k,h in r['actualOldWoodSourceHashes'].items()};old={}
with raw.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
 i=12
 while i+24<=len(m):
  c,z,ptr,sd,nr=struct.unpack_from('<4sIQii',m,i);a=i+24;b=a+z;assert b<=len(m)
  if c==b'DATA' and z==n*12:
   f=want.get(hashlib.sha256(m[a:b]).hexdigest())
   if f is not None:old[f]=np.frombuffer(m[a:b],dtype='<f4').reshape(n,3).copy()
  if c==b'ENDB':assert b==len(m);break
  i=b
assert sorted(old)==dates
rows=[];proof={}
for j,f in enumerate(dates):
 x=old[f];loc=np.any(t[j]!=x[idx],axis=1);ii=idx[loc];vv=t[j,loc];y=x.copy();y[ii]=vv;assert F(y)==r['actualNewWoodSourceHashes'][str(f)];rows.append(np.column_stack((np.full(len(ii),f),ii,vv)));proof[str(f)]={'actualChangedOriginalSourceVertexCount':len(ii),'actualExactSparseOriginalIndicesSHA256':hashlib.sha256(np.asarray(ii,dtype='<i4').tobytes()).hexdigest(),'actualExactSparseCurrentCoordinatesSHA256':F(vv),'actualFullOldSourceSHA256':F(x),'actualFullNewSourceSHA256':F(y)}
rows=np.concatenate(rows);csv=D/'src/PRIMARY-EXACT-PER-DATE-WOOD-ROWS.csv'
# The previous pure representation wrote exact round-trippable decimal float32;
# its first verifier incorrectly compared f64 textual representation to
# promoted f32. Preserve same exact CSV bytes, verify indices and IEEE f32.
v=np.loadtxt(csv,dtype='f8',delimiter=',',ndmin=2);assert np.array_equal(v[:,:2].astype('i8'),rows[:,:2].astype('i8')) and np.array_equal(v[:,2:].astype('<f4'),rows[:,2:].astype('<f4'))
for f in dates:
 z=v[v[:,0]==f];ii=z[:,1].astype(int);y=old[f].copy();y[ii]=z[:,2:].astype('<f4');assert F(y)==r['actualNewWoodSourceHashes'][str(f)]
summary={k:v for k,v in r.items() if k not in ('actualChangedWoodSourceRows','actualChangedBarkNativeRows','actualSparseWoodCSV','actualSparseWoodCSVSHA256','actualSparseWoodCoordinatesSHA256')}
summary.update({'kind':'Exact current stock native source per-date changed original rows, same historical primary cambium geometry/bark/mature fascicles. Previous union CSV kept local privately, no geometry simplification.','actualPriorFullLocalExactFixtureManifestSHA256':H(p),'actualPriorLocalUnionSourceCSVLocalOnlySHA256':r['actualSparseWoodCSVSHA256'],'actualPerDateSparseSourceCSV':csv.name,'actualPerDateSparseSourceCSVSHA256':H(csv),'actualPerDateSparseSourceCSVBytes':csv.stat().st_size,'actualPerDateOriginalSourceRowChanges':proof,'actualUniqueChangedWoodSourceRows':len(idx),'actualChangedBarkNativeRowsCount':len(r['actualChangedBarkNativeRows']),'actualChangedBarkNativeIndicesSHA256':hashlib.sha256(np.asarray(r['actualChangedBarkNativeRows'],dtype='<i4').tobytes()).hexdigest()})
f=D/'src/ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json'
with f.open('x') as h:json.dump(summary,h,indent=2,sort_keys=True);h.write('\n')
print('OUTPUT',H(f),len(rows),csv.stat().st_size,flush=True)
