#!/usr/bin/env python3
"""Resolve one exact existing Maple R10 viewing input. No playback or rendering."""
import argparse
import gzip
import hashlib
import json
import math
import struct
from pathlib import Path
from stat import S_ISREG
from os import fstat

PARENT = 'assets/tree-birds/tree/reconstruction/studies/maple/'
SOURCE = '5ea358ea4032cbf1ee4624eb4f0b4992099045dc'
BATCH = 'a4672a8b7867c225384e6d3f72748913191af9d7'
ROOT = '1c73bbb2b483902c68e1709e'
F74_GLB = (69228, '3f635a4e68d8dc54a14f7930e464dbcc3b1b9574271e9a542d67a83b84dc8c8d')
F74_META = (14017, 'c183bee6c5dd97596f8dc1204899f7b58b6b6859b87421ee6b74a795cad37bd4')
F760_ZIP = (19823495, '80971dc883ff1d15622cfad423a3d51f741cea1618dea7a69c1fedb33014d6c2')
F760_CAMS = (4402, 'e87bead573090211507f28e1f08210fdda17506d8116bbe5dc8fc854bb508d8f')
F760_RAW = (31842605, 'dc1b98783d6e6d70a8772cd3ef3c6ae285c48663270557c198b1bb43349135cc')
F760_GZIP_CEILING = 16 * 1024 * 1024


