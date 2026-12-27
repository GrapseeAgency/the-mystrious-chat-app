#!/usr/bin/env python3
"""Light read-only pure comparison on actual current saved pre-V10 bark
parent. Extract only exact mature position/axis blocks by stock byte hashes.
No geometry author, no shape-date scan, no Blender; this is independent
prior-parent provenance context, not a substitute for actual V10 diagnostic.
"""
import argparse,hashlib,json,mmap,os,struct,sys,tempfile,time,collections
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
from recompute_reconstructed_redbud_leaf_transfer import unpack
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 t=time.monotonic();p=argparse.ArgumentParser()
 for n in ('root','master','stock','out'):p.add_argument('--'+n,type=Path,required=True)
 a=p.parse_args();need(np.__version__=='1.24.3' and a.out.is_dir() and not any(a.out.iterdir()) and H(a.master)=='d3217ad69e63b518bd982677120245dc3b717d0bae446c86ba2dbc8dab0a79b5' and H(a.stock)=='67727814670c1d0477a54ae18ad6d73fd7905d9f2fefe064eac32417de011fb5','actual exact original saved bark parent and fresh pure output')
 st=J(a.stock);need(st['actualNativeLoaded'] and st['sourceUnchanged'] and st['actualSceneSHA256']==H(a.master) and st['stage']=='species-bark-finish','actual exact independently reopened current parent')
 need(H(HERE/'recompute_reconstructed_redbud_leaf_transfer.py')=='d1c0397bba9c95f3b85aaf11e32573fed17039010772fea784267cee178bc3b0','exact existing authorized source-only native compressed decoder')
 n=st['wood']['vertices'];need(n==99506,'actual original geometry source rows');wanted={st['wood']['coordinates']['282']:'mature',st['actualMatureLocalAxisSHA256']:'axis'};out={}
 with tempfile.TemporaryDirectory(prefix='prior-raw-exact-',dir=a.out) as folder:
  raw=Path(folder)/'prior-native.raw.blend';rh,rs=unpack(a.master,raw)
  with raw.open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as m:
   need(m[:12]==b'BLENDER-v403','actual exact source raw header');i=12
   while i+24<=len(m):
    tag,l,ptr,sd,nr=struct.unpack_from('<4sIQii',m,i);j=i+24;k=j+l;need(k<=len(m),'actual complete raw block')
    if tag==b'DATA' and l==n*12:
     h=hashlib.sha256(m[j:k]).hexdigest()
     if h in wanted:
      q=np.frombuffer(m[j:k],dtype='<f4').reshape(n,3).copy();key=wanted[h]
      if key in out:need(np.array_equal(out[key],q),'actual repeated exact source block')
      out[key]=q
    if tag==b'ENDB':need(k==len(m),'actual raw source closure');break
    i=k
 need(set(out)=={'mature','axis'} and F(out['mature'])==st['wood']['coordinates']['282'] and F(out['axis'])==st['actualMatureLocalAxisSHA256'],'actual exact two stock native stored arrays')
 src=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src';need(H(src/'cambial_wood.py')=='78ee28a7f3f4419933693d9e919f396cf5277a9d5473ec297ee340f162684b38' and H(src/'bark_axis_texture.py')=='d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9','actual exact same source canonical axis modules')
 sys.path.insert(0,str(src));import cambial_wood as cw;import bark_axis_texture as bt
 _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);need(len(meta)==n,'actual source owner topology exact')
 pure,w=bt.bark_axis_coordinates(tree,L,out['mature']);native=out['axis'];bad=native.view('<u4')!=pure.view('<u4');rows=np.any(bad,axis=1);diff=np.abs(native.astype(float)-pure.astype(float));owner=collections.Counter(meta[int(i)][0] for i in np.flatnonzero(rows));samples=[{'vertex':int(i),'owner':meta[int(i)][0],'native':native[i].tolist(),'pure':pure[i].tolist()} for i in np.flatnonzero(rows)[:24]]
 rec={'kind':'Actual saved prior bark parent exact native array vs official pure source axis comparison; contextual runtime numerical provenance only, does not replace actual V10 failed-stage diagnostic','actualOriginalParentMasterSHA256':H(a.master),'actualOriginalStockSHA256':H(a.stock),'actualOriginalDecodedRawSHA256':rh,'actualOriginalDecodedRawBytes':rs,'actualNativeMaturePositionSHA256':F(out['mature']),'actualSavedNativeAxisSHA256':F(native),'actualIndependentPureAxisSHA256':F(pure),'actualNativeAndPureAxisExact':F(native)==F(pure),'actualDifferentBitComponents':int(bad.sum()),'actualDifferentNumericComponents':int(np.count_nonzero(native!=pure)),'actualDifferentAxisRows':int(rows.sum()),'actualMaximumAbsoluteDifferenceM':float(diff.max(initial=0.)),'actualMismatchOwnerCounts':dict(sorted(owner.items())),'actualFirst24MismatchWitnesses':samples,'actualPureSocketWitnessCount':len(w),'actualPureNumPy':np.__version__,'actualPureBLASThreads':os.environ.get('OPENBLAS_NUM_THREADS'),'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 q=a.out/'ACTUAL-REDBUD-PRIOR-SAVED-NATIVE-AXIS-PURE-COMPARISON.json';q.write_text(json.dumps(rec,sort_keys=True,indent=2)+'\n');print(H(q),rec['actualNativeAndPureAxisExact'],rec['actualDifferentBitComponents'],rec['actualMaximumAbsoluteDifferenceM'],flush=True)
if __name__=='__main__':main()
