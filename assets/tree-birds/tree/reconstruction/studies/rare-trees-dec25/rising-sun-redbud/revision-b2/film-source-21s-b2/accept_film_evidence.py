#!/usr/bin/env python3
"""Only explicit actual f470 review seals remaining-film acceptance."""
import argparse,sys
from pathlib import Path
d=Path(__file__).resolve().parent;root=d.parent
sys.path.insert(0,str(d))
from film_common import *
def main():
 require(sys.flags.isolated and not sys.flags.optimize,'run /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser();p.add_argument('--evidence-png-sha256',required=True)
 p.add_argument('--permit',choices=['ROOT_ACCEPTED_ACTUAL_REDBUD_B2_F470_FOLIAGE_FOR_FILM'],required=True)
 a=p.parse_args()
 check_inputs(root);row,receipt=check_evidence(root)
 require(row['sanitizedPNG_SHA256']==a.evidence_png_sha256,'actual reviewed f470 image SHA required')
 out=root/'film-21s-b2'/'ART-ACCEPTANCE.json'
 require(not out.exists() and not out.is_symlink(),'new explicit acceptance only')
 json_new(out,{'species':'rising-sun-redbud','sourceSHA256':COMPACT,'decodedCleanSHA256':CLEAN,'sourceManifestSHA256':SOURCE,
   'approvedSpringScoutPNG_SHA256':SPRING_PNG,'approvedSpringScoutReceiptSHA256':SPRING_RECEIPT,
   'approvedFoliageFrame':470,'approvedFoliageIndex':EVIDENCE_INDEX,'approvedFoliageNativePNG_SHA256':row['sanitizedPNG_SHA256'],
   'approvedFoliageReceiptSHA256':receipt,'approvedForFilm':True,'nativeFPS':24,'firstFrame':1,'lastFrame':672,'filmFPS':FPS,'filmSampleCount':N,'filmSeconds':21})
 check_acceptance(root,hash_file(out));print('Actual accepted foliage/film receipt SHA256 '+hash_file(out))
if __name__=='__main__':main()
