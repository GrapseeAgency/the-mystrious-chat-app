"""Offline reference entry for exact Yoshino f1567 archival source. Never a viewer."""
import argparse
import contextlib
import hashlib
import io
import json
from pathlib import Path
import sys
import types

PUBLISHED_RESOLVER_SHA='0708b872b887bddb7a99319d9676def700ef9b9b3324f273692d668d807f3568'
WINTER_LOGICAL_SHA='fb39db9167db4880ce237f0728fe617aa4730683817dd3d39726d4cd9deae4e1'
UNFIT_SCOPE='archive-only; original Profile does not contain all verified scoped indexed geometry'

def require(ok,why):
 if not ok:raise ValueError(why)

def resolve(f1_parts,winter_parts,published_resolver,*,intent='offline_verify'):
 """Verify only; never extracts, selects a display sample, or returns draw data."""
 require(intent=='offline_verify','winter archive is not a preview, draw stage, or fitted Profile sample')
 raw=Path(published_resolver).read_bytes()
 require(hashlib.sha256(raw).hexdigest()==PUBLISHED_RESOLVER_SHA,'winter resolver bytes differ from pinned publication')
 module=types.ModuleType('trusted_yoshino_winter_resolver')
 exec(compile(raw,'<pinned published Yoshino winter resolver>','exec'),module.__dict__)
 captured=io.StringIO()
 old=sys.argv
 try:
  # Exactly the published verify-only arguments. Extraction is deliberately inaccessible here.
  sys.argv=['resolve_f1567_archive.py',str(Path(f1_parts)),str(Path(winter_parts))]
  with contextlib.redirect_stdout(captured):
   module.main()
 finally:
  sys.argv=old
 report=json.loads(captured.getvalue())
 roster=report['roster'];clip=report['indexed_original_camera_clip']
 require(report['frame']==1567 and report['scope']==UNFIT_SCOPE and
         report['same_original_camera_and_root_exact'] is True and report['resolved_bytes']==160759241 and
         report['ordered_logical_sha256']==WINTER_LOGICAL_SHA and
         roster['direct_mesh']+roster['native_instance_mesh']==37597 and
         clip['object']==['B01.2',None] and clip['prototype_vertex']==47 and clip['triangle_index']==359,
         'exact winter archival witness or source failed')
 return {'frame':1567,'mode':'offline_archival_reference_only','preview_draw_available':False,
         'original_profile_fit':False,'actor_count':37597,'exact_camera_clipping':clip,
         'resolved_bytes':report['resolved_bytes'],'ordered_logical_sha256':WINTER_LOGICAL_SHA}

if __name__=='__main__':
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('canonical_f1_parts',type=Path)
 parser.add_argument('canonical_winter_parts',type=Path)
 parser.add_argument('pinned_winter_resolver',type=Path)
 args=parser.parse_args()
 print(json.dumps(resolve(args.canonical_f1_parts,args.canonical_winter_parts,args.pinned_winter_resolver),
                  sort_keys=True,ensure_ascii=False))
