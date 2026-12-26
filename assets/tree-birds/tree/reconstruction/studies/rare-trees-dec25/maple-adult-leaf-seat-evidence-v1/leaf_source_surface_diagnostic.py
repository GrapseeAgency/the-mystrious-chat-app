"""Exact current Maple stored mature leaf mount distances to real closed wood.
No native evaluation or visual claim. A rigorous triangle nearest-point
certificate, not vertex-only or guessed biological remapping. Use only to
identify a real gap for later native adult cohort attachment diagnosis.
"""
import sys,json,hashlib,math,struct,importlib.util
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
sys.dont_write_bytecode=True
BASE=Path(__file__).resolve().parent.parent
MASTER='e80fac8c82ca68e5a26c05452dd0ce3ab4ff1e6881b419b1c66c23a8264deb54';STOCK='b8cbaca95a32075f175aeda15a3da69cf49b31cd80e9d9ed91801a64f84c6f20';PURE='33a004036924bdab8d4412461e29b8b343d0976b48c742fad0dd52f8f750daf0';V12='c714f385d76b10d0dde1c8fe58ffbd1eef3bbb7f609f0360911f4ec47dea730b';PARSER='9e897e2ebd1c21c625deb73b01bf07fe8b6e64da8a724c89efe60b821f63491f';HELPER='b62e1ede164119e498151aa16ccf327d4380c71eb4415ac8aa6ad617dcad365d'
def H(b):return hashlib.sha256(b).hexdigest()
def disk(p):
    with Path(p).open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def f32(p):return np.asarray(p,dtype='<f4').tobytes()
def js(q):return json.dumps(q,sort_keys=True,separators=(',',':')).encode()
def rows(R,mesh,count):
    off=mesh[-2]+R.fields('Mesh')['vdata'][0];n=struct.unpack_from('<i',R.raw,off+R.fields('CustomData')['totlayer'][0])[0];la=R.one(R.ptr(off),'CustomDataLayer');assert la[1]==120*n
    result=[]
    for i in range(n):
        a=la[-2]+i*120;name=R.raw[a+32:a+100].split(b'\0',1)[0].decode();ty=struct.unpack_from('<i',R.raw,a)[0]
        if name=='position':assert ty==48;result.append(np.frombuffer(R.data(R.ptr(a+104),count*12),'<f4').reshape(count,3).copy())
    assert len(result)==1;return result[0]
def closest_tri(p,T):
    a,b,c=T[:,0],T[:,1],T[:,2];e=b-a;f=c-a;ap=p-a;d00=np.einsum('ij,ij->i',e,e);d01=np.einsum('ij,ij->i',e,f);d11=np.einsum('ij,ij->i',f,f);d20=np.einsum('ij,ij->i',ap,e);d21=np.einsum('ij,ij->i',ap,f);det=d00*d11-d01*d01
    v=np.divide(d11*d20-d01*d21,det,out=np.zeros(len(T)),where=det>1e-35);w=np.divide(d00*d21-d01*d20,det,out=np.zeros(len(T)),where=det>1e-35);u=1-v-w;inside=(det>1e-35)&(u>=0)&(v>=0)&(w>=0);q=a+v[:,None]*e+w[:,None]*f;dist=np.where(inside,np.sum((q-p)**2,axis=1),np.inf);bary=np.c_[u,v,w]
    for i,j in ((0,1),(1,2),(2,0)):
        A=T[:,i];B=T[:,j];E=B-A;L=np.sum(E*E,axis=1);s=np.clip(np.divide(np.sum((p-A)*E,axis=1),L,out=np.zeros(len(T)),where=L>1e-35),0.,1.);Q=A+s[:,None]*E;rr=np.sum((Q-p)**2,axis=1);choose=rr<dist;dist[choose]=rr[choose];q[choose]=Q[choose];bary[choose]=0.;bary[choose,i]=1-s[choose];bary[choose,j]=s[choose]
    k=int(np.argmin(dist));assert np.isfinite(dist[k])and abs(bary[k].sum()-1)<1e-8 and np.linalg.norm(q[k]-(T[k]*bary[k,:,None]).sum(0))<1e-8;return k,q[k],float(math.sqrt(dist[k])),bary[k]

