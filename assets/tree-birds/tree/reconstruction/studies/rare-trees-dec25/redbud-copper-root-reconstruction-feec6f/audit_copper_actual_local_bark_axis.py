#!/usr/bin/env python3
"""Pure reproducible material coordinate audit, actual native raw shape block.
No native execution. Four-sector source geometry (new exact pure candidate)
is generated over the actual independently stock-reopened root-refined
parent; verify complete axes and shared collar field before material author.
"""
import argparse,hashlib,importlib.util,json,mmap,struct,sys,time,types
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def need(c,m):
 if not c:raise RuntimeError(m)
def J(p):return json.loads(p.read_text())
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 need(not a.out.exists(),'fresh pure source report only')
 C=a.root/'copper-beech';stock=C/'reconstructed-native-root-refined-stock-v1/actual-native-stock.json';proof=HERE/'COPPER-FOUR-SECTOR-BASAL-SOURCE.json';q=J(proof)
 need(H(stock)=='c5d62b24b04469610c0cbc89de018e609176e81680f9077ed6b3f8469b8266a4' and H(proof)=='60f7e62372408daf3de1ebce1cdebecf4c9ce4df60ad5b54aa5041388c1736c2','exact actual independently reopened parent and source contact proof')
 st=J(stock);dates=q['dates'];n=221272
 raw=J(HERE/'COPPER-DETACHED-FIELD-REPLAY.json')
 # The raw input is from the identical reconstruction, its full byte
 # identity is recorded by the actual leaf field replay.
 actualraw=raw.get('actualDecodedLocalNativeRawSHA256');need(actualraw and H(a.raw)==actualraw,'actual decoded native raw input custody')
 wanted={v:int(k) for k,v in st['wood']['coordinates'].items()};old={}
 with a.raw.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
  need(m[:12]==b'BLENDER-v403','native raw format')
  i=12
  while i+24<=len(m):
   tag,size,ptr,sd,nr=struct.unpack_from('<4sIQii',m,i);p0=i+24;p1=p0+size;need(p1<=len(m),'complete native block')
   if tag==b'DATA' and size==n*12:
    fr=wanted.get(hashlib.sha256(m[p0:p1]).hexdigest())
    if fr is not None:old[fr]=np.frombuffer(m[p0:p1],dtype='<f4').reshape(n,3).copy()
   if tag==b'ENDB':need(p1==len(m),'raw exact closure');break
   i=p1
 need(sorted(old)==dates,'actual native 23 shape blocks read')
 sys.path.insert(0,str(C/'revision-c2-9-persistent-spray-wood-node-leaves/src'));import cambial_wood as cw
 from copper_four_sector_basal_source import FourSector
 _,tree=cw.grow_tree('copper-beech');faces,meta,L=cw.wood_geom(tree);need(len(meta)==n,'actual wood source topology')
 roster={}
 for k,s in L.sockets.items():
  if tree[k].get('c1_root_class')!='primary' or s['host']!='stem':continue
  r0,r1=map(lambda x:np.array(x,int),s['transitionRings']);b,ns,_=L[k];roster[k]={'boundary':np.array(s['boundary'],int),'first':r0,'second':r1,'moved':np.r_[r0,r1],'shaft':np.arange(b,b+ns)}
 shape=FourSector(tree,L,types.SimpleNamespace(roster=roster),old);mature,_=shape.apply(old[282],282)
 exp={r['frame']:r for r in q['newRootFlareDateRecords']}[282];need(F(mature)==exp['new'],'actual exact mature four-sector physical geometry')
 axis=a.root/'rising-sun-redbud/revision-c3-9-true-root-collar-continuity/src/bark_axis_texture.py';need(H(axis)=='d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9','exact mature local axial field implementation')
 spec=importlib.util.spec_from_file_location('shared_bark_axis',axis);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 values,witnesses=mod.bark_axis_coordinates(tree,L,mature);need(values.shape==(n,3) and np.isfinite(values).all() and len(witnesses)==len(L.sockets),'complete real wood coordinate field')
 out={'kind':'Copper measured full local bark material coordinate pure source audit on exact actual-native-derived mature four-sector geometry; native material attachment and visual acceptance pending','parent_stock_sha256':H(stock),'raw_parent_sha256':H(a.raw),'four_sector_source_sha256':H(proof),'actual_mature_mesh_sha256':F(mature),'actual_material_attribute_sha256':F(values),'material_point_count':n,'actual_shared_socket_coordinate_witnesses':len(witnesses),'maximum_first_collar_coordinate_change_m':max(w[1] for w in witnesses),'coordinate_min_m':values.min(0).tolist(),'coordinate_max_m':values.max(0).tolist(),'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('COPPER_LOCAL_BARK_SOURCE',H(a.out),flush=True)
if __name__=='__main__':main()
