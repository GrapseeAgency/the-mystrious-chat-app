"""Actual Jacaranda material-space cortical coordinate and maturity atlas.
Source geometry/owners exact; actual repaired early root hosts included. Stable native topology point coordinates follow
each woody material station across growth; native physical radius governs
gradual monotone age/lenticel response, never season reset. No visual claim.
Species basis: UFMT Campus Bosques species profile describes gray rough scaly mature bark; municipal Nova Lima species inventory describes thin irregular fissured gray-brown plates. NYBG herbarium Jacaranda cuspidifolia monograph notes twig lenticels mostly inconspicuous. Provisional requested taxon, not generic unrelated Fabaceae jacaranda.
"""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import reconstruct_archived_prior_wood_key_coordinates_v1 as source
import verify_recovered_root_upper_continuous_world_merge_v1 as original
from verify_actual_jac_grounded_early_six_roots_all_wood_halfdate_chunk_v1 import early_repair,tip_repair
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def smooth(v):
    q=np.clip(v,0.,1.);return q*q*(3.-2.*q)
def main(base,out):
    assert not out.exists()
    E=original.binding(base,'jac');p=original.owner_path(base,'jac');assert sha(p)==original.OWNER_PINS['jac']['owner_archive_sha']
    assert sha(E['arr'])==source.PINS['jac']['expected_ring_archive']
    A=base/'cerrado-jacaranda-study/v3-structural-native-author-attempt1/cerrado-jacaranda-native-v3-living-junctions.author.json';assert sha(A)=='965c6144f57c91de20395476b50e6e3a07f470dcbe6ba601ec972a36c0ca1220'
    hist=json.loads(A.read_bytes())['stable_axis_history'];arrays={};rows=[]
    with np.load(E['arr'],allow_pickle=False)as z,np.load(p,allow_pickle=False)as o:
        for i,w in enumerate(hist):
            assert i==w['id'];k=f'axis_{i:04d}';d=z[k+'_dates'];raw=z[k+'_rings'];v=E['combined'].get(i,raw)
            if 1<=i<=6:v=early_repair(base,tip_repair(v,i),d,i)
            mature=v[-1].astype('f8');c=mature.mean(1);rad=np.linalg.norm(mature-c[:,None,:],axis=2).mean(1);assert np.isfinite(rad).all()and min(rad)>0.
            # Real physical material arclength, seam-free cylindrical rest
            # coordinates. Stable ring order and original sector angle.
            arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]
            theta=np.arange(mature.shape[1])*2*np.pi/mature.shape[1]
            # Smooth trunk local pore coordinates use ring mean radius and
            # actual axis arclength; tiny terminal tips receive smaller pores.
            coords=np.stack((rad[:,None]*np.cos(theta),rad[:,None]*np.sin(theta),np.broadcast_to(arc[:,None],mature.shape[:2])),axis=-1).astype('f4')
            if i>=7:dd=o[k+'_dates'];g=o[k+'_uniform_scale'];born=int(dd[1])
            else:dd=np.array([1,840]);g=np.ones(2);born=int(w['born'])
            dates=np.unique(np.r_[d,dd,[1,840]]).astype('f4')
            scale=np.interp(dates,dd,g)
            radii=[];age=[];centerline=[]
            for f,s in zip(dates,scale):
                x=E['sample'](d,v,f);c0=x.mean(1);r=np.linalg.norm(x-c0[:,None,:],axis=2).mean(1)
                # Actual middle shaft material stations, exclude collar and
                # last needle-thin tip; conservative median surface radius.
                R=float(np.median(r[2:-2]))*s
                radii.append(R)
                years=max(0.,float(f)-born)
                developmental=smooth(years/115.)
                thickening=smooth((R-.0020)/.0280)
                maturity=float(developmental*(.08+.92*thickening))
                if i in range(1,7): maturity=max(.28,maturity)
                age.append(maturity);centerline.append(float(np.sum(np.linalg.norm(np.diff(c0,axis=0),axis=1)))*s)
            # Bark is cumulative living tissue maturity; tiny temporary
            # source taper settling must never reverse age or lenticels.
            age=np.maximum.accumulate(age).astype('f4')
            assert np.all(np.diff(age)>=0.)and np.min(age)>=0 and np.max(age)<=1.
            arrays[k+'_coord']=coords;arrays[k+'_frame']=dates;arrays[k+'_age']=age
            rows.append(dict(axis=i,native_actor=w['native_object'],source_stable_ring_sector_shape=list(coords.shape[:2]),actual_source_birth=born,source_mature_stable_material_coordinate_sha256=hd(coords),actual_age_knots=len(dates),actual_age_curve_sha256=hd(np.column_stack((dates,age)).astype('f4')),actual_minimum_maximum_shaft_radius_m=[min(radii),max(radii)],actual_first_last_maturity=[float(age[0]),float(age[-1])],actual_stable_material_arclength_m=float(arc[-1]),actual_no_age_reversal=True))
    archive=out.parent/'actual-jac-bark-cortical-atlas-v1.npz';assert not archive.exists()
    np.savez_compressed(archive,**arrays)
    report=dict(scope='Exact original reconstructed provisional Jacaranda mature ring-based seam-free cortical material coordinate and physical growth age curves. No native material author or optical acceptance. Biological reference used for material character, not measured lenticel spacing.',species='jac',actual_original_source_ring_archive_sha256=sha(E['arr']),actual_exact_owner_curves_sha256=sha(p),actual_old_source_actor_author_sha256=sha(A),actual_bark_atlas_archive_sha256=sha(archive),actual_bark_atlas_archive_bytes=archive.stat().st_size,actual_wood_axes=len(rows),actual_point_material_coordinates=sum(np.prod(x['source_stable_ring_sector_shape']).item()for x in rows),actual_age_knots=sum(x['actual_age_knots']for x in rows),actual_all_age_curves_monotone=True,rows=rows)
    out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='rows'}))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
