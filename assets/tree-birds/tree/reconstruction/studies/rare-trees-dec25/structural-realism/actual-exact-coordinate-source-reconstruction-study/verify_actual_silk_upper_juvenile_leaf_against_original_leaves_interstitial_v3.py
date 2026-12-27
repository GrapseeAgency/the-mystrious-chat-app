"""Actual new nine-actor Silk juvenile upper-leader source versus existing
real old leaf actors from exact reconstructed supported native SDNA local
curves, actual owner transforms and exact seven donor meshes/daylit keys.
Both face fans, exact narrow closest physical witness. All 250 active original half-dates, daylit source geometry only.
"""
from pathlib import Path
from scipy.spatial.transform import Rotation
import sys,json,hashlib
import numpy as np
import verify_recovered_root_upper_continuous_world_merge_v1 as orig
from root_source_triangle_closest_witness_v1 import closest
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(x):return hashlib.sha256(np.ascontiguousarray(x).tobytes()).hexdigest()
def rot(x):
    a,b,c=np.moveaxis(x,-1,0);sa,ca=np.sin(a),np.cos(a);sb,cb=np.sin(b),np.cos(b);sc,cc=np.sin(c),np.cos(c)
    return np.stack([cc*cb,cc*sb*sa-sc*ca,cc*sb*ca+sc*sa,sc*cb,sc*sb*sa+cc*ca,sc*sb*ca-cc*sa,-sb,cb*sa,cb*ca],axis=-1).reshape(-1,3,3)