def derive():
    old=BASE/'japanese-maple/native-author-guarded-structural-v11';master=old/'Japanese-Maple-Structural-V11.blend';stock=old/'reopen-proof.json';assert disk(master)==MASTER and disk(stock)==STOCK;receipt=json.loads(stock.read_bytes());assert receipt['independent_reopen']and receipt['native_sha256']==MASTER
    pc=BASE/'japanese-maple/v11-native-expectations';assert disk(pc/'source-proof.json')==PURE;v12=BASE/'japanese-maple/v12-adult-phenology-source-proof.json';assert disk(v12)==V12
    P=BASE/'maple-v12-adult-phenology-source-v1/maple_v12_phenology_source.py';helper=BASE/'maple-metadata-proof/clean_native_fileselect_metadata.py';assert disk(P)==PARSER and disk(helper)==HELPER
    spec=importlib.util.spec_from_file_location('maple_exact_stored_source',P);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);R=m.Reader(master,helper);leaf=m.leaf_authority(R);p=leaf['poses']['Authored pose 480'].astype('f8');fields=leaf['fields'];assert len(p)==3306 and np.all(leaf['poses']['Authored pose 366']==leaf['poses']['Authored pose 480'])
    o=R.obj('OBMaple V11 · organic living fork and roots');mesh,counts=R.mesh(o);assert counts[:3]==(53505,99797,49971);_,allpose=R.mesh_poses(mesh,counts[0]);V=allpose['Authored pose 366'].astype('f8');vsha=H(f32(V));assert vsha==next(x['actual_exact_pose_sha256']for x in receipt['actual_native_readback']['actual_15_shape_rows']if x['shape_key']=='Authored pose 366')
    F=json.loads((pc/'wood-faces.json').read_bytes());assert H(js(F))==receipt['actual_native_readback']['actual_new_topology_sha256'];T=[];fi=[]
    for i,f in enumerate(F):
        for j in range(1,len(f)-1):T.append((f[0],f[j],f[j+1]));fi.append(i)
    ids=np.asarray(T,'i4');tri=V[ids];used=np.unique(ids);ctr=tri.mean(1);rad=np.max(np.linalg.norm(tri-ctr[:,None,:],axis=2),axis=1);largest=float(rad.max());tree=cKDTree(ctr);vtree=cKDTree(V[used]);d0,near=vtree.query(p,k=1)
    # Every omitted triangle has centroid distance > d0 + its enclosing
    # radius, so its entire filled surface cannot beat the known source
    # vertex distance upper bound. This certifies truly nearest triangles.
    candidate=tree.query_ball_point(p,d0+largest+1e-10);actual=[]
    for i,(q,cand,upper)in enumerate(zip(p,candidate,d0)):
        cand=np.asarray(cand,'i4');sc=np.linalg.norm(ctr[cand]-q,axis=1)-rad[cand];sel=cand[sc<=upper+1e-10];assert len(sel)>0
        k,foot,dist,bary=closest_tri(q,tri[sel]);triid=int(sel[k]);assert dist<=upper+2e-10
        actual.append(dict(leaf_index=i,actual_leaf_early=bool(fields['leaf_early'][i]),actual_old_source_leaf_mount_m=q.tolist(),actual_original_leaf_size_m=float(fields['leaf_size'][i]),actual_old_source_wood_nearest_vertex_m=float(upper),actual_nearest_closed_wood_surface_distance_m=dist,actual_nearest_triangle_index=triid,actual_source_native_polygon_id=fi[triid],actual_source_triangle_vertex_ids=ids[triid].tolist(),actual_source_barycentric=bary.tolist(),actual_exact_source_wood_surface_point_m=foot.tolist(),actual_all_possible_nearer_triangles_considered=len(sel)))
    # Real native blade prototype petiole begins extremely near its origin;
    # its first vertex is not a hidden two-centimetre connector.
    pp=R.obj('OBOriginal Slot01 3D surface');pm,dim=R.mesh(pp);pv=rows(R,pm,dim[0]);assert dim[0]==564;nearest=int(np.argmin(np.linalg.norm(pv,axis=1)));v=pv[nearest];assert np.linalg.norm(v)<.0052
    adult=[x for x in actual if not x['actual_leaf_early']];assert len(adult)==3304;dist=np.asarray([q['actual_nearest_closed_wood_surface_distance_m']for q in adult]);summary=dict(count=len(adult),actual_surface_distance_percentile_m={str(p):float(np.percentile(dist,p))for p in (0,10,25,50,75,90,95,99,100)},actual_counts_above_m={str(z):int(np.sum(dist>z))for z in (.001,.003,.006,.01,.015,.02,.03,.04,.05)},actual_count_exceeding_own_leaf_prototype_nearest_origin_plus3mm=int(sum(q['actual_nearest_closed_wood_surface_distance_m']>float(np.linalg.norm(v))*q['actual_original_leaf_size_m']+.003 for q in adult)))
    raw=(json.dumps(actual,sort_keys=True,separators=(',',':'))+'\n').encode();proof=dict(scope='Exact immutable V11 stored adult source mount vs closed woody mesh nearest triangles; V12 reuses these same inherited points. Source-only geometric distance, not evaluated wind or final visual proof. Native source seat diagnosis separately required before any remapping.',source_V11_native_sha256=MASTER,source_V11_stock_sha256=STOCK,source_V12_pure_sha256=V12,actual_mature_wood_pose_sha256=vsha,actual_3306_old_mount_pose_sha256=H(f32(p)),actual_triangle_count=len(ids),actual_maximum_triangle_enclosing_radius_m=largest,actual_native_prototype_dimensions=dim,actual_original_prototype_nearest_origin_vertex=nearest,actual_native_prototype_nearest_origin_unit_position=v.tolist(),actual_native_prototype_nearest_origin_unit_distance=float(np.linalg.norm(v)),actual_source_adult_distance_summary=summary,actual_worst_20_source_mounts=sorted(adult,key=lambda r:r['actual_nearest_closed_wood_surface_distance_m'],reverse=True)[:20],local_all_exact_triangle_correspondences=dict(name='all-source-seat-distance-records.json',bytes=len(raw),sha256=H(raw)))
    return proof,raw
if __name__=='__main__':
    assert len(sys.argv)==2;out=Path(sys.argv[1]);assert not out.exists();q,b=derive();out.mkdir(mode=0o700)
    with (out/q['local_all_exact_triangle_correspondences']['name']).open('xb')as f:f.write(b)
    with (out/'source-proof.json').open('x')as f:json.dump(q,f,sort_keys=True,indent=2,allow_nan=False);f.write('\n')
    print(json.dumps(dict(source_proof_sha256=disk(out/'source-proof.json'),summary=q['actual_source_adult_distance_summary'],data=q['local_all_exact_triangle_correspondences']),indent=1))
