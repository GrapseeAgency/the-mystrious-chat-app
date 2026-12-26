"""Source-only whole-tree/phone review framing for the exact same Maple.
Use actual immutable existing V12 Garden portrait fixed camera source pose
and actual V15 mature wood + actual mature leaf mounts/native prototype.
No camera/body mutation. A separately named temporary inspection camera has
same original position/orientation and honest lens/shift to fit the whole
crown and roots, never zoom crop. Native evaluated camera and visual gate
mandatory after actual combined source acceptance.
"""
import sys,json,hashlib,math,struct,runpy,collections,importlib.util
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;MASTER='f619f322f3820785b36a4d72781c186896182923ac07bdd8bf73a0c2bbadd693';P15='a856456324e693de777035444f0a1a3c8ddc03b0ed9fad24839f022e95fd4bdb';W15='f0d8461bda7a45198c55a0e486c380fe08e254259a0bc506ab63d1a56cbd3e84';L14='1dc951f09e21f32e31b7144fc645c4b60279be2be1f8670d2ca3adcd37438fb0';F11='d6a3e3854d6a006f19416c80fe032614d2ee314240bcef5611af570b5c4005f2';PRO='bc5a76f7544e9e47364a93011a05dc865408775a7ef6b740a8aa60b260cefee4'
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(n,p,h):
    assert disk(p)==h;s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def Euler(a):
    x,y,z=a;cx,sx=math.cos(x),math.sin(x);cy,sy=math.cos(y),math.sin(y);cz,sz=math.cos(z),math.sin(z)
    return np.array([[cz*cy,cz*sy*sx-sz*cx,cz*sy*cx+sz*sx],[sz*cy,sz*sy*sx+cz*cx,sz*sy*cx-cz*sx],[-sy,cy*sx,cy*cx]])