def need(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def content(path, wanted):
    n, h = wanted
    need(path.is_file(), 'input must be a regular file')
    with path.open('rb') as f:
        st = fstat(f.fileno())
        need(S_ISREG(st.st_mode) and st.st_size == n, 'input length differs from its published pin')
        body = f.read(n + 1)
    need(len(body) == n and sha(body) == h, 'input bytes differ from published pin')
    return body


def archive(path):
    n, h = F760_ZIP
    need(path.is_file() and path.stat().st_size == n, 'wrong f760 exact archive length')
    with path.open('rb') as f:
        st = fstat(f.fileno())
        need(S_ISREG(st.st_mode) and st.st_size == n, 'wrong f760 exact archive file')
        g = hashlib.sha256(); todo = n
        while todo:
            b = f.read(min(1024 * 1024, todo))
            need(bool(b), 'truncated f760 exact archive')
            g.update(b); todo -= len(b)
        need(not f.read(1) and g.hexdigest() == h, 'wrong f760 exact archive bytes')


def layout(viewport):
    w, h = viewport
    need(all(type(v) is int and 1 <= v <= 8192 for v in viewport), 'invalid viewport')
    factor = min(w / 390, h / 844)
    cw, ch = 390 * factor, 844 * factor
    return {'source_raster_px': [390, 844], 'viewport_px': [w, h],
            'content_rect_top_left_px': [(w - cw) / 2, (h - ch) / 2, cw, ch],
            'scale_policy': 'contain/letterbox, no lens change or refit'}


def check_matrix(x):
    need(isinstance(x, list) and len(x) == 16 and all(math.isfinite(v) for v in x), 'invalid pinned matrix')


def early(glb, manifest):
    m = json.loads(content(manifest, F74_META))
    b = content(glb, F74_GLB)
    magic, version, size, jsize, kind = struct.unpack_from('<4sIII4s', b)
    need((magic, version, size, kind) == (b'glTF', 2, len(b), b'JSON') and 20 + jsize < len(b), 'invalid GLB header')
    d = json.loads(b[20:20 + jsize])
    index = m['standard_camera_node']
    camera_i = d['nodes'][index]['camera']
    q = m['native_camera']
    check_matrix(q['world_matrix']); check_matrix(q['projection_matrix'])
    need(m['selected_frame'] == 74 and m['root_lock']['original_organ_id'] == ROOT and len(m['actors']) == len(d['meshes']) == 12 and
         d['cameras'][camera_i]['type'] == 'orthographic' and q['raster'] == [390, 844] and not d.get('animations'), 'wrong f74 source contract')
    return {'stage': 'seedling-f074', 'source_frame': 74, 'same_original_root_id': ROOT,
            'camera': {'id': 'authored-po-original', 'authority': 'original authored PO',
                       'native_exact_metadata': q, 'gltf_camera_node': index, 'gltf_camera_index': camera_i,
                       'use_standard_gltf_camera_without_reapplication_of_native_basis': True,
                       'framing': 'above-grade seedling; original roots retained and may show with no terrain'},
            'renderer_input': {'kind': 'exact_gltf_2_glb', 'bytes': len(b), 'sha256': F74_GLB[1],
                               'release_commit': SOURCE, 'release_path': PARENT + 'r10-po-f074-portable-specimen/',
                               'original_actor_count': 12, 'triangles': 2900, 'root_groups': m['root_groups']}}


def packet(path, cameras):
    count, h = F760_RAW
    need(path.is_file() and path.stat().st_size > 4, 'missing f760 draw input')
    with path.open('rb') as f:
        st = fstat(f.fileno())
        need(S_ISREG(st.st_mode), 'f760 draw input is not a regular file')
        compressed = f.read(2) == b'\x1f\x8b'; f.seek(0)
        if compressed:
            need(st.st_size <= F760_GZIP_CEILING, 'f760 packed draw transport exceeds input cap')
            import io
            packed = f.read(F760_GZIP_CEILING + 1)
            need(len(packed) == st.st_size, 'f760 packed draw transport changed during read')
            with gzip.GzipFile(fileobj=io.BytesIO(packed), mode='rb') as stream:
                b = stream.read(count + 1)
        else:
            need(st.st_size == count, 'wrong f760 raw packet length')
            b = f.read(count + 1)
    need(len(b) == count and sha(b) == h, 'wrong f760 uncompressed draw bytes')
    magic, n, nb = struct.unpack_from('<8sII', b)
    need(magic == b'AXMPGPU1' and n + nb + 16 == len(b), 'invalid f760 packet header')
    j = json.loads(b[16:16 + n])
    need(j['schema'] == 'anuxeve.maple.f760.exact-batched-source.v1' and j['frame'] == 760 and j['original_root_id'] == ROOT and
         j['camera_pair'] == cameras and j['source_archive_sha256'] == F760_ZIP[1] and j['not_authored_profile_accepted'] is True and
         len(j['actors']) == 2189 and len(j['draws']) == 549 and len(j['material_labels']) == 23, 'wrong f760 packet bindings')
    return {'kind': 'exact_AXMPGPU1_draw_packet', 'exact_raw_bytes': count, 'raw_sha256': h,
            'input_container': 'gzip' if compressed else 'raw', 'original_actor_count': len(j['actors']),
            'draw_records': len(j['draws']), 'native_material_labels': len(j['material_labels']),
            'reader_contract': 'original actor matrix palette, declared index widths and real instancing; no native shaders'}


def established(cams, option, sealed_archive=None, draw=None):
    c = json.loads(content(cams, F760_CAMS))
    need(c['frame'] == 760 and c['archive_sha256'] == F760_ZIP[1] and c['raster'] == [390, 844] and
         c['original_PL']['qualifies_authored_PL'] is False and c['new_review']['qualifies_authored_PL'] is False and
         c['new_review']['whole_admitted_triangle_envelope_pass'] is True, 'f760 camera contract differs')
    q = c['original_PL'] if option == 'authored-pl-original' else c['new_review']
    for key in ('world_native_row_major', 'view_native_row_major', 'projection_row_major'):
        check_matrix(q[key])
    need(q['id'] == option and (sealed_archive is None) != (draw is None), 'select an exact camera and one f760 input')
    if draw is not None:
        renderer = packet(draw, c)
    else:
        archive(sealed_archive)
        renderer = {'kind': 'exact_archive_verified_not_yet_draw_input', 'exact_archive_sha256': F760_ZIP[1],
                    'exact_archive_bytes': F760_ZIP[0], 'expected_AXMPGPU1_raw_sha256': F760_RAW[1],
                    'optional_source_generator': 'pack_maple_f760_lossless_batches.py'}
    return {'stage': 'established-f760', 'source_frame': 760, 'same_original_root_id': ROOT,
            'source_archive': {'commit': SOURCE, 'path': PARENT + 'r10-pl-f760-established-archive/'},
            'draw_recipe': {'commit': BATCH, 'path': PARENT + 'r10-f760-two-camera-lossless-batch/'},
            'camera': {'authority': 'original authored PL; crops horizontally' if option == 'authored-pl-original' else
                       'derived review camera; fits archived envelope; not original PL',
                       'exact_camera': q, 'authored_profile_framing_accepted': False,
                       'renderer_geometry_coordinate_basis': 'native XYZ metres, Z up; apply selected native view then projection, no extra Y-up adapter'},
            'renderer_input': renderer}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--viewport', required=True, nargs=2, type=int, metavar=('W', 'H'))
    sp = p.add_subparsers(dest='stage', required=True)
    e = sp.add_parser('seedling-f074'); e.add_argument('--glb', required=True, type=Path); e.add_argument('--manifest', required=True, type=Path)
    e = sp.add_parser('established-f760'); e.add_argument('--cameras', required=True, type=Path)
    e.add_argument('--camera', required=True, choices=('authored-pl-original', 'derived-whole-crown-review'))
    group = e.add_mutually_exclusive_group(required=True); group.add_argument('--archive', type=Path); group.add_argument('--draw-packet', type=Path)
    a = p.parse_args()
    try:
        rect = layout(a.viewport)
        stage = early(a.glb, a.manifest) if a.stage == 'seedling-f074' else established(a.cameras, a.camera, a.archive, a.draw_packet)
        print(json.dumps({**stage, 'viewport': rect, 'discrete_stage_selection_only': True,
                          'native_pose_interpolation': False, 'rendered_app_or_device_verified': False}, allow_nan=False, indent=2))
    except (OSError, ValueError, EOFError, KeyError, IndexError, struct.error) as exc:
        p.exit(2, 'Maple source rejected: ' + (str(exc) if type(exc) is ValueError else 'unreadable or mismatched input') + '\n')


if __name__ == '__main__':
    main()
