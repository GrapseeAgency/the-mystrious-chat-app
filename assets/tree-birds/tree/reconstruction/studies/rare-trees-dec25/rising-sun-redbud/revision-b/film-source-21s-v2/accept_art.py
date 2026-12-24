#!/usr/bin/env python3
"""Create explicit review acceptance only after real V2 source author and root-reviewed scout pixels."""
import argparse,sys
from pathlib import Path
d=Path(__file__).resolve().parent;root=d.parent
sys.path.insert(0,str(d))
from film_common import *
TOKEN='ROOT_CONFIRMED_ACTUAL_CROWN_B_SCOUT_PIXELS_FOR_FILM'
def main():
 require(sys.flags.isolated and not sys.flags.optimize,'run /usr/bin/python3 -I -B')
 p=argparse.ArgumentParser()
 p.add_argument('--scene-sha256',required=True)
 p.add_argument('--scout-frame',type=int,action='append',required=True)
 p.add_argument('--permit',choices=[TOKEN],required=True)
 a=p.parse_args();spec,scene,author_receipt,author=checked_source(root)
 require(hash_file(scene)==a.scene_sha256,'reviewed exact scene SHA required')
 frames=sorted(a.scout_frame);rows=checked_scouts(root,frames,a.scene_sha256)
 out=root/'film-21s-v2';out.mkdir(exist_ok=True);p=out/'ART-ACCEPTANCE.json'
 require(not out.is_symlink() and not p.exists() and not p.is_symlink(),'fresh explicit acceptance only')
 rec={'species':root.parent.name,'approvedForNativeFilm':True,'sourceManifestSHA256':spec['sourceManifestSHA256'],
      'sceneSHA256':a.scene_sha256,'sceneBytes':scene.stat().st_size,'nativeAuthorReceiptSHA256':hash_file(author_receipt),
      'reviewedFrames':frames,'scouts':rows,'clock':{'nativeFPS':24,'firstFrame':1,'lastFrame':672,'filmFPS':FPS,'samples':N,'seconds':21}}
 json_new(p,rec)
 checked_acceptance(root,hash_file(p))
 print('Exact accepted art receipt SHA256 '+hash_file(p))
if __name__=='__main__':main()