def source_camera(R,name):
    o=R.obj('OB'+name);c=R.one(R.field_ptr(o,'*data'),'Camera');f=R.fields('Object');g=R.fields('Camera')
    assert not R.field_ptr(o,'*adt') and not R.field_ptr(o,'*parent')
    def a(k):off,w,t=f[k];assert t=='float';return list(struct.unpack_from('<'+'f'*(w//4),R.raw,o[-2]+off))
    def b(k):off,w,t=g[k];assert t=='float';return struct.unpack_from('<f',R.raw,c[-2]+off)[0]
    rotmode=struct.unpack_from('<h',R.raw,o[-2]+f['rotmode'][0])[0];kind=R.raw[c[-2]+g['type'][0]];sensorfit=R.raw[c[-2]+g['sensor_fit'][0]]
    assert rotmode==1 and kind==0 and sensorfit==2 and a('dloc[3]')==[0.,0.,0.]and a('drot[3]')==[0.,0.,0.]and a('dscale[3]')==[1.,1.,1.]
    pos=a('loc[3]');rot=a('rot[3]');M=np.eye(4);M[:3,:3]=Euler(rot);M[:3,3]=pos
    return dict(name=name,location=pos,actual_static_euler_xyz=rot,source_static_world_matrix=M.tolist(),perspective=True,sensor_fit_vertical=True,original_lens=b('lens'),sensor_x=b('sensor_x'),sensor_y=b('sensor_y'),source_shift=[b('shiftx'),b('shifty')],clip_start=b('clipsta'),clip_end=b('clipend')),M
def bounds(body,leaf,rad,M):
    R=M[:3,:3];o=M[:3,3];X=(body-o)@R;Y=(leaf-o)@R;D=-X[:,2];E=-Y[:,2];assert min(D)>0 and min(E-rad)>0
    X0=X[:,:2]/D[:,None];lo=X0.min(0);hi=X0.max(0)
    for i in (0,1):
        b=np.stack([(Y[:,i]-rad)/(E-rad),(Y[:,i]-rad)/(E+rad),(Y[:,i]+rad)/(E-rad),(Y[:,i]+rad)/(E+rad)],1)
        lo[i]=min(lo[i],float(b.min()));hi[i]=max(hi[i],float(b.max()))
    return lo,hi
def main(out):
    assert not out.exists()
    native=BASE/'japanese-maple/native-author-guarded-adult-year-v12-material-binding-fixed/Japanese-Maple-Adult-Year-V12.blend';assert disk(native)==MASTER
    m=BASE/'japanese-maple/root-and-growth-combined-source-v15-expectations';assert disk(m/'source-proof.json')==P15 and disk(m/'root-and-persistent-growth-combined-wood-poses.f32')==W15
    f=BASE/'japanese-maple/v11-native-expectations/wood-faces.json';assert disk(f)==F11;F=json.loads(f.read_bytes());ids=sorted({x for p in F for x in p});body=np.fromfile(m/'root-and-persistent-growth-combined-wood-poses.f32','<f4').reshape(15,53505,3)[-1,ids].astype('f8')
    leafp=BASE/'japanese-maple/persistent-growth-transport-study-v1/original-leaf-poses.f32';assert disk(leafp)==L14;contract=json.loads((BASE/'maple-persistent-growth-native-v1/native-contract.json').read_bytes());k=contract['actual_original_27_old_leaf_key_names'].index('Authored pose 480');leaf=np.fromfile(leafp,'<f4').reshape(27,3306,3)[k].astype('f8')
    l=BASE/'japanese-maple/adult-leaf-source-seat-evidence-verified-v1';lp=json.loads((l/'source-proof.json').read_bytes());a=l/'all-source-seat-distance-records.json';assert disk(a)==lp['local_all_exact_triangle_correspondences']['sha256'];q=json.loads(a.read_bytes());keep=np.array([not x['actual_leaf_early']for x in q]);assert sum(keep)==3304;leaf=leaf[keep];sizes=np.array([x['actual_original_leaf_size_m']for x in q])[keep]
    P=load('actual_native_sdna',BASE/'maple-v12-adult-phenology-source-v1/maple_v12_phenology_source.py','9e897e2ebd1c21c625deb73b01bf07fe8b6e64da8a724c89efe60b821f63491f');helper=BASE/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert disk(helper)=='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d'
    r=P.Reader.__new__(P.Reader);api=runpy.run_path(str(helper),run_name='actual_v12_camera_sdna');r.raw=api['decode'](native);r.blocks=list(api['blocks'](r.raw));d=next(x for x in r.blocks if x[0]==b'DNA1');r.N,r.T,r.S,r.SS=api['sdna'](r.raw[d[-2]:d[-1]]);r.index=collections.defaultdict(list)
    for x in r.blocks:
        if x[2]:r.index[x[2]].append(x)
    r.layout={}
    proto=r.obj('OBOriginal Slot01 3D surface → bounded spatial LOD');me,cnt=r.mesh(proto);off=me[-2]+r.fields('Mesh')['vdata'][0];n=struct.unpack_from('<i',r.raw,off+r.fields('CustomData')['totlayer'][0])[0];lay=r.one(r.ptr(off),'CustomDataLayer')
    raw=None
    for i in range(n):
        a=lay[-2]+i*120;name=r.raw[a+32:a+100].split(b'\0',1)[0].decode()
        if name=='position':raw=r.data(r.ptr(a+104),cnt[0]*12)
    assert H(raw)==PRO and cnt[0]==564
    pv=np.frombuffer(raw,'<f4').reshape(-1,3);chord=float(np.max(np.linalg.norm(pv-pv[0],axis=1)));rad=sizes*chord+0.01
    C,M=source_camera(r,'Garden portrait • independent fixed telephoto');lo,hi=bounds(body,leaf,rad,M);rr=hi-lo;mid=(hi+lo)*.5
    fits=[]
    for name,width,height in [('phone-full-tree-portrait',432,832),('whole-tree-orchard-review',432,432)]:
        aspect=width/height;sy=C['sensor_y'];old=C['original_lens'];lens=min(.82*sy*aspect/rr[0],.84*sy/rr[1]);source_fill=[rr[0]*old/(sy*aspect),rr[1]*old/sy];fill=[rr[0]*lens/(sy*aspect),rr[1]*lens/sy];shift=[mid[0]*lens/sy,mid[1]*lens/sy]
        assert max(fill)<=.841 and min(fill)>0.;fits.append(dict(shot_name=name,actual_width=width,actual_height=height,original_source_camera_body_and_leaf_conservative_fill_fraction=source_fill,new_inspection_same_view_lens_mm=lens,new_inspection_shift_xy=shift,actual_conservative_body_and_leaf_fill_fraction=fill,actual_source_body_and_all_3304_mature_leaf_mount_extent_not_cropped=True,actual_native_post_world_to_camera_projection_required=True))
    z=dict(scope='Actual stored camera source, current same mature crown/wood and actual existing leaf prototype conservative physical fit. Separate proposed inspection camera, prior three original sources/optics remain exact. Native reviewed no-crop and image required.',source_exact_V12_master_sha256=MASTER,source_exact_V15_mature_root_growth_candidate_sha256=P15,actual_original_fixed_camera=C,actual_exact_source_mature_wood_used_vertex_count=len(ids),actual_mature_source_body_bbox_m=[body.min(0).tolist(),body.max(0).tolist()],actual_native_old_adult_leaf_mount_count=len(leaf),actual_conservative_native_prototype_max_physical_old_leaf_radius_m=float(rad.max()),actual_original_noncropped_body_and_leaf_camera_ratio_bounds=[lo.tolist(),hi.tolist()],actual_comparable_season_dates=[721,750,770,810,845,880,930,970,1085],actual_two_distinct_same_view_camera_fit_plans=fits,actual_no_camera_source_changes=True,actual_native_visual_acceptance=False)
    with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
    print(disk(out),out.stat().st_size,json.dumps(fits))
if __name__=='__main__':assert len(sys.argv)==2;main(Path(sys.argv[1]))
