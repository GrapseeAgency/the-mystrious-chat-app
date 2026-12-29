"""R581 complete source payload of two R579 local donors + all R580 true roots.
Actual old D6 source vertices/roles/bark fields pinned. Native helper fail-closed
and unexecuted; no wider instance contacts, native stock or optical acceptance.
"""
import argparse,hashlib,json,sys
from pathlib import Path
import numpy as np
D6=Path('/workspace/shared/rare-trees-dec25/colorado-blue-spruce/revision-d6/Source')
NEW_DATA_NAMES=('R581 physically closed linked spruce needle donor 0','R581 physically closed linked spruce needle donor 1')
OLD_OBJECT_NAMES=('Distal living botanical geometry · Radial four-angled needle-bearing shoot 0','Distal living botanical geometry · Radial four-angled needle-bearing shoot 1')

def H(b):return hashlib.sha256(b).hexdigest()
def raw(q):return (json.dumps(q,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode()

def payload(src,geometry,roots):
    sys.path.insert(0,str(src));sys.dont_write_bytecode=True
    import crown_modules as C,spruce_bark_maturity as SB
    a=geometry.read_bytes();b=roots.read_bytes();assert H(a)=='662300b03a6c20a3a4f28976cdc78265f54af39212ad104c963a80660d954f7b' and H(b)=='2c164c7c5fdf582c333c68019fb6a4753e9fce5425d24dbabf743830fb9040ba';x=json.loads(a);rr=json.loads(b);assert len(rr['sites'])==5488
    templates=[]
    for var in (0,1):
        old=C.spruce_module(var);new=x['templates'][var];v=np.asarray(new['vertices'],'<f4');orig=np.asarray(old.vertices,'<f4');assert v.shape==orig.shape;assert len(new['donors'])==old.leaf_count and np.array_equal(v[:288],orig[:288]);F=[tuple(z)for z in new['faces']];roles=np.asarray(new['roles'],'u1');assert len(F)==len(old.faces)+old.leaf_count and len(F)==len(roles);assert all(len(z) in (4,6)for z in F)
        oldfield=SB.fields_template(old);fields0=np.asarray([q[:6]for q in oldfield],'<f4');oldrest=np.asarray([q[6]for q in oldfield],'<f4');oldcent=np.asarray([q[7]for q in oldfield],'<f4');center=oldcent.copy();i=288
        # Needles' bark radius is zero and original source timing stays exact;
        # genuine source rest positions/centers re-bound after the rigid shifts.
        for q in new['donors']:
            p=v[i:i+16];assert np.array_equal(p,np.asarray(q['vertices'],'<f4'));assert np.all(fields0[i:i+16,0]==0.);center[i:i+16]=np.repeat(p.reshape(4,4,3).mean(1,dtype='f8').astype('<f4'),4,axis=0);i+=16
        assert i==len(v) and np.array_equal(center[:288],oldcent[:288]) and np.array_equal(v[:288],oldrest[:288]);templates.append(dict(old=old,new_vertices=v,new_faces=F,new_roles=roles,old_fields=fields0,new_rest=v,new_center=center,old_rest=oldrest,old_center=oldcent))
    # Same source age driver and exact per-site output in thin/full f64.
    sites=rr['sites'];assert len(set((r['host'],r['local_site'])for r in sites))==len(sites)
    return templates,sites

def native_install_exact_D6(bpy,src,geometry,roots):
    """Optional root-only native author mutation after complete preflight.
    No save. Original source data/hidden ledger remains archived. Verify exact
    D6 stock before calling; R581 wider physical contact remains unaccepted.
    """
    from mathutils import Vector
    T,sites=payload(src,geometry,roots)
    import spruce_bark_maturity as SB
    D=bpy.data;S=bpy.context.scene;oldmeshes=[];native=[]
    def get(m,n,k,w=1,d='<f4'):
        a=m.attributes[n];v=np.empty(len(a.data)*w,d);a.data.foreach_get(k,v);return v.reshape(-1,w)if w>1 else v
    for var,t in enumerate(T):
        o=D.objects[OLD_OBJECT_NAMES[var]];m=o.data;old=t['old'];v=np.empty(len(m.vertices)*3,'<f4');m.vertices.foreach_get('co',v);assert np.array_equal(v.reshape(-1,3),np.asarray(old.vertices,'<f4')) and [tuple(f.vertices)for f in m.polygons]==[tuple(f)for f in old.faces] and [f.material_index for f in m.polygons]==old.material
        assert len(m.materials)==2 and D.meshes.get(NEW_DATA_NAMES[var])is None
        for j,n in enumerate(SB.NAMES):assert np.array_equal(get(m,n,'value'),t['old_fields'][:,j])
        assert np.array_equal(get(m,SB.REST,'vector',3),t['old_rest'])and np.array_equal(get(m,SB.CENTER,'vector',3),t['old_center'])and np.all(get(m,'bark_stage','value')==np.float32(.22));oldmeshes.append(m)
    linked=[o for o in S.objects if 'shared_distal_site_owner'in o];assert len(linked)==5488
    for row in sites:
        i=row['host'];j=row['local_site'];var=row['template_variant'];o=D.objects['Linked real distal shoot %04d-%02d'%(i,j)];ledger=D.objects['Supported distal needle spray sites %04d'%i];assert o.parent==ledger.parent and o.data==oldmeshes[var] and int(o['shared_distal_site_owner'])==i and int(o['shared_distal_site_index'])==j and int(o['shared_distal_template_variant'])==var
        # Ledger remains exact original source. Old source float32 values
        # copied into existing parent clock properties by D6, never changed.
        attrs=ledger.data.attributes;prefix=f'distal_site_{j:02d}_';z=row['original']
        for name,prop,key in (('organ_birth','birth','birth'),('organ_retire','retire','retire'),('organ_length','size','scale'),('tone_seed','tone','tone')):
            v=float(np.float32(z[key]));assert attrs[name].data[j].value==v and float(o.parent[prefix+prop])==v
        assert np.linalg.norm(np.asarray(ledger.data.vertices[j].co)-np.asarray(row['original_seat']))<1e-6
        oldrot=Vector(row['original_direction']).to_track_quat('Z','Y');assert oldrot.rotation_difference(o.rotation_euler.to_quaternion()).angle<1e-4
        olddrivers=[f for f in o.animation_data.drivers];assert not any(f.data_path=='location'for f in olddrivers);sc=[f for f in olddrivers if f.data_path=='scale'];assert len(sc)==3;clock=[v for v in sc[0].driver.variables if v.name=='a'];assert len(clock)==1 and clock[0].type=='SINGLE_PROP';target=clock[0].targets[0];assert target.data_path=='["Years"]';native.append((o,row,target.id,target.data_path))
    # Only after full original source checks: new linked data from actual R579.
    newmeshes=[]
    def field(m,n,typ,key,vals):
        a=m.attributes.new(n,typ,'POINT');a.data.foreach_set(key,np.ascontiguousarray(vals).ravel());return a
    for var,t in enumerate(T):
        old=oldmeshes[var];old.use_fake_user=True;new=D.meshes.new(NEW_DATA_NAMES[var]);new.from_pydata(t['new_vertices'].tolist(),[],t['new_faces']);new.update();assert len(new.vertices)==len(t['new_vertices']) and [tuple(f.vertices)for f in new.polygons]==t['new_faces']
        for m in old.materials:new.materials.append(m)
        for f,r in zip(new.polygons,t['new_roles']):f.material_index=int(r);f.use_smooth=r==0
        field(new,'bark_stage','FLOAT','value',np.full(len(new.vertices),.22,'<f4'))
        for j,n in enumerate(SB.NAMES):field(new,n,'FLOAT','value',t['old_fields'][:,j])
        field(new,SB.REST,'FLOAT_VECTOR','vector',t['new_rest']);field(new,SB.CENTER,'FLOAT_VECTOR','vector',t['new_center'])
        for j,n in enumerate(SB.NAMES):assert np.array_equal(get(new,n,'value'),t['old_fields'][:,j])
        assert np.array_equal(get(new,SB.REST,'vector',3),t['new_rest'])and np.array_equal(get(new,SB.CENTER,'vector',3),t['new_center']);newmeshes.append(new)
    for o,row,clock,path in native:
        o.data=newmeshes[row['template_variant']];o.rotation_euler=Vector(row['actual_direction']).to_track_quat('Z','Y').to_euler();thin=np.asarray(row['thin']);delta=np.asarray(row['full'])-thin;b=row['axis_birth']
        for k in range(3):
            f=o.driver_add('location',k);d=f.driver;d.type='SCRIPTED';d.expression=f'{thin[k]:.17g}+({delta[k]:.17g})*(0.26+0.74*min(1,max(0,(a-{b:.17g})/8)))';v=d.variables.new();v.name='a';v.type='SINGLE_PROP';v.targets[0].id=clock;v.targets[0].data_path=path;assert d.is_simple_expression
    return dict(scope='R581 native candidate only, actual author/reopen and all wider contacts still pending',actual_new_linked_sites=len(native),actual_new_meshes=[m.name for m in newmeshes],old_original_meshes_archived=[m.name for m in oldmeshes],original_hidden_ledgers_and_site_clocks_unchanged=True)

def main(src,geometry,roots,out):
    T,sites=payload(src,geometry,roots);proof=[]
    for var,t in enumerate(T):
        old=t['old'];proof.append(dict(variant=var,actual_old_source_f32_sha256=H(np.asarray(old.vertices,'<f4').tobytes()),actual_new_source_f32_sha256=H(t['new_vertices'].tobytes()),actual_new_source_face_sha256=H(raw(t['new_faces'])),actual_old_bark_scalar_fields_sha256=H(t['old_fields'].tobytes()),actual_new_rest_field_sha256=H(t['new_rest'].tobytes()),actual_new_center_field_sha256=H(t['new_center'].tobytes()),old_faces=len(old.faces),new_faces=len(t['new_faces']),actual_vertices=len(t['new_vertices']),actual_old_wood_points_exact=288,actual_original_needles=old.leaf_count))
    a=np.asarray([x['thin']+x['full']+x['actual_direction'] for x in sites],'<f8');assert a.shape==(5488,9);q=dict(scope='actual source payload two complete R579 local donors and all R580 root positions; optional fail-closed native helper not run. No wider contact/native/optic claim.',actual_R579_source_sha256=H(geometry.read_bytes()),actual_R580_source_sha256=H(roots.read_bytes()),actual_source_template_rows=proof,actual_source_root_sites=len(sites),actual_true_root_arrays_sha256=H(a.tobytes()),source_clock_and_ledger_immutable=True)
    out.write_bytes(raw(q));print(json.dumps(q,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=D6);[p.add_argument(k,type=Path)for k in ('geometry','roots','out')];a=p.parse_args();main(a.source,a.geometry,a.roots,a.out)
