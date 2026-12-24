#!/usr/bin/env python3
"""Reuse the exact originally rendered Copper scout once; no bpy/FFmpeg."""
import argparse,sys
from pathlib import Path
d=Path(__file__).resolve().parent;root=d.parent
sys.path.insert(0,str(d));from film_common import *
def main():
 require(sys.flags.isolated and not sys.flags.optimize,'invoke /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('--scout-png-sha256',required=True)
 p.add_argument('--permit',choices=['ROOT_ACCEPTED_COPPER_B2_ACTUAL_EQUIVALENT_SCOUT_FOR_FILM'],required=True)
 a=p.parse_args();require(a.scout_png_sha256==SCOUT_PNG,'exact reviewed image required')
 source=d/'render_native_film.py';scene,scout,old,raster=check_inputs(root,source)
 out=root/'film-21s-b2'
 require(not out.exists() and not out.is_symlink(),'fresh staging output required')
 out.mkdir();frames=out/'frames';frames.mkdir()
 dst=frames/f'native-{EVIDENCE_INDEX:04}.png'
 raw=scout.read_bytes()
 with dst.open('xb') as h:h.write(raw)
 rec={'index':EVIDENCE_INDEX,'sourceFrame':470,'role':'reused-exact-native-f470-scout',
      'sourceSHA256':COMPACT,'decodedCleanSHA256':CLEAN,'approvedFoliageScoutSHA256':SCOUT_PNG,
      'nativeSourceScoutReceiptSHA256':SCOUT_RECEIPT,'resolution':[W,H],'samples':16,'renderer':'Cycles CPU OIDN','actualNativeRender':True,
      'renderedInThisStagingOperation':False,'originalScoutWallSeconds':old['wallSeconds'],'originalScoutRSSPeakKiB':old['processRssPeakKiB'],
      'rawNativePNG_SHA256':old['nativeRawPNG_SHA256'],'sanitizedPNG_SHA256':sha(raw),'exactIDAT_SHA256':old['exactIDAT_SHA256'],'filteredRasterSHA256':raster}
 verify_native_receipt(rec,EVIDENCE_INDEX,dst);json_new(dst.with_suffix('.json'),rec)
 acceptance=out/'ART-ACCEPTANCE.json';json_new(acceptance,accepted_document(hash_file(dst.with_suffix('.json')),hash_file(source)))
 check_acceptance(root,hash_file(acceptance),hash_file(source))
 print('Exact reused native movie sample SHA256 '+hash_file(dst))
 print('Exact accepted film receipt SHA256 '+hash_file(acceptance))
if __name__=='__main__':main()
