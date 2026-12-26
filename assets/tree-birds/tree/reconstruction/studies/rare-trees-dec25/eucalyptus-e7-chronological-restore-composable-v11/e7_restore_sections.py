"""Distinct E7 immutable native chronological restore split after old 75s
full-ledger scope timed out. Each independent leg opens exact native master
and replays ALL nine original dates, then restores f43; no skipped dates,
source change or render. World+scar exact before/after in one complete leg;
four exhaustive disjoint source row legs, actual canonical streams compose
to the prior exact aggregate. Old accepted derived dormant matrix_local
classification alone allowed exactly as prior E7 (not a world exception).
Root-only guarded native source, no launch in this module."""
import sys,json,hashlib,collections,datetime
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(BASE/'eucalyptus-e7-cortex-id-fixed-v1'))
import e7_native_cortex as E
C=E.C;R=E.R;V=E.V;P=E.P;H=E.H;js=E.js
MP='1e233178ce1561956447e27c445671e06092bb552bbd13473a8fd4087b0975b0';AP='db5968f8a77a8407105c9058a91b400b5097a8fafb634027b6d65dbae2bac342';PP='9c9363dfb255d1eee6e1621c88f4c0d52a1f086f940cc006b92daf86d12640fa';FAILED='6815f3ad6d9a952f439f66205bc40efa4029feae0a2933ec3b2bbb3f4a408f32'
ROOT=E.ROOT/'restore-composable-v1';FRAMES=E.FRAMES;SECTIONS=((0,1604),(1604,3208),(3208,4812),(4812,6416))
def stamp(msg,*x):print(datetime.datetime.now(datetime.timezone.utc).isoformat(),msg,*x,flush=True)
def authority(bpy):
    assert P.disk(E.ROOT/'restore/native.log')==FAILED and not (E.ROOT/'restore/proof.json').exists()
    c=E.setup(bpy,True,MP,AP);E.chain(c,'restore',PP);assert c['S'].frame_current==43;return c
def traversal(bpy,c):
    S=c['S'];assert S.frame_current==43
    for f in FRAMES:
        S.frame_set(f);bpy.context.evaluated_depsgraph_get();stamp('actual full chronology',f)
    S.frame_set(43);dg=bpy.context.evaluated_depsgraph_get();assert S.frame_current==43;stamp('actual chronological restore',43);return dg
def world_scope(bpy,c):
    baseline=c['baseline'];dg=bpy.context.evaluated_depsgraph_get();w,rows,oth,rh=V.world(bpy,c['A'],dg)
    assert w==baseline['actual_all_6416_world_phase'] and oth==baseline['actual_6396_unchanged_world_sha256'] and rh=={k:v[2]for k,v in baseline['actual_new_full_source_and_world_row_digests'].items()}
    dormant=sorted(n for n,x in rows.items()if not x['actual_source_live']);assert len(dormant)==w['actual_dormant_or_render_hidden_objects'];del rows
    scar=E.normalized_scar_fields(bpy,c,dg);assert scar==baseline['actual_initial_20_scar_world_and_geometry'];stamp('initial exact 6416 world/basis and 20 scar geometry',len(rh))
    dg=traversal(bpy,c);post,rows2,oth2,rh2=V.world(bpy,c['A'],dg);assert post==w and oth2==oth and rh2==rh and sorted(n for n,x in rows2.items()if not x['actual_source_live'])==dormant;del rows2
    scar2=E.normalized_scar_fields(bpy,c,dg);assert scar2==scar;stamp('final exact 6416 world/basis and 20 scar geometry',len(rh2))
    return dict(actual_all_6416_world_basis_parent_condition_before_after_exact=True,actual_all_20_scar_geometry_and_render_chronology_before_after_exact=True,actual_initial_and_restored_world_phase=w,actual_all_6416_world_row_hashes=rh,actual_6396_other_world_hash=oth,actual_20_scar_geometry_before_after=scar,actual_real_native_dormant_or_hidden_names=dormant)
def actual_live(o,c,dg,age):
    e=o.evaluated_get(dg);axis=R.ownership(o);hidden=bool(o.hide_render or e.hide_render or any(x.hide_render for x in o.users_collection));unborn=retired=False
    if axis is not None:
        q=c['A'][axis];unborn=age<=float(q['birth']);retired=age>=float(q['retirement'])
    return not(hidden or unborn or (retired and not o.name.startswith('Wood scar ')))
