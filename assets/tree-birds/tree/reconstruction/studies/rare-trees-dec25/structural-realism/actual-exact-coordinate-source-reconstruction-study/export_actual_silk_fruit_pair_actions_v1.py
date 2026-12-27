"""Actual no-save same-site Silk green/dry source numerical export after
supported emergence independently stocked. Every old real fruit actor and
its actual native local action and existing identical donor geometry only.
Exact old same-site census identifies all existing original pairs.
"""
from pathlib import Path
import json,hashlib,sys
import bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verify_reauthored_v1_native_editable_stock_v1 import coords
from author_reconstructed_supported_emergence_v1 import lookup,boolean_curves,preserve_local
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def main(base,P,SHA,ST,out):
    assert sha(P)==SHA and Path(bpy.data.filepath).resolve()==P
    D=Path(__file__).resolve().parent;stock=D/'actual-rebuilt-supported-emergence-silk-stock-v3/actual-rebuilt-supported-emergence-stock-receipt.json'
    assert sha(stock)==ST
    s=json.loads(stock.read_bytes());a=json.loads(P.with_suffix('.author.json').read_bytes());assert s['master_sha256']==a['sha256']==SHA and s['actual_supported_emergence_stock_pass'] and s['actual_native_20um_visible_and_forced_matrix_predicate_exact']
    C=base/'structural-realism/actual-seasonal-organ-continuity-study/actual-seasonal-census-v2-attempt1/silk.json';assert sha(C)=='64d3673b6ed74d02276c97aca97b8d8b6feba7aaad6f5d1f42172019aa5a320d'
    ce=json.loads(C.read_bytes());assert ce['actual_paired_existing_fruit_sites']==118
    hist=a['stable_axis_history'];orgs={x['name']:x for x in a['fruit_anchor_witnesses']};assert len(orgs)==236
    arrays={};rows=[];donors={}
    for i,old in enumerate(ce['actual_old_pair_sites']):
        tag=f'pair_{i:03d}';pair=[]
        for k in ('green','dry'):
            n=old[k+'_actor'];w=orgs[n];o=bpy.data.objects[n];assert w['axis']==old['axis'] and w['station']==old['station'] and bool(w['dry'])==(k=='dry')
            assert o.parent==bpy.data.objects[hist[w['axis']]['native_object']] and o.parent_type=='OBJECT' and not o.modifiers and not o.constraints
            m=o.data;name=m.name;assert name==old[k+'_donor']and not m.shape_keys
            v=coords(m.vertices,'co',3);corner=coords(m.loops,'vertex_index',1,'i4').reshape(-1);off=np.r_[coords(m.polygons,'loop_start',1,'i4').reshape(-1),len(corner)].astype('i4');mi=coords(m.polygons,'material_index',1,'i4').reshape(-1)
            if name not in donors:
                dk=f'donor_{len(donors):02d}';arrays[dk+'_v']=v;arrays[dk+'_corner']=corner;arrays[dk+'_off']=off;arrays[dk+'_mat']=mi
                donors[name]=dict(tag=dk,name=name,counts=[len(v),len(m.polygons),len(corner)],positions_sha256=hd(v),corner_sha256=hd(corner),face_offset_sha256=hd(off),actual_face_material_index_sha256=hd(mi),native_material_names=[x.name for x in m.materials])
            row=dict(kind=k,actor=n,donor=name,axis=w['axis'],station=w['station'],actual_native_local_nonvisibility_action_fingerprint=preserve_local(o),actual_native_visibility_curve_sha256=hd(boolean_curves(o)),actual_native_curves={})
            for path in ('location','rotation_euler','scale','hide_render','hide_viewport'):
                for j in range(1 if path.startswith('hide')else 3):
                    f=lookup(o,path,j);x=coords(f.keyframe_points,'co',2);assert np.all(np.diff(x[:,0])>0)and all(y.interpolation==('CONSTANT'if path.startswith('hide')else'LINEAR')for y in f.keyframe_points)
                    key=tag+'_'+k+'_'+path+'_'+str(j);arrays[key]=x;row['actual_native_curves'][path+':'+str(j)]=dict(array=key,sha256=hd(x),n=len(x))
            pair.append(row)
        g,d=pair;gd=donors[g['donor']];dd=donors[d['donor']];assert gd['positions_sha256']==dd['positions_sha256']and gd['corner_sha256']==dd['corner_sha256']and gd['face_offset_sha256']==dd['face_offset_sha256']and gd['actual_face_material_index_sha256']==dd['actual_face_material_index_sha256']
        assert gd['native_material_names'][1:]==dd['native_material_names'][1:]and gd['native_material_names'][0]!=dd['native_material_names'][0]
        rows.append(dict(tag=tag,axis=old['axis'],station=old['station'],historical_overlap_dates=old['actual_double_visible_dates'],green=g,dry=d))
    assert len(rows)==118
    npz=out/'actual-silk-fruit-pair-source-actions.npz';rec=out/'actual-silk-fruit-pair-source-actions-receipt.json';assert not npz.exists()and not rec.exists()
    np.savez_compressed(npz,**arrays)
    report=dict(scope='Actual reconstructed Silk 118 physically identical green/dry fruit peer sites and exact existing native local actions source numeric export; no native save or render, corrected single-shell prospective source separate.',species='silk',actual_native_parent_sha256=SHA,actual_native_stock_sha256=ST,actual_historical_original_same_site_census_sha256=sha(C),actual_native_pair_sites=len(rows),actual_source_archive_sha256=sha(npz),actual_source_archive_bytes=npz.stat().st_size,donors=donors,rows=rows)
    rec.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='rows'}),flush=True)
    assert sha(P)==SHA and sha(stock)==ST
if __name__=='__main__':
    p,h,s,o,permit=sys.argv[sys.argv.index('--')+1:];assert permit=='ROOT_COORDINATED_SILK_ACTUAL_FRUIT_PAIR_NUMERIC_EXPORT_ONLY';main(Path(__file__).resolve().parents[2],Path(p).resolve(),h,s,Path(o).resolve())
