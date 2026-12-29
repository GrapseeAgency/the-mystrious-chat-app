#!/usr/bin/env python3
"""Source-only actual mesh/material allocation and triangle validity.
No Blender, no native rendering, no new geometry outside habitat.
"""
import argparse,json,ast
from pathlib import Path
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from cercis_fagus_f166_actual_root_crown_habitat_native_adapter_dec29_v1 import arrays
HERE=Path(__file__).resolve().parent
PINS={'rising-sun-redbud':('aef5525e7ff41aaafd1c2bf4b642c8ef5dd2f43dbeb5c63068292db0a4530efc','e0734f6880129ebef306482d12cacff5386a0d1ae28dad6518e3a65f78079ce3','revision-c3-9-true-root-collar-continuity','5684c83e5eecf3a60a11aca3bad18e31cc58cdade40827b829024f0326c35c25'),'copper-beech':('70cee7744f55b991d6f20b538084923264034c7fe206dfca01c990c98e5d9c97','06982532de899a8d4dc52727c5dce1b214aa7b0ee076dab917879c2adee7773a','revision-c2-9-persistent-spray-wood-node-leaves','5cd10de6f4a7028f0d0068aba9465d69ed3b14199291c0caaf8c2e7c1b13ae85')}
def lin(s):
 v=tuple(int(s[i:i+2],16)/255 for i in (0,2,4));return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(1.,)
def main():
 p=argparse.ArgumentParser();p.add_argument('species',choices=PINS);p.add_argument('receipt',type=Path);p.add_argument('bundle',type=Path);p.add_argument('out',type=Path);a=p.parse_args();rh,bh,rev,sh=PINS[a.species];src=HERE.parent/a.species/rev/'src/build_species.py';old=HERE/'patch_reconstructed_root_clear_groundcover_v7.py';need(not a.out.exists() and H(a.receipt)==rh and H(a.bundle)==bh and H(src)==sh and H(old)=='281052ab6fc915a42ade49a7bb26dd8238d5894e6e5e533ad4d855b15dc26515','actual source pins');r=json.loads(a.receipt.read_text());need(r['actualAllBladeStaticWoodFoliageFootprintsClear'],'actual fixed source proof')
 orig=[x for x in ast.parse(src.read_text()).body if isinstance(x,ast.Assign) and any(isinstance(v,ast.Name) and v.id=='grass' for v in x.targets)];need(len(orig)==1 and ('Grass blades / ' in ast.unparse(orig[0])) and ('394d30' in ast.unparse(orig[0])) and ('869057' in ast.unparse(orig[0])),'actual original source palette')
 with np.load(a.bundle,allow_pickle=False) as z:d={k:z[k] for k in z.files}
 need(r['actualArraySHA256']=={k:F(v,v.dtype.str) for k,v in d.items()},'actual exact source readback');V,faces,M,C=arrays(d,a.species,lin);n=len(d['blade_xyz']);need(len(V)==7*n and len(faces)==3*n and C.shape==(7*n,4) and M.shape==(3*n,),'actual source allocation count')
 G=V.astype(float).reshape(n,7,3);minarea=[]
 for fan in (0,1):
  triangles=[]
  for rr in ((0,1,2,3),(3,2,4,5),(5,4,6)):
   q=rr[fan:]+rr[:fan];triangles.extend((q[0],q[j],q[j+1]) for j in range(1,len(q)-1))
  W=G[:,np.asarray(triangles,int),:];areas=np.linalg.norm(np.cross(W[:,:,1]-W[:,:,0],W[:,:,2]-W[:,:,0]),axis=2)*.5;need((areas>0).all(),'actual nondegenerate blade faces');minarea.append(float(areas.min()))
 out={'kind':'Actual f166 fixed habitat mesh allocation source, exact previous rooted blade geometry and native-ready original material indices/artist palette; no native execution or art acceptance','species':a.species,'actualHabitatSourceReceiptSHA256':rh,'actualHabitatSourceBundleSHA256':bh,'actualOriginalGrassShaderSourceSHA256':sh,'actualPreviousRootedGrassAdapterSHA256':H(old),'actualNativeReadyVertices':len(V),'actualNativeReadyPolygons':len(faces),'actualNativeReadyVerticesSHA256':F(V,'<f4'),'actualNativeReadyMaterialIndexSHA256':F(M,'<i4'),'actualNativeReadyTintSHA256':F(C,'<f4'),'actualMinTriangleAreaBothFansM2':minarea,'actualOriginalWoodTerrainFoliageNotModified':True,'nativeStarted':False}
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(H(a.out),len(V),len(faces),flush=True)
if __name__=='__main__':main()