def main(base,out):
    assert not out.exists();D=Path(__file__).resolve().parent
    pp=D/'actual-silk-upper-juvenile-leaf-source-v3/actual-silk-upper-juvenile-leaf-source-receipt.json';pn=pp.parent/'actual-silk-upper-juvenile-leaf-source-v1.npz';assert sha(pp)=='7a373ecfb032719811520efa03d07e95409b58bdf3e81b0179064f87a71693ea'and sha(pn)=='4186909d7a8499d205f025f64a6eb840ebd108489341a92f7a22e242203295e7'
    P=json.loads(pp.read_bytes());oldroot=D/'actual-silk-existing-leaf-actions-pure-v1';op=oldroot/'actual-silk-existing-leaf-source-actions-receipt.json';oz=oldroot/'actual-silk-existing-leaf-source-actions.npz'
    assert sha(op)=='e7076f892dc1f5b7d2f026b74c26b275f16805b9c2fb91fa72fde8713ab2250c'and sha(oz)=='3d5a3acbdce202c3489815cf68d9749c4031c05af6b92bbec432daec19924fa1'
    A=json.loads(op.read_bytes());assert A['actual_existing_leaf_actors']==3081
    exp=D/'actual-silk-native-organ-donor-numeric-pure-v3/actual-silk-organ-donor-source-numeric-receipt.json';ez=exp.parent/'actual-silk-organ-donor-source-numeric.npz';assert sha(exp)=='055261f74962297983f1f8e93fd70f3ffffe64b8e1ee21707e913b20e50c6f23'and sha(ez)=='21d71f6d4172076d386f26510491e493aa5fa8b3f5a1b07d82e043be7a35387d'
    EX=json.loads(exp.read_bytes());donors={}
    E=orig.binding(base,'silk');K=E['K'];owner=orig.owner_path(base,'silk');assert sha(owner)==orig.OWNER_PINS['silk']['owner_archive_sha']
    def faces(c,off,fan):
        rows=[]
        for j in range(len(off)-1):
            q=c[off[j]:off[j+1]].tolist();q=q if fan==0 else q[1:]+q[:1];rows.extend((q[0],q[k],q[k+1])for k in range(1,len(q)-1))
        return np.asarray(rows,dtype='i4')
    with np.load(ez,allow_pickle=False)as z:
        for r in EX['rows']:
            if not r['donor'].startswith('Native twice-divided'):continue
            k=r['archive_tag'];v=z[k+'_positions'];assert hd(v)==r['actual_original_position_sha256'];c=z[k+'_corners'];o=z[k+'_offsets']
            donors[r['donor']]=(v.astype('f8'),[faces(c,o,f)for f in (0,1)],float(np.linalg.norm(v,axis=1).max()))
    assert len(donors)==7
    with np.load(pn,allow_pickle=False)as z:
        new=[]
        for i,r in enumerate(P['rows']):
            q=z[f'leaf_{i:02d}_location'];m=z[f'leaf_{i:02d}_rotation_matrix'];g=z[f'leaf_{i:02d}_scale']
            assert hd(q)==r['actual_location_sha256']and hd(m)==r['actual_rotation_matrix_sha256']and hd(g)==r['actual_scale_sha256']
            qq=Rotation.from_matrix(m).as_quat().astype('f4')
            for j in range(1,len(qq)):
                if np.dot(qq[j-1],qq[j])<0.:qq[j]*=-1.
            new.append((r,q,qq,g))
    times=tuple(np.arange(115.5,365.,1.,dtype="f8"))
    # Read exact original old source action arrays once. Sample all 13 dates
    # and actual owner transformations; no per-actor source graph rerun.
    oldrows=[];times0=np.asarray(times,dtype='f8')
    with np.load(oz,allow_pickle=False)as z,np.load(owner,allow_pickle=False)as o:
        for r in A['rows']:
            C=r['actual_native_curves'];sc={}
            for p in ('location','rotation_euler','scale','hide_render','hide_viewport'):
                vals=[]
                for j in range(1 if p.startswith('hide')else 3):
                    q=z[C[p+':'+str(j)]['array']];assert hd(q)==C[p+':'+str(j)]['sha256']
                    vals.append(q[np.clip(np.searchsorted(q[:,0],times0,'right')-1,0,len(q)-1),1]if p.startswith('hide')else np.interp(times0,q[:,0],q[:,1]))
                sc[p]=np.column_stack(vals)
            i=r['axis'];assert np.array_equal(sc['hide_render'],sc['hide_viewport'])
            if i<7:g=np.ones(len(times));l=np.zeros((len(times),3));owner_visible=np.ones(len(times),bool)
            else:
                k=f'axis_{i:04d}';d=o[k+'_dates'];g=np.interp(times0,d,o[k+'_uniform_scale']);l=np.column_stack([np.interp(times0,d,o[k+'_location'][:,j])for j in range(3)]);owner_visible=times0>=d[1]
            visible=(sc['hide_render'][:,0]<.5)&owner_visible&(sc['scale'].max(1)*g>.03)
            oldrows.append((r,sc['location']*g[:,None]+l,sc['scale']*g[:,None],rot(sc['rotation_euler']),visible))
    def contacts(a,b):
        al=a.min(1);ah=a.max(1);bl=b.min(1);bh=b.max(1);ai=np.flatnonzero(np.all((al<=bh.max(0)+K['TOL'])&(ah>=bl.min(0)-K['TOL']),axis=1));bi=np.flatnonzero(np.all((bl<=ah.max(0)+K['TOL'])&(bh>=al.min(0)-K['TOL']),axis=1))
        if not len(ai)or not len(bi):return [],0
        hit,n= [],0
        # Exact triangle AABB broad in bounded batches; no omitted pairs.
        for start in range(0,len(ai),256):
            ia=ai[start:start+256];ii,jj=np.nonzero(np.all((al[ia,None,:]<=bh[bi][None,:,:]+K['TOL'])&(bl[bi][None,:,:]<=ah[ia,None,:]+K['TOL']),axis=2));ix=ia[ii];jx=bi[jj];n+=len(ix)
            if not len(ix):continue
            m=K['sat'](a[ix],b[jx])
            for i,j in zip(ix[m],jx[m]):
                d,p,q=closest(a[i],b[j])
                if d<=K['TOL']+1.e-10:hit.append([int(i),int(j),float(d)])
        return hit,n
    rows=[];held=[];total=0
    for k,f in enumerate(times):
        failures=[];checks=0;oldbroad=0
        for r,q,m,g in new:
            j=int(f)-1;scale=float((g[j]+g[j+1])*.5)
            if scale<.03:continue
            v,ti,_=donors[r['actual_source_donor']];x=v@Rotation.from_quat((m[j].astype('f8')+m[j+1].astype('f8'))*.5).as_matrix().T*scale+(q[j].astype('f8')+q[j+1].astype('f8'))*.5;lo,hi=x.min(0),x.max(0)
            for ro,l,sc,rr,vis in oldrows:
                if not vis[k]:continue
                y0,yi,rad=donors[ro['source_donor']];c=l[k];R=rad*float(sc[k].max())
                if np.any(c+R<lo-2.e-7)or np.any(c-R>hi+2.e-7):continue
                oldbroad+=1;y=(y0*sc[k])@rr[k].T+c
                if np.any(y.max(0)<lo-2.e-7)or np.any(y.min(0)>hi+2.e-7):continue
                for fan in(0,1):
                    hit,n=contacts(x[ti[fan]],y[yi[fan]]);checks+=n
                    if hit:failures.append(dict(frame=f,new_leaf=r['actor'],existing_original_leaf=ro['actor'],fan=fan,actual_true_contact_pairs=len(hit),first_actual_witnesses=hit[:5]))
        rows.append(dict(frame=f,actual_original_leaf_broad_pairs=oldbroad,actual_narrow_triangle_pairs=checks,actual_focal_leaf_intersections=failures));held.extend(failures);total+=checks
    res=dict(scope='Actual new nine juvenile leaf source all 250 active interstitial half-date original existing daylit leaf surface contact proof from exact local supported source action and original donor shapes. No unrelated wood, subhalfdate, alternate fold or native optical claim here.',species='silk',actual_source_new_leaf_plan_sha256=sha(pp),actual_existing_native_leaf_action_export_sha256=sha(op),actual_focal_dates=len(times),actual_actual_narrow_triangle_pairs=total,actual_focal_new_vs_old_leaf_contact_held_rows=held,actual_focal_new_vs_existing_leaf_contacts_clear=not held,rows=rows)
    out.write_text(json.dumps(res,indent=2)+'\n');print(json.dumps({k:v for k,v in res.items()if k not in ('rows','actual_focal_new_vs_old_leaf_contact_held_rows')}))
    if held:raise SystemExit(3)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