def source_scope(bpy,c,index,out,worldpin):
    world=E.read(ROOT/'world/proof.json',worldpin);assert world['complete']and world['mode']=='world'and world['native_sha256']==MP and world['source_author_sha256']==AP and world['previous_receipt_sha256']==PP and world['actual_exact_chronological_frames']==list(FRAMES)
    W=world['actual_native_world_restore'];assert W['actual_all_6416_world_basis_parent_condition_before_after_exact'] and W['actual_all_20_scar_geometry_and_render_chronology_before_after_exact']
    B=c['baseline'];prior=B['actual_new_full_source_and_world_row_digests'];assert W['actual_all_6416_world_row_hashes']=={k:v[2]for k,v in prior.items()}
    dormant=set(W['actual_real_native_dormant_or_hidden_names']);known=set(c['restore']['actual_known_nonpersisted_derived_matrix_local_rows']);names=sorted(prior);S=c['S'];objects=sorted(S.objects,key=lambda x:x.name);assert [o.name for o in objects]==names and len(names)==6416
    start,end=SECTIONS[index];dg=traversal(bpy,c);clock=c['clock'].evaluated_get(dg);age=float(clock['Years']);day=float(clock['Day']);phase=W['actual_initial_and_restored_world_phase'];assert age==phase['age_years'] and day==phase['local_day'] and S.camera.name==B['actual_new_full_raw_ledger']['camera']
    rows={};seen={};ng={};cnt=collections.Counter();nmesh=0;diff=[];paths={n:out.parent/(n+'.canonical-source')for n in ('raw','source','persistent','mesh')};assert all(not p.exists()for p in paths.values());streams={n:p.open('xb')for n,p in paths.items()};peels={o.name for o in c['peels']}
    try:
        for i,o in enumerate(objects[start:end],start):
            n=o.name;q=R.object_row(o,ng);r={k:v for k,v in q.items()if k!='matrix'};st=R.static_transform(o);raw=R.E.js(q);source=R.E.js(r);persistent=R.E.js([n,st])
            # Exact original R.snapshot aggregate stream and C.rows_digest
            # per-object hashes. Every old driver/action/modifier/source
            # value and every persistent source RNA component included.
            streams['raw'].write(raw);streams['source'].write(source);streams['persistent'].write(persistent)
            p=[H(js(r)),H(js(st)),H(js(q['matrix'])),R.finite(q['matrix'])];old=prior[n];assert p[:2]==old[:2],(n,'source/persistent restore mismatch')
            if p[2:]!=old[3:]:
                assert n in known and n in dormant and not actual_live(o,c,dg,age),(n,'actual unapproved derived local difference')
                diff.append(n)
            rows[n]=p
            for x in q['modifier_sources']:cnt[x['type']+(' supported IDProperties'if x['IDProperties']['supported']else' RNA rejects IDProperties')]+=1
            if o.type=='MESH':
                k=o.data.name
                if k not in seen:seen[k]=R.E.mesh_digest(o,c['t'],peels)
                streams['mesh'].write(R.E.js([n,k,seen[k]]));nmesh+=1
            if (i-start+1)%400==0:stamp('exact native section rows',index,i-start+1,end-start)
    finally:
        for f in streams.values():f.close()
    assert list(rows)==names[start:end];rawbase=B['actual_new_full_raw_ledger'];assert (S.frame_current,[S.frame_start,S.frame_end,S.render.fps],S.camera.name,len(S.objects))==(43,rawbase['timeline'],rawbase['camera'],6416)
    return dict(actual_all_section_source_and_persistent_rows_exact=True,actual_source_row_interval=[start,end],actual_source_row_digests=rows,actual_source_section_names=names[start:end],actual_only_prior_known_dormant_derived_matrix_difference_names=diff,actual_source_native_mesh_count=nmesh,actual_unique_original_native_mesh_digests=seen,actual_modifier_RNA_IDProperties_census=dict(cnt),actual_original_native_modifier_group_sha256=ng,actual_frame_current=43,actual_timeline=rawbase['timeline'],actual_camera=rawbase['camera'],actual_objects=6416,actual_local_canonical_streams=[dict(kind=n,name=p.name,bytes=p.stat().st_size,sha256=P.disk(p))for n,p in paths.items()],actual_exact_prior_world_restore_sha256=worldpin)
def main(bpy,mode,previous,out):
    assert mode=='world'or mode in tuple('source-%d'%x for x in range(4));assert out==ROOT/mode/'proof.json' and not out.exists();c=authority(bpy);z=dict(scope='Distinct full chronological restore composable leg; immutable exact E7 master, no author/render/save.',mode=mode,complete=True,native_sha256=MP,source_author_sha256=AP,previous_receipt_sha256=previous,source_E61_sha256=P.E61,source_exact_all_nine_date_inputs_sha256=PP,source_exact_prior_restore_timeout_log_sha256=FAILED,actual_exact_chronological_frames=list(FRAMES),actual_restored_frame=43)
    if mode=='world':assert previous==PP;z['actual_native_world_restore']=world_scope(bpy,c)
    else:z['actual_native_source_restore_section']=source_scope(bpy,c,int(mode[-1]),out,previous)
    assert not bpy.data.libraries and not bpy.utils.blend_paths(absolute=False,packed=False)
    with out.open('x')as f:json.dump(z,f,sort_keys=True,indent=2);f.write('\n')
if __name__=='__main__':
    import bpy
    mode,previous,out=sys.argv[sys.argv.index('--')+1:];main(bpy,mode,previous,Path(out))
