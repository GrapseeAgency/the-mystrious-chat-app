#!/usr/bin/env python3
"""Create a truthful f18 root/central-base native input from the exact
source-qualified V6 compact geometry and original terrain. Source-only.
No full model/foliage/native replay; active stem and seven real root
axes only. Distinct source bundle; originals untouched."""
from pathlib import Path
import argparse,ast,math,json,hashlib
import numpy as np
from readback_redbud_f82_compact_station_v4_1_dec28 import H,F,need
from screen_copper_fagus_cold_root01_central_host_strict_cached_dec28_v1 import polygons
from copper_fagus_cold_root01_proximal_descent_arclength_dec28_v4 import proximal_descent
from copper_fagus_cold_root01_sector_material_neck_dec28_v6 import sector
HERE=Path(__file__).resolve().parent
T=HERE.parent/'copper-beech/revision-c2-10-2-exact-c29-local-transfer-patch/src/detached_petiole_transfer.py'
def flatten(polygons):
 sizes=np.asarray([len(v) for v in polygons],dtype='<i8');return np.r_[0,np.cumsum(sizes)],np.concatenate([np.asarray(v,dtype='<i8') for v in polygons])
def main():
 p=argparse.ArgumentParser();p.add_argument('cached',type=Path);p.add_argument('out',type=Path);a=p.parse_args();bundle=a.out.with_suffix('.npz')
 need(not a.out.exists() and not bundle.exists(),'new additive source bundle')
 receipt=HERE/'COPPER-COLD-ROOT01-SECTOR-MATERIAL-NECK-V6-DEC28.json'
 need(H(a.cached)=='2dd3f6d074163e2e1cf62afdfee2b18cd063b256e37f1573779051275c957bc4' and H(receipt)=='829ecf9e17208f0dc533c685ed36e546e97b581d54d7331c1f7656873f82dbbf' and H(T)=='263bc9ba5541989aacb380140718a5f5b10ad4e5483653dae443c4895abc0f6a','exact V6 source/terrain pins')
 need(H(HERE/'screen_copper_fagus_cold_root01_central_host_strict_cached_dec28_v1.py')=='afacefeb8c8e32f5c393c06e306dd32b8ee04ed2909140a7a825f6753c7d1be0' and H(HERE/'copper_fagus_cold_root01_proximal_descent_arclength_dec28_v4.py')=='ea72fb96db7765d08e6c5c93bfb33cb8eae8565251ca6153718f7c7826c9c7df' and H(HERE/'copper_fagus_cold_root01_sector_material_neck_dec28_v6.py')=='7d74554a7b33cd0f48f411e64b8611aa4bbc065902a6921d0f2e2cbc536adb95','exact original topology and qualified geometry patches')
 with np.load(a.cached,allow_pickle=False) as d:
  ids=d['original_source_ids'];X=d['original_raw_f18'];Y=d['original_v2_f18'];ap=d['original_aperture_vertex_ids'];caps=d['original_cap_vertex_ids'];fans=d['original_fan_vertex_ids'];faceid=d['original_fan_face_ids'];starts=d['original_fan_start'];ends=d['original_fan_end']
 poly=polygons(ap,ids);z,_=proximal_descent(X,Y,ids);w,_=sector(X,z,ids,ap,poly)
 need(F(w,'<f4')==json.loads(receipt.read_text())['actualCorrectedGeometrySHA256'][0],'exact actual V6 f18 compact geometry')
 # Actual active named topology only. All finite source polygon indices
 # previously qualified; no latent foliage/whole-plant geometry invented.
 activeids=np.unique(np.concatenate([np.asarray(v,int) for v in poly.values()]));ix=np.full(221272,-1,int);ix[ids]=np.arange(len(ids));verts=w[ix[activeids]].astype('<f4');need(np.isfinite(verts).all(),'finite actual active coordinates')
 srcfaces=np.asarray(list(poly),dtype='<i8');offset,flat=flatten(list(poly.values()));need(np.array_equal(np.unique(flat),activeids),'actual active source face closure')
 # Original f18 source bark old factor is identically zero: all active
 # level0 stem/root axis start >= birth1 + lag24 >=25. Root-tissue mix on
 # existing shared bridge is exact 1/3 and 2/3, stem0/root shaft1.
 root=np.zeros(len(activeids),dtype='<f4');root[(activeids>=5952)&(activeids<10848)]=1.;root[(activeids>=212646)&(activeids<212736)]=1.
 for i in range(6):
  t=212736+44*i;root[(activeids>=t)&(activeids<t+22)]=np.float32(1/3);root[(activeids>=t+22)&(activeids<t+44)]=np.float32(2/3)
 # Exact pinned original terrain geometry only; no leaf/donor imports.
 ast0=ast.parse(T.read_text());fn=next(n for n in ast0.body if isinstance(n,ast.FunctionDef) and n.name=='exact_terrain_grid');ns={'np':np,'math':math};exec(compile(ast.Module(body=[fn],type_ignores=[]),str(T),'exec'),ns);terra,tf,_=ns['exact_terrain_grid']()
 need(F(terra,'<f4')=='3845335b016dd01e0aeef48670ff278ca9a95146629a506d7fc66cee6abadfc2','exact original triangulated ground vertices')
 toff,tflat=flatten(tf)
 np.savez_compressed(bundle,wood_original_vertex_ids=activeids.astype('<i8'),wood_xyz=verts,wood_original_face_ids=srcfaces,wood_polygon_offsets=offset.astype('<i8'),wood_original_polygon_vertices=flat.astype('<i8'),wood_root_tissue_weight=root,terrain_xyz=terra,terrain_polygon_offsets=toff.astype('<i8'),terrain_polygon_vertices=tflat.astype('<i8'))
 report={'kind':'Actual exact source-only Copper f18 central-base specimen input','sourceScope':'original active stem + six primary roots + original separate sinker, no foliage/grass/whole lifecycle','frame':18,'cachedSourceSHA256':H(a.cached),'sourceQualificationSHA256':H(receipt),'actualCorrectedCompactGeometrySHA256':F(w,'<f4'),'activeOriginalWoodVertices':len(verts),'activeOriginalWoodPolygons':len(poly),'actualWoodXYZSHA256':F(verts,'<f4'),'actualWoodOriginalIDsSHA256':F(activeids,'<i8'),'actualWoodFacesSHA256':F(flat,'<i8'),'actualWoodFaceIDsSHA256':F(srcfaces,'<i8'),'actualWoodOffsetsSHA256':F(offset,'<i8'),'actualRootMixSHA256':F(root,'<f4'),'terrainVertices':len(terra),'terrainFaces':len(tf),'terrainXYZSHA256':F(terra,'<f4'),'terrainFacesSHA256':F(tflat,'<i8'),'terrainOffsetsSHA256':F(toff,'<i8'),'sourceBundleSHA256':H(bundle),'sourceBundleBytes':bundle.stat().st_size,'originalF18BarkMaturityZeroAnalytic':True,'allStationAgeFieldsNotReconstructed':True,'nativeStarted':False,'artAccepted':False}
 a.out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print('COPPER_BASE_SPECIMEN_SOURCE',H(a.out),H(bundle),len(verts),len(poly),flush=True)
if __name__=='__main__':main()
