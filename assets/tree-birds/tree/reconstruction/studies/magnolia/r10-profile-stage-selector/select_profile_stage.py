#!/usr/bin/env python3
"""Resolve one immutable Magnolia source stage; does not render, fetch, or wire the app."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

HERE=Path(__file__).resolve().parent
CATALOG_SHA='d245c3db061eb9e329efed098470cc50cfac420161600104036959eb769ea813'


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(data):
    return json.dumps(data,sort_keys=True,separators=(',',':'),
                      ensure_ascii=False,allow_nan=False).encode()


def size_and_sha(path, expected):
    require(path.is_file() and path.stat().st_size==expected['bytes'],'archive size or file mismatch')
    with path.open('rb') as infile:
        require(hashlib.file_digest(infile,'sha256').hexdigest()==expected['sha256'],'archive digest mismatch')


def verify_base(path, stage, catalog):
    ap=stage['archive']
    size_and_sha(path,ap)
    with ZipFile(path) as pack:
        members=pack.infolist()
        require(sum(m.file_size for m in members)==ap['decoded_zip_bytes'],'decoded archive byte bound mismatch')
        require(len(members)==len(set(m.filename for m in members)),'nonunique archive entries')
        raw=pack.read('stage.json');s=json.loads(raw)
        require((s['schema'],s['scene'],s['frame'],s['source_sha256'],s['depsgraph'])==
                ('magnolia-profile-stage-capture-v1',catalog['specimen']['scene'],stage['frame'],
                 catalog['specimen']['master_sha256'],'VIEWPORT'),'wrong authored stage')
        require(sha(encoded(s['camera']))==stage['camera_sha256'] and s['camera']==stage['camera'],
                'authored camera mismatch')
        common={'matrix':s['trunk_world_matrix'],'coordinates':s['coordinates']}
        require(sha(encoded(common))==stage['source_root_sha256'],'shared original root mismatch')
        r=s['rows']
        require(r['sha256']==ap['actor_rows_sha256'] and sha(pack.read(r['path']))==r['sha256'],
                'exact actor roster mismatch')
        require(s['roster']['direct_mesh']+s['roster']['native_instance_mesh']==stage['exact_actor_count'],
                'actor count mismatch')
    return s


def verify_overlay(path, base, stage, selection):
    size_and_sha(path,selection['archive'])
    with ZipFile(path) as pack:
        require(sorted(pack.namelist())==selection['allowed_members'],'unexpected overlay paths')
        require(sum(x.file_size for x in pack.infolist())<8*1024*1024,'overlay metadata expansion limit')
        p=json.loads(pack.read('stage.json')); lod=p['presentation_lod']
        require(p['frame']==base['frame'] and p['camera']==base['camera'] and p['rows']==base['rows'] and
                p['coordinates']==base['coordinates'] and p['trunk_world_matrix']==base['trunk_world_matrix'],
                'fixed camera/root/roster mismatch')
        require((lod.get('source_archive_sha256') or lod.get('canonical_archive_sha256'))==
                 stage['archive']['sha256']==selection['requires_canonical_archive_sha256'],'wrong exact source for overlay')
        require(lod['mode']==selection['mode'] and lod['draw_triangle_count']==selection['expanded_triangles'] and
                lod['fit_height_max_css_px']==selection['max_css_height'] and
                lod['device_pixel_ratio_max']==selection['max_device_pixel_ratio'] and
                lod['requires_exact_source_projection_and_rotation'],'original fixed-view admission mismatch')
        require(sha(encoded(p['camera']))==stage['camera_sha256'],'fixed view camera hash mismatch')


def main():
    raw=(HERE/'profile-stages.json').read_bytes()
    require(sha(raw)==CATALOG_SHA,'unreviewed stage catalog')
    catalog=json.loads(raw)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',nargs='?',choices=sorted(catalog['stage_by_id']))
    p.add_argument('--list',action='store_true')
    p.add_argument('--mode',choices=('canonical','fixed-overlay'),default='canonical')
    p.add_argument('--base',type=Path)
    p.add_argument('--overlay',type=Path)
    p.add_argument('--bind-original-fixed-view',action='store_true')
    p.add_argument('--height-css',type=int,default=168)
    p.add_argument('--dpr',type=int,default=2)
    args=p.parse_args()
    if args.list:
        require(args.stage is None and args.base is None and args.overlay is None,'list only')
        print(json.dumps({x:catalog[x] for x in ('growth_selector','adult_season_selector')},indent=2))
        return
    require(args.stage is not None,'choose an exact stage key or --list')
    stage=catalog['stage_by_id'][args.stage]
    require(stage['status']=='exact-source-published',
            f'{args.stage}: {stage["status"]}; no source geometry is selectable and no stand-in is used')
    result={'stage':args.stage,'mode':args.mode,'label':stage['label'],'source_frame':stage['frame'],
            'canonical_source':stage['archive'],'display_contract':catalog['one_selection_contract'],
            'archive_bytes_checked':False,
            'expanded_triangles':stage['expanded_source_triangles'],
            'geometry_archival_status':stage['fixed_view_source_geometry_admission']}
    base=None
    if args.base:
        base=verify_base(args.base,stage,catalog)
        result['archive_bytes_checked']=True
        result['geometry_camera']=base['camera']
    if args.mode=='fixed-overlay':
        require('optional_far_overlay' in stage,'no verified fixed-view geometry overlay for this stage')
        o=stage['optional_far_overlay']
        require(base is not None and args.overlay is not None,'both exact base and exact overlay archives are required')
        require(args.bind_original_fixed_view and 1<=args.height_css<=o['max_css_height'] and
                1<=args.dpr<=min(o['max_device_pixel_ratio'],catalog['one_selection_contract']['optional_branch_max_dpr_app_policy']),
                'fixed-view expiry: bind original camera/no yaw-zoom-pan and enforce height/DPR limits')
        verify_overlay(args.overlay,base,stage,o)
        result.update(fixed_overlay=o,expanded_triangles=o['expanded_triangles'],
                      geometry_archival_status='fixed-view-geometric-admission-only-no-runtime-proof')
    else:
        require(args.overlay is None,'passing an overlay must be deliberate')
    print(json.dumps(result,indent=2,ensure_ascii=False))


if __name__=='__main__':
    main()
