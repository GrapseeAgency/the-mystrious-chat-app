"""New genuine juvenile Silk upper-leader compound-leaf cohort. Actual existing
material ring side-edge stations, never unsupported latent tip or axial center.
A fixed source surface meridian point is exactly on both native quad fans.
Actual physical source radius/segment controls emergence; individual leaf
growth and decline, no reused adult cohort and no source owner changes.
Source plan only pending real donor geometry/contact/native inspection.
"""
from pathlib import Path
import json,hashlib,sys,math
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as original
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def smooth(v):
    x=np.clip(v,0.,1.);return x*x*(3.-2.*x)
def main(base,out):
    assert not out.exists();D=Path(__file__).resolve().parent
    prior=D/'actual-rebuilt-living-crown-silk-stock-v1/actual-rebuilt-living-crown-native-stock-receipt.json'
    assert sha(prior)=='f3a0f4d946347ac994856ce671715774928872aa22139c5a69ea6a03dca0e2db';r=json.loads(prior.read_bytes())
    donors={x['mesh']:x for x in r['actual_native_source_donors'] if x['mesh'].endswith(('00','01'))and x['mesh'].startswith('Native twice-divided')}
    assert len(donors)==2
    E=original.binding(base,'silk');d,raw=E['original'][0];v=E['combined'][0];assert v.shape[1:3]==(13,11)
    dates=np.arange(1,841,dtype='f4');source=np.array([E['sample'](d,v,float(f))for f in dates],dtype='f8')
    c=source.mean(2);rows=[];A={}
    stations=(.435,.465,.525,.565,.615,.665,.715,.765,.815,.865,.915,.955)
    for i,t in enumerate(stations):
        u=t*(v.shape[1]-1);j=int(u);w=u-j;sector=(2+4*i+(i//3))%11
        # Stable actual mesh edge shared by both native quad fan choices.
        anchor=source[:,j,sector]*(1-w)+source[:,j+1,sector]*w
        center=c[:,j]*(1-w)+c[:,j+1]*w;rad=anchor-center;dist=np.linalg.norm(rad,axis=1)
        seg=c[:,j+1]-c[:,j];length=np.linalg.norm(seg,axis=1)
        birth_idx=np.flatnonzero((dist>=.00065)&(length>=.015))[0];birth=int(dates[birth_idx]);assert birth<350
        start=birth+2+(i%3);full=start+24+3*(i%4);fade0=max(full+38,276+5*i);fade1=fade0+28+2*(i%4)
        fac=(.78+.11*math.sin(i*1.73)+.025*(i%3))*smooth((dates-start)/(full-start))*(1-smooth((dates-fade0)/(fade1-fade0)))
        assert np.all(fac[dates<=start]==0)and np.all(fac[dates>=fade1]==0)and fac.max()>0
        R=[];outdot=[];updot=[]
        for q,rr,ll in zip(rad,seg,length):
            tangent=rr/ll if ll>1.e-8 else np.array((0.,0.,1.));n=q-np.dot(q,tangent)*tangent
            if np.linalg.norm(n)<=1.e-10:n=np.array((math.cos(sector*2*math.pi/11),math.sin(sector*2*math.pi/11),0.));n-=np.dot(n,tangent)*tangent
            n/=np.linalg.norm(n)
            slope=.16+.12*math.sin(i*1.31)
            y=n*math.cos(slope)+tangent*math.sin(slope);y/=np.linalg.norm(y)
            z=np.array((0.,0.,1.));z-=np.dot(z,y)*y
            if np.linalg.norm(z)<1.e-8:z=tangent-np.dot(tangent,y)*y
            z/=np.linalg.norm(z);x=np.cross(y,z);x/=np.linalg.norm(x);z=np.cross(x,y)
            m=np.stack((x,y,z),axis=1);assert np.linalg.det(m)>.9999999
            R.append(m);outdot.append(float(np.dot(y,n)));updot.append(float(np.dot(z,[0,0,1.])))
        R=np.asarray(R,dtype='f4');anchors=anchor.astype('f4');fac=fac.astype('f4')
        visible=fac>0;assert np.min(dist[visible])>=.00065 and np.min(length[visible])>=.015
        assert np.min(np.asarray(outdot)[visible])>.95
        tag=f'leaf_{i:02d}';A[tag+'_location']=anchors;A[tag+'_rotation_matrix']=R;A[tag+'_scale']=fac;A[tag+'_frame']=dates
        donor=f'Native twice-divided compound leaf • {i%2:02d}'
        rows.append(dict(actor=f'Juvenile upper leader compound leaf | {i:02d}',axis=0,actual_parent_material_station=t,actual_parent_edge_ring_ids=[j,j+1],actual_parent_edge_sector=sector,actual_parent_edge_fraction=w,actual_first_physically_supported_date=birth,actual_birth_scale_zero=start,actual_full_expansion_date=full,actual_natural_decline_start=fade0,actual_decline_zero=fade1,actual_source_donor=donor,actual_source_donor_position_sha256=donors[donor]['coordinate_sha256'],actual_source_donor_fold_sha256=donors[donor]['actual_native_folded_source_sha256'],actual_visible_dates=int(visible.sum()),actual_minimum_living_parent_radius_m=float(dist[visible].min()),actual_minimum_living_parent_segment_length_m=float(length[visible].min()),actual_living_outward_rachis_minimum_dot=float(np.asarray(outdot)[visible].min()),actual_location_sha256=hd(anchors),actual_rotation_matrix_sha256=hd(R),actual_scale_sha256=hd(fac),actual_parent_skin_shared_edge_exact=True))
    npz=out.parent/'actual-silk-upper-juvenile-leaf-source-v1.npz';assert not npz.exists();np.savez_compressed(npz,**A)
    report=dict(scope='Distinct actual source juvenile upper leader leaf plan: fixed native shared side-edge bark material anchors from exact original+candidate rings, live radius and segment gates, independent gradual individual expansion/decline. Adult owner and seasonal clocks untouched. Actual donor/wood/other organs native contact and optical proof pending.',species='silk',actual_original_ring_archive_sha256=sha(E['arr']),actual_existing_verified_nursery_donor_stock_sha256=sha(prior),actual_source_new_leaf_cohort_count=len(rows),actual_new_leaf_visible_date_pairs=sum(x['actual_visible_dates']for x in rows),actual_minimum_parent_radius_m=min(x['actual_minimum_living_parent_radius_m']for x in rows),actual_minimum_parent_segment_m=min(x['actual_minimum_living_parent_segment_length_m']for x in rows),actual_donor_and_optical_contact_proof_held=True,actual_source_archive_sha256=sha(npz),actual_source_archive_bytes=npz.stat().st_size,rows=rows)
    out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='rows'}))
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
