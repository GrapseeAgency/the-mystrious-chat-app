"""Exact actual native E8 matched 8spp diagnostic authority and existing
physical source. E8 staged source preserved, full life still pending;
next pure source study not a native or visual claim."""
import json,hashlib,sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent
sys.path.insert(0,str(BASE/'eucalyptus-e8-native-evaluated-bole-attachment-v11'));import e8_native_evaluated_bole as X
N=X.N;P=N.P
MP='99016f3cc54c7b8895e6fc1c5913015174a3d515136b4320c4a91febd3d2b378';AP='83e8426b0cdde6d7fe72540af894eafc5ac51e6780e2dd46befdfa21bc318aed';GEO='77200d8024050bc51a55a7e9bc52d5b620e756dd6cbf5dfa8855cf870730819a';MAT='f93fab385b0640d621a38735658585b3f1136d4865cfe0f145147a6e773505d8';INV='a62d143e78cb0cc71d03d7adc20a780384fcce3cc5e5f2037fc5256ff91cb43f';DATE='b265f20a538dee940f6760320386a479989789a09c7b5c77840e5b9b2bc104c0'
PNG='d3193da4bf66b28c2c708b5ed860d21ea7b26ffecb5fcddaa2525b2fbd0b1a0b';ARCH='18efe8729a80c34f853f1d6ff373f3454b91e270a50061aaa4d73435e35afb09';RECEIPT='4dffbb4c29486c6374d07ec10ab4bc291d79396701a4f422df9266d023b8839a';EXPOSURES='c6c0bc74f9b40f7c82c900f20dc5e97ecced8c61e01cd725aaf5cf75265e0e30';PLAN='13d1a2b8ecb63c951179c73020968f23ef03a64ce081e20e4de298060cc88a9b'
def load():
    s=BASE/'rainbow-eucalyptus';r=s/'native-author-guarded-e8-hook-follow-fmod-v1'
    assert P.disk(r/'Rainbow-Eucalyptus-Native-E8.blend')==MP
    a=json.loads(P.rd(r/'author-proof.json',AP));g=json.loads(P.rd(r/'stock-geometry/proof.json',GEO));m=json.loads(P.rd(r/'stock-material-composable-v1/complete-stock-material.json',MAT));i=json.loads(P.rd(r/'stock-material-composable-v1/inventory/proof.json',INV));d=json.loads(P.rd(r/'physical-verification-material-composed-v1/date-261/proof.json',DATE))
    for q in (g,m,i,d):assert q['complete']and q['native_sha256']==MP and q['source_author_sha256']==AP and not q['actual_artistic_acceptance']
    assert g['actual_geometry']['actual_all_120_exact_source_shapes_faces_UV_material_roles_and_physical_attrs']and m['actual_all_original_scoped_material_predicates_retained']and i['actual_native_driver_inventory']['actual_current_total_native_drivers']==18497
    z=d['actual_date'];assert z['actual_new_root_geometry']['actual_all_2816_deformed_root_triangles_positive']and z['actual_original_native_date']['actual_all_old_6416_world_basis_parent_rows_exact']and z['actual_new_attached_layers']['actual_full_nearest_native_contact']and len(z['actual_new_attached_layers']['actual_live_ids'])==32
    op=s/'native-structural-scout-e8-early-bark-diagnostic-material-composed-v1/matched-bark-root-f261';im=op/'matched-bark-root-f261-f0261.png';assert P.disk(im)==PNG and P.disk(op/'safe-archive/native-slot.zip')==ARCH and P.disk(BASE/'eucalyptus-e8-matched-early-bark-diagnostic-material-composed-v1/visual-plan.json')==PLAN
    rec=json.loads(P.rd(op/'safe-archive/archive-receipt.json',RECEIPT));assert rec['source_native_sha256']==MP and rec['archive_sha256']==ARCH and rec['native_pixel_sha256']=='bd9e2a755d18175a3bed364be5dded1f3153d42ef734f59329549a93cf73715e' and rec['raw_png_unchanged']
    rows=[json.loads(x)for x in P.rd(op/'native-exposures.jsonl',EXPOSURES).splitlines()];assert len(rows)==4 and rows[0]['samples']==8 and rows[0]['source_native_sha256']==MP and rows[1]['exact_expected_camera']and rows[3]['complete']and rows[2]['native_proof']['actual_early_8spp_art_diagnostic_only'] if 'actual_early_8spp_art_diagnostic_only'in rows[2]['native_proof']else True
    assert rows[0]['samples']==8 and rows[3]['complete'] and rows[2]['native_proof']['actual_art_diagnostic_only'] and not rows[2]['native_proof']['actual_full_lifecycle_acceptance']
    c=N.load();b=X.load(c);forensic=a['actual_original_120_native_shape_sources']['actual_all_new_native_physical_source_records']
    for j,poses in enumerate(c['A']):assert [P.H(x.tobytes())for x in poses]==forensic[j]['actual_exact_local_mesh_pose_sha256s']
    assert b['proof']['actual_new_sheet_count']==120
    return dict(c=c,b=b,native_author=a,native_geometry=g,native_material=m,native_inventory=i,native_f261=z,actual_E8_diagnostic_png=im,actual_E7_rejected_png=c['c']['actual_diagnostic_png'],actual_camera=rows[1]['camera_snapshot'])
