"""Pure exact SDNA readback of already locally authored, independently
stocked reconstructed Silk structural master. No Blender execution or
source mutation. Small exact donor/action numerical archive. Reuses the
pinned original pure SDNA parser only; all actual current parent source pins
verified, no historical missing binary reconstruction claim.
"""
from pathlib import Path
import sys,struct,ast,hashlib,json,resource,collections,math,re
import numpy as np
import zstandard as z
resource.setrlimit(resource.RLIMIT_AS,(3*1024**3,3*1024**3))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def hd(a):return hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
def main(base,out):
    D=Path(__file__).resolve().parent
    P=D/'actual-rebuilt-structural-cambium-silk-v1/Persian-Silk-Rebuilt-Structural-v4.blend';stock=D/'actual-rebuilt-structural-cambium-silk-stock-v1/actual-rebuilt-structural-native-stock-receipt.json'
    assert sha(P)=='36c6b475b523272caef854778a497c4d11ff81d7c17ae5e0d4421c41b7053781'and sha(stock)=='c2fde07c05ee6d4c8193c3cd2619b57f6a618646bfc86f5748e29d2c2bc8b504'
    R=json.loads(stock.read_bytes());a=json.loads(P.with_suffix('.author.json').read_bytes());assert R['actual_reconstructed_master_sha256']==a['sha256']==sha(P)and R['actual_complete_structural_native_stock_pass']
    helper=base/'neutral_factory_ui.py';assert sha(helper)=='61a3504c9c7993f60575acdd2b97cc4e53561f817b9f33888d6d112e3e1c478d'
    wanted={'blocks','dnabytes','sdna','seek_unpack'};sel=[n for n in ast.parse(helper.read_text()).body if isinstance(n,ast.FunctionDef)and n.name in wanted];assert len(sel)==4
    H=dict(struct=struct,z=z,collections=collections,math=math,re=re);exec(compile(ast.Module(body=sel,type_ignores=[]),str(helper),'exec'),H)
    data,_=H['seek_unpack'](P.read_bytes());bs=H['blocks'](data);T={t['type']:t for t in H['sdna'](H['dnabytes'](data,bs))};by={b['addr']:b for b in bs if b['addr']}
    def val(b,t,k,fmt='<Q',shift=0):return struct.unpack_from(fmt,data,b['off']+shift+t['fields'][k]['offset'])[0]
    def txt(b,t,k,shift=0):
        f=t['fields'][k];o=b['off']+shift+f['offset'];return data[o:o+f['bytes']].split(b'\0',1)[0].decode('utf-8')
    def iv(b,t,k,shift=0):return val(b,t,k,{'int':'<i','short':'<h','char':'<b','unsigned int':'<I','ushort':'<H','uchar':'<B'}[t['fields'][k]['ctype']],shift)
    def seq(first,t):
        seen=set()
        while first:
            assert first not in seen;seen.add(first);b=by[first];yield b;first=val(b,t,'*next')
    ID,O,ME,CD,CL,KEY,KB,AD,AC,FC=(T[k]for k in ('ID','Object','Mesh','CustomData','CustomDataLayer','Key','KeyBlock','AnimData','bAction','FCurve'))
    objs={txt(b,ID,'name[66]')[2:]:b for b in bs if b['index']==O['index']and b['code']==b'OB\0\0'}
    meshes={txt(b,ID,'name[66]')[2:]:b for b in bs if b['index']==ME['index']and b['code']==b'ME\0\0'}
    def layer(m,dom,name,kind,dt,n):
        shift=ME['fields'][dom]['offset'];q=by[val(m,CD,'*layers',shift=shift)];rows=[]
        for i in range(iv(m,CD,'totlayer',shift)):
            k=i*CL['sdna_size']
            if txt(q,CL,'name[68]',k)!=name:continue
            assert iv(q,CL,'type',k)==kind;b=by[val(q,CL,'*data',shift=k)];nr=n*np.dtype(dt).itemsize;assert b['length']==(nr+3)//4*4
            rows.append(np.frombuffer(data,dtype=dt,count=n,offset=b['off']))
        assert len(rows)==1,(dom,name,len(rows));return rows[0]
    def donor(name):
        m=meshes[name];nv,ne,nf,nl=[iv(m,ME,k)for k in ('totvert','totedge','totpoly','totloop')]
        v=layer(m,'vdata','position',48,'<f4',nv*3).reshape(nv,3);e=layer(m,'edata','.edge_verts',46,'<i4',ne*2).reshape(ne,2);c=layer(m,'ldata','.corner_vert',11,'<i4',nl)
        b=by[val(m,ME,'*poly_offset_indices')];assert b['length']==(nf+1)*4;off=np.frombuffer(data,dtype='<i4',count=nf+1,offset=b['off'])
        mi=layer(m,'pdata','material_index',11,'<i4',nf)
        ptr=by[val(m,ME,'**mat')];mats=[txt(by[struct.unpack_from('<Q',data,ptr['off']+8*j)[0]],ID,'name[66]')[2:]for j in range(iv(m,ME,'totcol'))]
        kp=val(m,ME,'*key');keys=[]
        if kp:
            kb=by[kp];assert iv(kb,KEY,'type')==1
            for k in seq(val(kb,KEY,'block'),KB):
                b=by[val(k,KB,'*data')];assert b['length']==nv*12 and iv(k,KB,'totelem')==nv
                keys.append((txt(k,KB,'name[64]'),np.frombuffer(data,dtype='<f4',count=nv*3,offset=b['off']).reshape(nv,3)))
        return v,e,c,off,mi,mats,keys
    B=base/'structural-realism/actual-mature-organ-wood-seat-study';p=B/'actual-mature-terminal-donor-support-attempt1/silk-actual-mature-terminal-donor-support.json';q=B/'actual-native-leaf-pinna-selective-seat-v3-attempt2/silk-actual-leaf-pinna-seat-candidate.json'
    assert sha(p)=='4a8ec2ae027e58acad26c3f85a34dd024f7e57ddb077d7d35ba78745a1bcbf60'and sha(q)=='ff3053915bf8321f041b0faec70c125d88f453cf61fb8f19980b89d86184f0cc'
    old=json.loads(p.read_bytes());plan=json.loads(q.read_bytes())
    living=D/'actual-rebuilt-living-crown-silk-stock-v1/actual-rebuilt-living-crown-native-stock-receipt.json';assert sha(living)=='f3a0f4d946347ac994856ce671715774928872aa22139c5a69ea6a03dca0e2db'
    L=json.loads(living.read_bytes())['actual_native_source_donors'];A={};rows=[]
    names=sorted(old['actual_native_rooted_leaf_flower_donor_rows'])+[f'Native twice-divided compound leaf • {i:02d}'for i in range(2)]
    for i,name in enumerate(names):
        tag=f'donor_{i:02d}'if i<11 else f'nursery_{i-11:02d}'
        v,e,c,off,mi,mats,keys=donor(name)
        if i<11:
            row=old['actual_native_rooted_leaf_flower_donor_rows'][name];assert hd(v)==row['actual_mesh_vertex_sha256'];n=row['actual_native_root_ring_vertices']
            assert hd(v[:n])==row['actual_root_ring_sha256']and [hd(x[:n])for _,x in keys]==row['actual_root_shape_key_ring_sha256']
            if name.startswith('Native twice-divided'):
                pr=next(x for x in plan['actual_source_donor_root_seat_rows']if x['donor']==name);assert pr['actual_original_position_float32_sha256']==hd(v)
                assert [x['name']for x in pr['actual_existing_native_shape_key_target_payloads']]==[k for k,_ in keys]and [x['original_position_float32_sha256']for x in pr['actual_existing_native_shape_key_target_payloads']]==[hd(x)for _,x in keys]
        else:
            row=next(x for x in L if x['mesh']==name);n=5;assert hd(v)==row['coordinate_sha256']and [hd(x)for _,x in keys]==[row['coordinate_sha256'],row['actual_native_folded_source_sha256']]
        A[tag+'_positions']=v;A[tag+'_corners']=c;A[tag+'_offsets']=off;A[tag+'_edges']=e;A[tag+'_materials']=mi
        for j,(k,x)in enumerate(keys):A[tag+f'_shape_{j:02d}']=x
        rows.append(dict(donor=name,archive_tag=tag,actual_vertices=len(v),actual_faces=len(off)-1,actual_original_position_sha256=hd(v),actual_original_topology_corner_sha256=hd(c),actual_original_topology_offsets_sha256=hd(off),actual_actual_native_edge_vertices_sha256=hd(e),actual_native_face_material_sha256=hd(mi),actual_native_material_names=mats,actual_relative_key_names=[k for k,_ in keys],actual_relative_key_sha256=[hd(x)for _,x in keys],actual_exact_root_ring_vertices=n))
    Hpath=D/'actual-rebuilt-supported-emergence-silk-v1/actual-distinct-supported-emergence-author-receipt.json';assert sha(Hpath)=='ffe4c91aa0e418a1d836eb089d86cddb5bab88e7fd919119a64f6b00eda5d9eb'
    support=json.loads(Hpath.read_bytes());assert support['exact_reconstructed_prior_master_sha256']==sha(P)and support['actual_historical_all_4607_native_organ_gate_fingerprints_and_replacements_exact']
    organ={x['actor']:x for x in support['organ_rows']if x['kind']=='flower'};flower=[]
    for i,w in enumerate(a['flower_anchor_witnesses']):
        o=objs[w['name']];sr=organ[w['name']];assert sr['axis']==w['axis']and sr['mesh']==txt(by[val(o,O,'*data')],ID,'name[66]')[2:]
        ac=by[val(by[val(o,O,'*adt')],AD,'*action')];tag=f'flower_actor_{i:04d}';channels={}
        for f in seq(val(ac,AC,'curves'),FC):
            b=by[val(f,FC,'*rna_path')];path=data[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode()
            if path not in ('scale','hide_render','hide_viewport'):continue
            j=iv(f,FC,'array_index');n=iv(f,FC,'totvert');b=by[val(f,FC,'*bezt')];assert b['length']==n*72
            v=np.ndarray((n,2),dtype='<f4',buffer=data,offset=b['off']+12,strides=(72,4)).copy()
            ipo=np.ndarray((n,),dtype='u1',buffer=data,offset=b['off']+48,strides=(72,)).copy();assert np.all(ipo==(0 if path.startswith('hide')else 1))and np.all(np.diff(v[:,0])>0)
            if path.startswith('hide'):assert hd(v)==sr['old_visibility_float32_sha256']
            k=tag+'_'+path+'_'+str(j);A[k]=v;channels[path+':'+str(j)]=dict(array=k,sha256=hd(v))
        assert len(channels)==5
        flower.append(dict(actor=w['name'],axis=w['axis'],station=w['station'],donor=sr['mesh'],source_channels=channels,actual_exact_supported_visibility_gate=sr['new_visibility_gate']))
    assert len(flower)==len(organ)==1290
    npz=out/'actual-silk-organ-donor-source-numeric.npz';rec=out/'actual-silk-organ-donor-source-numeric-receipt.json';assert not npz.exists()and not rec.exists()
    np.savez_compressed(npz,**A)
    result=dict(scope='Exact pure local actual rebuilt structural Silk .blend SDNA donor+flower actor channel export, not Blender execution or historical missing binary claim. Original exact donor receipt and real supported gate plan bound.',species='silk',actual_native_source_sha256=sha(P),actual_native_structural_stock_sha256=sha(stock),actual_exact_historical_donor_census_sha256=sha(p),actual_exact_historical_leaf_pinna_plan_sha256=sha(q),actual_donor_meshes=len(rows),actual_flower_actor_source_channels=len(flower),actual_flower_actor_source_rows=flower,actual_exact_supported_author_receipt_sha256=sha(Hpath),actual_exact_nursery_source_stock_sha256=sha(living),actual_source_numeric_archive_sha256=sha(npz),actual_source_numeric_archive_bytes=npz.stat().st_size,actual_pinned_pure_sdna_parser_sha256=sha(helper),rows=rows)
    rec.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in ('rows','actual_flower_actor_source_rows')}),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
