#!/usr/bin/env python3
"""Pure measured actual native-derived mature Redbud axial bark field.
Rebuild the exact primary and V3 basal source over original raw key blocks.
No native launch or saved Blender author claim."""
import argparse,hashlib,importlib.util,json,mmap,struct,sys,time
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def H(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def F(x):return hashlib.sha256(np.asarray(x,dtype='<f4').tobytes()).hexdigest()
def J(p):return json.loads(p.read_text())
def need(c,m):
 if not c:raise RuntimeError(m)
def main():
 t=time.monotonic();p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--raw',type=Path,required=True);p.add_argument('--wood-csv',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
 need(not a.out.exists(),'fresh report only')
 S=a.root/'rising-sun-redbud';base=S/'revision-c3-9-true-root-collar-continuity/src';rdir=S/'revision-c3-10-1-aperture-root-crest/src';src=S/'revision-c3-11-l-2-exact-stock-parent-primary-cambial/src'
 wp=src/'ACTUAL-C311-LOCAL-COMPACT-PER-DATE-FIXTURES.json';W=J(wp);rp=HERE/'REDBUD-LEAF-FIELD-REPLAY.json';r=J(rp);bp=HERE/'REDBUD-FOUR-BUTTRESS-SOURCE-V3.json';b=J(bp)
 need(H(wp)=='f517180f1cdf9fb120da5a96d453d12fcb846303b9b207d7acd91ca4beb6a6ba' and H(a.wood_csv)==W['actualPerDateSparseSourceCSVSHA256'] and H(rp)=='48a9dc3915f1d7efe5fad6018985856ae68c64870d6eeb72fe15c059e2f267fa' and H(a.raw)==r['actualDecodedLocalNativeRawSHA256'],'actual exact raw and primary fixture source custody')
 need(H(bp)=='f953fe352be45be531d6922503fd6ab644c90cd5be8ad106c91168482aaad449' and b['actualAllAffectedHalfFrameNoNewContactsOrGradeLoss'],'actual complete new physical source proof')
 n=W['actualOriginalWoodSourceRows'];dates=[90,282];want={W['actualOldWoodSourceHashes'][str(f)]:f for f in dates};old0={}
 with a.raw.open('rb') as h,mmap.mmap(h.fileno(),0,access=mmap.ACCESS_READ) as m:
  need(m[:12]==b'BLENDER-v403','actual source native raw format')
  i=12
  while i+24<=len(m):
   tag,size,ptr,sd,nr=struct.unpack_from('<4sIQii',m,i);p0=i+24;p1=p0+size;need(p1<=len(m),'complete native raw block')
   if tag==b'DATA' and size==n*12:
    fr=want.get(hashlib.sha256(m[p0:p1]).hexdigest())
    if fr is not None:old0[fr]=np.frombuffer(m[p0:p1],dtype='<f4').reshape(n,3).copy()
   if tag==b'ENDB':need(p1==len(m),'exact raw closure');break
   i=p1
 need(sorted(old0)==dates,'the two actual source shape blocks measured')
 tb=np.loadtxt(a.wood_csv,dtype='f8',delimiter=',',ndmin=2);old={}
 for f,x in old0.items():
  z=tb[tb[:,0]==f];y=x.copy();y[z[:,1].astype(int)]=z[:,2:].astype('<f4');need(F(y)==W['actualNewWoodSourceHashes'][str(f)],'exact adaptive primary source physical key');old[f]=y
 sys.path.insert(0,str(base));sys.path.insert(0,str(rdir));import cambial_wood as cw
 from root_collar_fairing import RootCollarGeometry
 from redbud_integrated_four_buttress_source_v3 import Buttress
 _,tree=cw.grow_tree('rising-sun-redbud');faces,meta,L=cw.wood_geom(tree);G=RootCollarGeometry(tree,L,faces)
 shape=Buttress(tree,L,G,old);mature,_=shape.apply(old[282],282)
 expect={r['frame']:r for r in b['bodyShapeDates']}[282]['new'];need(F(mature)==expect,'actual exact mature V3 source shape')
 axis=base/'bark_axis_texture.py';need(H(axis)=='d49c0289bcf18cf558f98eb17f4775601f9d47989f2edca3d977f0f4a99414a9','exact local material mapping source')
 from bark_axis_texture import bark_axis_coordinates
 val,witnesses=bark_axis_coordinates(tree,L,mature);need(val.shape==(n,3) and np.isfinite(val).all() and len(witnesses)==len(L.sockets),'all actual measured anatomical material coordinates incl shared sockets')
 out={'kind':'Measured Redbud actual-native-derived V3 buttress mature bark material coordinates; pure source only, native/render pending','raw_parent_sha256':H(a.raw),'primary_source_manifest_sha256':H(wp),'buttress_source_proof_sha256':H(bp),'actual_mature_mesh_sha256':F(mature),'actual_material_attribute_sha256':F(val),'material_point_count':n,'actual_shared_socket_coordinate_witnesses':len(witnesses),'maximum_first_collar_coordinate_change_m':max(w[1] for w in witnesses),'coordinate_min_m':val.min(0).tolist(),'coordinate_max_m':val.max(0).tolist(),'nativeStarted':False,'wallSeconds':round(time.monotonic()-t,3)}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('REDBUD_LOCAL_BARK_SOURCE',H(a.out),flush=True)
if __name__=='__main__':main()
