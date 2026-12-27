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
    P=D/'actual-rebuilt-supported-emergence-silk-v1/Persian-Silk-Rebuilt-Supported-Emergence-v1.blend';stock=D/'actual-rebuilt-supported-emergence-silk-stock-v3/actual-rebuilt-supported-emergence-stock-receipt.json'
    assert sha(P)=='abd82ccf063a798f66661c07e641614886c835685df3062987fcd50b86183f5e'and sha(stock)=='bdb12f917ecaf88e08c36dbb9eb902384211d2f3283ce03e0862128d60e05298'
    R=json.loads(stock.read_bytes());a=json.loads(P.with_suffix('.author.json').read_bytes());assert R['master_sha256']==a['sha256']==sha(P)and R['actual_supported_emergence_stock_pass']and R['actual_native_20um_visible_and_forced_matrix_predicate_exact']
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
    hist=a['stable_axis_history'];leaves=a['flower_anchor_witnesses'];assert len(leaves)==1290
    arr={};rows=[]
    for i,w in enumerate(leaves):
        o=objs[w['name']];assert val(o,O,'*parent')==objs[hist[w['axis']]['native_object']]['addr']
        name=txt(by[val(o,O,'*data')],ID,'name[66]')[2:];assert name.startswith('Actual flowering anatomy variant')
        variant=int(name.rsplit(' ',1)[-1]);ac=by[val(by[val(o,O,'*adt')],AD,'*action')];parts=[];channels={};tag=f'flower_{i:04d}'
        for f in seq(val(ac,AC,'curves'),FC):
            b=by[val(f,FC,'*rna_path')];path=data[b['off']:b['off']+b['length']].split(b'\0',1)[0].decode()
            j=iv(f,FC,'array_index');nv=iv(f,FC,'totvert');b=by[val(f,FC,'*bezt')];assert b['length']==nv*72
            q=np.ndarray((nv,2),dtype='<f4',buffer=data,offset=b['off']+12,strides=(72,4)).copy();ipo=np.ndarray((nv,),dtype='u1',buffer=data,offset=b['off']+48,strides=(72,)).copy()
            assert np.isfinite(q).all()and np.all(np.diff(q[:,0])>0);parts.append([path,j,nv,hd(q),hd(ipo)])
            if path not in ('scale','location','rotation_euler','hide_render','hide_viewport'):continue
            assert np.all(ipo==(0 if path.startswith('hide')else 1));key=tag+'_'+path+'_'+str(j);arr[key]=q;channels[path+':'+str(j)]=dict(array=key,sha256=hd(q),n=len(q))
        assert len(channels)==11
        rows.append(dict(actor=w['name'],axis=w['axis'],station=w['station'],source_donor=name,variant=variant,actual_original_baseline_actor_native_action_sha256=hashlib.sha256(json.dumps(sorted(parts),ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest(),actual_native_curves=channels))
    npz=out/'actual-silk-existing-flower-source-actions.npz';rec=out/'actual-silk-existing-flower-source-actions-receipt.json';assert not npz.exists()and not rec.exists()
    np.savez_compressed(npz,**arr)
    report=dict(scope='Actual pure SDNA source exact 1290 existing Silk flower actors/real parent/bloom donor and native local source FCurves. Actual supported source master/independent stock exact. No Blender run/edit; actual reproductive source array binding only.',species='silk',actual_native_parent_sha256=sha(P),actual_native_stock_sha256=sha(stock),actual_existing_flower_actors=len(rows),actual_numeric_archive_sha256=sha(npz),actual_numeric_archive_bytes=npz.stat().st_size,rows=rows)
    rec.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='rows'}),flush=True)
if __name__=='__main__':main(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
